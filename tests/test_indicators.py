import unittest
import numpy as np
import pandas as pd
from src.landscape import calculate_hhi
from src.present_score import calculate_normalized_citations
from src.future_score import calculate_generality

class TestIndicators(unittest.TestCase):
    def test_hhi_known_answers(self):
        # Case 1: Monopoly (1 firm with 100% share) -> HHI = 1.0^2 = 1.0
        monopoly_shares = np.array([1.0])
        self.assertEqual(calculate_hhi(monopoly_shares), 1.0)

        # Case 2: Duopoly with 60% and 40% shares -> HHI = 0.6^2 + 0.4^2 = 0.36 + 0.16 = 0.52
        duopoly_shares = np.array([0.6, 0.4])
        self.assertTrue(np.isclose(calculate_hhi(duopoly_shares), 0.52))

        # Case 3: Symmetric 4-firm oligopoly (25% each) -> 4 * 0.25^2 = 4 * 0.0625 = 0.25
        symmetric_shares = np.array([0.25, 0.25, 0.25, 0.25])
        self.assertTrue(np.isclose(calculate_hhi(symmetric_shares), 0.25))

    def test_generality_known_answers(self):
        # Case 1: Narrow patent (all citations from same technological class) -> Generality = 1 - 1.0^2 = 0.0
        narrow_shares = np.array([1.0])
        self.assertEqual(calculate_generality(narrow_shares), 0.0)

        # Case 2: Broad general-purpose patent (citations evenly split across 2 classes) -> 1 - (0.5^2 + 0.5^2) = 0.5
        broad_shares = np.array([0.5, 0.5])
        self.assertTrue(np.isclose(calculate_generality(broad_shares), 0.5))

    def test_normalized_citations_known_answers(self):
        # Patent with 15 citations in a cohort where the average is 5.0 -> C_norm = 3.0
        self.assertEqual(calculate_normalized_citations(citations=15.0, cohort_mean=5.0), 3.0)
        # Average patent with 5 citations in same cohort -> C_norm = 1.0
        self.assertEqual(calculate_normalized_citations(citations=5.0, cohort_mean=5.0), 1.0)
        # Zero cohort mean guard
        self.assertEqual(calculate_normalized_citations(citations=10.0, cohort_mean=0.0), 0.0)

if __name__ == '__main__':
    unittest.main()
