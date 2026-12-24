import json
import unittest
from copy import deepcopy

from paired import ARMS, SCENARIOS
from metrics import score
from reporting import report
from test_metrics import fixture


class ReportingTests(unittest.TestCase):
    def test_descriptives(self):
        path = score(fixture())
        records = [dict(seed=i, outcomes={s: {a: deepcopy(path) for a in ARMS}
                                          for s in SCENARIOS}) for i in (41, 42)]
        first = records[0]["outcomes"]["temporary"]["D"]
        first["vetoes"][1] = 2
        first["invalid"][2] = 1
        first["recovery"] = dict(preexisting=True, status="censored", weeks=39)
        records[1]["outcomes"]["temporary"]["D"]["recovery"] = dict(
            preexisting=False, status="cleared", weeks=4)
        result = report(records, [41, 42])
        self.assertEqual(result, report(json.loads(json.dumps(records)), [41, 42]))
        self.assertTrue(result["conventional_cap_inactive"])
        self.assertFalse(result["comparisons"]["primary_success"])
        d = result["arms"]["D"]
        self.assertEqual(d["overall"]["tiers"][1]["veto_rate"], 2/208)
        self.assertEqual(d["temporary"]["tiers"][2]["fallback_rate"], 1/104)
        self.assertEqual(d["overall"]["tiers"][2]["undefined_local"], 4)
        self.assertIsNone(d["temporary"]["tiers"][2]["defined_local_mean"])
        self.assertEqual(d["overall"]["mean_total_cost"]["5"], 4680)
        self.assertEqual(d["overall"]["recovery"]["cleared"]["mean_observed_weeks"], 4)
        self.assertEqual(d["overall"]["recovery"]["censored"]["paths"], 1)
        self.assertEqual(d["sustained"]["recovery"]["none"]["paths"], 2)
        first["shortfall_weeks"] = 3
        records[0]["outcomes"]["temporary"]["capped_A"]["fill"] = .8
        with self.assertRaisesRegex(ValueError, "inactive control"):
            report(records, [41, 42])
