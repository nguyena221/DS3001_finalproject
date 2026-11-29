import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from check_budget_coverage import positive_budget
class BudgetChecks(unittest.TestCase):
    def test_missing_zero_negative_and_nonfinite_are_not_budgets(self):
        for value in [None,"",r"\N","0","-12","NaN","inf"]:
            self.assertIsNone(positive_budget(value))
        self.assertEqual(positive_budget("45000000"),45000000)
