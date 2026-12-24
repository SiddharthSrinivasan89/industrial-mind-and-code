import unittest

from metrics import score


def fixture():
    # Deliberately separate numerators, local denominators and external demand.
    return [[dict(demand=d, order=q, immediate=d, stock=10, transit=20,
                  open_orders=25, backlog=0, veto=False, invalid=False)
             for d, q in [(100+j, 100+2*j), (100+2*j, 100), (100, 100+3*j)]]
            for j in [0, 1]*26]


class MetricsTests(unittest.TestCase):
    def test_distinct_denominators(self):
        result = score(fixture())
        self.assertEqual(result["amplification"], 9)
        self.assertEqual(result["local"], [4, 0, None])
        self.assertEqual(result["inventory"], 90)
        self.assertEqual(result["recovery"]["status"], "none")

    def test_recovery(self):
        weeks = fixture()
        weeks[12][0].update(backlog=5, immediate=95)
        result = score(weeks)
        self.assertEqual(result["recovery"]["weeks"], 1)
        self.assertEqual(result["fill"], 1 - 5/5226)
        self.assertEqual(result["cost"][5], 52*90 + 25)
        for w in weeks[13:]:
            w[1]["backlog"] = 1
        self.assertEqual(score(weeks)["recovery"],
                         dict(preexisting=False, status="censored", weeks=39))

    def test_incomplete_or_undefined(self):
        with self.assertRaises(ValueError):
            score(fixture()[1:])
        with self.assertRaises(ValueError):
            score(fixture()[::2]*2)
