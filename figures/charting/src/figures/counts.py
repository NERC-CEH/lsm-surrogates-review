"""Corpus statistics quoted in the paper, as LaTeX macros.

Percentages are whole numbers, without the percent sign.
"""

import math
import re
from pathlib import Path

import pandas as pd

from figures import utils

EARLY_PERIOD = (2014, 2019)
LATE_START = 2020

COST_TERMS = [
    ("Nt", "costeq-nt", "costeq-nt_partial", "N_T"),
    ("Ne", "costeq-ne", "costeq-ne_partial", "N_E"),
    ("Cm", "costeq-cm", None, "C_M"),
    ("Cs", "costeq-cs", None, "C_S"),
    ("Ctrain", "costeq-ctrain", None, "C_train"),
]


def _camel(text: str) -> str:
    """``"design/scenario optimisation"`` -> ``"DesignScenarioOptimisation"``."""
    return "".join(w[:1].upper() + w[1:] for w in re.findall(r"[A-Za-z]+", text))


def _true(series: pd.Series) -> pd.Series:
    return series.fillna(False).astype(bool)


def _pct(n: int, d: int) -> int:
    return round(100 * n / d) if d else 0


def compute(df: pd.DataFrame) -> list[tuple[str, str, int]]:
    """Return ``(macro name, description, value)`` for every statistic."""
    rows: list[tuple[str, str, int]] = []

    def add(name: str, desc: str, value) -> None:
        rows.append((f"corpus{name}", desc, int(value)))

    n = len(df)
    add("N", "Studies in the corpus", n)

    groups = df["use_case"].apply(utils.normalise_all_use_cases)
    subtags = df["use_case"].apply(utils.normalise_all_subtags)
    for group, tags in utils.USE_CASE_SUBTAGS.items():
        add(
            f"Use{_camel(group)}",
            f"Use-case group: {group}",
            groups.apply(lambda g, grp=group: grp in g).sum(),
        )
        for tag in tags:
            add(
                f"Use{_camel(tag)}",
                f"Use case: {tag}",
                subtags.apply(lambda s, t=tag: t in s).sum(),
            )

    def any_of(group: str) -> pd.Series:
        cols = [col for col, _ in utils.MOTIVATION_GROUPS[group]]
        return _true(df[cols]).any(axis=1)

    cost = any_of("Cost / speed")
    noncost = any_of("Non-cost")
    infeasible = _true(df["motivation-enable-infeasible"])
    fixed_budget = _true(df["motivation-fixed-budget"])
    early = df["year"].between(*EARLY_PERIOD).fillna(False).astype(bool)
    late = (df["year"] >= LATE_START).fillna(False).astype(bool)
    hybrid = _true(df["tradition-hybrid"])

    add("MotivCost", "Studies stating any cost/speed motivation", cost.sum())
    add("MotivNonCost", "Studies stating any non-cost motivation", noncost.sum())
    add(
        "MotivNonCostOnly",
        "Studies whose only stated motivations are non-cost",
        (noncost & ~cost).sum(),
    )
    add(
        "MotivNonCostOnlyHybrid",
        "... of which hybrid tradition",
        (noncost & ~cost & hybrid).sum(),
    )
    for tag in ("reduce-runs", "enable-infeasible", "fixed-budget"):
        add(
            f"Motiv{_camel(tag)}",
            f"Studies stating motivation-{tag}",
            _true(df[f"motivation-{tag}"]).sum(),
        )
    add(
        "MotivReduceRunsInfeasible",
        "... of which (reduce-runs) also enable-infeasible",
        (_true(df["motivation-reduce-runs"]) & infeasible).sum(),
    )
    add(
        "MotivFixedBudgetOnly",
        "Studies stating motivation-fixed-budget but not enable-infeasible",
        (fixed_budget & ~infeasible).sum(),
    )
    add(
        "MotivCheaperOnly",
        "Cost-motivated, neither enable-infeasible nor fixed-budget",
        (cost & ~infeasible & ~fixed_budget).sum(),
    )
    add("MotivCostEarly", "Cost-motivated studies, 2014-2019", (cost & early).sum())
    add(
        "MotivInfeasibleEarly",
        "... of which enable-infeasible",
        (cost & early & infeasible).sum(),
    )
    add(
        "MotivInfeasibleEarlyPct",
        "... of which enable-infeasible, %",
        _pct((cost & early & infeasible).sum(), (cost & early).sum()),
    )
    add("MotivCostLate", "Cost-motivated studies, 2020 on", (cost & late).sum())
    add(
        "MotivInfeasibleLate",
        "... of which enable-infeasible",
        (cost & late & infeasible).sum(),
    )
    add(
        "MotivInfeasibleLatePct",
        "... of which enable-infeasible, %",
        _pct((cost & late & infeasible).sum(), (cost & late).sum()),
    )

    for col, label in utils.TRADITIONS:
        add(
            f"Trad{_camel(col.removeprefix('tradition-'))}",
            f"Tradition: {label}",
            _true(df[col]).sum(),
        )
    calibrated = df["surr_model_family"].apply(
        lambda fams: bool(set(fams or []) & utils.CALIBRATED_UQ_FAMILIES)
    )
    add(
        "TradStatisticalCalibrated",
        "... statistical, with a surrogate family giving calibrated uncertainty",
        (_true(df["tradition-statistical"]) & calibrated).sum(),
    )
    add(
        "TradHybridForecasting",
        "Hybrid + dd-forecasting traditions",
        (hybrid | _true(df["tradition-dd-forecasting"])).sum(),
    )

    na = _true(df["costeq-na"])
    app = df[~na]
    n_app = len(app)
    add("CostNa", "Cost framework not applicable (costeq-na)", na.sum())
    add("CostApplicable", "Cost framework applicable", n_app)
    for name, det, part, sym in COST_TERMS:
        n_det = _true(app[det]).sum()
        n_part = _true(app[part]).sum() if part else 0
        add(f"Cost{name}", f"{sym} determinable", n_det)
        add(
            f"Cost{name}Pct", f"{sym} determinable, % of applicable", _pct(n_det, n_app)
        )
        if part:
            add(f"Cost{name}Partial", f"{sym} partial", n_part)
            add(
                f"Cost{name}AnyPct",
                f"{sym} determinable or partial, % of applicable",
                _pct(n_det + n_part, n_app),
            )
    nt_cm = _true(app["costeq-nt"]) & _true(app["costeq-cm"])
    add("CostNtCm", "N_T and C_M both determinable", nt_cm.sum())
    add(
        "CostNtCmPct",
        "N_T and C_M both determinable, % of applicable",
        _pct(nt_cm.sum(), n_app),
    )
    add(
        "CostCsCm",
        "C_S and C_M both determinable",
        (_true(app["costeq-cs"]) & _true(app["costeq-cm"])).sum(),
    )
    add(
        "CostCtrainCm",
        "C_train and C_M both determinable",
        (_true(app["costeq-ctrain"]) & _true(app["costeq-cm"])).sum(),
    )
    nt_ne = _true(app["costeq-nt"]) & _true(app["costeq-ne"])
    add("CostNtNe", "N_T and N_E both determinable", nt_ne.sum())
    comparable = app[nt_ne & _true(app["ntne_comparable"])]
    factor = comparable["ne_runs"] / (
        comparable["nt_runs"] + comparable["nt_extra_runs"]
    )
    orders = factor.astype(float).apply(lambda f: round(math.log10(f)))
    add("CostNtNeComparable", "... of which N_T and N_E comparable", len(comparable))
    add("CostNtNeOrdersMin", "... min orders of magnitude, N_E / N_T", orders.min())
    add("CostNtNeOrdersMax", "... max orders of magnitude, N_E / N_T", orders.max())
    add("CostNtNeMedianFactor", "... median N_E / N_T", round(factor.median()))
    infeasible_app = infeasible & ~na
    add(
        "MotivInfeasibleApplicable",
        "Enable-infeasible studies, cost framework applicable",
        infeasible_app.sum(),
    )
    add(
        "MotivInfeasibleNoCm",
        "... of which C_M not determinable",
        (infeasible_app & ~_true(df["costeq-cm"])).sum(),
    )

    hw = _true(df["e_hardware"])
    dc = _true(df["n_datacentre_region"])
    speed = _true(df["g_speed_comparison"])
    add("Hardware", "Hardware reported (e)", hw.sum())
    add("HardwarePct", "Hardware reported (e), % of corpus", _pct(hw.sum(), n))
    add("Datacentre", "Data-centre region reported (n)", dc.sum())
    add(
        "DatacentrePct",
        "Data-centre region reported (n), % of corpus",
        _pct(dc.sum(), n),
    )
    add("NEarly", "Studies before 2020", (~late).sum())
    add("NLate", "Studies 2020 on", late.sum())
    add("HardwareEarly", "Hardware reported, before 2020", (hw & ~late).sum())
    add("HardwareLate", "Hardware reported, 2020 on", (hw & late).sum())
    add(
        "DatacentreEarly",
        "Data-centre region reported, before 2020",
        (dc & ~late).sum(),
    )
    add("DatacentreLate", "Data-centre region reported, 2020 on", (dc & late).sum())
    add(
        "EnergyCarbon",
        "Energy or carbon estimated directly (m)",
        _true(df["m_energy_carbon"]).sum(),
    )
    add("Speed", "Speed comparison with a baseline (g)", speed.sum())
    add("SpeedNoHardware", "... of which hardware not reported", (speed & ~hw).sum())
    add(
        "MotivCostSpeed",
        "Cost-motivated studies making a speed comparison",
        (cost & speed).sum(),
    )

    spinup = _true(df["spinup"])
    target = subtags.apply(lambda s: "reduce spin-up time" in s)
    add(
        "Spinup", "Studies citing spin-up as a problematic cost (#spinup)", spinup.sum()
    )
    add(
        "SpinupTarget",
        "Studies whose surrogate targets spin-up (use case)",
        target.sum(),
    )
    add(
        "SpinupOther", "#spinup studies not targeting spin-up", (spinup & ~target).sum()
    )

    output, ensemble, full = (_true(df[col]) for col in DEPOSIT_TAGS)
    add(
        "Deposit",
        "Studies depositing any LSM output (#deposit/*)",
        (output | ensemble | full).sum(),
    )
    add("DepositOutput", "... some output, not the training runs", output.sum())
    add(
        "DepositEnsemble",
        "... every training run, processed or full",
        (ensemble | full).sum(),
    )
    add("DepositEnsembleProcessed", "... every training run, processed", ensemble.sum())
    add("DepositEnsembleFull", "... every training run, full model output", full.sum())

    return rows


