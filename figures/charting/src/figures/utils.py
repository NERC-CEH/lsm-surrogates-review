import ast

import numpy as np
import pandas as pd
from matplotlib import colormaps

COLOUR_PALETTE = [
    "#4C72B0",
    "#DD8452",
    "#55A868",
    "#C44E52",
    "#8172B3",
    "#937860",
    "#CCCCCC",
]

HATCH_PATTERNS = [
    "///",
    "\\\\",
    "|||",
    "---",
    "xxx",
    "oo",
    "..",
]

MARKER_STYLES = ["o", "s", "^", "D", "v", "P", "X"]

SURR_FAMILY_MAP = {
    "Gaussian process": ["Gaussian process"],
    "Finite basis": [
        "PCE",
        "POD",
        "Radial basis functions",
        "MARS",
        "Gaussian mixture",
        "linear regression / GLM",
    ],
    "Shallow ML": [
        "XGBoost",
        "random forest",
        "bootstrap aggregated decision tree",
        "support vector machine",
        "Empirical",
    ],
    "Deep learning": [
        "LSTM",
        "MLP/feedforward neural network",
        "Bayesian neural network",
    ],
    "Physics-based": ["ODE system", "simplified physics / parametric"],
    "Multiple / Comparison": ["Multiple (comparison)"],
    "Other": [],
    "Unknown": [],
}

SURR_FAMILY_ORDER = [k for k in SURR_FAMILY_MAP if k != "Unknown"]

CALIBRATED_UQ_FAMILIES = {
    "Gaussian process",
    "PCE",
    "linear regression / GLM",
    "Bayesian neural network",
}

DOMAIN_MAP = {
    "Single site": ["single site"],
    "Multi site": ["multi site"],
    "Regional / Basin": ["regional", "single basin", "multi basin"],
    "Global": ["global"],
    "Unknown": [],
}

DOMAIN_ORDER = [k for k in DOMAIN_MAP if k != "Unknown"]

BIN_WIDTH = 2

TRADITIONS = [
    ("tradition-statistical", "Statistical emulation"),
    ("tradition-climate", "Climate emulation"),
    ("tradition-engineering", "Engineering optimisation"),
    ("tradition-rom", "Reduced-order modelling"),
    ("tradition-hybrid", "Hybrid modelling"),
    ("tradition-dd-forecasting", "Data-driven forecasting"),
]

MOTIVATION_GROUPS = {
    "Cost / speed": [
        ("motivation-reduce-runs", "Reduce no. of runs"),
        ("motivation-enable-infeasible", "Enable infeasible analysis"),
        ("motivation-fixed-budget", "More from fixed budget"),
        ("motivation-throughput", "Throughput / online use"),
    ],
    "Non-cost": [
        ("motivation-method-enabler", "Method enabler"),
        ("motivation-accuracy", "Accuracy / skill"),
        ("motivation-interpretability", "Interpretability"),
        ("motivation-usability", "Usability"),
    ],
}

USE_CASE_KEYWORDS = {
    "Analysis & tuning": [
        "sensitivity analysis",
        "uncertainty quantification",
        "parameter calibration",
        "state optimisation",
        "design/scenario optimisation",
    ],
    "Model replacement": [
        "faster prediction",
        "speed up solver",
        "reduce spin-up time",
        "spin-up",
        "spinup",
        "general-purpose emulator",
        "online coupled surrogate",
    ],
    "Other": [],
}

USE_CASE_ORDER = [*USE_CASE_KEYWORDS]

USE_CASE_SUBTAGS = {
    "Analysis & tuning": [
        "sensitivity analysis",
        "uncertainty quantification",
        "parameter calibration",
        "state optimisation",
        "design/scenario optimisation",
    ],
    "Model replacement": [
        "faster prediction",
        "speed up solver",
        "reduce spin-up time",
        "general-purpose emulator",
        "online coupled surrogate",
    ],
}

SUBTAG_ORDER = [t for tags in USE_CASE_SUBTAGS.values() for t in tags]
SUBTAG_TO_GROUP = {t: g for g, tags in USE_CASE_SUBTAGS.items() for t in tags}

