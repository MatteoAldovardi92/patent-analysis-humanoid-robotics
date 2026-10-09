"""
Macro Patent Landscape & Econometric Analysis module.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def calculate_hhi(shares: np.ndarray) -> float:
    """Calculates Herfindahl-Hirschman Index: HHI = sum(s_i^2)."""
    if len(shares) == 0:
        return 0.0
    shares = np.asarray(shares, dtype=float)
    if not np.isclose(shares.sum(), 1.0, atol=1e-3):
        shares = shares / shares.sum()
    return float(np.sum(shares ** 2))

def calculate_annual_dynamics(df: pd.DataFrame) -> pd.DataFrame:
    """Computes total patent families per priority year, separating truncated periods."""
    dynamics = (
        df.groupby(['earliest_priority_year', 'is_truncated'])
        .agg(total_families=('docdb_family_id', 'count'))
        .reset_index()
        .sort_values('earliest_priority_year')
    )
    return dynamics

def calculate_applicant_hhi(df: pd.DataFrame, applicant_col: str = 'harmonized_applicant') -> float:
    """Computes HHI across all applicants in the dataset."""
    if applicant_col not in df.columns:
        applicant_col = 'applicant_name'
    counts = df[applicant_col].value_counts()
    shares = (counts / counts.sum()).values
    return calculate_hhi(shares)

def run_landscape_analysis(input_path: str = "outputs/cleaned_families.csv"):
    """Generates landscape statistics, plots annual filing trends, and exports figures."""
    if not os.path.exists(input_path):
        input_path = "tests/data/toy_families.csv"
        
    df = pd.read_csv(input_path)
    if 'is_truncated' not in df.columns:
        from src.clean import clean_families
        df = clean_families(df)

    dynamics = calculate_annual_dynamics(df)
    os.makedirs("outputs/tables", exist_ok=True)
    os.makedirs("outputs/figures", exist_ok=True)
    dynamics.to_csv("outputs/tables/annual_dynamics.csv", index=False)

    hhi = calculate_applicant_hhi(df)
    print(f"[✓] Overall Applicant HHI Concentration: {hhi:.4f}")

    plt.figure(figsize=(10, 5))
    sns.barplot(data=dynamics, x='earliest_priority_year', y='total_families', hue='is_truncated', palette={False: '#1f77b4', True: '#ff7f0e'})
    plt.title("Humanoid Robotics Patent Filings Dynamics (EPO PATSTAT)")
    plt.xlabel("Earliest Priority Year")
    plt.ylabel("Unique DOCDB Patent Families")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("outputs/figures/annual_filings_scurve.png", dpi=300)
    plt.close()
    print("[✓] Saved annual dynamics figure to outputs/figures/annual_filings_scurve.png")

if __name__ == "__main__":
    run_landscape_analysis()
