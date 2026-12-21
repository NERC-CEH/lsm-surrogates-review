import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

from figures.utils import COLOUR_PALETTE, HATCH_PATTERNS

REPORTING_CLUSTERS = {
    "Reproducibility": [
        "a_architecture",
        "b_data",
        "c_training",
        "d_application",
        "e_hardware",
        "f_software",
    ],
    "Comparative metrics": [
        "g_speed_comparison",
        "h_optimisation_comparison",
        "i_resources_comparison",
    ],
    "Quantitative metrics": [
        "j_data_metrics",
        "k_training_metrics",
        "l_application_metrics",
    ],
    "Energy/carbon focus": [
        "m_energy_carbon",
        "n_datacentre_region",
    ],
}

FIELD_LABELS = {
    "a_architecture": "Architecture described",
    "b_data": "Training data acquisition described",
    "c_training": "Training/calibration described",
    "d_application": "Application described",
    "e_hardware": "Hardware specified",
    "f_software": "Software specified",
    "g_speed_comparison": "Speed comparison made",
    "h_optimisation_comparison": "Resource optimisation compared",
    "i_resources_comparison": "Resource requirements compared",
    "j_data_metrics": "Data metrics reported",
    "k_training_metrics": "Training metrics reported",
    "l_application_metrics": "Application metrics reported",
    "m_energy_carbon": "Energy/carbon estimated",
    "n_datacentre_region": "Computing facility location reported",
}


def _reporting_rate(df: pd.DataFrame, field: str) -> float:
    col = df[field]
    reported = col.fillna(False)
    return reported.sum() / len(df)


def plot_reporting_scorecard(
    df: pd.DataFrame,
    outfile: str,
    dpi: int = 300,
) -> None:
    cluster_colours = dict(zip(REPORTING_CLUSTERS.keys(), COLOUR_PALETTE))
    cluster_hatch = dict(zip(REPORTING_CLUSTERS.keys(), HATCH_PATTERNS))

    entries = []
    y = 0
    for cluster, fields in REPORTING_CLUSTERS.items():
        for field in fields:
            if field not in df.columns:
                rate = 0.0
            else:
                rate = _reporting_rate(df, field)
            label = FIELD_LABELS.get(field, field)
            entries.append((label, rate, cluster_colours[cluster], cluster))
            y += 1
        y += 0.5

    labels = [e[0] for e in entries]
    rates = [e[1] for e in entries]
    colours = [e[2] for e in entries]

    fig, ax = plt.subplots(figsize=(8, max(4, len(entries) * 0.55 + 1.5)))

    y_pos = []
    y = 0
    cluster_label_positions = []
    prev_cluster = None
    for e in entries:
        if e[3] != prev_cluster:
            if prev_cluster is not None:
                y += 0.5
            cluster_label_positions.append((y, e[3]))
            prev_cluster = e[3]
        y_pos.append(y)
        y += 1

    bars = ax.barh(
        y_pos,
        rates,
        color=colours,
        height=0.65,
        edgecolor="#444444",
        linewidth=0.5,
    )
    for bar, entry in zip(bars, entries):
        bar.set_hatch(cluster_hatch[entry[3]])

    for bar, rate in zip(bars, rates):
        pct = f"{rate * 100:.0f}%"
        ax.text(
            rate + 0.01,
            bar.get_y() + bar.get_height() / 2,
            pct,
            va="center",
            ha="left",
            fontsize=9,
        )

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=10)
    ax.invert_yaxis()

    for pos, cluster in cluster_label_positions:
        cluster_entries = [y_pos[i] for i, e in enumerate(entries) if e[3] == cluster]
        mid = (cluster_entries[0] + cluster_entries[-1]) / 2
        ax.text(
            1.02,
            mid,
            cluster,
            transform=ax.get_yaxis_transform(),
            fontsize=9,
            fontweight="bold",
            color=cluster_colours[cluster],
            va="center",
            ha="left",
            rotation=0,
        )

    ax.set_xlim(0, 1.0)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.set_xlabel("Proportion of papers reporting this information", fontsize=10)
    ax.set_title(
        "Sustainability reporting rates across the corpus",
        fontsize=11,
        fontweight="bold",
        loc="left",
    )
    ax.spines[["top", "right"]].set_visible(False)

    ax.axvline(1.0, color="#CCCCCC", linewidth=0.8, linestyle="--")

    plt.tight_layout()
    plt.savefig(outfile, dpi=dpi, bbox_inches="tight")
    plt.close()
    print(f"Figure 4 saved to {outfile}")