_GROUP_CMAPS = {
    "Analysis & tuning": "Blues",
    "Model replacement": "Oranges",
}

GROUP_COLOURS = {g: colormaps[c](0.65) for g, c in _GROUP_CMAPS.items()}
GROUP_COLOURS["Other"] = "#CCCCCC"

SUBTAG_COLOURS = {}
for _group, _tags in USE_CASE_SUBTAGS.items():
    _cmap = colormaps[_GROUP_CMAPS[_group]]
    for _t, _shade in zip(_tags, np.linspace(0.45, 0.85, len(_tags))):
        SUBTAG_COLOURS[_t] = _cmap(_shade)


def normalise_subtag(raw: str):
    """Map a raw frontmatter use_case value to its canonical sub-tag, or None."""
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return None
    r = str(raw).strip().lower()
    for tag in SUBTAG_ORDER:
        if r == tag.lower():
            return tag
    return None


def normalise_all_subtags(lst):
    """Deduped canonical sub-tags for a paper, in SUBTAG_ORDER order (all tags)."""
    if not lst:
        return []
    present = {normalise_subtag(v) for v in lst}
    return [t for t in SUBTAG_ORDER if t in present]


def normalise_use_case(raw: str) -> str:
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return "Other"
    r = raw.lower()
    for category, keywords in USE_CASE_KEYWORDS.items():
        if any(k in r for k in keywords):
            return category
    return "Other"


def normalise_surr_family(raw: str) -> str:
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return "Other"
    raw = raw.strip()
    for category, inputs in SURR_FAMILY_MAP.items():
        if raw in inputs:
            return category
    return "Other"


def normalise_domain(raw: str) -> str:
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return "Unknown"
    raw = raw.strip()
    for category, inputs in DOMAIN_MAP.items():
        if raw in inputs:
            return category
    return "Unknown"


