import copy,itertools,unittest
import replay
class ReplayTests(unittest.TestCase):
 def setUp(self):
  self.source=[dict(id=i,options=['x','y'],correct=[True,False],asset_name='asset',relevancy='direction',question_type='polarity') for i in range(487)]
  self.rows=[dict(round=n,model=m,order=o,source_id=i,choice='A') for n,m,o,i in itertools.product(range(1,6),replay.MODELS,replay.PHASES,range(487))]
 def test_reversal_follows_content(self):
  panels=replay.build_panels(self.source,self.rows)
  self.assertEqual([p['correct'] for p in panels],[487 if p['phase']=='original' else 0 for p in panels])
  result=replay.aggregate(panels)
  for v in result['models'].values():
   self.assertEqual(v['balanced_round_accuracy_percent']['mean'],50)
   self.assertTrue(all(p['same_content']==0 and p['same_letter']==487 for p in v['paired_presentations']))
 def test_duplicate_rejected(self):
  with self.assertRaises(ValueError):replay.build_panels(self.source,self.rows+[self.rows[0]])
 def test_missing_rejected(self):
  with self.assertRaises(ValueError):replay.build_panels(self.source,self.rows[:-1])
 def test_invalid_choice_rejected(self):
  self.rows[0]['choice']='C'
  with self.assertRaises(ValueError):replay.build_panels(self.source,self.rows)
 def test_two_gold_answers_rejected(self):
  self.source[0]['correct']=[True,True]
  with self.assertRaises(ValueError):replay.build_panels(self.source,self.rows)
if __name__=='__main__':unittest.main()
