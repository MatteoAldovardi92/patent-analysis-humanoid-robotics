"""
Step 1: Data Extraction Pipeline from EPO PATSTAT via Technology Intelligence Platform (TIP)
"""

import os
import yaml
import pandas as pd
from src.utils.sql_loader import render_query

def run_extraction(env: str = "TEST", config_path: str = "config/sector.yaml"):
    """Orchestrates query rendering and extraction against EPO TIP PATSTAT."""
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    print(f"[*] Starting extraction for sector: {config['sector_name']} (Client: {config['client_name']})...")

    # Render Jinja2-templated SQL query
    sql_query = render_query("src/sql/extract_families.sql.j2", config_path=config_path)
    print(f"[*] Rendered SQL query successfully.")

    try:
        from epo.tipdata.patstat import PatstatClient
        patstat = PatstatClient(env=env)
        try:
            df = patstat.query(sql_query)
        except AttributeError:
            try:
                df = pd.read_sql(sql_query, patstat.engine)
            except AttributeError:
                df = pd.read_sql(sql_query, patstat.connection)
        print(f"[✓] Successfully retrieved {len(df)} records from EPO PATSTAT ({env} environment).")
    except ImportError:
        print("[!] Note: 'epo.tipdata.patstat' package not found in local environment.")
        print("[*] Running in mock/offline mode for local development.")
        toy_path = "tests/data/toy_families.csv"
        if os.path.exists(toy_path):
            df = pd.read_csv(toy_path)
            print(f"[*] Loaded mock dataset from {toy_path} ({len(df)} rows).")
        else:
            raise FileNotFoundError(f"Neither EPO client nor mock data found at {toy_path}")

    # Save bulk output (gitignored)
    os.makedirs("outputs", exist_ok=True)
    raw_path = "outputs/raw_extraction.csv"
    df.to_csv(raw_path, index=False)
    print(f"[✓] Bulk extraction saved to {raw_path}.")

    # Save minimal sample dataset (<100 rows) committed for reproducibility
    sample_path = "outputs/sample_data.csv"
    sample_df = df.head(50)
    sample_df.to_csv(sample_path, index=False)
    print(f"[✓] Committed sample dataset saved to {sample_path}.")

    return df

if __name__ == "__main__":
    run_extraction()
