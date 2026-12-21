import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import colormaps

from figures.utils import (
    MOTIVATION_GROUPS,
    USE_CASE_ORDER,
    USE_CASE_SUBTAGS,
    SUBTAG_ORDER,
    SUBTAG_TO_GROUP,
    GROUP_COLOURS,
    normalise_all_use_cases,
    normalise_all_subtags,
)

MOTIV_GROUP_COLOURS = {
    "Cost / speed": colormaps["Blues"](0.65),
    "Non-cost": colormaps["Oranges"](0.65),
}


def build_motivation_counts(df: pd.DataFrame):
    """Papers per use-case group and motivation.

    Also returns the ``(column, label, group)`` of each motivation.
    """
    df = df.copy()
    df["_use_cases"] = df["use_case"].apply(normalise_all_use_cases)

    motiv_cols = [
        (col, label, group)
        for group, items in MOTIVATION_GROUPS.items()
        for col, label in items
    ]

    counts = pd.DataFrame(0, index=USE_CASE_ORDER, columns=range(len(motiv_cols)))
    for _, row in df.iterrows():
        use_cases = row["_use_cases"]
        for j, (col, _, _) in enumerate(motiv_cols):
            if row.get(col) is True:
                for uc in use_cases:
                    if uc in counts.index:
                        counts.loc[uc, j] += 1

    return counts, motiv_cols


def build_motivation_subtag_counts(df: pd.DataFrame):
    """Papers per motivation and use-case sub-tag.

    Also returns the ``(column, label, group)`` of each motivation and the
    number of papers per sub-tag.
    """
    df = df.copy()
    df["_subtags"] = df["use_case"].apply(normalise_all_subtags)

    motiv_cols = [
        (col, label, group)
        for group, items in MOTIVATION_GROUPS.items()
        for col, label in items
    ]

    counts = pd.DataFrame(0, index=range(len(motiv_cols)), columns=SUBTAG_ORDER)
    subtag_papers = pd.Series(0, index=SUBTAG_ORDER, dtype=int)
    for _, row in df.iterrows():
        subtags = [st for st in row["_subtags"] if st in counts.columns]
        for st in subtags:
            subtag_papers[st] += 1
        for j, (col, _, _) in enumerate(motiv_cols):
            if row.get(col) is True:
                for st in subtags:
                    counts.loc[j, st] += 1

    return counts, motiv_cols, subtag_papers


def plot_motivation_usecase_heatmap(
    df: pd.DataFrame,
    outfile: str,
    dpi: int = 300,
) -> None:
    """Motivation by use-case sub-tag, as a share of papers per sub-tag (Figure 13)."""
    counts, motiv_cols, subtag_papers = build_motivation_subtag_counts(df)
    row_labels = [label for _, label, _ in motiv_cols]

    present = [st for st in SUBTAG_ORDER if subtag_papers[st] > 0]
    counts = counts[present]

    denom = subtag_papers[present].replace(0, np.nan)
    proportions = counts.div(denom, axis=1).fillna(0)

    fig, ax = plt.subplots(figsize=(10, 5.2))

    cmap = plt.cm.Blues
    im = ax.imshow(proportions.values, aspect="auto", cmap=cmap, vmin=0, vmax=1)

    ax.set_xticks(range(len(present)))
    ax.set_xticklabels(
        [f"{st} (n={subtag_papers[st]})" for st in present],
        rotation=40,
        ha="right",
        fontsize=8,
    )
    ax.set_yticks(range(len(row_labels)))
    ax.set_yticklabels(row_labels, fontsize=9)

    for i in range(len(row_labels)):
        for j in range(len(present)):
            raw = counts.iat[i, j]
            pct = proportions.iat[i, j]
            if raw > 0:
                ax.text(
                    j,
                    i,
                    f"{int(raw)}",
                    ha="center",
                    va="center",
                    fontsize=9,
                    color="white" if pct > 0.55 else "black",
                    fontweight="bold",
                )

    boundaries = []
    start = 0
    for group, tags in USE_CASE_SUBTAGS.items():
        cols = [j for j, st in enumerate(present) if SUBTAG_TO_GROUP[st] == group]
        if not cols:
            continue
        lo, hi = min(cols), max(cols)
        ax.plot(
            [lo - 0.4, hi + 0.4],
            [-0.7, -0.7],
            color=GROUP_COLOURS[group],
            linewidth=3,
            clip_on=False,
        )
        ax.text(
            (lo + hi) / 2,
            -1.15,
            group,
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color=GROUP_COLOURS[group],
            clip_on=False,
        )
        if start != 0:
            boundaries.append(start - 0.5)
        start = hi + 1
    for b in boundaries:
        ax.axvline(b, color="#888888", linewidth=0.8)

    ytrans = ax.get_yaxis_transform()
    row_boundaries = []
    start = 0
    for group, items in MOTIVATION_GROUPS.items():
        colour = MOTIV_GROUP_COLOURS[group]
        lo, hi = start, start + len(items) - 1
        ax.plot(
            [1.02, 1.02],
            [lo - 0.4, hi + 0.4],
            color=colour,
            linewidth=3,
            transform=ytrans,
            clip_on=False,
        )
        ax.text(
            1.05,
            (lo + hi) / 2,
            group,
            ha="left",
            va="center",
            rotation=270,
            fontsize=9,
            fontweight="bold",
            color=colour,
            transform=ytrans,
            clip_on=False,
        )
        if start != 0:
            row_boundaries.append(start - 0.5)
        start = hi + 1
    for b in row_boundaries:
        ax.axhline(b, color="#888888", linewidth=0.8)

    ax.set_ylim(len(row_labels) - 0.5, -0.5)

    ax.set_xlabel("Use case", fontsize=10)
    ax.set_ylabel("Author motivation", fontsize=10)
    ax.set_title(
        "Author motivation by use case",
        fontsize=11,
        fontweight="bold",
        loc="left",
        pad=38,
    )

    cbar = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.10)
    cbar.set_label("Share of papers in use case", fontsize=9, rotation=270, labelpad=15)
    cbar.ax.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda v, _: f"{int(v * 100)}%")
    )

    plt.tight_layout()
    plt.savefig(outfile, dpi=dpi, bbox_inches="tight")
    plt.close()
    print(f"Figure 13 saved to {outfile}")
