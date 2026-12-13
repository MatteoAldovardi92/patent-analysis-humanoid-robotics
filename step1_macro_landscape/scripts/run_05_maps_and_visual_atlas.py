"""Step 1 — Run 05: Offline Geographic Choropleth Heatmaps, T02 Stacked Trajectories & 2D UMAP Density Map.

100% offline visual atlas consuming cached CSV/NPY outputs from Step 1 Runs 02, 03, and 04
(zero new PATSTAT or EPAB queries required).

Implements course rubric & Lecture 12 / Tutorial 02 visual deliverables:
1. Side-by-side World Geographical Choropleth Heatmaps (`fig_07_world_choropleth_markets_vs_origin.png`):
   - Left: Target Filing Markets (`appln_auth` % share of complete-window applications, with EP & WO callout).
   - Right: Internationally Visible R&D Origin (`inventor_borrowed_share_pct`, with CN/JP missingness caveat).
   Uses Natural Earth 110m country polygons via `geopandas` (with `ISO_A2_EH` fix for France/Norway)
   and falls back cleanly if `geopandas` or network is unavailable.
2. Longitudinal 100% Stacked Area Charts (`fig_08_temporal_stacked_cpc4_and_geo.png`, `T02` / Lecture 12):
   - CPC4 Subclass Mix Over Time, IP5 + WO Filing Offices Over Time, and Top Origin Countries Over Time.
3. 2D UMAP Semantic Landscape & KDE Density Heatmap (`fig_09_umap_semantic_density_heatmap.png`, Lecture 12):
   - Projects `Run 04`'s cached `sbert-adapt-ub` embeddings (`X_epab_sbert.npy`) to 2D with Gaussian KDE
     density contours (white-space scouting) alongside labeled `BERTopic` clusters.

Outputs (`step1_macro_landscape/outputs/run_05_visual_atlas/<env>/`):
    - world_markets_vs_origin_table.csv
    - cpc4_annual_shares_100pct.csv
    - ip5_annual_shares_100pct.csv
    - umap_2d_coordinates.csv (when Run 04 embeddings are present)
    - fig_07_world_choropleth_markets_vs_origin.png
    - fig_08_temporal_stacked_cpc4_and_geo.png
    - fig_09_umap_semantic_density_heatmap.png (when Run 04 embeddings are present)
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_PIPELINE_CONFIG,
    POLITO_COLORS,
    STEP1_DIR,
    ensure_step_run_dir,
    load_pipeline_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)

NATURAL_EARTH_110M_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson"
)


def load_world_geometries(geo_cache_path: Path) -> Any | None:
    """Load Natural Earth 110m country polygons with ISO-2 codes (`ISO_A2_EH` fixes FR/NO `-99`)."""
    try:
        import geopandas as gpd
    except ImportError:
        return None

    geo_cache_path.parent.mkdir(parents=True, exist_ok=True)
    if not geo_cache_path.exists():
        try:
            req = urllib.request.Request(NATURAL_EARTH_110M_URL, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                geo_cache_path.write_bytes(resp.read())
        except Exception:
            return None

    try:
        world = gpd.read_file(geo_cache_path)
    except Exception:
        return None

    # Natural Earth 110m famously sets ISO_A2 = '-99' for France (FR) and Norway (NO); ISO_A2_EH fixes this.
    iso_eh = world["ISO_A2_EH"].astype(str).str.strip() if "ISO_A2_EH" in world.columns else pd.Series("", index=world.index)
    iso_a2 = world["ISO_A2"].astype(str).str.strip() if "ISO_A2" in world.columns else pd.Series("", index=world.index)
    world["iso2"] = np.where((iso_eh != "") & (iso_eh != "-99"), iso_eh, iso_a2)
    world = world[world["iso2"] != "AQ"].copy()
    return world


def build_world_markets_vs_origin_table(
    apps_df: pd.DataFrame,
    ctry_df: pd.DataFrame,
    *,
    last_complete_year: int,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Combine complete-window filing-market shares (`appln_auth`) with inventor origin shares by ISO-2."""
    supranational: dict[str, float] = {}
    if not apps_df.empty:
        comp = apps_df[apps_df["appln_filing_year"] <= last_complete_year].copy()
        comp["auth"] = comp["appln_auth"].fillna("").astype(str).str.strip().str.upper()
        total_apps = max(len(comp), 1)
        auth_counts = comp.groupby("auth")["appln_id"].nunique()
        auth_shares = (auth_counts / total_apps * 100.0).round(3)
        for code in ("EP", "WO", "EA", "OA", "AP", "GC"):
            if code in auth_shares.index:
                supranational[code] = float(auth_shares[code])
        market_df = pd.DataFrame(
            {
                "iso2": auth_counts.index,
                "market_applications": auth_counts.values.astype(int),
                "market_share_pct": auth_shares.values,
            }
        )
        market_df = market_df[~market_df["iso2"].isin(["EP", "WO", "EA", "OA", "AP", "GC", ""])].copy()
    else:
        market_df = pd.DataFrame(columns=["iso2", "market_applications", "market_share_pct"])

    if not ctry_df.empty:
        orig_df = ctry_df.rename(columns={"ctry": "iso2"})[
            ["iso2", "applicant_borrowed_share_pct", "inventor_borrowed_share_pct"]
        ].copy()
        orig_df["iso2"] = orig_df["iso2"].astype(str).str.strip().str.upper()
    else:
        orig_df = pd.DataFrame(columns=["iso2", "applicant_borrowed_share_pct", "inventor_borrowed_share_pct"])

    merged = market_df.merge(orig_df, on="iso2", how="outer").fillna(0.0)
    merged["market_applications"] = merged["market_applications"].astype(int)
    merged = merged.sort_values(["market_share_pct", "inventor_borrowed_share_pct"], ascending=False).reset_index(drop=True)
    return merged, supranational


