"""Recompute the published comparison from saved choices and upstream data.

Standard library only. This program makes no network or model/API requests.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FLIP = {'A': 'B', 'B': 'A'}
MODELS = ('decision', 'muse')
PHASES = ('original', 'swapped')
FIELDS = {'decision_id', 'decision_original', 'decision_swapped', 'muse_original', 'muse_swapped', 'decision_swapped_repeats'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def category(first, second):
    return ('both_wrong', 'second_only', 'first_only', 'both_correct')[2 * int(first) + int(second)]


def compute(source, records):
    require(len(source) == len(records) and len(source) > 0, 'panel length')
    rows = []
    for question, answer in zip(source, records):
        identity = question['subject'] + ':' + str(question['id'])
        require(set(answer) == FIELDS and answer['decision_id'] == identity, 'record shape/order')
        require(question['option_ids'] == ['A', 'B'] and len(question['options']) == 2 and len(question['correct']) == 2 and sum(question['correct']) == 1 and all(type(v) is bool for v in question['correct']), 'binary source shape')
        require(all(answer[m+'_'+p] in ('A', 'B', None) for m in MODELS for p in PHASES), 'choice')
        repeats = answer['decision_swapped_repeats']
        require(repeats and all(v in FLIP for v in repeats) and repeats[0] == answer['decision_swapped'], 'repeat binding')
        gold = question['option_ids'][question['correct'].index(True)]
        row = {'decision_id': identity, 'asset': question['asset_name'], 'gold': gold, 'swapped_gold': FLIP[gold], 'choices': answer}
        row['correct'] = {m: {p: answer[m+'_'+p] == (gold if p == 'original' else FLIP[gold]) for p in PHASES} for m in MODELS}
        row['both_wrong'] = {m: all(answer[m+'_'+p] in FLIP and not row['correct'][m][p] for p in PHASES) for m in MODELS}
        rows.append(row)
    require(len({r['decision_id'] for r in rows}) == len(rows), 'duplicate questions')

    def score(group, model, phase):
        correct = sum(r['correct'][model][phase] for r in group)
        return {'n': len(group), 'correct': correct, 'accuracy': correct/len(group), 'invalid': sum(r['choices'][model+'_'+phase] is None for r in group)}

    phase_scores = {m: {p: score(rows, m, p) for p in PHASES} for m in MODELS}
    paired = {}
    for model in MODELS:
        counts = dict.fromkeys(('both_correct', 'first_only', 'second_only', 'both_wrong', 'invalid_pair'), 0)
        content = 0
        for row in rows:
            a, b = (row['choices'][model+'_'+p] for p in PHASES)
            valid = a in FLIP and b in FLIP
            counts[category(row['correct'][model]['original'], row['correct'][model]['swapped']) if valid else 'invalid_pair'] += 1
            content += valid and a == FLIP[b]
        paired[model] = {**counts, 'same_content': content}
    equipment = {}
    for asset in sorted({r['asset'] for r in rows}):
        group = [r for r in rows if r['asset'] == asset]
        equipment[asset] = {'n': len(group), 'scores': {m: {p: score(group, m, p) for p in PHASES} for m in MODELS}, 'both_wrong': {m: sum(r['both_wrong'][m] for r in group) for m in MODELS}}
    sets = {m: {r['decision_id'] for r in rows if r['both_wrong'][m]} for m in MODELS}
    repeat_count = len(rows[0]['choices']['decision_swapped_repeats'])
    require(all(len(r['choices']['decision_swapped_repeats']) == repeat_count for r in rows), 'repeat count')
    correct_counts = [sum(v == r['swapped_gold'] for v in r['choices']['decision_swapped_repeats']) for r in rows]
    return {'n': len(rows), 'phase_scores': phase_scores, 'within_model_paired': paired,
            'cross_model_correctness': {p: dict(collections.Counter(category(r['correct']['decision'][p], r['correct']['muse'][p]) for r in rows)) for p in PHASES},
            'gap_correct_decision_minus_muse': {p: phase_scores['decision'][p]['correct']-phase_scores['muse'][p]['correct'] for p in PHASES},
            'all_equipment': equipment,
            'repeated_error_overlap': {'shared_ids': sorted(sets['decision'] & sets['muse']), 'decision_only_ids': sorted(sets['decision'] - sets['muse']), 'muse_only_ids': sorted(sets['muse'] - sets['decision'])},
            'decision_repetitions_context': {'runs': repeat_count, 'correct_per_run': [sum(r['choices']['decision_swapped_repeats'][i] == r['swapped_gold'] for r in rows) for i in range(repeat_count)], 'always_correct': correct_counts.count(repeat_count), 'always_wrong': correct_counts.count(0), 'variable': sum(0 < v < repeat_count for v in correct_counts), 'same_content_all_repeats': sum(len(set(r['choices']['decision_swapped_repeats'])) == 1 for r in rows)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path, required=True, help='Pinned upstream all.jsonl; see README for download URL')
    args = parser.parse_args()
    manifest = json.loads((ROOT/'PUBLIC-MANIFEST.json').read_text())
    for name, expected in manifest['files'].items():
        require(sha(ROOT/name) == expected, 'public file drift: '+name)
    provenance = json.loads((ROOT/'provenance.json').read_text())
    require(sha(args.dataset) == provenance['dataset']['sha256'], 'dataset hash mismatch')
    population = [json.loads(line) for line in args.dataset.read_text().splitlines()]
    source = [r for r in population if len(r['options']) == 2]
    require(len(population) == 2667 and len(source) == 487, 'dataset census')
    records = [json.loads(line) for line in (ROOT/'records.jsonl').read_text().splitlines()]
    result = compute(source, records)
    require(result == json.loads((ROOT/'results.json').read_text()), 'reported results differ')
    print('REPRODUCTION PASS: all 487 IDs, original/swapped scores, equipment groups, paired/error overlap and five-run Decision context match.')
    for model in MODELS:
        print(model, {phase: result['phase_scores'][model][phase] for phase in PHASES})


if __name__ == '__main__':
    main()
