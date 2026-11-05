#!/usr/bin/env python3
"""Optional paid rerun on the reader's own Azure endpoint; never used by replay."""
import argparse
import email.utils
import json
import os
from pathlib import Path
import random
import time
import urllib.error
import urllib.parse
import urllib.request
from requests import verify_dataset, render
from replay import sha


def save(path, value):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2) + '\n')
    temp.replace(path)


def delay_for(attempt, header=None, now=time.time, jitter=random.uniform):
    delay = jitter(.5, 1.5) * min(60, 2 ** min(attempt, 6))
    if header:
        try:
            delay = max(delay, float(header))
        except ValueError:
            delay = max(delay, email.utils.parsedate_to_datetime(header).timestamp() - now())
    return max(0, delay)


def post_case(folder, payload, key, endpoint, opener=urllib.request.urlopen, sleeper=time.sleep, now=time.time):
    folder.mkdir(parents=True, exist_ok=True)
    body = json.dumps(payload).encode()
    import hashlib
    digest = hashlib.sha256(body).hexdigest()
    state_file, raw = folder / 'state.json', folder / 'response.json'
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    if state and state['request_sha256'] != digest:
        raise ValueError('Changed request; use a new output directory')
    if raw.exists():
        if state.get('response_sha256') and sha(raw) != state['response_sha256']:
            raise ValueError('Saved response hash changed; do not overwrite it')
        return json.loads(raw.read_text())
    if state.get('status') in ('inflight', 'uncertain', 'permanent'):
        raise RuntimeError('Held case: reconcile the saved state with your provider before resubmitting')
    sleeper(max(0, state.get('retry_not_before', 0) - now()))
    attempt = state.get('attempt', 0)
    while True:
        attempt += 1
        state = {'status': 'inflight', 'attempt': attempt, 'request_sha256': digest, 'time': now()}
        save(state_file, state)
        request = urllib.request.Request(endpoint, data=body, headers={'api-key': key, 'Content-Type': 'application/json'})
        try:
            with opener(request, timeout=1800) as response:
                result = json.load(response)
            with raw.open('x') as stream:
                json.dump(result, stream)
            save(state_file, dict(state, status='complete', response_sha256=sha(raw)))
            return result
        except urllib.error.HTTPError as error:
            transient = error.code in (408, 429) or 500 <= error.code <= 599
            delay = delay_for(attempt, error.headers.get('Retry-After'), now) if transient else 0
            state.update(status='retry' if transient else 'permanent', http_status=error.code,
                         retry_delay=delay, retry_not_before=now() + delay)
            save(folder / f'attempt-{attempt:04d}.json', state)
            save(state_file, state)
            if not transient:
                raise RuntimeError('Permanent HTTP error ' + str(error.code)) from error
            sleeper(delay)
        except (OSError, TimeoutError) as error:
            # A refused connection proves no HTTP submission. Other transport
            # errors may occur after submission; never silently duplicate calls.
            refused = isinstance(error, ConnectionRefusedError) or (isinstance(error, urllib.error.URLError) and isinstance(error.reason, ConnectionRefusedError))
            delay = delay_for(attempt, now=now) if refused else 0
            state.update(status='retry' if refused else 'uncertain', error_type=type(error).__name__,
                         retry_delay=delay, retry_not_before=now() + delay)
            save(folder / f'attempt-{attempt:04d}.json', state)
            save(state_file, state)
            if not refused:
                raise RuntimeError('Submission uncertain; provider reconciliation is required') from error
            sleeper(delay)


def main():
    import fcntl  # Paid detached runner is Linux-only; offline replay is portable.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--allow-paid', action='store_true')
    parser.add_argument('--provider-guidance-reviewed', action='store_true')
    args = parser.parse_args()
    if not args.allow_paid or not args.provider_guidance_reviewed:
        parser.error('Read current official guidance and explicitly pass --allow-paid --provider-guidance-reviewed')
    endpoint, key = os.environ.get('AZURE_AI_ENDPOINT', ''), os.environ.get('AZURE_AI_API_KEY', '')
    url = urllib.parse.urlsplit(endpoint)
    if url.scheme != 'https' or not url.hostname or url.username or url.password or url.query or not url.path.endswith('/openai/v1/responses') or not key:
        parser.error('Set your own HTTPS Responses endpoint and AZURE_AI_API_KEY; do not embed credentials in the URL')
    plan = verify_dataset(args.dataset)
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / 'run.lease').open('a+') as lease:
        fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
        config = {'model': 'grok-4.7', 'endpoint': endpoint, 'cases': plan['schedule'],
                  'sampling': 'original provider-default request contract; high reasoning/high image detail; JSON mode; store:true'}
        previous = args.output / 'config.json'
        if previous.exists() and json.loads(previous.read_text()) != config:
            raise ValueError('Run configuration changed')
        save(previous, config)
        # Capture live documentation before model requests. Failure stops preflight.
        urls = ['https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-grok',
                'https://docs.x.ai/developers/grok-4-7', 'https://docs.x.ai/developers/model-capabilities/images/understanding']
        evidence = []
        stamp = time.time_ns()
        for index, address in enumerate(urls):
            target = args.output / f'provider-{stamp}-{index}.html'
            with urllib.request.urlopen(address, timeout=90) as response:
                target.write_bytes(response.read())
            evidence.append({'url': address, 'retrieved_at': time.time(), 'sha256': sha(target)})
        save(args.output / f'provider-{stamp}.json', evidence)
        projected = []
        for n, case in enumerate(plan['schedule']):
            result = post_case(args.output / f'{n:04d}', render(plan, case, args.dataset), key, endpoint)
            if result.get('model') != 'grok-4.7':
                raise ValueError('Provider model identity differs; do not mix results')
            text = ''.join(c.get('text', '') for item in (result.get('output') or []) if item.get('type') == 'message'
                           for c in (item.get('content') or []) if c.get('type') == 'output_text')
            projected.append(dict(case, status=result.get('status'), text=text))
            save(args.output / 'responses.json', projected)
            print('COMPLETED', n + 1, '/', len(plan['schedule']), flush=True)


if __name__ == '__main__':
    main()