RUN_COUNT_FIELDS = ("nt_runs", "nt_extra_runs", "ne_runs", "ntne_comparable")
DEPOSIT_TAGS = ("deposit-output", "deposit-ensemble", "deposit-ensemble-full")


def check_deposits(df: pd.DataFrame) -> list[str]:
    """Return every study carrying more than one ``#deposit/*`` tag.

    The tiers are exclusive (``charting/codebook.md``, "``#deposit/*``").
    """
    n_tags = sum(_true(df[col]).astype(int) for col in DEPOSIT_TAGS)
    return [f"{name}: more than one #deposit tag" for name in df["name"][n_tags > 1]]


def check_run_counts(df: pd.DataFrame) -> list[str]:
    """Return every inconsistency between the run-count fields and their tags.

    ``nt_runs`` and ``nt_extra_runs`` may be set only with ``#costeq/nt``,
    ``ne_runs`` only with ``#costeq/ne``, and all four fields are required
    when both tags are set (``charting/codebook.md``, "Run counts").
    """
    problems = []
    nt, ne = _true(df["costeq-nt"]), _true(df["costeq-ne"])
    allowed = {
        "nt_runs": nt,
        "nt_extra_runs": nt,
        "ne_runs": ne,
        "ntne_comparable": nt & ne,
    }
    for _, row in df.iterrows():
        both = bool(nt[row.name] and ne[row.name])
        for col in RUN_COUNT_FIELDS:
            present = not pd.isna(row[col])
            if present and not allowed[col][row.name]:
                problems.append(f"{row['name']}: {col} set without its #costeq tag")
            if both and not present:
                problems.append(f"{row['name']}: {col} missing (#costeq/nt and /ne)")
    return problems


