from collections import Counter
from datetime import datetime
from enum import Enum
from pathlib import Path

import pandas as pd
import typer

from figures import utils
from figures import temporal as temporal_module
from figures import spine as spine_module
from figures import scorecard as scorecard_module
from figures import cost as cost_module
from figures import family_heatmap as family_heatmap_module
from figures import motivation_heatmap as motivation_heatmap_module
from figures import tabs as tabs_module
from figures import counts as counts_module

app = typer.Typer(context_settings={"help_option_names": ["-h", "--help"]})


class Format(str, Enum):
    pdf = "pdf"
    png = "png"


DPI_OPTION = typer.Option(300, "--dpi", help="Resolution of PNG output")
FORMAT_OPTION = typer.Option(Format.pdf, "-f", "--format", help="Output format")


def _find_vault(corpus_csv: Path) -> Path | None:
    """The charting vault (directory holding BASE.base) nearest above the CSV."""
    for parent in corpus_csv.resolve().parents:
        if (parent / "charting" / "BASE.base").is_file():
            return parent / "charting"
    return None


def _report_staleness(corpus_csv: Path) -> None:
    """Print when the CSV was exported, and warn if charting files changed since.

    Modification times are only a hint: a git checkout resets them.
    """
    exported = corpus_csv.stat().st_mtime
    print(f"  exported {datetime.fromtimestamp(exported):%Y-%m-%d %H:%M}")
    vault = _find_vault(corpus_csv)
    if vault is None:
        return
    newer = sorted(
        p.stem
        for p in [*vault.glob("*.md"), vault / "BASE.base"]
        if p.name not in ("codebook.md", "CLAUDE.md") and p.stat().st_mtime > exported
    )
    if newer:
        shown = ", ".join(newer[:10]) + (", ..." if len(newer) > 10 else "")
        print(
            f"  WARNING: {len(newer)} charting file(s) changed since the export: "
            f"{shown}. Re-export with `just charting-export`."
        )


def _load_data(corpus_csv: Path) -> pd.DataFrame:
    print(f"Loading corpus from {corpus_csv} ...")
    _report_staleness(corpus_csv)
    data = utils.load_corpus(corpus_csv)
    print(f"  {len(data)} papers loaded.")
    return data


def _debug_normalization(df: pd.DataFrame) -> None:
    print("\n" + "=" * 60)
    print("NORMALIZATION DEBUG")
    print("=" * 60)

    all_use_cases = []
    for uc in df["use_case"]:
        if uc:
            all_use_cases.extend(uc)
    unique_use_cases = sorted(set(all_use_cases))
    use_case_counts = Counter()
    for uc in all_use_cases:
        use_case_counts[utils.normalise_use_case(uc)] += 1

    print(f"\n=== Use case ({len(unique_use_cases)} unique values) ===")
    for category in sorted(use_case_counts.keys()):
        count = use_case_counts[category]
        originals = [
            uc for uc in unique_use_cases if utils.normalise_use_case(uc) == category
        ]
        print(f"  {category}: {count}")
        for orig in originals:
            print(f"    - {orig}")

    all_surr = []
    for s in df["surr_model_family"]:
        if s:
            all_surr.extend(s)
    unique_surr = sorted(set(all_surr))
    surr_counts = Counter()
    for s in all_surr:
        surr_counts[utils.normalise_surr_family(s)] += 1

    print(f"\n=== Surrogate family ({len(unique_surr)} unique values) ===")
    for category in sorted(surr_counts.keys()):
        count = surr_counts[category]
        originals = [
            s for s in unique_surr if utils.normalise_surr_family(s) == category
        ]
        print(f"  {category}: {count}")
        for orig in originals:
            print(f"    - {orig}")

    all_domains = [
        d
        for d in df["lsm_domain"]
        if d is not None and not (isinstance(d, float) and pd.isna(d))
    ]
    unique_domains = sorted(set(all_domains))
    domain_counts = Counter()
    for d in all_domains:
        domain_counts[utils.normalise_domain(d)] += 1

    print(f"\n=== Domain ({len(unique_domains)} unique values) ===")
    for category in sorted(domain_counts.keys()):
        count = domain_counts[category]
        originals = [d for d in unique_domains if utils.normalise_domain(d) == category]
        print(f"  {category}: {count}")
        for orig in originals:
            print(f"    - {orig}")

    print("\n" + "=" * 60)


