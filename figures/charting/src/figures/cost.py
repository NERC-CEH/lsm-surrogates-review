"""Reporting coverage of each term of the cost framework (Figure 5).

Studies tagged ``costeq-na`` are excluded from the denominator.
"""

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import Patch

from figures.utils import COLOUR_PALETTE

# (determinable column, partial column or None, math symbol, plain gloss, group)
COST_TERMS = [
    ("costeq-nt", "costeq-nt_partial", r"$N_T$", "training-ensemble size", "count"),
    ("costeq-ne", "costeq-ne_partial", r"$N_E$", "surrogate evaluations", "count"),
    ("costeq-cm", None, r"$C_M$", "full-model evaluation cost", "cost"),
    ("costeq-cs", None, r"$C_S$", "surrogate evaluation cost", "cost"),
    (
        "costeq-ctrain",
        None,
        r"$C_{\mathrm{train}}$",
        "surrogate training cost",
        "training",
    ),
]

COUNT_COLOUR = COLOUR_PALETTE[0]
COST_COLOUR = COLOUR_PALETTE[1]
TRAIN_COLOUR = COLOUR_PALETTE[2]


def _true(series: pd.Series) -> int:
    return int((series == True).fillna(False).sum())  # noqa: E712


def _coverage(df: pd.DataFrame):
    """Return (n_applicable, n_excluded, [per-term dicts])."""
    na = (df["costeq-na"] == True).fillna(False)  # noqa: E712
    app = df[~na]
    n = len(app)
    terms = []
    for key, part, sym, gloss, group in COST_TERMS:
        det = _true(app[key])
        partial = _true(app[part]) if part else 0
        terms.append(
            {
                "sym": sym,
                "gloss": gloss,
                "group": group,
                "det": det,
                "partial": partial,
                "nr": n - det - partial,
                "coverage": (det + partial) / n if n else 0.0,
            }
        )

    all_mask = pd.Series(True, index=app.index)
    for key, part, _, _, _ in COST_TERMS:
        covered = (app[key] == True).fillna(False)  # noqa: E712
        if part:
            covered = covered | (app[part] == True).fillna(False)  # noqa: E712
        all_mask = all_mask & covered
    all_det = int(all_mask.sum())
    terms.append(
        {
            "sym": r"$\{N_T, N_E, C_M, C_S, C_{\mathrm{train}}\}$",
            "gloss": "all five given",
            "group": "all",
            "det": all_det,
            "partial": 0,
            "nr": n - all_det,
            "coverage": all_det / n if n else 0.0,
        }
    )

    print(
        f"Cost coverage: {len(df)} total studies, "
        f"{len(df) - n} excluded (costeq-na), {n} applicable"
    )
    return n, len(df) - n, terms


def plot_cost_coverage(df: pd.DataFrame, outfile: str, dpi: int = 300) -> None:
    n, n_excl, terms = _coverage(df)

    fig, ax = plt.subplots(figsize=(8, 5.0))

    n_framework = len(terms) - 1
    y_pos = list(range(n_framework))[::-1] + [-1.2]
    labels = []
    for y, t in zip(y_pos, terms):
        if t["group"] == "count":
            colour = COUNT_COLOUR
        elif t["group"] == "cost":
            colour = COST_COLOUR
        elif t["group"] == "all":
            colour = COLOUR_PALETTE[3]
        else:
            colour = TRAIN_COLOUR
        det_frac = t["det"] / n
        part_frac = t["partial"] / n
        ax.barh(
            y,
            det_frac,
            height=0.62,
            color=colour,
            edgecolor="#333333",
            linewidth=0.5,
            zorder=3,
        )
        if part_frac > 0:
            ax.barh(
                y,
                part_frac,
                left=det_frac,
                height=0.62,
                color=colour,
                alpha=0.4,
                hatch="///",
                edgecolor="#333333",
                linewidth=0.5,
                zorder=3,
            )
        ax.text(
            det_frac + part_frac + 0.012,
            y,
            f"{t['coverage'] * 100:.0f}%",
            va="center",
            ha="left",
            fontsize=9,
            fontweight="bold",
        )
        labels.append(f"{t['sym']}\n{t['gloss']}")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlim(0, 1.05)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.set_xlabel("Proportion of applicable studies reporting the term", fontsize=10)
    ax.set_title(
        "Cost-framework reporting coverage across the corpus",
        fontsize=11,
        fontweight="bold",
        loc="left",
    )
    ax.spines[["top", "right"]].set_visible(False)
    ax.axvline(1.0, color="#CCCCCC", linewidth=0.8, linestyle="--")

    legend_handles = [
        Patch(facecolor="#777777", edgecolor="#333333", label="Determinable"),
        Patch(
            facecolor="#777777",
            edgecolor="#333333",
            alpha=0.4,
            hatch="///",
            label="Partial / ambiguous",
        ),
    ]
    ax.legend(handles=legend_handles, loc="lower right", fontsize=8, framealpha=0.9)

    plt.tight_layout()
    plt.savefig(outfile, dpi=dpi, bbox_inches="tight")
    plt.close()
    print(f"Cost-coverage figure saved to {outfile}")