def apply_patch(df: pd.DataFrame, spec: str) -> pd.DataFrame:
    """Return a copy of ``df`` with one cell changed, from ``"Key:column=value"``.

    ``value`` is parsed as a raw ``Table.csv`` cell of that column (``true`` /
    ``false`` for tags and booleans, ``[a, b]`` for lists), so a patch previews
    a charting change exactly as a re-export would load it.
    """
    try:
        key, assignment = spec.split(":", 1)
        col, value = assignment.split("=", 1)
    except ValueError:
        raise ValueError(f"patch {spec!r} is not of the form Key:column=value")
    if col not in df.columns:
        raise ValueError(f"patch {spec!r}: no column {col!r} in Table.csv")
    rows = df.index[df["name"] == key]
    if len(rows) != 1:
        raise ValueError(f"patch {spec!r}: {len(rows)} rows named {key!r}")
    out = df.copy()
    out.at[rows[0], col] = utils.parse_field(col, value)
    return out


def diff(
    before: list[tuple[str, str, int]], after: list[tuple[str, str, int]]
) -> list[tuple[str, int | None, int | None]]:
    """``(macro, old, new)`` for every statistic whose value differs."""
    old = {m: v for m, _, v in before}
    new = {m: v for m, _, v in after}
    return [
        (m, old.get(m), new.get(m))
        for m in [*old, *(m for m in new if m not in old)]
        if old.get(m) != new.get(m)
    ]


def report(rows: list[tuple[str, str, int]]) -> str:
    """The statistics as a terminal table, with the macro for each."""
    width = max(len(desc) for _, desc, _ in rows)
    return "\n".join(f"{desc:<{width}}  {v:>5}  \\{m}" for m, desc, v in rows)


def write_macros(rows: list[tuple[str, str, int]], path: Path) -> None:
    """Write one ``\\newcommand`` per statistic."""
    lines = [
        "% Generated by `figures counts` from Table.csv; do not edit by hand.",
        *(f"\\newcommand{{\\{m}}}{{{v}}} % {desc}" for m, desc, v in rows),
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")
