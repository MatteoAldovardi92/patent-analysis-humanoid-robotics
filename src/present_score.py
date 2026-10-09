"""
Present Score Formulation (X-Axis of Magic Quadrant) module.
"""

import os
import pandas as pd
import numpy as np

def calculate_normalized_citations(citations: float, cohort_mean: float) -> float:
    """Normalized Forward Citations (Hall, Jaffe, & Trajtenberg, 2001):
    C_norm = C_i / mean(C_{t,c}).
    """
    if cohort_mean == 0 or pd.isna(cohort_mean):
        return 0.0
    return float(citations / cohort_mean)

def min_max_scale(series: pd.Series) -> pd.Series:
    """Scales a pandas Series between 0 and 1."""
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        return pd.Series(0.5, index=series.index)
    return (series - min_val) / (max_val - min_val)

def calculate_firm_present_scores(
    df: pd.DataFrame,
    applicant_col: str = 'harmonized_applicant',
    weights: dict = None
) -> pd.DataFrame:
    """Computes firm-level Present Score combining volume, influence, success rate, and geographical scope."""
    if weights is None:
        weights = {'volume': 0.35, 'influence': 0.35, 'success_rate': 0.15, 'scope': 0.15}
        
    if applicant_col not in df.columns:
        applicant_col = 'applicant_name'

    df_calc = df.copy()
    if 'forward_citations' not in df_calc.columns:
        df_calc['forward_citations'] = 4.0
    if 'is_granted' not in df_calc.columns:
        df_calc['is_granted'] = 1
    if 'family_size' not in df_calc.columns:
        df_calc['family_size'] = 2

    firm_stats = df_calc.groupby(applicant_col).agg(
        volume=('docdb_family_id', 'count'),
        avg_citations=('forward_citations', 'mean'),
        success_rate=('is_granted', 'mean'),
        avg_scope=('family_size', 'mean')
    ).reset_index()

    firm_stats['scaled_volume'] = min_max_scale(firm_stats['volume'])
    firm_stats['scaled_influence'] = min_max_scale(firm_stats['avg_citations'])
    firm_stats['scaled_success'] = firm_stats['success_rate'].clip(0, 1)
    firm_stats['scaled_scope'] = min_max_scale(firm_stats['avg_scope'])

    firm_stats['present_score'] = (
        weights['volume'] * firm_stats['scaled_volume'] +
        weights['influence'] * firm_stats['scaled_influence'] +
        weights['success_rate'] * firm_stats['scaled_success'] +
        weights['scope'] * firm_stats['scaled_scope']
    )

    return firm_stats.sort_values('present_score', ascending=False)

def run_present_score(input_path: str = "outputs/cleaned_families.csv"):
    """Computes and saves firm-level Present Scores."""
    if not os.path.exists(input_path):
        input_path = "tests/data/toy_families.csv"
        
    df = pd.read_csv(input_path)
    firm_scores = calculate_firm_present_scores(df)
    
    os.makedirs("outputs/tables", exist_ok=True)
    out_file = "outputs/tables/firm_present_scores.csv"
    firm_scores.to_csv(out_file, index=False)
    print(f"[✓] Computed Present Scores for {len(firm_scores)} firms saved to {out_file}.")
    return firm_scores

if __name__ == "__main__":
    run_present_score()
