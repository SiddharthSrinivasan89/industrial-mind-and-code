import io
import json
from pathlib import Path
import tempfile
import unittest
import urllib.error
from unittest.mock import patch
import replay
from run_fresh import post_case, delay_for


class ReplayTests(unittest.TestCase):
    def test_recorded_results(self):
        result = replay.replay()['all']
        self.assertEqual(result['query_only']['correct_detections'], 238)
        self.assertEqual(result['references']['correct_detections'], 341)
        self.assertEqual(result['references']['false_alarms'], 142)

    def test_rectangle_union(self):
        self.assertEqual(replay.rectangle_union([[0, 0, 9, 9], [5, 0, 14, 9]]), 150)
        self.assertEqual(replay.rectangle_iou([[0, 0, 9, 9]], [0, 0, 9, 9]), 1)
        self.assertEqual(replay.rectangle_iou([], [0, 0, 9, 9]), 0)

    def test_schema_negative_and_empty(self):
        query = {'label': 'normal', 'width': 10, 'height': 10, 'defects': [], 'gold_box': None}
        response = {'status': 'completed', 'text': json.dumps({'is_anomalous': False, 'boxes_xyxy': [], 'defects': [], 'defect_description': ''})}
        self.assertTrue(replay.score(query, response)['correct'])
        response['text'] = '{}'
        self.assertFalse(replay.score(query, response)['valid'])
        response['status'] = 'incomplete'
        self.assertFalse(replay.score(query, response)['correct'])

    def test_bad_types(self):
        query = {'label': 'anomaly', 'width': 10, 'height': 10, 'defects': ['bent'], 'gold_box': [0, 0, 9, 9]}
        for boxes in [None, [[0, 0, 1001, 1000]], [[False, 0, 1, 1]]]:
            text = json.dumps({'is_anomalous': True, 'boxes_xyxy': boxes, 'defects': ['bent'], 'defect_description': ''})
            self.assertFalse(replay.score(query, {'status': 'completed', 'text': text})['valid'])

    def test_retry_and_resume_no_duplicates(self):
        calls, delays = [], []
        def opener(request, **kwargs):
            calls.append(request)
            if len(calls) == 1:
                raise urllib.error.HTTPError('https://example.invalid', 429, '', {'Retry-After': '5'}, None)
            return io.BytesIO(b'{"status":"completed"}')
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            result = post_case(root, {'model': 'test'}, 'synthetic-placeholder', 'https://example.invalid', opener, delays.append)
            self.assertEqual(result['status'], 'completed')
            self.assertGreaterEqual(delays[-1], 5)
            post_case(root, {'model': 'test'}, 'synthetic-placeholder', 'https://example.invalid', opener, delays.append)
            self.assertEqual(len(calls), 2)
            self.assertTrue((root / 'attempt-0001.json').exists())

    def test_permanent_not_retried(self):
        def opener(*args, **kwargs):
            raise urllib.error.HTTPError('https://example.invalid', 401, '', {}, None)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(RuntimeError):
                post_case(root, {}, 'synthetic-placeholder', 'https://example.invalid', opener, lambda _: None)
            self.assertEqual(json.loads((root / 'state.json').read_text())['status'], 'permanent')

    def test_transport_uncertainty_held(self):
        calls = []
        def opener(*args, **kwargs):
            calls.append(1)
            raise ConnectionResetError()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for _ in range(2):
                with self.assertRaises(RuntimeError):
                    post_case(root, {}, 'synthetic-placeholder', 'https://example.invalid', opener, lambda _: None)
            self.assertEqual(len(calls), 1)

    def test_backoff_retry_after(self):
        self.assertEqual(delay_for(0, '10', jitter=lambda a, b: 1), 10)
        self.assertEqual(delay_for(4, jitter=lambda a, b: 1), 16)

    def test_checkpoint_retry_recovers(self):
        calls, waits = [], []
        def interrupted(request, **kwargs):
            calls.append(1)
            raise urllib.error.HTTPError('https://example.invalid', 503, '', {'Retry-After': '10'}, None)
        def stop_after_checkpoint(delay):
            if delay:
                raise KeyboardInterrupt()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(KeyboardInterrupt):
                post_case(root, {}, 'synthetic-placeholder', 'https://example.invalid', interrupted, stop_after_checkpoint, lambda: 100)
            state = json.loads((root / 'state.json').read_text())
            self.assertEqual(state['status'], 'retry')
            post_case(root, {}, 'synthetic-placeholder', 'https://example.invalid', lambda *a, **k: io.BytesIO(b'{}'), waits.append, lambda: 100)
            self.assertGreaterEqual(waits[0], 10)
            self.assertEqual(json.loads((root / 'state.json').read_text())['attempt'], 2)

    def test_refused_connection_retries(self):
        calls = []
        def opener(*args, **kwargs):
            calls.append(1)
            if len(calls) == 1:
                raise urllib.error.URLError(ConnectionRefusedError())
            return io.BytesIO(b'{}')
        with tempfile.TemporaryDirectory() as temp:
            post_case(Path(temp), {}, 'synthetic-placeholder', 'https://example.invalid', opener, lambda _: None)
            self.assertEqual(len(calls), 2)

    def test_modified_response_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            opener = lambda *a, **k: io.BytesIO(b'{}')
            post_case(root, {}, 'synthetic-placeholder', 'https://example.invalid', opener, lambda _: None)
            (root / 'response.json').write_text('{"changed": true}')
            with self.assertRaises(ValueError):
                post_case(root, {}, 'synthetic-placeholder', 'https://example.invalid', opener, lambda _: None)

    def test_duplicate_membership_rejected(self):
        rows = replay.load(replay.HERE / 'responses.json')
        with tempfile.TemporaryDirectory() as temp:
            f = Path(temp) / 'duplicate.json'
            f.write_text(json.dumps(rows + rows[:1]))
            with self.assertRaises(ValueError):
                replay.replay(f)


if __name__ == '__main__':
    unittest.main()
