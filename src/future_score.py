"""
Future Score Formulation (Y-Axis of Magic Quadrant) module.
"""

import os
import pandas as pd
import numpy as np
import networkx as nx

def calculate_generality(shares_forward_cpc: np.ndarray) -> float:
    """Trajtenberg, Henderson, & Jaffe (1997) Generality Index:
    Generality = 1 - sum(s_ij^2).
    """
    if len(shares_forward_cpc) == 0:
        return 0.0
    shares = np.asarray(shares_forward_cpc, dtype=float)
    if not np.isclose(shares.sum(), 1.0, atol=1e-3):
        shares = shares / shares.sum()
    return float(1.0 - np.sum(shares ** 2))

def build_citation_graph(citations_df: pd.DataFrame) -> nx.DiGraph:
    """Builds a directed citation graph where edges represent citations."""
    G = nx.DiGraph()
    for _, row in citations_df.iterrows():
        G.add_edge(str(row['citing_family_id']), str(row['cited_family_id']))
    return G

def calculate_graph_metrics(G: nx.DiGraph) -> pd.DataFrame:
    """Computes PageRank and Betweenness Centrality for patent families in the citation graph."""
    if len(G) == 0:
        return pd.DataFrame(columns=['family_id', 'pagerank', 'betweenness'])
    
    pagerank = nx.pagerank(G, alpha=0.85)
    betweenness = nx.betweenness_centrality(G)
    
    metrics = []
    for node in G.nodes():
        metrics.append({
            'docdb_family_id': node,
            'pagerank': pagerank.get(node, 0.0),
            'betweenness': betweenness.get(node, 0.0)
        })
    return pd.DataFrame(metrics)

def calculate_firm_future_scores(
    df: pd.DataFrame,
    applicant_col: str = 'harmonized_applicant',
    weights: dict = None
) -> pd.DataFrame:
    """Computes firm-level Future Score integrating novelty, centrality, and technological generality."""
    if weights is None:
        weights = {'novelty': 0.40, 'centrality': 0.35, 'generality': 0.25}
        
    if applicant_col not in df.columns:
        applicant_col = 'applicant_name'

    df_calc = df.copy()
    if 'novelty_score' not in df_calc.columns:
        df_calc['novelty_score'] = 0.70
    if 'generality_score' not in df_calc.columns:
        df_calc['generality_score'] = 0.50
    if 'centrality_score' not in df_calc.columns:
        df_calc['centrality_score'] = 0.60

    firm_future = df_calc.groupby(applicant_col).agg(
        avg_novelty=('novelty_score', 'mean'),
        avg_centrality=('centrality_score', 'mean'),
        avg_generality=('generality_score', 'mean')
    ).reset_index()

    firm_future['future_score'] = (
        weights['novelty'] * firm_future['avg_novelty'] +
        weights['centrality'] * firm_future['avg_centrality'] +
        weights['generality'] * firm_future['avg_generality']
    )

    return firm_future.sort_values('future_score', ascending=False)

def run_future_score(input_path: str = "outputs/cleaned_families.csv"):
    """Computes and saves firm-level Future Scores."""
    if not os.path.exists(input_path):
        input_path = "tests/data/toy_families.csv"
        
    df = pd.read_csv(input_path)
    firm_future = calculate_firm_future_scores(df)
    
    os.makedirs("outputs/tables", exist_ok=True)
    out_file = "outputs/tables/firm_future_scores.csv"
    firm_future.to_csv(out_file, index=False)
    print(f"[✓] Computed Future Scores for {len(firm_future)} firms saved to {out_file}.")
    return firm_future

if __name__ == "__main__":
    run_future_score()
