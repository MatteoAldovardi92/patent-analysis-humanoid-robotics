"""
2D Strategic Magic Quadrant & Electrolux M&A Recommendations module.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def assign_quadrant(row, x_med: float, y_med: float) -> str:
    """Classifies a firm into one of four strategic quadrants based on median splits."""
    if row['present_score'] >= x_med and row['future_score'] >= y_med:
        return 'Leader'
    elif row['present_score'] < x_med and row['future_score'] >= y_med:
        return 'Visionary'
    elif row['present_score'] >= x_med and row['future_score'] < y_med:
        return 'Challenger'
    else:
        return 'Niche Player'

def generate_magic_quadrant(
    present_df: pd.DataFrame,
    future_df: pd.DataFrame,
    id_col: str = 'harmonized_applicant'
) -> tuple:
    """Merges Present and Future scores, calculates thresholds, and categorizes firms."""
    df_merged = pd.merge(present_df, future_df, on=id_col, how='inner')
    
    x_threshold = df_merged['present_score'].median()
    y_threshold = df_merged['future_score'].median()
    
    df_merged['quadrant'] = df_merged.apply(assign_quadrant, x_med=x_threshold, y_med=y_threshold, axis=1)
    return df_merged, x_threshold, y_threshold

def plot_magic_quadrant(
    df: pd.DataFrame,
    x_threshold: float,
    y_threshold: float,
    output_path: str = "outputs/figures/magic_quadrant.png"
):
    """Plots and formats the 2D Strategic Magic Quadrant."""
    plt.figure(figsize=(12, 8))
    sns.set_style("whitegrid")
    
    palette = {
        'Leader': '#2ca02c',       # Green
        'Visionary': '#1f77b4',    # Blue
        'Challenger': '#ff7f0e',   # Orange
        'Niche Player': '#7f7f7f'  # Gray
    }
    
    scatter = sns.scatterplot(
        data=df,
        x='present_score',
        y='future_score',
        hue='quadrant',
        palette=palette,
        s=180,
        edgecolor='black',
        alpha=0.85
    )
    
    plt.axvline(x=x_threshold, color='red', linestyle='--', alpha=0.6, label='X Median Split')
    plt.axhline(y=y_threshold, color='red', linestyle='--', alpha=0.6, label='Y Median Split')
    
    xlim = plt.gca().get_xlim()
    ylim = plt.gca().get_ylim()
    
    plt.text(xlim[0] + 0.05 * (xlim[1] - xlim[0]), ylim[1] - 0.05 * (ylim[1] - ylim[0]),
             "VISIONARIES\n(M&A Targets / High Novelty)", fontsize=11, fontweight='bold', color='#1f77b4', alpha=0.8)
    plt.text(xlim[1] - 0.35 * (xlim[1] - xlim[0]), ylim[1] - 0.05 * (ylim[1] - ylim[0]),
             "LEADERS\n(Dominant Incumbents / FTO)", fontsize=11, fontweight='bold', color='#2ca02c', alpha=0.8)
    plt.text(xlim[0] + 0.05 * (xlim[1] - xlim[0]), ylim[0] + 0.05 * (ylim[1] - ylim[0]),
             "NICHE PLAYERS\n(Specialized Components)", fontsize=11, fontweight='bold', color='#7f7f7f', alpha=0.8)
    plt.text(xlim[1] - 0.35 * (xlim[1] - xlim[0]), ylim[0] + 0.05 * (ylim[1] - ylim[0]),
             "CHALLENGERS\n(High Volume / Fast Followers)", fontsize=11, fontweight='bold', color='#ff7f0e', alpha=0.8)

    for _, row in df.iterrows():
        plt.annotate(
            row['harmonized_applicant'],
            (row['present_score'], row['future_score']),
            textcoords="offset points",
            xytext=(6, 5),
            fontsize=9
        )
        
    plt.title("Strategic Magic Quadrant: Humanoid Robotics Positioning for Electrolux", fontsize=14, fontweight='bold')
    plt.xlabel("Present Score (Volume, Normalized Citations, Success Rate, Scope)", fontsize=11)
    plt.ylabel("Future Score (Text Novelty, Citation Centrality, Generality)", fontsize=11)
    plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left')
    plt.tight_layout()
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"[✓] Magic Quadrant figure saved to {output_path}")

def run_quadrant_analysis():
    """Runs end-to-end quadrant generation and produces the board chart."""
    present_file = "outputs/tables/firm_present_scores.csv"
    future_file = "outputs/tables/firm_future_scores.csv"
    
    if not (os.path.exists(present_file) and os.path.exists(future_file)):
        from src.present_score import run_present_score
        from src.future_score import run_future_score
        present_df = run_present_score()
        future_df = run_future_score()
    else:
        present_df = pd.read_csv(present_file)
        future_df = pd.read_csv(future_file)
        
    quadrant_df, x_th, y_th = generate_magic_quadrant(present_df, future_df)
    
    os.makedirs("outputs/tables", exist_ok=True)
    out_table = "outputs/tables/strategic_quadrant_classification.csv"
    quadrant_df.to_csv(out_table, index=False)
    print(f"[✓] Quadrant classifications saved to {out_table}")
    
    plot_magic_quadrant(quadrant_df, x_th, y_th)
    return quadrant_df

if __name__ == "__main__":
    run_quadrant_analysis()
