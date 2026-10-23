import unittest
from cost_metrics import calculate, percentage_change
from factorial import MODELS

class RelativeCost(unittest.TestCase):
    def setUp(self):
        self.responses=[dict(source_index=0,model=m) for m in MODELS]
        self.usage=[dict(r,input_tokens=10,output_tokens=20,cache_read_input_tokens=0,cache_creation_input_tokens=0) for r in self.responses]
        self.rates={MODELS[0]:dict(input=1,output=5),MODELS[1]:dict(input=2,output=10)}
        self.overall={'questions':2,'strict_correct':{'sonnet_count':1,'opus_count':2}}
    def test_known_normalization(self):
        # Double tariff and double credited answers: equal cost per credit.
        r=calculate(self.usage,self.responses,self.rates,self.overall)
        self.assertEqual(r['strict_accuracy_change_percent'],100)
        self.assertEqual(r['estimated_token_cost_change_percent'],100)
        self.assertEqual(r['cost_per_strictly_correct_change_percent'],0)
        self.assertEqual(r['billed_output_tokens_change_percent'],0)
    def test_percent_not_percentage_points(self):
        self.assertAlmostEqual(percentage_change(50,66),32)
    def test_reject_duplicate_missing_unexpected_and_cache(self):
        for usage in [self.usage+self.usage[:1],self.usage[:1],self.usage+[dict(self.usage[0],source_index=99)], [dict(self.usage[0],cache_read_input_tokens=1),self.usage[1]]]:
            with self.assertRaises(ValueError):calculate(usage,self.responses,self.rates,self.overall)

if __name__=='__main__':unittest.main()