def plot_world_choropleth(
    world_table: pd.DataFrame,
    supranational: dict[str, float],
    world_gdf: Any | None,
    out_path: Path,
) -> tuple[str, bool]:
    """Plot side-by-side World Geographical Heatmaps (Markets vs. R&D Origin), with bar fallback."""
    if world_gdf is not None and not world_table.empty:
        g = world_gdf.merge(world_table, on="iso2", how="left")
        fig, axes = plt.subplots(1, 2, figsize=(16, 5.2))

        panels = [
            (
                "market_share_pct",
                "Target Filing Markets (Complete Window %)",
                "YlGnBu",
                f"Supranational filings not mapped to single country:\nEP = {supranational.get('EP', 0.0):.2f}%  |  WO (PCT) = {supranational.get('WO', 0.0):.2f}%",
            ),
            (
                "inventor_borrowed_share_pct",
                "Internationally Visible R&D Origin (Inventor Country %)",
                "OrRd",
                "Note: Domestic CN (98.7%) & JP (100%) lack country codes;\nmap reflects internationally visible families (22.2% located).",
            ),
        ]

        for ax, (col, title, cmap, note) in zip(axes, panels):
            g.plot(ax=ax, color="#ECEFF1", edgecolor="#B0BEC5", linewidth=0.35)
            pos = g[g[col].fillna(0.0) > 0]
            if not pos.empty:
                pos.plot(
                    column=col,
                    ax=ax,
                    cmap=cmap,
                    edgecolor="#546E7A",
                    linewidth=0.45,
                    legend=True,
                    legend_kwds={"shrink": 0.58, "orientation": "horizontal", "pad": 0.04, "label": "Share (%)"},
                )
            ax.set_xlim(-170, 180)
            ax.set_ylim(-56, 80)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.set_xlabel("")
            ax.set_ylabel("")
            ax.set_title(title, fontsize=10.5, fontweight="bold", pad=8)
            ax.text(
                0.02,
                0.06,
                note,
                transform=ax.transAxes,
                fontsize=7.8,
                bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#CFD8DC", "alpha": 0.9},
            )

        fig.suptitle("Humanoid Robotics — Global Geographic Heatmaps: Protection Markets vs. R&D Origin", fontsize=12.5, fontweight="bold", y=0.98)
        fig.tight_layout(rect=[0, 0, 1, 0.94])
        return save_matplotlib_figure(fig, out_path), True

    # Graceful offline fallback if geopandas or Natural Earth GeoJSON is unavailable
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    top = world_table.head(15).set_index("iso2")[["market_share_pct", "inventor_borrowed_share_pct"]]
    if not top.empty:
        im = ax.imshow(top.values.T, aspect="auto", cmap="YlOrRd")
        ax.set_xticks(range(len(top)))
        ax.set_xticklabels(top.index, fontweight="bold")
        ax.set_yticks([0, 1])
        ax.set_yticklabels(["Filing Market (%)", "Inventor Origin (%)"])
        for r in range(2):
            for c in range(len(top)):
                val = float(top.values.T[r, c])
                ax.text(c, r, f"{val:.1f}", ha="center", va="center", fontsize=8)
        fig.colorbar(im, ax=ax, shrink=0.75, label="Share (%)")
    ax.set_title("Global Markets vs. R&D Origin Heatmap Matrix (GeoJSON Fallback)", fontweight="bold")
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path), False