def parse_dataset_size(val) -> float | None:
    """Return a numeric dataset size, or None if unparseable."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    s = str(val).strip()
    if not s or s.lower() in {"nr", "not reported", "none", ""}:
        return None
    sep = "–" if "–" in s else ("-" if "-" in s else None)
    if sep:
        parts = s.split(sep, 1)
        try:
            lo = float(parts[0].replace(",", ""))
            hi = float(parts[1].replace(",", ""))
            return (lo + hi) / 2
        except (ValueError, IndexError):
            pass
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return None


# Every Table.csv column must be in exactly one of these four sets.
SCALAR_FIELDS = {
    "name",
    "title",
    "authors",
    "lsm",
    "lsm_component",
    "lsm_domain",
    "lsm_land_cover",
    "publication_type",
    "training_algorithm",
    "platform",
    "dataset_size",
}

LIST_FIELDS = {
    "author_region",
    "data_variables",
    "lsm_region",
    "use_case",
    "surr_model_family",
    "data_sources",
    "metrics",
    "hardware",
    "languages",
    "software",
}

BOOLEAN_FIELDS = {
    "bespoke_training_data",
    "surr_is_data_driven",
    "surr_is_interpolation",
    "surrogate_is_coupled",
    "periodic_retraining",
    "m_energy_carbon",
    "n_datacentre_region",
    "g_speed_comparison",
    "i_resources_comparison",
    "e_hardware",
    "f_software",
    "a_architecture",
    "b_data",
    "c_training",
    "d_application",
    "h_optimisation_comparison",
    "j_data_metrics",
    "k_training_metrics",
    "l_application_metrics",
    "displacement",
    "expansion",
    "de_indeterminate",
    "offaxis_skill_surrogate",
    "offaxis_augmentation",
    "offaxis_methods",
    "costeq-nt",
    "costeq-cm",
    "costeq-ne",
    "costeq-cs",
    "costeq-ne_partial",
    "costeq-nt_partial",
    "costeq-na",
    "costeq-ctrain",
    "costeq-multi",
    "tradition-statistical",
    "tradition-climate",
    "tradition-engineering",
    "tradition-rom",
    "tradition-hybrid",
    "tradition-dd-forecasting",
    "secondary-tradition-statistical",
    "secondary-tradition-engineering",
    "de_na",
    "exclude-no-lsm-hydrological-model",
    "exclude-no-lsm-climate-model",
    "exclude-no-lsm-ecosystem-model",
    "exclude-no-lsm-regional-climate-model",
    "exclude-no-surrogate-uses-lsm-output",
    "exclude-no-surrogate-response-surface",
    "exclude-insufficient-information",
    "motivation-reduce-runs",
    "motivation-enable-infeasible",
    "motivation-fixed-budget",
    "motivation-throughput",
    "motivation-method-enabler",
    "motivation-accuracy",
    "motivation-interpretability",
    "motivation-usability",
    "spinup",
    "deposit-output",
    "deposit-ensemble",
    "deposit-ensemble-full",
    "ntne_comparable",
}

INTEGER_FIELDS = {"year", "nt_runs", "nt_extra_runs", "ne_runs"}


def _parse_cell(value):
    if pd.isna(value) or str(value).strip() == "":
        return None
    s = str(value).strip()
    if s.startswith("["):
        try:
            parsed = ast.literal_eval(s)
            if isinstance(parsed, (list, tuple)):
                return [str(v).strip() for v in parsed]
            return [str(parsed).strip()]
        except (ValueError, SyntaxError):
            inner = s.strip("[]")
            return [v.strip().strip("'\"") for v in inner.split(",") if v.strip()]
    if "," in s:
        return [v.strip() for v in s.split(",") if v.strip()]
    return [s]


def _coerce_bool(value):
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    if isinstance(value, bool):
        return value
    s = str(value).strip().lower()
    if s in {"true", "yes", "1", "t", "y"}:
        return True
    if s in {"false", "no", "0", "f", "n", "nr", "not reported", ""}:
        return False
    return None


def _parse_scalar(value):
    return None if pd.isna(value) or str(value).strip() == "" else str(value).strip()


def parse_field(col: str, value):
    """Parse one raw CSV cell of column ``col`` as ``load_corpus`` does."""
    if col in BOOLEAN_FIELDS:
        return _coerce_bool(value)
    if col in INTEGER_FIELDS:
        return None if pd.isna(value) or str(value).strip() == "" else int(value)
    if col in SCALAR_FIELDS:
        return _parse_scalar(value)
    if col in LIST_FIELDS:
        return _parse_cell(value)
    raise ValueError(f"column {col!r} has no type in utils.py")


def load_corpus(filepath: str) -> pd.DataFrame:
    # Only an empty cell is missing: `NA` (not applicable) is a charted value.
    df = pd.read_csv(filepath, dtype=str, keep_default_na=False, na_values=[""])

    for col in df.columns:
        df[col] = df[col].apply(lambda v, c=col: parse_field(c, v))
        if col in BOOLEAN_FIELDS:
            df[col] = df[col].astype(pd.BooleanDtype())
        elif col in INTEGER_FIELDS:
            df[col] = df[col].astype(pd.Int64Dtype())

    return df


def normalise_primary_use_case(lst):
    if lst:
        return normalise_use_case(lst[0])
    return "Other"


def normalise_primary_surr_family(lst):
    if lst:
        return normalise_surr_family(lst[0])
    return "Other"


def normalise_all_use_cases(lst):
    if not lst:
        return ["Other"]
    out = []
    for v in lst:
        c = normalise_use_case(v)
        if c not in out:
            out.append(c)
    return out


def normalise_all_surr_families(lst):
    if not lst:
        return ["Other"]
    return [normalise_surr_family(v) for v in lst]


def papers_per_use_case(df: pd.DataFrame) -> pd.Series:
    """Number of papers in each use-case group."""
    counts = pd.Series(0, index=USE_CASE_ORDER, dtype=int)
    for lst in df["use_case"].apply(normalise_all_use_cases):
        for uc in set(lst):
            if uc in counts.index:
                counts[uc] += 1
    return counts
