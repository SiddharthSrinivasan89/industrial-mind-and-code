import json
import unittest

from analysis import compare, passes
from paired import ARMS, SCENARIOS, pair
from planning import GRID, SIZING, TUNING, select, size, summarize


def render(kind, obs):
    return {"kind": kind, "obs": obs}


def fixture(seed, base, checked):
    scenarios = {}
    for scenario in SCENARIOS:
        scenarios[scenario] = {
            a: dict(amplification=(1 if a == "D" else 2), fill=.99,
                    inventory=checked if a == "D" else base) for a in ARMS}
    return dict(seed=seed, outcomes=scenarios)


class PairTests(unittest.TestCase):
    def test_sizing(self):
        records = [fixture(i, 100, 100) for i in SIZING]
        self.assertEqual(size(records)["pairs"], 30)
        for i, r in enumerate(records):
            for scenario in SCENARIOS:
                r["outcomes"][scenario]["D"]["amplification"] = 2 * (i % 2)
        # Alternating -2 and 0 gives sample variance 12/11.
        # Tabulated z values 1.95996 and 1.50109 yield 1306.8 before ceiling.
        self.assertEqual(size(records)["pairs"], 1307)
        records[0]["seed"] = 10000
        with self.assertRaises(ValueError):
            size(records)

    def test_tuning(self):
        rows = {i: {s: dict(amplification=1, inventory=300, fill=.98)
                    for s in SCENARIOS} for i in TUNING}
        grid = {params: summarize(rows) for params in GRID}
        self.assertEqual(select(grid), dict(alpha=.1, safety=0, boundary=True, eligible=55))
        grid[.3, 20]["temporary"]["inventory"] = 299
        grid[.7, 40]["temporary"]["amplification"] = .9
        grid[.7, 40]["sustained"]["fill"] = .979
        grid[.7, 40]["temporary"]["fill"] = 1
        self.assertEqual(select(grid)["safety"], 20)
        for summary in grid.values():
            summary["temporary"]["fill"] = .97
        with self.assertRaises(ValueError):
            select(grid)

    def test_full_pair(self):
        requests = []
        def respond(payload):
            requests.append(payload)
            request = json.loads(payload)
            self.assertEqual(set(request["obs"]), {
                "tier", "incoming", "on_hand", "open_orders", "backlog",
                "previous_forecast", "alpha", "safety"})
            if request["kind"] == "weight":
                return 30
            return request["obs"]["incoming"][-1]

        result = pair(7, .3, 30, render, respond)
        self.assertEqual(len(result["warm"]), 12)
        self.assertEqual(len(result["calls"]), 936)
        self.assertEqual(requests, list(dict.fromkeys(q for q, _ in result["calls"])))
        self.assertLessEqual(len(requests), 810)
        for arm in ARMS:
            left, right = [result["traces"][s][arm] for s in SCENARIOS]
            self.assertEqual(left[:14], right[:14])
            self.assertEqual(right[14][0]["demand"]-left[14][0]["demand"], 40)
            for rows in (left, right):
                for week in rows:
                    for row in week:
                        self.assertGreaterEqual(row["order"], 0)
        for traces in result["traces"].values():
            for a, c in zip(traces["A"], traces["C"]):
                self.assertEqual([dict(row, action=30) for row in a], c)
            self.assertEqual(traces["B"], traces["D"])

    def test_bootstrap_unit_and_ratio(self):
        records = [fixture(1, 100, 50), fixture(2, 300, 350)]
        for r in records:
            r["outcomes"]["temporary"]["D"]["amplification"] = 0
            r["outcomes"]["sustained"]["D"]["amplification"] = 2
        results = compare(records, [1, 2])
        overall = results["A"]["overall"]
        self.assertEqual(overall["amplification"], dict(estimate=-1, lower=-1, upper=-1))
        self.assertEqual(overall["inventory"], dict(estimate=1, lower=.5, upper=350/300))
        self.assertFalse(results["primary_success"])
        self.assertEqual(results, compare(records[::-1], [1, 2]))
        self.assertTrue(compare([fixture(1, 10, 10), fixture(2, 10, 10)],
                                [1, 2])["primary_success"])

    def test_membership(self):
        record = fixture(1, 100, 100)
        for invalid in ([record], [record, record], [record, fixture(3, 10, 10)]):
            with self.assertRaises(ValueError):
                compare(invalid, [1, 2])

    def test_strict_bounds(self):
        self.assertTrue(passes([-2, -.0099, .8], [-.001, 0, 1.049]))
        for amp, fill, inventory in [(0, 0, 1), (-1, -.01, 1), (-1, 0, 1.05)]:
            self.assertFalse(passes([-2, fill, .8], [amp, 0, inventory]))
