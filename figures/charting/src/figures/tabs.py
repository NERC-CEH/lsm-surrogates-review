from pathlib import Path

import pandas as pd

from figures.utils import (
    MOTIVATION_GROUPS,
    SURR_FAMILY_ORDER,
    normalise_all_subtags,
    normalise_surr_family,
)

FALLBACK_LABEL = "---"

# Charting `lsm` values shown under the short names the paper uses.
LSM_LABELS = {
    "E3SM-ELM": "ELM",
    "NCAR CLM": "CLM",
    "CTSM": "CLM",
}


def _latex_escape(text: str) -> str:
    """Escape the LaTeX special characters that occur in free-text fields."""
    replacements = {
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
    text = text.replace("\\", replacements["\\"])
    for ch, repl in replacements.items():
        if ch == "\\":
            continue
        text = text.replace(ch, repl)
    return text


def _normalise_families(raw_list) -> str:
    """Map a paper's surrogate-family list to unique canonical categories."""
    if not raw_list:
        return "---"
    items = [
        part.strip()
        for cell in raw_list
        for part in str(cell).split(",")
        if part.strip()
    ]
    seen = []
    for item in items:
        cat = normalise_surr_family(item)
        if cat not in seen:
            seen.append(cat)
    ordered = [c for c in SURR_FAMILY_ORDER if c in seen]
    ordered += [c for c in seen if c not in ordered]
    return ", ".join(ordered)


def _use_cases(raw_list) -> str:
    """Canonical, deduped, ordered use-case sub-tags for one paper."""
    tags = normalise_all_subtags(raw_list)
    return ", ".join(tags) if tags else FALLBACK_LABEL


def _motivations(row) -> str:
    """Short labels of every True motivation, Cost/speed first then Non-cost."""
    labels = [
        label
        for _group, items in MOTIVATION_GROUPS.items()
        for col, label in items
        if row.get(col) is True
    ]
    return ", ".join(labels) if labels else FALLBACK_LABEL


def tab4_corpus_overview(
    df: pd.DataFrame,
    outfile: str = "tab4_corpus_overview.tex",
) -> None:
    """Overview of the corpus, one row per paper (Table 4)."""
    df = df.copy()
    df["_author_lower"] = df["name"].str.lower()
    df = df.sort_values(["year", "_author_lower"]).drop(columns=["_author_lower"])

    col_widths = [0.16, 0.24, 0.24, 0.14, 0.10]
    headers = [
        "Citation",
        "Use-case",
        "Motivations",
        "Surrogate family",
        "Target LSM",
    ]

    ncols = len(headers)
    col_spec = "@{}" + " ".join(rf"p{{{w}\linewidth}}" for w in col_widths) + "@{}"
    header_row = " & ".join(headers) + r" \\"
    caption = (
        r"\caption{Overview of the corpus papers: use-case workflow, motivations, "
        r"surrogate family, and target land-surface model. Surrogate families "
        r"follow the canonical groupings used throughout; papers comparing "
        r"several families list each, and papers carrying several use-cases or "
        r"motivations list each.}"
    )

    lines = [
        r"\begingroup",
        r"\small",
        r"\setlength{\emergencystretch}{2em}",
        r"\begin{longtable}{" + col_spec + r"}",
        caption,
        r"\label{tab-corpus-overview} \\",
        r"\toprule",
        header_row,
        r"\midrule",
        r"\endfirsthead",
        rf"\multicolumn{{{ncols}}}{{c}}{{\tablename\ \thetable\ -- \textit{{continued}}}} \\",
        r"\toprule",
        header_row,
        r"\midrule",
        r"\endhead",
        rf"\midrule \multicolumn{{{ncols}}}{{r}}{{\textit{{continued on next page}}}} \\",
        r"\endfoot",
        r"\bottomrule",
        r"\endlastfoot",
    ]

    for _, row in df.iterrows():
        citekey = row["name"]
        lsm = LSM_LABELS.get(row["lsm"], row["lsm"]) if row["lsm"] else "---"
        cells = [
            r"\textcite{" + citekey + r"}",
            _use_cases(row["use_case"]),
            _motivations(row),
            _normalise_families(row["surr_model_family"]),
            _latex_escape(str(lsm)),
        ]
        lines.append(" & ".join(cells) + r" \\")
        lines.append(r"\addlinespace")

    lines += [r"\end{longtable}", r"\endgroup"]

    Path(outfile).write_text("\n".join(lines), encoding="utf-8")
    print(f"Table 4 saved to {outfile} ({len(df)} papers)")


