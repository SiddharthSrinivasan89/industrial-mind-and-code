#!/usr/bin/env python3
"""Verify externally acquired VisA files and render the exact scientific inputs."""
import argparse
import base64
import csv
import hashlib
import json
from pathlib import Path
from replay import HERE, LABELS, load, sha, verify_manifest


def source(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('Unsafe source path')
    return path


def jpeg_bytes(path):
    data = path.read_bytes()
    if not data.startswith(b'\xff\xd8'):
        raise ValueError('This frozen run uses JPEG queries/references')
    out, offset = bytearray(data[:2]), 2
    while offset < len(data):
        if data[offset] != 255:
            raise ValueError('Invalid JPEG')
        start = offset
        while data[offset] == 255:
            offset += 1
        marker = data[offset]
        offset += 1
        if marker == 0xDA:
            return bytes(out) + data[start:]
        if marker in (0x01, 0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            out.extend(data[start:offset])
            continue
        length = int.from_bytes(data[offset:offset+2], 'big')
        end = offset + length
        if length < 2 or end > len(data):
            raise ValueError('Invalid JPEG segment')
        if not (0xE0 <= marker <= 0xEF or marker == 0xFE):
            out.extend(data[start:end])
        offset = end
    raise ValueError('JPEG missing scan')


def verify_dataset(root):
    verify_manifest()
    plan = load(HERE / 'inputs.json')
    for name, digest in plan['source_csv_sha256'].items():
        if sha(source(root, name)) != digest:
            raise ValueError('Annotation/split version mismatch: ' + name)
    with source(root, 'split_csv/1cls.csv').open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    official = {r['image'] for r in rows if r['object'] in ('pcb1', 'pcb2', 'pcb3', 'pcb4') and r['split'] == 'test'}
    queries = {q['source'] for q in plan['images'] if q['role'] == 'query'}
    if queries != official:
        raise ValueError('Official query membership differs')
    for image in plan['images']:
        if sha(source(root, image['source'])) != image['sha256']:
            raise ValueError('Image differs: ' + image['id'])
        if image['mask'] and sha(source(root, image['mask'])) != image['mask_sha256']:
            raise ValueError('Mask differs: ' + image['id'])
        if hashlib.sha256(jpeg_bytes(source(root, image['source']))).hexdigest() != image['transport_sha256']:
            raise ValueError('Transport differs: ' + image['id'])
    return plan


def render(plan, case, root):
    images = {q['id']: q for q in plan['images']}
    query = images[case['query_id']]
    category = query['category']
    arm = case['arm']
    if arm not in ('query_only', 'references'):
        raise ValueError('Invalid arm')
    text = ('Inspect Image 1 only for visible PCB defects. Category: ' + category + '. '
            + ('Images 2–5 are known-good examples of the same type, for comparison only. ' if arm == 'references' else '')
            + 'Return exactly one JSON object with keys is_anomalous (boolean), boxes_xyxy '
            '(zero to three [left,top,right,bottom] integer boxes normalized to 0–1000), '
            'defects (unique strings from ' + ', '.join(LABELS) + '), defect_description '
            '(at most 240 characters). Identify defect types visible in Image 1; do not guess root causes. '
            'For no visible defect use false, empty boxes and empty defects. Use other for unlisted defect types.')
    content = [{'type': 'input_text', 'text': text}]
    selected = [query] + ([images[i] for i in plan['references'][category]] if arm == 'references' else [])
    for image in selected:
        data = jpeg_bytes(source(root, image['source']))
        if hashlib.sha256(data).hexdigest() != image['transport_sha256']:
            raise ValueError('Transport changed')
        content.append({'type': 'input_image', 'detail': 'high', 'image_url': 'data:image/jpeg;base64,' + base64.b64encode(data).decode()})
    # No source filenames, identifiers, evaluator labels or masks enter this object.
    return {'model': 'grok-4.7', 'input': [{'role': 'user', 'content': content}],
            'reasoning': {'effort': 'high'}, 'text': {'format': {'type': 'json_object'}}, 'store': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', required=True, type=Path)
    parser.add_argument('--output', type=Path, help='New directory for all 1604 rendered requests; roughly 1.5 GB')
    args = parser.parse_args()
    plan = verify_dataset(args.dataset)
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        for n, case in enumerate(plan['schedule']):
            (args.output / (f'{n:04d}.json')).write_text(json.dumps(render(plan, case, args.dataset)) + '\n')
    print('PASS: 802 queries, 16 reference images, source CSVs, masks and transport hashes verified')