@app.command()
def fig2(
    corpus_csv: Path = typer.Argument(..., help="Path to corpus CSV file"),
    output_dir: Path = typer.Option(".", "-o", "--output-dir", help="Output directory"),
    hero: str = typer.Option(
        "tradition",
        "--hero",
        help=(
            "Which variable gets the full-width bottom panel "
            f"(one of: {', '.join(sorted(temporal_module.PANELS))})."
        ),
    ),
    dpi: int = DPI_OPTION,
    fmt: Format = FORMAT_OPTION,
    debug: bool = typer.Option(
        False, "-d", "--debug", help="Show normalization debug info"
    ),
):
    """Generate the temporal overview figure (paper Figure 2)."""
    data = _load_data(corpus_csv)
    if debug:
        _debug_normalization(data)
    output_dir.mkdir(parents=True, exist_ok=True)
    temporal_module.plot_temporal(
        data,
        outfile=output_dir / f"fig2_temporal_overview.{fmt.value}",
        hero=hero,
        dpi=dpi,
    )


@app.command()
def fig3(
    corpus_csv: Path = typer.Argument(..., help="Path to corpus CSV file"),
    output_dir: Path = typer.Option(".", "-o", "--output-dir", help="Output directory"),
    dpi: int = DPI_OPTION,
    fmt: Format = FORMAT_OPTION,
):
    """Generate use-case-spine triptych (paper Figure 3)."""
    data = _load_data(corpus_csv)
    output_dir.mkdir(parents=True, exist_ok=True)
    spine_module.plot_usecase_spine(
        data, outfile=output_dir / f"fig3_usecase_spine.{fmt.value}", dpi=dpi
    )


@app.command()
def fig4(
    corpus_csv: Path = typer.Argument(..., help="Path to corpus CSV file"),
    output_dir: Path = typer.Option(".", "-o", "--output-dir", help="Output directory"),
    dpi: int = DPI_OPTION,
    fmt: Format = FORMAT_OPTION,
    debug: bool = typer.Option(
        False, "-d", "--debug", help="Show normalization debug info"
    ),
):
    """Generate reporting scorecard figure (paper Figure 4)."""
    data = _load_data(corpus_csv)
    if debug:
        _debug_normalization(data)
    output_dir.mkdir(parents=True, exist_ok=True)
    scorecard_module.plot_reporting_scorecard(
        data, outfile=output_dir / f"fig4_reporting_scorecard.{fmt.value}", dpi=dpi
    )


@app.command()
def fig5(
    corpus_csv: Path = typer.Argument(..., help="Path to corpus CSV file"),
    output_dir: Path = typer.Option(".", "-o", "--output-dir", help="Output directory"),
    dpi: int = DPI_OPTION,
    fmt: Format = FORMAT_OPTION,
):
    """Generate cost-framework reporting-coverage figure (paper Figure 5)."""
    data = _load_data(corpus_csv)
    output_dir.mkdir(parents=True, exist_ok=True)
    cost_module.plot_cost_coverage(
        data, outfile=output_dir / f"fig5_cost_coverage.{fmt.value}", dpi=dpi
    )


