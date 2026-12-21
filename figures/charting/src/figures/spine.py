"""Motivation and surrogate family by use-case group (Figure 3)."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from figures.utils import (
    MOTIVATION_GROUPS,
    USE_CASE_ORDER,
    SURR_FAMILY_ORDER,
    GROUP_COLOURS,
    normalise_all_use_cases,
    normalise_all_surr_families,
    papers_per_use_case,
)
from figures.motivation_heatmap import build_motivation_counts


def _build_family_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Papers per use-case group and surrogate family."""
    df = df.copy()
    df["_use_cases"] = df["use_case"].apply(normalise_all_use_cases)
    df["_surr_families"] = df["surr_model_family"].apply(normalise_all_surr_families)

    counts = pd.DataFrame(0, index=USE_CASE_ORDER, columns=SURR_FAMILY_ORDER)
    for _, row in df.iterrows():
        families = {f for f in row["_surr_families"] if f in counts.columns}
        for uc in row["_use_cases"]:
            if uc in counts.index:
                for f in families:
                    counts.loc[uc, f] += 1

    families = [f for f in SURR_FAMILY_ORDER if counts[f].sum() > 0]
    return counts[families]


def _annotate(ax, counts: pd.DataFrame, props: pd.DataFrame) -> None:
    """Write the raw counts on the cells."""
    for i in range(counts.shape[0]):
        for j in range(counts.shape[1]):
            raw = counts.iat[i, j]
            if raw > 0:
                ax.text(
                    j,
                    i,
                    f"{int(raw)}",
                    ha="center",
                    va="center",
                    fontsize=9,
                    color="white" if props.iat[i, j] > 0.55 else "black",
                    fontweight="bold",
                )


def _print_motivation_summary(df: pd.DataFrame) -> None:
    cost_cols = [col for col, _ in MOTIVATION_GROUPS["Cost / speed"]]
    noncost_cols = [col for col, _ in MOTIVATION_GROUPS["Non-cost"]]

    df = df.copy()
    df["_use_cases"] = df["use_case"].apply(normalise_all_use_cases)
    df["_any_cost"] = df[cost_cols].fillna(False).any(axis=1)
    df["_any_noncost"] = df[noncost_cols].fillna(False).any(axis=1)
    df["_only_cost"] = df["_any_cost"] & ~df["_any_noncost"]
    df["_only_noncost"] = df["_any_noncost"] & ~df["_any_cost"]

    def _row(label, sub):
        return (
            f"  {label:<22} {len(sub):>5}  {int(sub['_any_cost'].sum()):>8}"
            f"  {int(sub['_any_noncost'].sum()):>12}"
            f"  {int(sub['_only_cost'].sum()):>10}"
            f"  {int(sub['_only_noncost'].sum()):>14}"
        )

    print("\nMotivation summary by use-case group:")
    print(f"  {'Use case':<22} {'n':>5}  {'any cost':>8}  {'any non-cost':>12}  {'cost only':>10}  {'non-cost only':>14}")
    for uc in USE_CASE_ORDER:
        if uc == "Other":
            continue
        mask = df["_use_cases"].apply(lambda ucs: uc in ucs)
        print(_row(uc, df[mask]))
    print(_row("Total (all papers)", df))


def plot_usecase_spine(
    df: pd.DataFrame,
    outfile: str,
    dpi: int = 300,
) -> None:
    _print_motivation_summary(df)
    motiv_counts, motiv_cols = build_motivation_counts(df)
    motiv_labels = [label for _, label, _ in motiv_cols]

    fam_counts = _build_family_counts(df)
    families = list(fam_counts.columns)

    rows = [
        uc
        for uc in USE_CASE_ORDER
        if motiv_counts.loc[uc].sum() > 0 or fam_counts.loc[uc].sum() > 0
    ]
    motiv_counts = motiv_counts.loc[rows]
    fam_counts = fam_counts.loc[rows]

    paper_counts = papers_per_use_case(df).loc[rows]
    denom = paper_counts.replace(0, np.nan)
    motiv_props = motiv_counts.div(denom, axis=0).fillna(0)
    fam_props = fam_counts.div(denom, axis=0).fillna(0)

    n_rows = len(rows)
    cmap = plt.cm.Blues

    fig = plt.figure(figsize=(13, 0.6 * n_rows + 1.0))
    gs = fig.add_gridspec(
        1,
        4,
        width_ratios=[len(motiv_labels), 3.4, len(families), 0.35],
        wspace=0.08,
    )
    ax_l = fig.add_subplot(gs[0, 0])
    ax_m = fig.add_subplot(gs[0, 1])
    ax_r = fig.add_subplot(gs[0, 2])
    cax = fig.add_subplot(gs[0, 3])

    ax_l.imshow(motiv_props.values, aspect="auto", cmap=cmap, vmin=0, vmax=1)
    ax_l.set_xticks(range(len(motiv_labels)))
    ax_l.set_xticklabels(motiv_labels, rotation=40, ha="right", fontsize=8)
    ax_l.set_yticks(range(n_rows))
    ax_l.set_yticklabels([])
    ax_l.yaxis.set_ticks_position("right")
    ax_l.tick_params(axis="y", length=5, direction="out")
    _annotate(ax_l, motiv_counts, motiv_props)

    start = 0
    for group, items in MOTIVATION_GROUPS.items():
        present_cols = [
            j for j, (_, _, g) in enumerate(motiv_cols) if g == group
        ]
        if not present_cols:
            continue
        lo, hi = min(present_cols), max(present_cols)
        ax_l.plot([lo - 0.4, hi + 0.4], [-0.62, -0.62], color="black", linewidth=3, clip_on=False)
        ax_l.text(
            (lo + hi) / 2, -0.72, group, ha="center", va="bottom",
            fontsize=9, fontweight="bold", color="black", clip_on=False,
        )
        if start != 0:
            ax_l.axvline(start - 0.5, color="#888888", linewidth=0.8)
        start = hi + 1
    ylim = (n_rows - 0.5, -0.5)
    ax_l.set_ylim(ylim)
    ax_l.set_title("Why (author motivation)", fontsize=11, fontweight="bold", loc="right", pad=34)

    ax_m.set_xlim(0, 1)
    ax_m.set_ylim(ylim)
    ax_m.axis("off")
    for i, uc in enumerate(rows):
        ax_m.text(
            0.5, i, f"{uc}\n(n={int(paper_counts[uc])})", ha="center", va="center",
            fontsize=10, fontweight="bold", color=GROUP_COLOURS.get(uc, "black"),
        )
    ax_m.set_title("Use case", fontsize=11, fontweight="bold", pad=34)

    im_r = ax_r.imshow(fam_props.values, aspect="auto", cmap=cmap, vmin=0, vmax=1)
    ax_r.set_xticks(range(len(families)))
    ax_r.set_xticklabels(families, rotation=40, ha="right", fontsize=8)
    ax_r.set_yticks(range(n_rows))
    ax_r.set_yticklabels([])
    ax_r.yaxis.set_ticks_position("left")
    ax_r.tick_params(axis="y", length=5, direction="out")
    _annotate(ax_r, fam_counts, fam_props)
    ax_r.set_ylim(ylim)
    ax_r.set_title("How (surrogate family)", fontsize=11, fontweight="bold", loc="left", pad=34)

    cbar = fig.colorbar(im_r, cax=cax)
    cbar.set_label("Share of papers in use case", fontsize=9, rotation=270, labelpad=15)
    cbar.ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{int(v * 100)}%"))

    fig.savefig(outfile, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"Figure 3 saved to {outfile}")