def compute_annual_stacked_shares(
    df: pd.DataFrame,
    *,
    year_col: str,
    cat_col: str,
    weight_col: str | None,
    year_min: int,
    last_complete_year: int,
    top_n: int = 7,
) -> pd.DataFrame:
    """Compute 100%-normalized annual share pivot table (`year x top_n + Other`) over complete years."""
    if df.empty:
        return pd.DataFrame()
    sub = df[df[year_col].between(year_min, last_complete_year)].copy()
    if sub.empty:
        return pd.DataFrame()

    if weight_col is None:
        sub["_w"] = 1.0
        wcol = "_w"
    else:
        wcol = weight_col

    totals = sub.groupby(cat_col)[wcol].sum().sort_values(ascending=False)
    top_cats = [str(c) for c in totals.index if str(c) != "Other"][:top_n]
    sub["_cat"] = np.where(sub[cat_col].astype(str).isin(top_cats), sub[cat_col].astype(str), "Other")

    piv = sub.pivot_table(index=year_col, columns="_cat", values=wcol, aggfunc="sum", fill_value=0.0)
    col_order = list(dict.fromkeys([c for c in top_cats if c in piv.columns] + (["Other"] if "Other" in piv.columns else [])))
    piv = piv[col_order]
    row_sums = piv.sum(axis=1).replace(0.0, np.nan)
    return piv.div(row_sums, axis=0).fillna(0.0) * 100.0


def plot_temporal_stacked_panels(
    cpc_piv: pd.DataFrame,
    ip5_piv: pd.DataFrame,
    orig_piv: pd.DataFrame,
    out_path: Path,
) -> str:
    """Plot 3-panel T02 / Lecture 12 100% stacked temporal trajectories (CPC4, IP5, Origin Countries)."""
    from matplotlib.ticker import MaxNLocator

    fig, axes = plt.subplots(1, 3, figsize=(17, 4.8))
    cmap = plt.get_cmap("tab10")

    specs = [
        (cpc_piv, "A. CPC4 Subclass Mix Over Time (100% Stacked)"),
        (ip5_piv, "B. Target Filing Offices Over Time (IP5 + WO)"),
        (orig_piv, "C. Located Inventor Origin Over Time (100% Stacked)"),
    ]
    for ax, (piv, title) in zip(axes, specs):
        if piv.empty:
            ax.text(0.5, 0.5, "No cached series available", ha="center", va="center", transform=ax.transAxes)
            ax.set_title(title, fontsize=10, fontweight="bold")
            continue
        colors = [
            "#B0BEC5" if col == "Other" else cmap(i % 10)
            for i, col in enumerate(piv.columns)
        ]
        ax.stackplot(
            piv.index.to_numpy(),
            [piv.iloc[:, j].to_numpy(dtype=float) for j in range(piv.shape[1])],
            labels=list(piv.columns),
            colors=colors,
            alpha=0.88,
        )
        y0, y1 = int(piv.index.min()), int(piv.index.max())
        ax.set_xlim(y0, y1)
        ax.set_ylim(0, 100)
        ticks = sorted(set(list(range(y0, y1 + 1, 5)) + [y1]))
        ax.set_xticks(ticks)
        ax.set_xlabel("Year")
        ax.set_ylabel("Annual Share (%)")
        ax.set_title(title, fontsize=10, fontweight="bold")
        if title.startswith("C."):
            ax.text(
                0.02,
                0.04,
                "22.2% located families; single-year spikes reflect small-n counts",
                transform=ax.transAxes,
                fontsize=7.2,
                color="#37474F",
                bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "edgecolor": "#CFD8DC", "alpha": 0.88},
            )
        ax.grid(axis="y", alpha=0.25)
        ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.18), ncol=4, frameon=False, fontsize=7.8)

    fig.suptitle("Humanoid Robotics — Longitudinal Technology & Geographic Mix", fontsize=12, fontweight="bold", y=1.02)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def project_embeddings_2d(X: np.ndarray, *, random_state: int = 42) -> tuple[np.ndarray, str]:
    """Project `N x D` embeddings to 2D via cosine UMAP (falling back to TruncatedSVD if UMAP unavailable)."""
    if len(X) < 5:
        from sklearn.decomposition import TruncatedSVD

        return TruncatedSVD(n_components=2, random_state=random_state).fit_transform(X), "TruncatedSVD"
    try:
        from umap import UMAP

        reducer = UMAP(
            n_neighbors=min(15, max(5, len(X) - 2)),
            n_components=2,
            min_dist=0.1,
            metric="cosine",
            random_state=random_state,
        )
        return reducer.fit_transform(X), "UMAP, cosine"
    except ImportError:
        from sklearn.decomposition import TruncatedSVD

        return TruncatedSVD(n_components=2, random_state=random_state).fit_transform(X), "TruncatedSVD"