@app.command()
def fig12(
    corpus_csv: Path = typer.Argument(..., help="Path to corpus CSV file"),
    output_dir: Path = typer.Option(".", "-o", "--output-dir", help="Output directory"),
    dpi: int = DPI_OPTION,
    fmt: Format = FORMAT_OPTION,
):
    """Generate surrogate family × use case heatmap (paper Figure 12)."""
    data = _load_data(corpus_csv)
    output_dir.mkdir(parents=True, exist_ok=True)
    family_heatmap_module.plot_family_usecase_heatmap(
        data, outfile=output_dir / f"fig12_family_usecase_heatmap.{fmt.value}", dpi=dpi
    )


@app.command()
def fig13(
    corpus_csv: Path = typer.Argument(..., help="Path to corpus CSV file"),
    output_dir: Path = typer.Option(".", "-o", "--output-dir", help="Output directory"),
    dpi: int = DPI_OPTION,
    fmt: Format = FORMAT_OPTION,
):
    """Generate author-motivation × use case heatmap (paper Figure 13)."""
    data = _load_data(corpus_csv)
    output_dir.mkdir(parents=True, exist_ok=True)
    motivation_heatmap_module.plot_motivation_usecase_heatmap(
        data,
        outfile=output_dir / f"fig13_motivation_usecase_heatmap.{fmt.value}",
        dpi=dpi,
    )


@app.command()
def motivations(
    corpus_csv: Path = typer.Argument(..., help="Path to corpus CSV file"),
    output_dir: Path = typer.Option(".", "-o", "--output-dir", help="Output directory"),
    dpi: int = DPI_OPTION,
    fmt: Format = FORMAT_OPTION,
):
    """Generate stated motivations over time (not used in the paper)."""
    data = _load_data(corpus_csv)
    output_dir.mkdir(parents=True, exist_ok=True)
    temporal_module.plot_motivations(
        data, outfile=output_dir / f"motivation_temporal.{fmt.value}", dpi=dpi
    )


@app.command()
def tab4(
    corpus_csv: Path = typer.Argument(..., help="Path to corpus CSV file"),
    output_dir: Path = typer.Option(".", "-o", "--output-dir", help="Output directory"),
):
    """Generate per-paper corpus overview table (paper Table 4)."""
    data = _load_data(corpus_csv)
    output_dir.mkdir(parents=True, exist_ok=True)
    tabs_module.tab4_corpus_overview(
        data,
        outfile=str(output_dir / "tab4_corpus_overview.tex"),
    )


@app.command()
def counts(
    corpus_csv: Path = typer.Argument(..., help="Path to corpus CSV file"),
    output_dir: Path = typer.Option(".", "-o", "--output-dir", help="Output directory"),
    patch: list[str] = typer.Option(
        [],
        "--patch",
        help=(
            "Preview a charting change, as Key:column=value (repeatable), e.g. "
            "Lu2018:costeq-ne=true. Prints only the macros that change; "
            "writes nothing."
        ),
    ),
):
    """Compute the corpus statistics quoted in the paper text, as LaTeX macros."""
    data = _load_data(corpus_csv)
    if patch:
        patched = data
        for spec in patch:
            try:
                patched = counts_module.apply_patch(patched, spec)
            except ValueError as e:
                raise typer.BadParameter(str(e), param_hint="--patch")
        changed = counts_module.diff(
            counts_module.compute(data), counts_module.compute(patched)
        )
        for problem in counts_module.check_run_counts(
            patched
        ) + counts_module.check_deposits(patched):
            print(f"warning: {problem}")
        for macro, old, new in changed:
            print(f"\\{macro}: {old} -> {new}")
        if not changed:
            print("No macro changes.")
        return
    problems = counts_module.check_run_counts(data) + counts_module.check_deposits(data)
    if problems:
        for problem in problems:
            print(problem)
        raise typer.Exit(1)
    rows = counts_module.compute(data)
    print(counts_module.report(rows))
    outfile = output_dir / "corpus_counts.tex"
    counts_module.write_macros(rows, outfile)
    print(f"Written: {outfile}")


if __name__ == "__main__":
    app()
