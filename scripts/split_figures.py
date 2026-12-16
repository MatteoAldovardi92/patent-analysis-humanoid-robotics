#!/usr/bin/env python3
"""Losslessly split multi-panel Step 1–5 production PNGs into standalone single-panel figures.

Automatically detects white vertical gutters between subplots (1x2 and 1x3 layouts),
strips shared centered suptitles on multi-panel figures while preserving each panel's
native axis title, trims excess margins with uniform white padding, and copies
already single-panel figures alongside them for reports and slide decks.

Zero EPO TIP dependencies — operates purely on local high-resolution PNG artifacts.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import shutil
from typing import Sequence

import numpy as np
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = PROJECT_ROOT.parent / "patent-analysis-humanoid-robotics-slides" / "assets" / "figures_split"


@dataclass(frozen=True)
class FigureSpec:
    rel_path: str
    out_names: tuple[str, ...]
    has_suptitle: bool = False
    split_bounds: tuple[float, float] = (0.30, 0.70)


# Complete Step 1 -> Step 5 production figure manifest (`len(out_names)` = 1, 2, or 3 panels)
FIGURE_SPECS: tuple[FigureSpec, ...] = (
    # Step 1: Macro Landscape & EPAB NLP
    FigureSpec(
        "step1_macro_landscape/outputs/run_01_temporal_baseline/prod/fig_01_volume_and_pct_dual.png",
        ("s1_fig_01a_annual_families", "s1_fig_01b_annual_applications"),
        has_suptitle=True,
    ),
    FigureSpec(
        "step1_macro_landscape/outputs/run_01_temporal_baseline/prod/fig_02_cumulative_growth_vs_patstat.png",
        ("s1_fig_02a_cumulative_growth_families", "s1_fig_02b_cumulative_growth_applications"),
        has_suptitle=True,
    ),
    FigureSpec(
        "step1_macro_landscape/outputs/run_02_tech_mix_maturity/prod/fig_03_cpc4_and_wipo_sectors.png",
        ("s1_fig_03a_top_cpc4_fractional", "s1_fig_03b_wipo_sectors_fractional"),
        has_suptitle=True,
    ),
    FigureSpec(
        "step1_macro_landscape/outputs/run_02_tech_mix_maturity/prod/fig_04_innovation_maturity_matrix.png",
        ("s1_fig_04_innovation_maturity_matrix",),
    ),
    FigureSpec(
        "step1_macro_landscape/outputs/run_03_geography/prod/fig_05_ip5_offices_and_origins.png",
        ("s1_fig_05a_ip5_protection_markets", "s1_fig_05b_rd_inventive_origins"),
        has_suptitle=True,
    ),
    FigureSpec(
        "step1_macro_landscape/outputs/run_04_epab_bertopic/prod/fig_06_bertopic_share_evolution.png",
        ("s1_fig_06_bertopic_share_evolution",),
    ),
    FigureSpec(
        "step1_macro_landscape/outputs/run_05_visual_atlas/prod/fig_07_world_choropleth_markets_vs_origin.png",
        ("s1_fig_07a_world_map_protection_markets", "s1_fig_07b_world_map_rd_origin"),
        has_suptitle=True,
    ),
    FigureSpec(
        "step1_macro_landscape/outputs/run_05_visual_atlas/prod/fig_08_temporal_stacked_cpc4_and_geo.png",
        (
            "s1_fig_08a_stacked_cpc4_shares",
            "s1_fig_08b_stacked_ip5_shares",
            "s1_fig_08c_stacked_origin_shares",
        ),
        has_suptitle=True,
    ),
    FigureSpec(
        "step1_macro_landscape/outputs/run_05_visual_atlas/prod/fig_09_umap_semantic_density_heatmap.png",
        ("s1_fig_09a_umap_kde_density", "s1_fig_09b_umap_semantic_clusters"),
        has_suptitle=True,
    ),
    # Step 2: Competitive Landscape, Citations & Spillovers
    FigureSpec(
        "step2_competitive_landscape/outputs/run_02_concentration_entry/prod/fig_01_lorenz_and_rolling_hh.png",
        ("s2_fig_01a_lorenz_concentration", "s2_fig_01b_rolling_cr4_hh"),
    ),
    FigureSpec(
        "step2_competitive_landscape/outputs/run_02_concentration_entry/prod/fig_02_entry_exit_and_subfields.png",
        ("s2_fig_02a_entry_exit_dynamics", "s2_fig_02b_fastest_growing_cpc_subfields"),
    ),
    FigureSpec(
        "step2_competitive_landscape/outputs/run_03_citations_npl/prod/fig_03_inter_firm_citation_balance.png",
        ("s2_fig_03_inter_firm_citation_balance",),
    ),
    FigureSpec(
        "step2_competitive_landscape/outputs/run_04_spatial_spillovers/prod/fig_04_jth_localisation_and_decay.png",
        ("s2_fig_04a_jth_same_region_localisation", "s2_fig_04b_jth_distance_decay"),
        split_bounds=(0.58, 0.74),
    ),
    # Step 3: Present Valuation
    FigureSpec(
        "step3_present_valuation/outputs/run_01_calibration/prod/fig_01_ep_grant_lag_and_window.png",
        ("s3_fig_01_ep_grant_lag_and_window",),
    ),
    FigureSpec(
        "step3_present_valuation/outputs/run_02_present_score/prod/fig_02_present_score_mean_vs_rrf.png",
        ("s3_fig_02a_present_score_mean_vs_rrf", "s3_fig_02b_present_score_sensitivity"),
        split_bounds=(0.58, 0.74),
    ),
    FigureSpec(
        "step3_present_valuation/outputs/run_03_mature_profiles/prod/fig_03_polito_subscores_and_claim1_breadth.png",
        ("s3_fig_03a_polito_leonardo_subscores", "s3_fig_03b_claim1_breadth_distribution"),
    ),
    # Step 4: Ex-Ante Future Scoring & Magic Quadrant
    FigureSpec(
        "step4_future_scoring/outputs/run_01_ex_ante_features/prod/fig_01_ex_ante_novelty_and_subfield_surge.png",
        ("s4_fig_01a_ex_ante_novelty_trend", "s4_fig_01b_hot_cpc4_subfield_surge"),
    ),
    FigureSpec(
        "step4_future_scoring/outputs/run_02_econometric_future/prod/fig_02_econometric_effects_and_rule_scorecard.png",
        ("s4_fig_02a_econometric_ols_logit_effects", "s4_fig_02b_family_a_future_scorecard"),
    ),
    FigureSpec(
        "step4_future_scoring/outputs/run_03_predictive_ml/prod/fig_03_predictive_ml_lift_and_explainability.png",
        ("s4_fig_03a_ml_temporal_pr_auc_benchmark", "s4_fig_03b_ml_permutation_explainability"),
    ),
    FigureSpec(
        "step4_future_scoring/outputs/run_04_magic_quadrant/prod/fig_04_magic_quadrant_2d.png",
        ("s4_fig_04_magic_quadrant_2d",),
    ),
    FigureSpec(
        "step4_future_scoring/outputs/run_04_magic_quadrant/prod/fig_05_subdimension_profile_heatmap.png",
        ("s4_fig_05_subdimension_profile_heatmap",),
    ),
    # Step 5: Strategic Synthesis & e3value
    FigureSpec(
        "step5_strategic_synthesis/outputs/run_02_targets_e3value/prod/fig_01_e3value_surplus_comparison.png",
        ("s5_fig_01_e3value_surplus_comparison",),
    ),
)


def _find_ink_mask(arr: np.ndarray, white_threshold: int = 248) -> np.ndarray:
    """Return 2D boolean mask of non-white pixels."""
    return (arr < white_threshold).any(axis=2)


def _strip_suptitle_y(ink: np.ndarray) -> int:
    """Detect the bottom of a centered top suptitle band separated by a horizontal white gap."""
    h = ink.shape[0]
    row_has_ink = ink.any(axis=1)
    top_limit = int(h * 0.14)

    # Locate first ink row
    y = 0
    while y < top_limit and not row_has_ink[y]:
        y += 1
    if y >= top_limit:
        return 0

    # Walk through the suptitle text band
    band_start = y
    while y < top_limit and row_has_ink[y]:
        y += 1
    band_end = y

    # Verify a clear white gap (>= 6 px) follows the suptitle band before subplot titles/frames
    gap = 0
    while y + gap < int(h * 0.22) and not row_has_ink[y + gap]:
        gap += 1
    if gap >= 6 and (band_end - band_start) <= int(h * 0.10):
        return band_end + gap // 2
    return 0


def _widest_white_gutter_center(col_has_ink: np.ndarray, lo_frac: float, hi_frac: float) -> int:
    """Find the midpoint of the widest pure-white column run within [lo_frac, hi_frac] of image width."""
    w = len(col_has_ink)
    lo = max(0, int(w * lo_frac))
    hi = min(w, int(w * hi_frac))
    best_len = -1
    best_mid = (lo + hi) // 2

    cur_start: int | None = None
    for x in range(lo, hi):
        if not col_has_ink[x]:
            if cur_start is None:
                cur_start = x
        else:
            if cur_start is not None:
                run_len = x - cur_start
                if run_len > best_len:
                    best_len = run_len
                    best_mid = cur_start + run_len // 2
                cur_start = None
    if cur_start is not None:
        run_len = hi - cur_start
        if run_len > best_len:
            best_len = run_len
            best_mid = cur_start + run_len // 2
    return best_mid


def _trim_and_pad(panel_im: Image.Image, pad_px: int = 24, white_threshold: int = 248) -> Image.Image:
    """Tightly crop whitespace around ink and add uniform white padding (lossless)."""
    rgb = panel_im.convert("RGB")
    arr = np.asarray(rgb)
    ink = _find_ink_mask(arr, white_threshold=white_threshold)
    ys, xs = np.where(ink)
    if len(ys) == 0 or len(xs) == 0:
        return rgb

    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    cropped = rgb.crop((x0, y0, x1, y1))

    out = Image.new("RGB", (cropped.width + 2 * pad_px, cropped.height + 2 * pad_px), (255, 255, 255))
    out.paste(cropped, (pad_px, pad_px))
    return out


def split_figure_file(
    src_path: Path,
    out_dir: Path,
    out_names: Sequence[str],
    *,
    has_suptitle: bool = False,
    split_bounds: tuple[float, float] = (0.30, 0.70),
    pad_px: int = 24,
) -> list[tuple[Path, tuple[int, int]]]:
    """Split a 1x1, 1x2, or 1x3 PNG figure into standalone padded PNG files."""
    n_panels = len(out_names)
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[tuple[Path, tuple[int, int]]] = []

    if n_panels == 1:
        dst = out_dir / f"{out_names[0]}.png"
        shutil.copy2(src_path, dst)
        with Image.open(dst) as im:
            written.append((dst, im.size))
        return written

    with Image.open(src_path) as im:
        dpi = im.info.get("dpi", (300, 300))
        rgb = im.convert("RGB")
        arr = np.asarray(rgb)
        ink = _find_ink_mask(arr)
        y_start = _strip_suptitle_y(ink) if has_suptitle else 0
        col_has_ink = ink[y_start:, :].any(axis=0)
        w, h = rgb.size

        if n_panels == 2:
            split_x = _widest_white_gutter_center(col_has_ink, split_bounds[0], split_bounds[1])
            x_ranges = [(0, split_x), (split_x, w)]
        elif n_panels == 3:
            s1 = _widest_white_gutter_center(col_has_ink, 0.22, 0.45)
            s2 = _widest_white_gutter_center(col_has_ink, 0.55, 0.78)
            x_ranges = [(0, s1), (s1, s2), (s2, w)]
        else:
            raise ValueError(f"Unsupported panel count {n_panels} for {src_path}")

        for name, (x0, x1) in zip(out_names, x_ranges):
            panel = rgb.crop((x0, y_start, x1, h))
            clean = _trim_and_pad(panel, pad_px=pad_px)
            dst = out_dir / f"{name}.png"
            clean.save(dst, format="PNG", dpi=dpi, compress_level=6)
            written.append((dst, clean.size))
    return written


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Split multi-panel Step 1-5 PNG figures into single-panel PNGs.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"Destination directory for single-panel PNGs (default: {DEFAULT_OUT_DIR})",
    )
    parser.add_argument("--pad-px", type=int, default=24, help="Uniform white margin around each cropped panel (px).")
    args = parser.parse_args(argv)

    out_dir = args.out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest_lines = [
        "# Single-Panel Figures Manifest (Auto-Generated)",
        "",
        "| Output File | Dimensions (px) | Source Figure |",
        "| :--- | :---: | :--- |",
    ]
    total_written = 0
    missing = 0

    for spec in FIGURE_SPECS:
        src = PROJECT_ROOT / spec.rel_path
        if not src.is_file():
            print(f"[WARN] Missing source figure: {spec.rel_path}")
            missing += 1
            continue
        written = split_figure_file(
            src,
            out_dir,
            spec.out_names,
            has_suptitle=spec.has_suptitle,
            split_bounds=spec.split_bounds,
            pad_px=args.pad_px,
        )
        for dst, (pw, ph) in written:
            total_written += 1
            manifest_lines.append(f"| `{dst.name}` | `{pw}x{ph}` | `{spec.rel_path}` |")

    manifest_path = out_dir / "MANIFEST.md"
    manifest_path.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    print(f"Split complete: wrote {total_written} single-panel PNGs to {out_dir} (missing={missing})")
    return 0 if missing == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
