"""Step 1 — Run 02: Technology Mix (`CPC4` & WIPO 35/5), `SRTA` & WIPO/IPOS Innovation Maturity Matrix.

Implements:
1. Equal-split fractional counting ($1/K_u$) across 4-character CPC subclasses (`TLS224_APPLN_CPC`)
   with official `CPCTitleList` descriptions (`T02 [cell 20, 32]`).
2. Rescaled fractional counting (`w / w_total`) across WIPO's 35 technology fields and 5 macro sectors
   (`TLS230_APPLN_TECHN_FIELD` + `TLS901_TECHN_FIELD_IPC`, `T02 [cell 20, 35-38]`).
3. Symmetric Revealed Technological Advantage (`SRTA` in [-1, +1]) vs. all PATSTAT `PI` families.
4. WIPO/IPOS Innovation Maturity Matrix: Relative Recency $R$ vs. $\\log_{10}(\\sum w_i)$ (Lecture 15).
5. Mapping of Step 0 families across Electrolux's 5 Humanoid Robotics Pillars (`H1` vs. `H2`).

Outputs (`step1_macro_landscape/outputs/run_02_tech_mix_maturity/<env>/`):
    - cpc4_fractional_shares_and_srta.csv
    - wipo_5_sectors_shares.csv
    - wipo_35_fields_shares_and_srta.csv
    - cpc4_innovation_maturity_matrix.csv
    - electrolux_5_pillars_coverage.csv
    - fig_03_cpc4_and_wipo_sectors.png
    - fig_04_innovation_maturity_matrix.png
    - feedback_packet.md & run_manifest.json
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.io_helpers import (
    DEFAULT_PIPELINE_CONFIG,
    DEFAULT_SECTOR_CONFIG,
    POLITO_COLORS,
    STEP1_DIR,
    ensure_step_run_dir,
    load_pipeline_config,
    load_sector_config,
    save_matplotlib_figure,
    write_step_feedback_packet,
)
from src.common.tip_helpers import connect_patstat, patstat_models, query_in_chunks, resolve_sector_cohort
from src.step1.macro_metrics import (
    build_patstat_scopes,
    compute_maturity_matrix,
    compute_rta_srta,
    fetch_cpc_and_wipo_fractional,
    lookup_cpc4_official_titles,
    tag_electrolux_pillars,
)


def plot_cpc_and_wipo_mix(
    cpc_srta: pd.DataFrame,
    wipo_sec_df: pd.DataFrame,
    top_n: int,
    out_path: Path,
) -> str:
    """Plot Top CPC4 fractional shares + WIPO 5 Macro Sectors breakdown."""
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0))

    top_cpc = cpc_srta.head(top_n).iloc[::-1]
    if not top_cpc.empty:
        bars0 = axes[0].barh(top_cpc["cpc4"], top_cpc["sector_share_pct"], color=POLITO_COLORS["navy"])
        xmax0 = max(float(top_cpc["sector_share_pct"].max()), 1.0)
        axes[0].set_xlim(0, xmax0 * 1.15)
        for bar, val in zip(bars0, top_cpc["sector_share_pct"]):
            axes[0].text(
                bar.get_width() + xmax0 * 0.015,
                bar.get_y() + bar.get_height() / 2.0,
                f"{float(val):.1f}%",
                va="center",
                ha="left",
                fontsize=8.2,
                color="#263238",
            )
        axes[0].set_xlabel("Fractional Family Share (%)")
        axes[0].set_title(f"Top {min(top_n, len(top_cpc))} 4-Char CPC Subclasses", fontweight="bold")
        axes[0].grid(axis="x", alpha=0.25)

    w_sub = wipo_sec_df[wipo_sec_df["level"] == "family"].sort_values("share_pct", ascending=True)
    if not w_sub.empty:
        bars1 = axes[1].barh(w_sub["techn_sector"], w_sub["share_pct"], color=POLITO_COLORS["blue"])
        xmax1 = max(float(w_sub["share_pct"].max()), 1.0)
        axes[1].set_xlim(0, xmax1 * 1.15)
        for bar, val in zip(bars1, w_sub["share_pct"]):
            axes[1].text(
                bar.get_width() + xmax1 * 0.015,
                bar.get_y() + bar.get_height() / 2.0,
                f"{float(val):.1f}%",
                va="center",
                ha="left",
                fontsize=8.2,
                color="#263238",
            )
        axes[1].set_xlabel("Rescaled Fractional Family Share (%)")
        axes[1].set_title("WIPO 5 Macro Technology Sectors (TLS230 / TLS901)", fontweight="bold")
        axes[1].grid(axis="x", alpha=0.25)

    fig.suptitle("Humanoid Robotics — Fractional Technology Composition", fontsize=12, fontweight="bold", y=1.02)
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def plot_maturity_matrix(mat_df: pd.DataFrame, mat_meta: dict[str, float], out_path: Path) -> str:
    """Plot the WIPO/IPOS Innovation Maturity Matrix ($R$ vs. $\\log_{10}\\sum w_i$)."""
    fig, ax = plt.subplots(figsize=(9.2, 6.2))
    if not mat_df.empty:
        palette = {
            "1. Current Hot Topics": POLITO_COLORS["orange"],
            "2. Emerging Interest": POLITO_COLORS["teal"],
            "3. Mature Sectors": POLITO_COLORS["navy"],
            "4. Modest / Legacy": POLITO_COLORS["grey"],
        }
        custom_offsets = {
            "B25J": (-6, 8),
            "B62D": (5, -11),
            "G09B": (-7, -3),
            "G06V": (6, 5),
            "A61H": (-7, 4),
            "A63H": (6, -9),
            "G06F": (6, -10),
            "G05B": (6, -11),
        }
        right_aligned = {"B25J", "G09B", "A61H"}
        for quad, grp in mat_df.groupby("quadrant"):
            ax.scatter(
                grp["log10_volume"],
                grp["relative_recency_R"],
                s=85,
                color=palette.get(quad, POLITO_COLORS["blue"]),
                alpha=0.88,
                label=quad,
            )
            for _, row in grp.iterrows():
                code = str(row["cpc4"])
                dx, dy = custom_offsets.get(code, (5, 4))
                ha = "right" if code in right_aligned else "left"
                ax.annotate(
                    code,
                    (row["log10_volume"], row["relative_recency_R"]),
                    xytext=(dx, dy),
                    textcoords="offset points",
                    ha=ha,
                    fontsize=8.5,
                    fontweight="bold",
                )
        if pd.notna(mat_meta.get("sector_R")):
            ax.axhline(
                mat_meta["sector_R"],
                color=POLITO_COLORS["grey"],
                ls="--",
                lw=1.1,
                label=f"Sector R = {mat_meta['sector_R']:.3f}",
            )
        if pd.notna(mat_meta.get("median_log10_scale")):
            ax.axvline(
                mat_meta["median_log10_scale"],
                color=POLITO_COLORS["grey"],
                ls=":",
                lw=1.2,
                label=f"Median log10(Vol) = {mat_meta['median_log10_scale']:.2f}",
            )
        ax.margins(x=0.10, y=0.08)

    ax.set_xlabel(r"Cumulative Scale $\log_{10}(\sum w_i)$")
    ax.set_ylabel(r"Relative Recency $R = \sum (w_i \cdot i) / (n \sum w_i)$")
    ax.set_title("WIPO / IPOS Innovation Maturity Matrix (CPC Subclasses)", fontweight="bold")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    fig.tight_layout()
    return save_matplotlib_figure(fig, out_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Step 1 Run 02: Technology mix, SRTA & Maturity Matrix.")
    parser.add_argument("--env", default="TEST", choices=["TEST", "PROD"], help="PATSTAT environment.")
    parser.add_argument("--sector-config", default=str(DEFAULT_SECTOR_CONFIG), help="Path to config/sector.yaml.")
    parser.add_argument("--pipeline-config", default=str(DEFAULT_PIPELINE_CONFIG), help="Path to config/pipeline_config.yaml.")
    parser.add_argument("--cpc-zip", default=None, help="Optional path to CPCTitleListYYYYMM.zip.")
    parser.add_argument("--master-csv", default=None, help="Optional explicit path to frozen step0_master_families.csv.")
    parser.add_argument("--from-cache", action="store_true", help="Recompute from cached raw fractional CSVs.")
    args = parser.parse_args()

    env = args.env.upper()
    sec_cfg = load_sector_config(args.sector_config)
    pipe_cfg = load_pipeline_config(args.pipeline_config)
    s1 = pipe_cfg["step1"]
    cpc_zip = args.cpc_zip or pipe_cfg["project"].get("cpc_zip_default")

    year_min = int(s1["year_min"])
    year_max = int(s1["year_max"])
    last_complete = int(s1["last_complete_year"])
    top_n = int(s1.get("top_n_categories", 8))
    strict_pi = bool(sec_cfg.get("strict_pi", True))

    out_dir = ensure_step_run_dir(STEP1_DIR, "run_02_tech_mix_maturity", env=env)
    raw_cpc_path = out_dir / "raw_cpc4_fractional.csv"
    raw_wipo_path = out_dir / "raw_wipo_fractional.csv"
    raw_lookup_path = out_dir / "raw_wipo_lookup.csv"
    raw_fam_cpc_path = out_dir / "raw_family_cpc_full.csv"

    if args.from_cache and raw_cpc_path.exists() and raw_wipo_path.exists():
        cpc_raw = pd.read_csv(raw_cpc_path)
        wipo_raw = pd.read_csv(raw_wipo_path)
        lookup_df = pd.read_csv(raw_lookup_path)
        fam_cpc_full = pd.read_csv(raw_fam_cpc_path) if raw_fam_cpc_path.exists() else pd.DataFrame()
    else:
        print(f"[Step 1 Run 02] Connecting to PATSTAT ({env}) ...")
        patstat, db = connect_patstat(env=env)
        cohort_df, _ = resolve_sector_cohort(patstat, db, sec_cfg, env=env, master_csv=args.master_csv)
        fam_ids = cohort_df["docdb_family_id"].astype(int).tolist()

        scopes = build_patstat_scopes(db, fam_ids, year_min=year_min, year_max=year_max, strict_pi=strict_pi)
        cpc_raw, wipo_raw, lookup_df = fetch_cpc_and_wipo_fractional(patstat, db, scopes, strict_pi=strict_pi)

        models = patstat_models()
        TLS201, TLS224 = models["TLS201_APPLN"], models["TLS224_APPLN_CPC"]

        def _q_full_cpc(chunk: list[int]):
            return (
                db.query(TLS201.docdb_family_id, TLS224.cpc_class_symbol)
                .join(TLS224, TLS201.appln_id == TLS224.appln_id)
                .filter(TLS201.appln_id < 900_000_000, TLS201.docdb_family_id.in_(chunk))
                .distinct()
            )

        fam_cpc_full = query_in_chunks(patstat, fam_ids, _q_full_cpc, chunk_size=2500)

        cpc_raw.to_csv(raw_cpc_path, index=False)
        wipo_raw.to_csv(raw_wipo_path, index=False)
        lookup_df.to_csv(raw_lookup_path, index=False)
        fam_cpc_full.to_csv(raw_fam_cpc_path, index=False)

    # 1. CPC4 Fractional Shares + Official Definitions + SRTA
    sec_cpc_fam = cpc_raw[(cpc_raw["scope"] == "Humanoid robotics") & (cpc_raw["level"] == "family")]
    all_cpc_fam = cpc_raw[(cpc_raw["scope"] == "all patents") & (cpc_raw["level"] == "family")]
    cpc_srta = compute_rta_srta(sec_cpc_fam, all_cpc_fam, cat_col="cpc4", last_complete_year=last_complete)
    titles_map = lookup_cpc4_official_titles(cpc_srta["cpc4"].tolist(), cpc_zip_path=cpc_zip)
    cpc_srta["official_definition"] = cpc_srta["cpc4"].map(titles_map)

    # Add application-level share side-by-side (`T02 [cell 32]`)
    sec_cpc_app = cpc_raw[
        (cpc_raw["scope"] == "Humanoid robotics") & (cpc_raw["level"] == "application") & (cpc_raw["year"] <= last_complete)
    ]
    app_tot = max(float(sec_cpc_app["n_frac"].sum()), 1e-9)
    app_share = (sec_cpc_app.groupby("cpc4")["n_frac"].sum() / app_tot * 100.0).round(3)
    cpc_srta["appln_share_pct"] = cpc_srta["cpc4"].map(app_share).fillna(0.0)

    # 2. WIPO 35 Fields & 5 Macro Sectors (`T02 [cell 35-38]`)
    wipo_joined = wipo_raw.merge(lookup_df, on="techn_field_nr", how="left")
    sec_wipo_fam = wipo_joined[(wipo_joined["scope"] == "Humanoid robotics") & (wipo_joined["level"] == "family")]
    all_wipo_fam = wipo_joined[(wipo_joined["scope"] == "all patents") & (wipo_joined["level"] == "family")]

    wipo35_srta = compute_rta_srta(
        sec_wipo_fam, all_wipo_fam, cat_col="techn_field_nr", last_complete_year=last_complete
    ).merge(lookup_df, on="techn_field_nr", how="left")

    wipo5_rows: list[dict[str, Any]] = []
    for level in ("family", "application"):
        sub = wipo_joined[
            (wipo_joined["scope"] == "Humanoid robotics") & (wipo_joined["level"] == level) & (wipo_joined["year"] <= last_complete)
        ]
        tot = max(float(sub["n_frac"].sum()), 1e-9)
        for sec_name, grp in sub.groupby("techn_sector"):
            w_sum = float(grp["n_frac"].sum())
            wipo5_rows.append(
                {
                    "level": level,
                    "techn_sector": sec_name,
                    "n_frac": round(w_sum, 2),
                    "share_pct": round(100.0 * w_sum / tot, 2),
                }
            )
    wipo5_df = pd.DataFrame(wipo5_rows).sort_values(["level", "share_pct"], ascending=[True, False])

    # 3. WIPO/IPOS Innovation Maturity Matrix on CPC4
    min_w = 1.0 if env == "TEST" else 5.0
    mat_df, mat_meta = compute_maturity_matrix(
        sec_cpc_fam,
        cat_col="cpc4",
        year_min=year_min,
        last_complete_year=last_complete,
        min_cumulative_weight=min_w,
    )
    if not mat_df.empty:
        mat_df["official_definition"] = mat_df["cpc4"].map(titles_map)

    # 4. Electrolux 5 Pillars Tagging
    pillars_df = tag_electrolux_pillars(fam_cpc_full, s1.get("electrolux_pillars", {}))

    cpc_out = out_dir / "cpc4_fractional_shares_and_srta.csv"
    wipo5_out = out_dir / "wipo_5_sectors_shares.csv"
    wipo35_out = out_dir / "wipo_35_fields_shares_and_srta.csv"
    mat_out = out_dir / "cpc4_innovation_maturity_matrix.csv"
    pil_out = out_dir / "electrolux_5_pillars_coverage.csv"

    cpc_srta.to_csv(cpc_out, index=False)
    wipo5_df.to_csv(wipo5_out, index=False)
    wipo35_srta.to_csv(wipo35_out, index=False)
    mat_df.to_csv(mat_out, index=False)
    pillars_df.to_csv(pil_out, index=False)

    fig3_rel = plot_cpc_and_wipo_mix(cpc_srta, wipo5_df, top_n=top_n, out_path=out_dir / "fig_03_cpc4_and_wipo_sectors.png")
    fig4_rel = plot_maturity_matrix(mat_df, mat_meta, out_path=out_dir / "fig_04_innovation_maturity_matrix.png")

    hot_classes = mat_df.loc[mat_df["quadrant"] == "1. Current Hot Topics", "cpc4"].tolist() if not mat_df.empty else []
    emerging_classes = mat_df.loc[mat_df["quadrant"] == "2. Emerging Interest", "cpc4"].tolist() if not mat_df.empty else []

    write_step_feedback_packet(
        STEP1_DIR,
        out_dir,
        run_id=f"STEP1-RUN02-{env}",
        script="step1_macro_landscape/scripts/run_02_technology_mix_and_maturity.py",
        env=env,
        parameters={
            "year_min": year_min,
            "last_complete_year": last_complete,
            "min_maturity_weight": min_w,
            "cpc_zip": str(cpc_zip or ""),
        },
        metrics={
            "distinct_cpc4_subclasses": len(cpc_srta),
            "top_cpc4": str(cpc_srta["cpc4"].iloc[0]) if not cpc_srta.empty else "",
            "top_cpc4_share_pct": float(cpc_srta["sector_share_pct"].iloc[0]) if not cpc_srta.empty else 0.0,
            "sector_relative_recency_R": mat_meta.get("sector_R"),
            "hot_cpc4_subclasses": ", ".join(hot_classes) or "none",
            "emerging_cpc4_subclasses": ", ".join(emerging_classes) or "none",
        },
        artifacts=[
            str(cpc_out.relative_to(PROJECT_ROOT)),
            str(wipo5_out.relative_to(PROJECT_ROOT)),
            str(wipo35_out.relative_to(PROJECT_ROOT)),
            str(mat_out.relative_to(PROJECT_ROOT)),
            str(pil_out.relative_to(PROJECT_ROOT)),
            fig3_rel,
            fig4_rel,
        ],
        tables=[
            ("Top 12 CPC Subclasses: Fractional Share & SRTA", cpc_srta.head(12), 12),
            ("WIPO 5 Macro Sectors (`TLS230` Rescaled)", wipo5_df, 10),
            ("Top 10 WIPO 35 Fields & SRTA", wipo35_srta[["techn_field_nr", "techn_sector", "techn_field", "sector_share_pct", "SRTA"]].head(10), 10),
            ("Innovation Maturity Matrix (CPC Subclasses)", mat_df, 15),
            ("Electrolux 5 Mechatronic Pillars Coverage (`H1` vs `H2`)", pillars_df, 10),
        ],
        decision_questions=[
            "Inspect `cpc4_innovation_maturity_matrix.csv` to verify which subclasses sit in Hot vs. Emerging Interest quadrants.",
            "Confirm official CPC definitions populated cleanly from `CPCTitleList`.",
            "Review Electrolux H1 vs. H2 pillar weights before proceeding to Step 1 Run 03 (`make step1-run03 ENV=PROD`).",
        ],
        report_filename=f"run_02_{env.lower()}_report.md",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
