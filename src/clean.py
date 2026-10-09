"""
Data Cleaning, Deduplication, and Econometric Preprocessing module.
"""

import os
import pandas as pd
import numpy as np

def clean_families(df: pd.DataFrame, lag_years: int = 3) -> pd.DataFrame:
    """Consolidates patent applications into unique DOCDB families and flags publication lag.
    
    Rules:
    1. Unit of Analysis: Group by docdb_family_id to treat worldwide multi-filings as one invention.
    2. Time Anchor: Use earliest_filing_year / priority date.
    3. Truncation Handling: Flag the last `lag_years` due to the 18-month publication lag.
    """
    df_clean = df.copy()
    
    if 'earliest_filing_year' in df_clean.columns:
        df_clean['earliest_priority_year'] = pd.to_numeric(df_clean['earliest_filing_year'], errors='coerce')
    elif 'earliest_priority_year' not in df_clean.columns:
        raise ValueError("Dataset must contain 'earliest_filing_year' or 'earliest_priority_year'.")
        
    # Deduplicate to unique DOCDB family (keeping the earliest record)
    df_clean = df_clean.sort_values('earliest_priority_year').drop_duplicates(subset=['docdb_family_id']).reset_index(drop=True)
    
    # Publication lag cutoff
    max_year = df_clean['earliest_priority_year'].max()
    if pd.isna(max_year):
        df_clean['is_truncated'] = False
    else:
        cutoff_year = max_year - lag_years
        df_clean['is_truncated'] = df_clean['earliest_priority_year'] > cutoff_year
        
    return df_clean

def harmonize_applicants(df: pd.DataFrame, name_col: str = 'applicant_name') -> pd.DataFrame:
    """Harmonizes applicant entity names by cleaning punctuation, legal suffixes, and casing."""
    df_harm = df.copy()
    if name_col in df_harm.columns:
        df_harm['harmonized_applicant'] = (
            df_harm[name_col]
            .astype(str)
            .str.upper()
            .str.replace(r'\b(INC|CORP|CORPORATION|LLC|LTD|GMBH|AG|CO|SA|SPA|SRL)\b', '', regex=True)
            .str.replace(r'[^A-Z0-9\s]', '', regex=True)
            .str.strip()
        )
    return df_harm

def run_cleaning(input_path: str = "outputs/raw_extraction.csv", output_path: str = "outputs/cleaned_families.csv"):
    """Loads raw extraction, applies cleaning and harmonization, and exports results."""
    if not os.path.exists(input_path):
        input_path = "tests/data/toy_families.csv"
        print(f"[*] Input raw data not found. Falling back to sample at {input_path}")
        
    df = pd.read_csv(input_path)
    df_clean = clean_families(df)
    df_clean = harmonize_applicants(df_clean)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df_clean.to_csv(output_path, index=False)
    print(f"[✓] Cleaned {len(df_clean)} unique DOCDB families saved to {output_path}.")
    return df_clean

if __name__ == "__main__":
    run_cleaning()
