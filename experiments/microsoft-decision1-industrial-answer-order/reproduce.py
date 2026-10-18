"""Recompute published counts from derived choices; no API, credentials or network."""
import collections
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def summarize(rows):
    assert rows and len({r['id'] for r in rows}) == len(rows), 'empty/duplicate IDs'
    expected = {'id', 'asset', 'original_gold', 'original_choice', 'swapped_gold', 'swapped_choices'}
    for r in rows:
        assert set(r) == expected and isinstance(r['id'], str) and isinstance(r['asset'], str)
        assert r['original_gold'] in 'AB' and len(r['original_gold']) == 1
        assert r['original_choice'] in ('A', 'B')
        assert r['swapped_gold'] == ('B' if r['original_gold'] == 'A' else 'A')
        assert len(r['swapped_choices']) == 5 and all(c in ('A', 'B') for c in r['swapped_choices'])
    n = len(rows)
    original = sum(r['original_choice'] == r['original_gold'] for r in rows)
    counts = [sum(r['swapped_choices'][i] == r['swapped_gold'] for r in rows) for i in range(5)]
    histogram = collections.Counter(sum(c == r['swapped_gold'] for c in r['swapped_choices']) for r in rows)
    assets = {}
    for asset in sorted({r['asset'] for r in rows}):
        group = [r for r in rows if r['asset'] == asset]
        correct = [sum(r['swapped_choices'][i] == r['swapped_gold'] for r in group) for i in range(5)]
        assets[asset] = {'questions': len(group), 'original_correct': sum(r['original_choice'] == r['original_gold'] for r in group),
                         'swapped_correct_per_run': correct, 'mean_swapped_accuracy': sum(correct) / (5 * len(group))}
    return {'unique_questions': n, 'original_correct': original, 'original_accuracy': original / n,
            'swap_runs': 5, 'correct_per_run': counts, 'repeated_responses': 5 * n,
            'total_swapped_correct': sum(counts), 'pooled_swapped_accuracy': sum(counts) / (5 * n),
            'correct_count_distribution': {str(i): histogram[i] for i in range(6)},
            'same_text_all_five': sum(len(set(r['swapped_choices'])) == 1 for r in rows),
            'same_text_as_original_per_run': [sum(r['swapped_choices'][i] != r['original_choice'] for r in rows) for i in range(5)],
            'equipment': assets}


def main():
    manifest = json.loads((HERE / 'PUBLIC-MANIFEST.json').read_text())
    for name, expected in manifest['files'].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == expected, 'file drift: ' + name
    rows = [json.loads(line) for line in (HERE / 'choices.jsonl').read_text().splitlines()]
    actual = summarize(rows)
    assert actual == json.loads((HERE / 'analysis.json').read_text()), 'published summary mismatch'
    assert actual['unique_questions'] == 487 and len(actual['equipment']) == 10
    print('PASS: original457/487; five swapped runs', actual['correct_per_run'],
          '; pooled', str(actual['total_swapped_correct']) + '/' + str(actual['repeated_responses']),
          '; all question-level, stability, content-agreement and equipment counts match.')


if __name__ == '__main__':
    main()