def plot_umap_density_and_clusters(
    coords_df: pd.DataFrame,
    topic_info: pd.DataFrame,
    method_label: str,
    out_path: Path,
) -> str:
    """Plot 2-panel 2D Semantic Density Heatmap (KDE) & Labeled BERTopic Clusters (Lecture 12)."""
    from scipy.stats import gaussian_kde

    fig, axes = plt.subplots(1, 2, figsize=(16.2, 5.8), gridspec_kw={"wspace": 0.28})
    x = coords_df["x"].values
    y = coords_df["y"].values

    pad_x = max((x.max() - x.min()) * 0.08, 0.5) if len(coords_df) else 0.5
    pad_y = max((y.max() - y.min()) * 0.08, 0.5) if len(coords_df) else 0.5
    xlim = (float(x.min() - pad_x), float(x.max() + pad_x)) if len(coords_df) else (-1.0, 1.0)
    ylim = (float(y.min() - pad_y), float(y.max() + pad_y)) if len(coords_df) else (-1.0, 1.0)

    # Left: 2D KDE Density Heatmap (technological concentration vs. white spaces)
    ax0 = axes[0]
    if len(coords_df) >= 10:
        try:
            kde = gaussian_kde(np.vstack([x, y]))
            gx, gy = np.mgrid[xlim[0] : xlim[1] : 140j, ylim[0] : ylim[1] : 140j]
            z = kde(np.vstack([gx.ravel(), gy.ravel()])).reshape(gx.shape)
            cf = ax0.contourf(gx, gy, z, levels=14, cmap="YlOrRd", alpha=0.9)
            fig.colorbar(cf, ax=ax0, shrink=0.78, pad=0.025, label="Patent Embedding Density (KDE)")
        except Exception:
            pass
    ax0.scatter(x, y, s=6, color=POLITO_COLORS["navy"], alpha=0.22, linewidths=0)
    ax0.set_xlim(*xlim)
    ax0.set_ylim(*ylim)
    clean_method = method_label.replace("UMAP(cosine)", "UMAP, cosine")
    ax0.set_title(f"A. Semantic Density Heatmap ({clean_method})", fontsize=10.5, fontweight="bold")
    ax0.set_xlabel("Dimension 1")
    ax0.set_ylabel("Dimension 2")
    ax0.grid(alpha=0.2)

    # Right: BERTopic Cluster Scatter with Centroid Labels
    ax1 = axes[1]
    noise = coords_df[coords_df["topic"] == -1]
    if not noise.empty:
        ax1.scatter(noise["x"], noise["y"], s=8, color="#B0BEC5", alpha=0.55, label="Outliers (-1)", linewidths=0)

    non_noise = coords_df[coords_df["topic"] != -1]
    top_topics = non_noise["topic"].value_counts().head(10).index.tolist()
    name_map = dict(zip(topic_info["Topic"], topic_info["Name"])) if not topic_info.empty else {}
    cmap = plt.get_cmap("tab10")

    for idx, tid in enumerate(top_topics):
        sub = non_noise[non_noise["topic"] == tid]
        raw_name = str(name_map.get(tid, f"T{tid}"))
        parts = [p.strip() for p in raw_name.split("_") if p.strip()]
        short_label = "_".join(parts[:4]) if parts else raw_name
        ax1.scatter(sub["x"], sub["y"], s=11, color=cmap(idx % 10), alpha=0.72, label=short_label, linewidths=0)
        ax1.annotate(
            f"T{tid}",
            (float(sub["x"].median()), float(sub["y"].median())),
            fontsize=8.5,
            fontweight="bold",
            bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "edgecolor": cmap(idx % 10), "alpha": 0.85},
        )

    ax1.set_xlim(*xlim)
    ax1.set_ylim(*ylim)
    ax1.set_title("B. Top 10 BERTopic Clusters in 2D Semantic Space", fontsize=10.5, fontweight="bold")
    ax1.set_xlabel("Dimension 1")
    ax1.set_ylabel("Dimension 2")
    ax1.grid(alpha=0.2)
    ax1.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False, fontsize=7.8, markerscale=2.0)

    fig.suptitle("Humanoid Robotics — 2D Semantic Patent Landscape & White-Space Heatmap", fontsize=12.5, fontweight="bold", y=1.01)
    fig.tight_layout(w_pad=3.2)
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 1 Run 05: Offline geographic choropleths, stacked trends & 2D UMAP heatmap.")
    parser.add_argument("--env", default="PROD", choices=["TEST", "PROD"], help="Cached Step 1 output environment to read.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--world-geojson", default=str(PROJECT_ROOT / "data/world_geo/ne_110m_admin_0_countries.geojson"), help="Local cache path for Natural Earth 110m GeoJSON.")
    args = parser.parse_args()

    env = args.env.upper()
    env_low = env.lower()
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    s1 = pipe_cfg["step1"]

    year_min = int(s1["year_min"])
    last_complete = int(s1["last_complete_year"])
    ip5 = [str(x) for x in s1.get("ip5_offices", ["CN", "EP", "JP", "KR", "US"])]

    r2_dir = STEP1_DIR / "outputs" / "run_02_tech_mix_maturity" / env_low
    r3_dir = STEP1_DIR / "outputs" / "run_03_geography" / env_low
    r4_dir = STEP1_DIR / "outputs" / "run_04_epab_bertopic" / env_low
    out_dir = ensure_step_run_dir(STEP1_DIR, "run_05_visual_atlas", env=env)

    # 1. World Choropleth Heatmaps (Markets vs. R&D Origin)
    apps_df = pd.read_csv(r3_dir / "raw_sector_applications.csv") if (r3_dir / "raw_sector_applications.csv").exists() else pd.DataFrame()
    ctry_df = pd.read_csv(r3_dir / "country_fractional_raw_vs_borrowed.csv") if (r3_dir / "country_fractional_raw_vs_borrowed.csv").exists() else pd.DataFrame()
    links_df = pd.read_csv(r3_dir / "raw_person_links.csv") if (r3_dir / "raw_person_links.csv").exists() else pd.DataFrame()

    world_tbl, supranational = build_world_markets_vs_origin_table(apps_df, ctry_df, last_complete_year=last_complete)
    world_out = out_dir / "world_markets_vs_origin_table.csv"
    world_tbl.to_csv(world_out, index=False)

    world_gdf = load_world_geometries(Path(args.world_geojson))
    fig7_rel, used_choropleth = plot_world_choropleth(
        world_tbl, supranational, world_gdf, out_dir / "fig_07_world_choropleth_markets_vs_origin.png"
    )

    # 2. Longitudinal 100% Stacked Area Charts (CPC4, IP5, Origin)
    cpc_raw = pd.read_csv(r2_dir / "raw_cpc4_fractional.csv") if (r2_dir / "raw_cpc4_fractional.csv").exists() else pd.DataFrame()
    if not cpc_raw.empty:
        cpc_fam = cpc_raw[(cpc_raw["scope"] == "Humanoid robotics") & (cpc_raw["level"] == "family")]
        cpc_piv = compute_annual_stacked_shares(
            cpc_fam, year_col="year", cat_col="cpc4", weight_col="n_frac", year_min=year_min, last_complete_year=last_complete, top_n=7
        )
    else:
        cpc_piv = pd.DataFrame()

    if not apps_df.empty:
        apps_b = apps_df.copy()
        apps_b["office_bucket"] = apps_b["appln_auth"].astype(str).str.strip().map(lambda a: a if (a in ip5 or a == "WO") else "Other")
        ip5_piv = compute_annual_stacked_shares(
            apps_b, year_col="appln_filing_year", cat_col="office_bucket", weight_col=None, year_min=year_min, last_complete_year=last_complete, top_n=7
        )
    else:
        ip5_piv = pd.DataFrame()

    if not links_df.empty:
        inv_known = links_df[(links_df["role"] == "inventor") & (links_df["ctry"].fillna("").astype(str).str.strip() != "")].copy()
        inv_known["ctry"] = inv_known["ctry"].astype(str).str.strip()
        orig_piv = compute_annual_stacked_shares(
            inv_known, year_col="year", cat_col="ctry", weight_col=None, year_min=year_min, last_complete_year=last_complete, top_n=7
        )
    else:
        orig_piv = pd.DataFrame()

    cpc_piv_out = out_dir / "cpc4_annual_shares_100pct.csv"
    ip5_piv_out = out_dir / "ip5_annual_shares_100pct.csv"
    cpc_piv.reset_index().to_csv(cpc_piv_out, index=False)
    ip5_piv.reset_index().to_csv(ip5_piv_out, index=False)
    fig8_rel = plot_temporal_stacked_panels(cpc_piv, ip5_piv, orig_piv, out_dir / "fig_08_temporal_stacked_cpc4_and_geo.png")

    # 3. 2D UMAP Semantic Landscape & Density Heatmap (when Run 04 embeddings exist)
    artifacts = [
        str(world_out.relative_to(PROJECT_ROOT)),
        str(cpc_piv_out.relative_to(PROJECT_ROOT)),
        str(ip5_piv_out.relative_to(PROJECT_ROOT)),
        fig7_rel,
        fig8_rel,
    ]
    umap_method = "skipped_no_run04_embeddings"
    n_umap_docs = 0
    emb_path = r4_dir / "X_epab_sbert.npy"
    docs_path = r4_dir / "bertopic_document_topics.csv"
    info_path = r4_dir / "bertopic_topic_summary.csv"

    if emb_path.exists() and docs_path.exists():
        X = np.load(emb_path)
        docs_df = pd.read_csv(docs_path)
        topic_info = pd.read_csv(info_path) if info_path.exists() else pd.DataFrame()
        if len(X) == len(docs_df) and len(X) >= 5:
            xy, umap_method = project_embeddings_2d(X, random_state=int(s1.get("bertopic", {}).get("random_state", 42)))
            coords_df = docs_df[["docdb_family_id", "year", "topic"]].copy()
            coords_df["x"] = xy[:, 0]
            coords_df["y"] = xy[:, 1]
            umap_out = out_dir / "umap_2d_coordinates.csv"
            coords_df.to_csv(umap_out, index=False)
            fig9_rel = plot_umap_density_and_clusters(
                coords_df, topic_info, umap_method, out_dir / "fig_09_umap_semantic_density_heatmap.png"
            )
            artifacts.extend([str(umap_out.relative_to(PROJECT_ROOT)), fig9_rel])
            n_umap_docs = len(coords_df)

    write_step_feedback_packet(
        STEP1_DIR,
        out_dir,
        run_id=f"STEP1-RUN05-{env}",
        script="step1_macro_landscape/scripts/run_05_maps_and_visual_atlas.py",
        env=env,
        parameters={"year_min": year_min, "last_complete_year": last_complete, "world_geojson": args.world_geojson},
        metrics={
            "used_world_choropleth_polygons": used_choropleth,
            "countries_in_world_table": int(len(world_tbl)),
            "ep_supranational_share_pct": round(supranational.get("EP", 0.0), 2),
            "wo_supranational_share_pct": round(supranational.get("WO", 0.0), 2),
            "umap_projection_method": umap_method,
            "umap_documents_mapped": int(n_umap_docs),
        },
        artifacts=artifacts,
        tables=[
            ("Top 15 Countries: Target Filing Markets vs. R&D Origin (ISO-2)", world_tbl.head(15), 15),
        ],
        decision_questions=[
            "Inspect `fig_07_world_choropleth_markets_vs_origin.png` to confirm France, Japan, China, Korea, and the US render cleanly.",
            "Review `fig_08_temporal_stacked_cpc4_and_geo.png` for longitudinal shifts in CPC4 mix and IP5 filing offices (`2000-2022`).",
            "Review `fig_09_umap_semantic_density_heatmap.png` for semantic concentration peaks and white-space pockets before closing Gate 1.",
        ],
        report_filename=f"run_05_{env_low}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
