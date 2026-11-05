#!/usr/bin/env python3
"""Replay published PCB classifications, labels and rectangle overlap offline."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = ('bent', 'melt', 'scratch', 'missing', 'burnt', 'damage', 'extra', 'wrong place', 'dirt', 'other')
load = lambda path: json.loads(Path(path).read_text())
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_manifest():
    for name, expected in load(HERE / 'PUBLIC-MANIFEST.json')['files'].items():
        path = (HERE / name).resolve()
        if not path.is_relative_to(HERE) or sha(path) != expected:
            raise ValueError('Public file changed: ' + name)


def rectangle_union(boxes):
    xs = sorted({b[0] for b in boxes} | {b[2] + 1 for b in boxes})
    area = 0
    for x1, x2 in zip(xs, xs[1:]):
        intervals = sorted((b[1], b[3] + 1) for b in boxes if b[0] < x2 and b[2] + 1 > x1)
        if not intervals:
            continue
        start, end = intervals[0]
        for left, right in intervals[1:]:
            if left > end:
                area += (x2 - x1) * (end - start)
                start, end = left, right
            else:
                end = max(end, right)
        area += (x2 - x1) * (end - start)
    return area


def rectangle_iou(boxes, gold):
    clipped = [[max(b[0], gold[0]), max(b[1], gold[1]), min(b[2], gold[2]), min(b[3], gold[3])] for b in boxes]
    clipped = [b for b in clipped if b[0] <= b[2] and b[1] <= b[3]]
    overlap = rectangle_union(clipped)
    total = rectangle_union(boxes) + (gold[2] - gold[0] + 1) * (gold[3] - gold[1] + 1) - overlap
    return overlap / total if total else 0.0


def score(query, response):
    gold = query['label'] == 'anomaly'
    result = {'valid': False, 'gold': gold, 'prediction': None, 'correct': False,
              'exact_labels': False, 'predicted_labels': [], 'localized': False}
    try:
        if response['status'] != 'completed':
            return result
        value = json.loads(response['text'])
        if not isinstance(value, dict) or set(value) != {'is_anomalous', 'boxes_xyxy', 'defects', 'defect_description'}:
            return result
        if type(value['is_anomalous']) is not bool or not isinstance(value['defect_description'], str) or len(value['defect_description']) > 240:
            return result
        labels, boxes = value['defects'], value['boxes_xyxy']
        if not isinstance(labels, list) or any(not isinstance(x, str) or x.strip().lower() not in LABELS for x in labels):
            return result
        if not isinstance(boxes, list) or len(boxes) > 3:
            return result
        for b in boxes:
            if not isinstance(b, list) or len(b) != 4 or any(type(x) is not int for x in b):
                return result
            if not (0 <= b[0] <= b[2] <= 1000 and 0 <= b[1] <= b[3] <= 1000):
                return result
        labels = sorted(set(x.strip().lower() for x in labels))
        w, h = query['width'], query['height']
        pixels = [[round(b[0] * (w-1) / 1000), round(b[1] * (h-1) / 1000),
                   round(b[2] * (w-1) / 1000), round(b[3] * (h-1) / 1000)] for b in boxes]
        return dict(result, valid=True, prediction=value['is_anomalous'], correct=value['is_anomalous'] == gold,
                    exact_labels=labels == query['defects'], predicted_labels=labels,
                    localized=bool(gold and rectangle_iou(pixels, query['gold_box']) >= .3))
    except (ValueError, TypeError, KeyError):
        return result


def summarize(rows):
    anomalies = [r for r in rows if r['score']['gold']]
    normals = [r for r in rows if not r['score']['gold']]
    out = {'calls': len(rows), 'anomalies': len(anomalies), 'normals': len(normals),
           'correct_detections': sum(r['score']['correct'] for r in anomalies),
           'correct_clearances': sum(r['score']['correct'] for r in normals),
           'false_alarms': sum(r['score']['prediction'] is True for r in normals),
           'misses': sum(r['score']['prediction'] is False for r in anomalies),
           'valid': sum(r['score']['valid'] for r in rows),
           'exact_labels_all': sum(r['score']['exact_labels'] for r in rows),
           'exact_labels_defects': sum(r['score']['exact_labels'] for r in anomalies),
           'localized': sum(r['score']['localized'] for r in anomalies)}
    out['labels'] = {label: {'gold': sum(label in r['query']['defects'] for r in rows),
                             'predicted': sum(label in r['score']['predicted_labels'] for r in rows),
                             'true_positive': sum(label in r['query']['defects'] and label in r['score']['predicted_labels'] for r in rows)} for label in LABELS}
    return out


def replay(responses=None):
    verify_manifest()
    plan = load(HERE / 'inputs.json')
    by_id = {q['id']: q for q in plan['images']}
    responses = load(responses or HERE / 'responses.json')
    expected = {(r['query_id'], r['arm']) for r in plan['schedule']}
    actual = [(r['query_id'], r['arm']) for r in responses]
    if len(actual) != len(set(actual)) or set(actual) != expected:
        raise ValueError('Responses must contain each planned query/arm exactly once')
    rows = [dict(r, query=by_id[r['query_id']], score=score(by_id[r['query_id']], r)) for r in responses]
    groups = {c: {arm: summarize([r for r in rows if (c == 'all' or r['query']['category'] == c) and r['arm'] == arm])
                  for arm in ('query_only', 'references')} for c in ('all', 'pcb1', 'pcb2', 'pcb3', 'pcb4')}
    if responses == load(HERE / 'responses.json') and groups != load(HERE / 'expected.json'):
        raise ValueError('Published results do not reproduce')
    return groups


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--responses', type=Path, help='Projected responses from a fresh run')
    parser.add_argument('--output', type=Path, help='Write recomputed groups to a NEW file')
    args = parser.parse_args()
    result = replay(args.responses)
    if args.output:
        with args.output.open('x') as stream:
            json.dump(result, stream, indent=2)
    for arm, row in result['all'].items():
        print(arm, 'detected', str(row['correct_detections'])+'/400', 'false alarms', str(row['false_alarms'])+'/402',
              'exact defect sets', str(row['exact_labels_defects'])+'/400', 'localized', str(row['localized'])+'/400')
    print('PASS: all recorded category/label counts reproduce' if not args.responses else 'Fresh responses scored; these are not the original published run')
