"""Stacked-bar panels of the corpus over time (Figure 2)."""

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib import colormaps
from matplotlib.axes import Axes

from figures.utils import (
    BIN_WIDTH,
    COLOUR_PALETTE,
    HATCH_PATTERNS,
    USE_CASE_ORDER,
    SURR_FAMILY_ORDER,
    DOMAIN_ORDER,
    MOTIVATION_GROUPS,
    TRADITIONS,
    normalise_all_use_cases,
    normalise_primary_surr_family,
    normalise_domain,
)

TRADITION_FALLBACK = "No clear tradition"


def _tradition_label(row) -> str:
    """The label of the paper's primary tradition."""
    for col, label in TRADITIONS:
        if row.get(col) is True:
            return label
    return TRADITION_FALLBACK


@dataclass
class PanelSpec:
    """One stacked-bar panel.

    ``extractor`` returns a list of category labels for each paper.
    """

    title: str
    categories: list[str]
    colours: list
    extractor: Callable[[pd.DataFrame], pd.Series]
    hatches: list = field(default_factory=lambda: list(HATCH_PATTERNS))
    note: str | None = None


def _coupled_list(df: pd.DataFrame) -> pd.Series:
    return df["surrogate_is_coupled"].apply(
        lambda b: ["Coupled / online"]
        if b is True
        else (["Offline"] if b is False else [])
    )


PANELS: dict[str, PanelSpec] = {
    "use_case": PanelSpec(
        title="By use case",
        categories=USE_CASE_ORDER,
        colours=list(COLOUR_PALETTE),
        extractor=lambda df: df["use_case"].apply(normalise_all_use_cases),
    ),
    "coupled": PanelSpec(
        title="By coupling",
        categories=["Offline", "Coupled / online"],
        colours=list(COLOUR_PALETTE),
        extractor=_coupled_list,
    ),
    "family": PanelSpec(
        title="By surrogate family",
        categories=SURR_FAMILY_ORDER,
        colours=list(COLOUR_PALETTE),
        extractor=lambda df: df["surr_model_family"].apply(
            lambda v: [normalise_primary_surr_family(v)]
        ),
    ),
    "tradition": PanelSpec(
        title="By surrogate tradition",
        categories=[label for _, label in TRADITIONS] + [TRADITION_FALLBACK],
        colours=list(COLOUR_PALETTE),
        extractor=lambda df: df.apply(lambda r: [_tradition_label(r)], axis=1),
    ),
    "domain": PanelSpec(
        title="By spatial scale",
        categories=DOMAIN_ORDER,
        colours=list(COLOUR_PALETTE),
        extractor=lambda df: df["lsm_domain"].apply(lambda v: [normalise_domain(v)]),
    ),
}


def _motivation_flags(df: pd.DataFrame, group: str) -> pd.DataFrame:
    cols = [col for col, _ in MOTIVATION_GROUPS[group]]
    return df[cols].fillna(False) == True


def _motivation_family(df: pd.DataFrame) -> pd.Series:
    cost = _motivation_flags(df, "Cost / speed").any(axis=1)
    non = _motivation_flags(df, "Non-cost").any(axis=1)
    family = np.select(
        [cost & non, cost, non], ["Both", "Cost / speed only", "Non-cost only"], ""
    )
    return pd.Series([[f] if f else [] for f in family], index=df.index)


def _motivation_list(df: pd.DataFrame) -> pd.Series:
    items = [item for group in MOTIVATION_GROUPS.values() for item in group]
    flags = df[[col for col, _ in items]].fillna(False) == True
    return flags.apply(lambda r: [label for col, label in items if r[col]], axis=1)


MOTIVATION_PANELS: list[tuple[PanelSpec, int]] = [
    (
        PanelSpec(
            title="By motivation family (cost vs non-cost)",
            categories=["Cost / speed only", "Both", "Non-cost only"],
            colours=[COLOUR_PALETTE[0], COLOUR_PALETTE[4], COLOUR_PALETTE[1]],
            hatches=[HATCH_PATTERNS[0], HATCH_PATTERNS[4], HATCH_PATTERNS[1]],
            extractor=_motivation_family,
        ),
        1,
    ),
    (
        PanelSpec(
            title="By motivation",
            categories=[
                label for group in MOTIVATION_GROUPS.values() for _, label in group
            ],
            colours=[colormaps["Blues"](v) for v in np.linspace(0.85, 0.35, 4)]
            + [colormaps["Oranges"](v) for v in np.linspace(0.85, 0.35, 4)],
            hatches=list(HATCH_PATTERNS[:4]) * 2,
            extractor=_motivation_list,
            note="Papers carry 1–3 motivations; bars count tags, not papers.",
        ),
        2,
    ),
]

GRID_ORDER = ["use_case", "coupled", "family", "tradition", "domain"]


