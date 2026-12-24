import json
import unittest

from astra import COMMON, TASK, parse, render
from paired import SCENARIOS, pair


class AstraTests(unittest.TestCase):
    def test_response(self):
        raw = {"model": "gpt-6.3-astra", "status": "completed",
               "output": [{"type": "reasoning"}, {"type": "message",
                           "content": [{"type": "output_text", "text": " 120\n"}]}]}
        self.assertEqual(parse(raw), 120)
        for text in ("", "5.0", "-1", "10 units", "10\n20", "1e3", "+1"):
            raw["output"][1]["content"][0]["text"] = text
            self.assertIsNone(parse(raw))
        raw["output"][1]["content"] = [{"type": "refusal"}]
        self.assertIsNone(parse(raw))
        self.assertIsNone(parse(dict(raw, status="incomplete",
                                     incomplete_details={"reason": "max_output_tokens"})))
        for override in (dict(model="different"), dict(status="failed"), dict(output=[])):
            with self.assertRaises(ValueError):
                parse(dict(raw, **override))

    def test_requests(self):
        # Synthetic over-orders force B and D apart. C uses a different forecast.
        result = pair(41, .3, 20, render, lambda q: 70 if TASK["weight"] in q else 340)
        calls = iter(result["calls"])
        seen = set()
        for scenario in SCENARIOS:
            for arm in ("B", "C", "D"):
                history = result["warm"].copy()
                kind = "weight" if arm == "C" else "quantity"
                for week in result["traces"][scenario][arm]:
                    for tier, row in enumerate(week):
                        prev = history[-1][tier]
                        expected = dict(
                            tier=tier, alpha=.3, safety=20,
                            incoming=[w[tier]["demand"] for w in history[-7:]] + [row["demand"]],
                            on_hand=prev["stock"] + prev["transit"] - row["shipped"],
                            open_orders=prev["open_orders"] - prev["transit"],
                            backlog=prev["backlog"] + row["demand"] - row["shipped"],
                            previous_forecast=prev["forecast"])
                        payload, reused = next(calls)
                        self.assertEqual(reused, payload in seen)
                        seen.add(payload)
                        text = COMMON + TASK[kind] + "\n" + json.dumps(
                            expected, sort_keys=True, separators=(",", ":"))
                        envelope = dict(model="gpt-6.3-astra", input=text, store=False,
                                        max_output_tokens=4096)
                        self.assertEqual(payload, json.dumps(envelope, sort_keys=True,
                                                             separators=(",", ":")))
                    history.append(week)
        self.assertIsNone(next(calls, None))
        for extra in (dict(seed=41), dict(path="source.csv"), dict(tier="temporary"),
                      dict(incoming=[1]*7 + ["sustained"]), dict(alpha=True)):
            with self.assertRaises(ValueError):
                render("quantity", dict(expected, **extra))
