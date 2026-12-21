import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from figures.utils import (
    USE_CASE_SUBTAGS,
    SUBTAG_ORDER,
    SUBTAG_TO_GROUP,
    SURR_FAMILY_ORDER,
    GROUP_COLOURS,
    normalise_all_subtags,
    normalise_all_surr_families,
)


def plot_family_usecase_heatmap(
    df: pd.DataFrame,
    outfile: str,
    dpi: int = 300,
) -> None:
    df = df.copy()
    df["_subtags"] = df["use_case"].apply(normalise_all_subtags)
    df["_surr_families"] = df["surr_model_family"].apply(normalise_all_surr_families)

    counts = pd.DataFrame(0, index=SURR_FAMILY_ORDER, columns=SUBTAG_ORDER)
    subtag_papers = pd.Series(0, index=SUBTAG_ORDER, dtype=int)
    for _, row in df.iterrows():
        fams = {f for f in row["_surr_families"] if f in counts.index}
        for st in row["_subtags"]:
            if st in counts.columns:
                subtag_papers[st] += 1
                for sf in fams:
                    counts.loc[sf, st] += 1

    present = [st for st in SUBTAG_ORDER if subtag_papers[st] > 0]
    counts = counts[present]

    families = [sf for sf in SURR_FAMILY_ORDER if counts.loc[sf].sum() > 0]
    counts = counts.loc[families]

    denom = subtag_papers[present].replace(0, np.nan)
    proportions = counts.div(denom, axis=1).fillna(0)

    fig, ax = plt.subplots(figsize=(10, 5))

    cmap = plt.cm.Blues
    im = ax.imshow(proportions.values, aspect="auto", cmap=cmap, vmin=0, vmax=1)

    ax.set_xticks(range(len(present)))
    ax.set_xticklabels(
        [f"{st} (n={subtag_papers[st]})" for st in present],
        rotation=40,
        ha="right",
        fontsize=8,
    )
    ax.set_yticks(range(len(families)))
    ax.set_yticklabels(families, fontsize=9)

    for i, sf in enumerate(families):
        for j, st in enumerate(present):
            raw = counts.loc[sf, st]
            pct = proportions.loc[sf, st]
            if raw > 0:
                ax.text(
                    j,
                    i,
                    f"{raw}",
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
            -1.05,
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

    ax.set_ylim(len(families) - 0.5, -0.5)

    ax.set_xlabel("Use case", fontsize=10)
    ax.set_ylabel("Surrogate family", fontsize=10)
    ax.set_title(
        "Surrogate family by use case",
        fontsize=11,
        fontweight="bold",
        loc="left",
        pad=38,
    )

    cbar = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
    cbar.set_label("Share of papers in use case", fontsize=9, rotation=270, labelpad=15)
    cbar.ax.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda v, _: f"{int(v * 100)}%")
    )

    plt.tight_layout()
    plt.savefig(outfile, dpi=dpi, bbox_inches="tight")
    plt.close()
    print(f"Figure 12 saved to {outfile}")