def _bin_corpus(df: pd.DataFrame, bin_width: int):
    """Drop rows without a year and add a ``_year_bin`` column."""
    df = df.dropna(subset=["year"]).copy()
    df["year"] = df["year"].astype(int)
    year_min, year_max = df["year"].min(), df["year"].max()
    bins = np.arange(
        (year_min // bin_width) * bin_width,
        ((year_max // bin_width) + 2) * bin_width,
        bin_width,
    )
    bin_labels = [f"{b}–{b + bin_width - 1}" for b in bins[:-1]]
    df["_year_bin"] = pd.cut(df["year"], bins=bins, right=False, labels=bin_labels)
    return df, bin_labels


def _panel_counts(df: pd.DataFrame, spec: PanelSpec, bin_labels: list[str]):
    counts = pd.DataFrame(0, index=bin_labels, columns=spec.categories)
    values = spec.extractor(df)
    for idx, b in df["_year_bin"].items():
        if pd.isna(b):
            continue
        for val in values[idx] or []:
            if val in counts.columns:
                counts.loc[b, val] += 1
    return counts


def _draw_panel(
    ax: Axes,
    df: pd.DataFrame,
    spec: PanelSpec,
    bin_labels: list[str],
    *,
    letter: str,
    xlabels: str = "full",
    ylim: tuple[float, float] | None = None,
    show_ylabel: bool = True,
    legend_ncol: int = 1,
    legend_fontsize: int = 7,
    title_fontsize: int = 10,
) -> None:
    """Draw one stacked-bar panel onto ``ax``."""
    counts = _panel_counts(df, spec, bin_labels)
    totals = counts.sum(axis=0)
    cats = [c for c in spec.categories if totals[c] > 0]
    colour_map = dict(zip(spec.categories, list(spec.colours)))
    hatch_map = dict(zip(spec.categories, list(spec.hatches) or [""]))

    x = range(len(bin_labels))
    bottom = np.zeros(len(bin_labels))
    for cat in cats:
        vals = counts[cat].values.astype(float)
        ax.bar(
            x,
            vals,
            bottom=bottom,
            color=colour_map.get(cat, "#CCCCCC"),
            hatch=hatch_map.get(cat, ""),
            label=f"{cat} ({int(totals[cat])})",
            width=0.8,
            edgecolor="#444444",
            linewidth=0.4,
        )
        bottom += vals

    ax.set_title(
        f"({letter}) {spec.title}",
        fontsize=title_fontsize,
        fontweight="bold",
        loc="left",
        pad=4,
    )
    if show_ylabel:
        ax.set_ylabel("No. papers", fontsize=9)
    if ylim is not None:
        ax.set_ylim(*ylim)
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(
        loc="upper left",
        fontsize=legend_fontsize,
        frameon=False,
        ncol=legend_ncol,
        handlelength=1.1,
        labelspacing=0.25,
        columnspacing=1.0,
    )

    ax.set_xticks(list(x))
    if xlabels == "full":
        ax.set_xticklabels(bin_labels, rotation=45, ha="right", fontsize=9)
        ax.set_xlabel("Year", fontsize=10)
    elif xlabels == "sparse":
        sparse = [""] * len(bin_labels)
        sparse[0] = bin_labels[0]
        sparse[-1] = bin_labels[-1]
        ax.set_xticklabels(sparse, fontsize=7, color="#666666")
        ax.tick_params(axis="x", length=2)
    else:
        ax.set_xticklabels([])
        ax.tick_params(axis="x", length=0)

    if spec.note:
        ax.text(
            0.99,
            0.97,
            spec.note,
            transform=ax.transAxes,
            fontsize=6.5,
            color="#555555",
            ha="right",
            va="top",
        )


def plot_temporal(
    df: pd.DataFrame,
    outfile: str,
    hero: str = "tradition",
    dpi: int = 300,
    bin_width: int = BIN_WIDTH,
) -> None:
    if hero not in PANELS:
        raise ValueError(
            f"Unknown hero panel {hero!r}; choose from {sorted(PANELS)}"
        )

    df, bin_labels = _bin_corpus(df, bin_width)

    grid_keys = [k for k in GRID_ORDER if k != hero]

    gmax = max(
        _panel_counts(df, PANELS[k], bin_labels).sum(axis=1).max() for k in PANELS
    )
    ylim = (0, gmax * 1.18)

    fig = plt.figure(figsize=(8.27, 10.4), constrained_layout=True)
    gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 1.0, 1.25])

    cells = [(0, 0), (0, 1), (1, 0), (1, 1)]
    letters = iter("abcdefgh")
    for key, (r, c) in zip(grid_keys, cells):
        ax = fig.add_subplot(gs[r, c])
        spec = PANELS[key]
        ncol = 2 if len(spec.categories) > 4 else 1
        _draw_panel(
            ax,
            df,
            spec,
            bin_labels,
            letter=next(letters),
            xlabels="sparse",
            ylim=ylim,
            show_ylabel=(c == 0),
            legend_ncol=ncol,
            legend_fontsize=7.5,
            title_fontsize=9.5,
        )

    ax_hero = fig.add_subplot(gs[2, :])
    _draw_panel(
        ax_hero,
        df,
        PANELS[hero],
        bin_labels,
        letter=next(letters),
        xlabels="full",
        ylim=ylim,
        legend_ncol=2,
        legend_fontsize=8,
        title_fontsize=11,
    )

    fig.suptitle(
        "Temporal overview of the LSM surrogate modelling corpus",
        fontsize=12,
        fontweight="bold",
    )

    fig.savefig(outfile, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"Temporal overview saved to {outfile} (hero: {hero})")


def plot_motivations(
    df: pd.DataFrame,
    outfile: str,
    dpi: int = 300,
    bin_width: int = BIN_WIDTH,
) -> None:
    """Motivation families and individual motivations over time."""
    df, bin_labels = _bin_corpus(df, bin_width)

    fig, axes = plt.subplots(2, 1, figsize=(8.27, 7.8), constrained_layout=True)
    for ax, (spec, ncol), letter in zip(axes, MOTIVATION_PANELS, "ab"):
        ymax = _panel_counts(df, spec, bin_labels).sum(axis=1).max()
        _draw_panel(
            ax,
            df,
            spec,
            bin_labels,
            letter=letter,
            ylim=(0, ymax * 1.18),
            legend_ncol=ncol,
            legend_fontsize=8,
            title_fontsize=11,
        )
    axes[1].set_ylabel("No. motivation tags", fontsize=9)
    fig.suptitle("Author motivation over time", fontsize=12, fontweight="bold")

    fig.savefig(outfile, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"Motivations over time saved to {outfile}")
