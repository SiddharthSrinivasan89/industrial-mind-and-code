"""Reproduce the published aggregate scores from the released paired outcomes."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent
ARMS = ('text', 'ontology')


def main():
    config = json.loads((ROOT / 'replay-config.json').read_text(encoding='utf-8'))
    with (ROOT / 'paired-outcomes.csv').open(newline='', encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))

    total_correct = Counter()
    required_facts = Counter()
    paired = Counter()
    by_mode = defaultdict(Counter)
    by_source = defaultdict(Counter)
    by_group = defaultdict(list)
    for row in rows:
        correct = {arm: int(row[f'{arm}_correct']) for arm in ARMS}
        coverage = {arm: int(row[f'{arm}_all_required_facts']) for arm in ARMS}
        if (set(correct.values()) | set(coverage.values())) - {0, 1}:
            raise ValueError('Outcome and coverage flags must be binary')
        total_correct.update(correct)
        required_facts.update(coverage)
        by_mode[row['mode']].update(total=1, **correct)
        by_source[row['scenario_source']].update(total=1, **correct)
        difference = correct['ontology'] - correct['text']
        by_group[row['plant_pair']].append(difference)
        paired[{0: 'tie', -1: 'text', 1: 'ontology'}[difference]] += 1

    groups = list(by_group.values())
    if (len(rows) != config['question_count'] or len(groups) != config['group_count']
            or any(len(group) != config['questions_per_group'] for group in groups)):
        raise ValueError('Released rows do not match the paired design')

    bootstrap = config['group_bootstrap']
    rng = Random(bootstrap['seed'])
    deltas = [sum(group) for group in groups]
    draws = sorted(100 * sum(rng.choices(deltas, k=len(groups))) / len(rows)
                   for _ in range(bootstrap['draws']))
    result = {
        'questions': len(rows),
        'plant_pairs': len(groups),
        'correct': total_correct,
        'paired': paired,
        'by_mode': by_mode,
        'by_scenario_source': by_source,
        'all_required_facts': required_facts,
        'ontology_lift_points': 100 * sum(deltas) / len(rows),
        'clustered_percentile_95': [draws[i] for i in bootstrap['interval_indices_zero_based']],
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
