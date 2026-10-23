#!/usr/bin/env python3
"""Reproduce percentage cost differences from saved usage; no model calls."""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from replay import replay
from factorial import MODELS

HERE=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())


def percentage_change(reference, comparison):
    if reference <= 0:
        raise ValueError('Positive reference required.')
    return float(100*(Decimal(comparison)/Decimal(reference)-1))


def calculate(usage, responses, rates, overall):
    expected={(r['source_index'],r['model']) for r in responses}
    if len(expected)!=len(responses):
        raise ValueError('Duplicate response keys.')
    seen=set(); totals={m:{'cost':Decimal(0),'output':0} for m in MODELS}
    for r in usage:
        key=(r['source_index'],r['model'])
        if key not in expected or key in seen or r['model'] not in MODELS:
            raise ValueError('Unexpected or duplicate usage record.')
        seen.add(key)
        for name in ('input_tokens','output_tokens','cache_read_input_tokens','cache_creation_input_tokens'):
            if type(r[name]) is not int or r[name]<0:
                raise ValueError('Expected nonnegative integer usage.')
        if r['cache_read_input_tokens'] or r['cache_creation_input_tokens']:
            raise ValueError('Caching requires separate pricing; zero cache expected.')
        price=rates[r['model']]
        totals[r['model']]['cost']+=Decimal(r['input_tokens'])*Decimal(str(price['input']))+Decimal(r['output_tokens'])*Decimal(str(price['output']))
        totals[r['model']]['output']+=r['output_tokens']
    if seen!=expected:
        raise ValueError('Missing usage records.')
    s,o=(totals[m] for m in MODELS)
    sc=overall['strict_correct']['sonnet_count'];oc=overall['strict_correct']['opus_count']
    if not sc or not oc or not overall['questions']:
        raise ValueError('Positive correct counts and paired denominator required.')
    return {'baseline':'claude-sonnet-5-5','comparison':'claude-opus-5-5','unit':'percent change relative to baseline',
            'strict_accuracy_change_percent':percentage_change(sc,oc),
            'estimated_token_cost_change_percent':percentage_change(s['cost'],o['cost']),
            'cost_per_strictly_correct_change_percent':percentage_change(s['cost']/sc,o['cost']/oc),
            'billed_output_tokens_change_percent':percentage_change(s['output'],o['output'])}


def recompute(dataset):
    result=replay(dataset)
    return calculate(read(HERE/'usage.json'),read(HERE/'responses.json'),read(HERE/'relative-pricing.json')['rates'],result['overall'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--dataset',required=True,type=Path);args=parser.parse_args()
    for name,expected in read(HERE/'SHA256SUMS.json').items():
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('Public package drift: '+name)
    result=recompute(args.dataset)
    if result!=read(HERE/'expected-relative-cost.json'):
        raise ValueError('Relative cost metrics differ from reviewed expectations.')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
