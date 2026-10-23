#!/usr/bin/env python3
"""Offline replay from public final text and a hash-verified upstream answer key."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import re
from factorial import MODELS, analyze

HERE = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text())


def score(text, stop_reason, labels, gold):
    match = re.fullmatch(r'([A-Z])\.?', text.strip())
    predicted = match.group(1) if match else None
    valid = stop_reason == 'end_turn' and predicted in labels
    return valid, valid and predicted == gold


def replay(dataset):
    provenance = read(HERE / 'provenance.json')
    if hashlib.sha256(dataset.read_bytes()).hexdigest() != provenance['dataset']['sha256']:
        raise ValueError('Dataset hash mismatch; use the pinned standard all.jsonl.')
    questions = [json.loads(line) for line in dataset.read_text().splitlines()]
    if len(questions) != 2667:
        raise ValueError('Dataset population mismatch.')
    original = sorted(random.Random(42).sample(range(2667), 500))
    indices = [original[i] for i in sorted(random.Random(250).sample(range(500), 250))]
    records = read(HERE / 'responses.json')
    grouped = {}
    for r in records:
        key = (r['source_index'], r['model'])
        if key in grouped or key[0] not in indices or key[1] not in MODELS:
            raise ValueError('Duplicate or unexpected response.')
        grouped[key] = r
    if len(grouped) != 500:
        raise ValueError('Expected all 500 responses.')
    pairs = []
    for i in indices:
        q = questions[i]
        gold = [label for label, correct in zip(q['option_ids'], q['correct']) if correct]
        if len(gold) != 1:
            raise ValueError('Expected a single gold answer.')
        pair = dict(source_index=i, asset=q['asset_name'], polarity=q['question_type'], option_count=len(q['options']))
        for short, model in zip(('sonnet', 'opus'), MODELS):
            r = grouped[(i, model)]
            valid, correct = score(r['text'], r['stop_reason'], q['option_ids'], gold[0])
            pair.update({short+'_correct': correct, short+'_valid': valid,
                         short+'_invalid_format': not valid, short+'_valid_wrong': valid and not correct})
        pairs.append(pair)
    return analyze(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', required=True, type=Path)
    parser.add_argument('--output', type=Path, help='Optional new JSON file; existing files are never overwritten.')
    args = parser.parse_args()
    manifest = read(HERE / 'SHA256SUMS.json')
    for name, expected in manifest.items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != expected:
            raise ValueError('Public package drift: ' + name)
    result = replay(args.dataset)
    if result != read(HERE / 'expected-analysis.json'):
        raise ValueError('Recomputed analysis differs from reviewed results.')
    if args.output:
        with args.output.open('x') as f:
            json.dump(result, f, indent=2, allow_nan=False); f.write('\n')
    print('PASS: 500 responses, paired accuracy/format scores, all factorial cells and 104 contrasts match reviewed results.')


if __name__ == '__main__':
    main()
