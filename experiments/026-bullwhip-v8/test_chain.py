import unittest

from chain import Tier, chain, paths, physical, step


class ChainTests(unittest.TestCase):
    def test_partial_and_oldest_first(self):
        tiers = [Tier(), Tier(transit=20, outstanding=20), Tier()]
        first = step(tiers, 100, 0, 0)
        self.assertEqual([r["order"] for r in first], [100, 180, 180])
        self.assertEqual([r["transit"] for r in first], [20, 100, 180])
        self.assertEqual([r["backlog"] for r in first], [0, 80, 80])
        self.assertEqual(physical(tiers), 300)
        second = step(tiers, 50, 0, 0)
        self.assertEqual([r["immediate"] for r in second], [20, 20, 50])
        self.assertEqual([r["order"] for r in second], [50, 50, 50])
        self.assertEqual([r["open_orders"] for r in second], [130, 130, 50])
        self.assertEqual([r["backlog"] for r in second], [30, 30, 0])
        third = step(tiers, 50, 0, 0)
        self.assertEqual([r["backlog"] for r in third], [0, 0, 0])
        self.assertEqual([r["shipped"] for r in third], [80, 80, 50])
        self.assertEqual([r["immediate"] for r in third], [50]*3)

    def test_shocks(self):
        temporary, sustained = paths(42)
        self.assertEqual(len(temporary), 64)
        self.assertEqual(temporary[:26], sustained[:26])
        self.assertEqual([b-a for a,b in zip(temporary, sustained)], [0]*26+[40]*38)
        self.assertTrue(all(130 <= x <= 150 for x in temporary[24:26]))

    def test_boundary(self):
        for action, expected, veto in [(300, 300, False), (301, 100, True)]:
            row = step(chain(), 100, .3, 0, "D", lambda *_: action)[0]
            self.assertEqual((row["order"], row["veto"]), (expected, veto))
        tiers = chain()
        tiers[0].stock = 400
        self.assertEqual(step(tiers, 100, .3, 0, "D", lambda *_: 10)[0]["order"], 0)

    def test_invalid_and_transport(self):
        for arm in ("B", "C", "D"):
            for action in (True, None, -1, 1.5, "100"):
                row = step(chain(), 100, .3, 0, arm, lambda *_: action)[0]
                self.assertTrue(row["invalid"])
                self.assertEqual(row["order"], 100)
        def timeout(*args):
            raise TimeoutError()
        with self.assertRaises(TimeoutError):
            step(chain(), 100, .3, 0, "D", timeout)

    def test_local_information_and_weight(self):
        seen = []
        def decide(kind, obs):
            seen.append((kind, obs))
            return 50 if kind == "weight" else 100
        for arm in ("B", "D"):
            step(chain(), 140, .1, 0, arm, decide)
        self.assertEqual(seen[:3], seen[3:])
        self.assertEqual(step(chain(), 140, .1, 0, "C", decide)[0]["order"], 160)
