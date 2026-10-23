"""Boundary examples establish the strict rule independently of saved results."""
import unittest
from replay import score

class StrictRule(unittest.TestCase):
    def test_accepted_letter_and_period(self):
        for text in ['A', ' A.\n']:
            self.assertEqual(score(text, 'end_turn', ['A','B'], 'A'), (True,True))
    def test_explanations_markdown_case_and_non_options(self):
        for text in ['A because', '**A**', 'a', 'C', '', 'Answer: A', 'A.\nB']:
            self.assertEqual(score(text, 'end_turn', ['A','B'], 'A'), (False,False))
    def test_wrong_choice_is_valid(self):
        self.assertEqual(score('B', 'end_turn', ['A','B'], 'A'), (True,False))
    def test_interrupted_output_not_accepted(self):
        self.assertEqual(score('A', 'max_tokens', ['A','B'], 'A'), (False,False))

if __name__ == '__main__': unittest.main()
