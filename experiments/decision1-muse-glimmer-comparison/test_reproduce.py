import copy
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('reproduce', Path(__file__).with_name('reproduce.py'))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


class ReproductionTests(unittest.TestCase):
    def fixture(self):
        source = [{'subject':'toy','id':i,'asset_name':'fixture','options':['red','blue'],'option_ids':['A','B'],'correct':[True,False]} for i in range(4)]
        # The four truth-table cases, in original content coordinates.
        choices = [('A','A','A','A'),('A','A','B','B'),('B','B','A','A'),('B','B','B','B')]
        records = []
        for i,(do,ds,mo,ms) in enumerate(choices):
            records.append({'decision_id':'toy:'+str(i),'decision_original':do,'decision_swapped':r.FLIP[ds],'muse_original':mo,'muse_swapped':r.FLIP[ms],'decision_swapped_repeats':[r.FLIP[ds],r.FLIP[ds]]})
        return source,records

    def test_independent_counts_and_shared_errors(self):
        source,records=self.fixture();out=r.compute(source,records)
        self.assertEqual(out['phase_scores']['decision']['original']['correct'],2)
        self.assertEqual(out['phase_scores']['muse']['swapped']['accuracy'],0.5)
        self.assertEqual(out['cross_model_correctness']['original'],{'both_correct':1,'first_only':1,'second_only':1,'both_wrong':1})
        self.assertEqual(out['repeated_error_overlap'],{'shared_ids':['toy:3'],'decision_only_ids':['toy:2'],'muse_only_ids':['toy:1']})
        self.assertEqual(out['within_model_paired']['decision']['same_content'],4)
        self.assertEqual(out['decision_repetitions_context']['correct_per_run'],[2,2])

    def test_invalid_stays_in_denominator(self):
        source,records=self.fixture();records[0]['muse_original']=None
        out=r.compute(source,records)
        self.assertEqual(out['phase_scores']['muse']['original'],{'n':4,'correct':1,'accuracy':0.25,'invalid':1})
        self.assertEqual(out['within_model_paired']['muse']['invalid_pair'],1)

    def test_mismatched_ids_and_added_fields_rejected(self):
        source,records=self.fixture()
        for mutate in [lambda rs:rs.reverse(),lambda rs:rs[0].update({'extra':'not permitted'}),lambda rs:rs[0]['decision_swapped_repeats'].__setitem__(0,'A')]:
            changed=copy.deepcopy(records);mutate(changed)
            with self.assertRaises(ValueError):r.compute(source,changed)


if __name__ == '__main__':unittest.main()
