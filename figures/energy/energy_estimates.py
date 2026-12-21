#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["typer"]
# ///
"""Order-of-magnitude energy and carbon estimates for LSM runs.

Usage:
    uv run energy_estimates.py [energy.toml] [-o OUTPUT] [--table Table.csv]

With ``--table``, the studies in the config are first checked against the
selection rule; see README.md.
"""

import csv
import tomllib
from pathlib import Path

import typer

app = typer.Typer(context_settings={"help_option_names": ["-h", "--help"]})


_LATEX_SPECIAL = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def _latex_escape(text: str) -> str:
    """Escape the LaTeX special characters that occur in free-text fields."""
    text = text.replace("\\", _LATEX_SPECIAL["\\"])
    for ch, repl in _LATEX_SPECIAL.items():
        if ch == "\\":
            continue
        text = text.replace(ch, repl)
    return text


def load_config(path: str | Path) -> dict:
    """Load the energy/carbon config from a TOML file."""
    with open(path, "rb") as f:
        return tomllib.load(f)


def _p_core_w(study: dict, cfg: dict) -> float:
    """Per-core power: named chip's TDP/cores, else the generic default."""
    hw_name = study.get("hardware")
    if hw_name is None:
        return float(cfg["constants"]["default_p_core_w"])
    hw = cfg["hardware"][hw_name]
    return float(hw["tdp_w"]) / float(hw["n_cores"])


def _study_core_hours(study: dict) -> float:
    """Sum core-hours over a study's phases.

    Each phase gives ``core_hours`` directly, or ``cores * n_runs * hours_per_run``
    with ``cores`` and ``n_runs`` defaulting to 1.
    """
    total = 0.0
    for comp in study.get("component", []):
        if "core_hours" in comp:
            total += float(comp["core_hours"])
        else:
            cores = float(comp.get("cores", 1))
            n_runs = float(comp.get("n_runs", 1))
            hours = float(comp["hours_per_run"])
            total += cores * n_runs * hours
    return total


def compute(cfg: dict) -> list[dict]:
    """Energy and carbon per study, sorted by core-hours descending.

    ``carbon_kg`` is a ``(low, high)`` tuple if the study has several grids.
    """
    overhead = float(cfg["constants"]["overhead"])
    results = []
    for study in cfg["study"]:
        core_hours = _study_core_hours(study)
        p_core = _p_core_w(study, cfg)
        energy = core_hours * p_core / 1000.0 * overhead
        intensities = [float(cfg["grid"][g]["intensity"]) for g in study["grids"]]
        carbons = sorted(energy * i for i in intensities)
        carbon = carbons[0] if len(carbons) == 1 else (carbons[0], carbons[-1])
        results.append(
            {
                "key": study["key"],
                "lsm": study["lsm"],
                "core_hours": core_hours,
                "p_core_w": p_core,
                "energy_kWh": energy,
                "carbon_kg": carbon,
                "grid_label": study.get(
                    "grid_label", cfg["grid"][study["grids"][0]]["label"]
                ),
                "stated": study.get("core_hours_stated", False),
                "approx": study.get("core_hours_approx", False),
                "note": study.get("note", ""),
            }
        )
    results.sort(key=lambda r: r["core_hours"], reverse=True)
    return results


