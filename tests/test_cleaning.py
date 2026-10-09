import unittest
import pandas as pd
import numpy as np
from src.clean import clean_families, harmonize_applicants

class TestCleaning(unittest.TestCase):
    def test_family_deduplication(self):
        # Synthetic toy data: 3 application records belonging to 2 families
        toy_data = pd.DataFrame({
            'appln_id': [101, 102, 103],
            'docdb_family_id': [9001, 9001, 9002],  # 9001 has two applications
            'earliest_filing_year': [2018, 2019, 2020]
        })
        cleaned = clean_families(toy_data)
        self.assertEqual(len(cleaned), 2, "DOCDB families must be deduplicated to unique inventions")
        self.assertEqual(set(cleaned['docdb_family_id']), {9001, 9002})
        row_9001 = cleaned[cleaned['docdb_family_id'] == 9001].iloc[0]
        self.assertEqual(row_9001['earliest_priority_year'], 2018)

    def test_truncation_lag_flag(self):
        toy_data = pd.DataFrame({
            'appln_id': [1, 2, 3],
            'docdb_family_id': [10, 20, 30],
            'earliest_filing_year': [2018, 2022, 2024]  # max_year is 2024, cutoff is 2021
        })
        cleaned = clean_families(toy_data, lag_years=3)
        flags = dict(zip(cleaned['earliest_filing_year'], cleaned['is_truncated']))
        self.assertFalse(flags[2018])
        self.assertTrue(flags[2022])
        self.assertTrue(flags[2024])

    def test_applicant_harmonization(self):
        raw_df = pd.DataFrame({
            'applicant_name': ['Boston Dynamics Inc.', 'TESLA CORP', 'Electrolux AB']
        })
        harm = harmonize_applicants(raw_df)
        self.assertIn('BOSTON DYNAMICS', harm['harmonized_applicant'].iloc[0])
        self.assertIn('TESLA', harm['harmonized_applicant'].iloc[1])
        self.assertIn('ELECTROLUX', harm['harmonized_applicant'].iloc[2])

if __name__ == '__main__':
    unittest.main()