def costable_keys(table: str | Path) -> set[str]:
    """Studies charted with both ``#costeq/nt`` and ``#costeq/cm`` in Table.csv."""
    with open(table, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {
        r["name"]
        for r in rows
        if r.get("costeq-nt") == "true" and r.get("costeq-cm") == "true"
    }


def check_selection(cfg: dict, table: str | Path) -> list[str]:
    """Return one message per mismatch between the tag rule and energy.toml."""
    rule = costable_keys(table)
    studies = {s["key"]: s for s in cfg["study"]}
    excluded = {e["key"]: e for e in cfg.get("excluded", [])}
    problems = []
    for key in sorted(rule - studies.keys() - excluded.keys()):
        problems.append(f"{key}: meets the rule but has no [[study]] or [[excluded]]")
    for key in sorted(studies.keys() & excluded.keys()):
        problems.append(f"{key}: listed in both [[study]] and [[excluded]]")
    for key, e in sorted(excluded.items()):
        if key not in rule:
            problems.append(f"{key}: [[excluded]] but does not meet the rule")
        if not e.get("reason"):
            problems.append(f"{key}: [[excluded]] without a reason")
    for key, s in sorted(studies.items()):
        if key not in rule and not s.get("include_reason"):
            problems.append(f"{key}: does not meet the rule and has no include_reason")
    return problems


def _round_1sf(x: float) -> float:
    """Round to one significant figure."""
    if x == 0:
        return 0.0
    from math import floor, log10

    digits = -floor(log10(abs(x)))
    return round(x, digits)


def _fmt_int(x: float) -> str:
    """Integer with comma thousands separators."""
    return f"{int(round(x)):,}"


def _fmt_core_hours(r: dict) -> str:
    """Core-hours rounded to the nearest 10, with stated (*) / approx (~) markers."""
    value = _fmt_int(round(r["core_hours"] / 10.0) * 10)
    if r["approx"]:
        return rf"${{\sim}}{value}$"
    marker = r"\textsuperscript{*}" if r["stated"] else ""
    return f"{value}{marker}"


def _fmt_approx(x: float) -> str:
    """A single ``~N`` figure rounded to one significant figure."""
    return rf"${{\sim}}{_fmt_int(_round_1sf(x))}$"


def _fmt_carbon(carbon) -> str:
    """Carbon as ``~N`` or ``~lo--hi`` (kg CO2e), one significant figure."""
    if isinstance(carbon, tuple):
        lo, hi = _fmt_int(_round_1sf(carbon[0])), _fmt_int(_round_1sf(carbon[1]))
        return rf"${{\sim}}{lo}$--${hi}$"
    return _fmt_approx(carbon)


def tab_energy_estimates(
    cfg: dict,
    outfile: str = "tab3_energy_estimates.tex",
) -> None:
    """Write the LaTeX table and print the breakdown per study."""
    rows = compute(cfg)

    lines = [
        r"\begin{table}[htbp]",
        r"\small",
        r"\centering",
        r"\caption{" + cfg["table"]["caption"].strip() + "}",
        r"\label{tab:energy-estimates}",
        r"\begin{tabular}{l l r r l r}",
        r"\toprule",
        r"Study & LSM & Core-hours & Energy (kWh) & Grid & "
        r"CO\textsubscript{2}e (kg) \\",
        r"\midrule",
    ]

    for r in rows:
        cells = [
            r"\textcite{" + r["key"] + r"}",
            _latex_escape(str(r["lsm"])),
            _fmt_core_hours(r),
            _fmt_approx(r["energy_kWh"]),
            _latex_escape(str(r["grid_label"])),
            _fmt_carbon(r["carbon_kg"]),
        ]
        lines.append(" & ".join(cells) + r" \\")

    lines += [
        r"\bottomrule",
        r"\end{tabular}",
        r"\end{table}",
    ]

    Path(outfile).write_text("\n".join(lines), encoding="utf-8")
    print(f"Energy-estimate table saved to {outfile}")

    print(f"\n{'Study':<20}{'core-hr':>10}{'W/core':>8}{'kWh':>9}   CO2e (kg)")
    for r in rows:
        carbon = r["carbon_kg"]
        carbon_str = (
            f"{carbon[0]:.0f}-{carbon[1]:.0f}"
            if isinstance(carbon, tuple)
            else f"{carbon:.0f}"
        )
        print(
            f"{r['key']:<20}{r['core_hours']:>10,.0f}{r['p_core_w']:>8.1f}"
            f"{r['energy_kWh']:>9.0f}   {carbon_str}"
        )


@app.command()
def main(
    config: Path = typer.Argument(
        "energy.toml",
        help="TOML config with the raw energy/carbon inputs",
        exists=True,
        file_okay=True,
        dir_okay=False,
    ),
    output: Path = typer.Option(
        "tab3_energy_estimates.tex", "--output", "-o", help="Output .tex file"
    ),
    table: Path | None = typer.Option(
        None,
        "--table",
        help="Table.csv charting export; check study membership against it",
        exists=True,
        dir_okay=False,
    ),
):
    """Generate the order-of-magnitude energy/carbon estimate table."""
    print(f"Loading energy config from {config} ...")
    cfg = load_config(config)
    if table is not None:
        problems = check_selection(cfg, table)
        if problems:
            print(f"Selection check against {table} failed:")
            for msg in problems:
                print(f"  {msg}")
            raise typer.Exit(1)
        print(f"Selection check against {table} passed.")
    tab_energy_estimates(cfg, outfile=str(output))


if __name__ == "__main__":
    app()
