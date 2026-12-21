#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["graphviz", "typer"]
# ///
"""Generate a PRISMA 2020 flow diagram from a TOML config file.

Usage:
    uv run prisma_scr.py [config.toml] [-o OUTPUT] [-f svg|pdf|png|tikz]

The svg, pdf and png formats need Graphviz to be installed.
"""

import csv
from enum import Enum
from pathlib import Path
import re
import tomllib

import graphviz
import typer

app = typer.Typer(context_settings={"help_option_names": ["-h", "--help"]})


class Format(str, Enum):
    svg = "svg"
    pdf = "pdf"
    png = "png"
    tikz = "tikz"


def main_node(dot, name, label, s):
    dot.node(
        name,
        label=label,
        shape="box",
        style="filled",
        fillcolor=s["main_fill"],
        fontcolor="black",
        fontname=s["font"],
        fontsize=str(s["fontsize"]),
        width=str(s["node_width"]),
        fixedsize="false",
        margin="0.15,0.10",
    )


def excl_node(dot, name, label, s):
    dot.node(
        name,
        label=label,
        shape="box",
        style="filled",
        fillcolor=s["excl_fill"],
        fontcolor="black",
        fontname=s["font"],
        fontsize=str(s["fontsize"]),
        width=str(s["excl_width"]),
        fixedsize="false",
        margin="0.15,0.10",
    )


def header_node(dot, name, label, s):
    dot.node(
        name,
        label=label,
        shape="box",
        style="filled",
        fillcolor=s["section_fill"],
        fontcolor=s["section_font_color"],
        fontname=s["font"],
        fontsize=str(s["fontsize"] + 1),
        width="1.1",
        fixedsize="false",
    )


def same_rank(dot, *names):
    with dot.subgraph() as sg:
        sg.attr(rank="same")
        for n in names:
            sg.node(n)


def _matches(tag: str, prefix: str) -> bool:
    return tag == prefix or tag.startswith(prefix + "/")


def count_corpus(cfg: dict, config_path: Path) -> dict:
    """Count included studies and exclusions from the screening records.

    Raises ``SystemExit`` listing every inconsistency found.
    """
    path = (config_path.parent / cfg["corpus"]["records"]).resolve()
    categories = cfg["eligibility"]["full_text_exclusions"]

    # A record found in several databases has one row for each.
    outcomes: dict[str, set[tuple[str, str]]] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["citekey"]:
                outcome = (row["screening"], row["reason"])
                outcomes.setdefault(row["citekey"], set()).add(outcome)

    errors = []
    counts = {c["tag"]: 0 for c in categories}
    n_included = n_not_retrieved = 0
    for citekey, found in sorted(outcomes.items()):
        if len(found) != 1:
            errors.append(f"{citekey}: rows disagree on the outcome: {sorted(found)}")
            continue
        ((screening, reason),) = found
        if screening == "included":
            n_included += 1
        elif screening == "not-retrieved":
            n_not_retrieved += 1
        elif screening == "excluded-full-text":
            hits = [c["tag"] for c in categories if _matches(reason, c["tag"])]
            if len(hits) == 1:
                counts[hits[0]] += 1
            else:
                errors.append(
                    f"{citekey}: expected one exclusion category for "
                    f"{reason!r}, got {hits or 'none'}"
                )
        else:
            errors.append(f"{citekey}: unexpected screening outcome {screening!r}")

    n_excluded = sum(counts.values())
    sought = cfg["screening"]["reports_sought"]
    total = n_included + n_excluded + n_not_retrieved
    if total != sought:
        errors.append(
            f"included ({n_included}) + excluded ({n_excluded}) + not retrieved "
            f"({n_not_retrieved}) = {total}, but reports_sought = {sought}"
        )

    if errors:
        raise SystemExit(f"{path.name} is inconsistent:\n  " + "\n  ".join(errors))

    return {
        "included": n_included,
        "full_text_exclusions": [
            {"reason": c["reason"], "tag": c["tag"], "n": counts[c["tag"]]}
            for c in categories
        ],
        "not_retrieved": n_not_retrieved,
    }


def _camel(text: str) -> str:
    """``"Web of Science"`` -> ``"WebOfScience"``; letters only, for macro names."""
    return "".join(w[:1].upper() + w[1:] for w in re.findall(r"[A-Za-z]+", text))


def count_rows(cfg: dict, counts: dict) -> list[tuple[str, str, int]]:
    """Every number in the diagram as ``(macro name, label, value)``."""
    idt = cfg["identification"]
    scr = cfg["screening"]
    rbs = idt.get("removed_before_screening", {})
    ft = counts["full_text_exclusions"]
    rows = [
        (f"Id{_camel(db['name'])}", f"Identified: {db['name']}", db["n"])
        for db in idt["databases"]
    ]
    rows += [
        ("IdTotal", "Identified: total", sum(db["n"] for db in idt["databases"])),
        (
            "RemovedDuplicates",
            "Removed before screening: duplicates",
            rbs.get("duplicates", 0),
        ),
        (
            "RemovedAutomation",
            "Removed before screening: automation tools",
            rbs.get("automation_tools", 0),
        ),
        (
            "RemovedOther",
            "Removed before screening: other",
            rbs.get("other_reasons", 0),
        ),
        ("Screened", "Records screened", scr["records_screened"]),
        (
            "ExclTitleAbstract",
            "Excluded at title/abstract",
            scr["excluded_title_abstract"],
        ),
        ("Sought", "Reports sought", scr["reports_sought"]),
        ("NotRetrieved", "Reports not retrieved", counts["not_retrieved"]),
        (
            "Assessed",
            "Reports assessed",
            scr["reports_sought"] - counts["not_retrieved"],
        ),
    ]
    rows += [
        (
            f"Excl{_camel(r['tag'].rsplit('/', 1)[-1])}",
            f"Excluded at full text: {r['reason']}",
            r["n"],
        )
        for r in ft
    ]
    rows += [
        ("ExclTotal", "Excluded at full text: total", sum(r["n"] for r in ft)),
        ("Included", "Studies included", counts["included"]),
    ]
    return [(f"prisma{name}", label, n) for name, label, n in rows]


def report(rows: list[tuple[str, str, int]]) -> str:
    """The counts as a table for the terminal, with the macro for each."""
    w_label = max(len(label) for _, label, _ in rows)
    return "\n".join(
        f"{label:<{w_label}}  {n:>5}  \\{macro}" for macro, label, n in rows
    )


def write_macros(rows: list[tuple[str, str, int]], path: Path) -> None:
    """Write one ``\\newcommand`` per count, for ``\\input`` into the paper."""
    lines = [
        "% Generated by figures/prisma/prisma_scr.py; do not edit by hand.",
        *(f"\\newcommand{{\\{macro}}}{{{n}}} % {label}" for macro, label, n in rows),
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")


def derive(cfg: dict, counts: dict) -> dict:
    """Compute every node label from the config."""
    idt = cfg["identification"]
    scr = cfg["screening"]

    grand_total = sum(db["n"] for db in idt["databases"])
    db_lines = "\n".join(f"• {db['name']}: **{db['n']}**" for db in idt["databases"])
    id_label = f"**{grand_total}** records identified\n\n{db_lines}"

    rbs = idt.get("removed_before_screening", {})
    n_dup = rbs.get("duplicates", 0)
    n_auto = rbs.get("automation_tools", 0)
    n_other = rbs.get("other_reasons", 0)
    n_removed = n_dup + n_auto + n_other
    removed_lines = []
    if n_dup:
        removed_lines.append(f"• Duplicates: **{n_dup}**")
    if n_auto:
        removed_lines.append(f"• Automation tools: **{n_auto}**")
    if n_other:
        removed_lines.append(f"• Other: **{n_other}**")
    removed_label = f"**{n_removed}** records removed before screening\n\n" + "\n".join(
        removed_lines
    )

    ft_excl = counts["full_text_exclusions"]
    n_ft_excl = sum(r["n"] for r in ft_excl)
    ft_lines = "\n".join(f"• {r['reason']}: **{r['n']}**" for r in ft_excl)
    ft_excl_label = f"**{n_ft_excl}** reports excluded\n\n{ft_lines}"

    n_not_retrieved = counts["not_retrieved"]
    n_assessed = scr["reports_sought"] - n_not_retrieved

    return {
        "identified": id_label,
        "screened": f"**{scr['records_screened']}** records screened",
        "sought": f"**{scr['reports_sought']}** reports sought for retrieval",
        "assessed": f"**{n_assessed}** reports assessed for eligibility",
        "included": f"**{counts['included']}** studies included",
        "excl_removed": removed_label,
        "excl_ta": f"**{scr['excluded_title_abstract']}** records excluded",
        "excl_ft": ft_excl_label,
        "excl_notret": f"**{n_not_retrieved}** reports not retrieved",
        "n_not_retrieved": n_not_retrieved,
    }


def _gv_label(text: str) -> str:
    """Convert **bold** / bullet markers and newlines to a Graphviz HTML label."""
    lines = text.split("\n")
    html_lines = []
    for line in lines:
        esc = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        esc = re.sub(r"\*\*([^*]+)\*\*", r"<B>\1</B>", esc)
        html_lines.append(esc)

    result = ""
    for i, line in enumerate(html_lines):
        result += line
        is_bullet = line.lstrip().startswith("•")
        align = "LEFT" if is_bullet else "CENTER"
        result += f'<BR ALIGN="{align}"/>'
    return "<" + result + ">"


def build_graphviz(d: dict, cfg: dict, output_stem: str, fmt: str) -> Path:
    s = cfg["style"]

    dot = graphviz.Digraph(
        name="PRISMA",
        format=fmt,
        graph_attr={
            "rankdir": "TB",
            "splines": "ortho",
            "nodesep": "0.5",
            "ranksep": "0.3",
            "bgcolor": "white",
            "fontname": s["font"],
            "fontsize": str(s["fontsize"]),
            **({"dpi": "300"} if fmt == "png" else {}),
        },
        node_attr={"fontname": s["font"], "fontsize": str(s["fontsize"])},
        edge_attr={
            "color": "#333333",
            "fontname": s["font"],
            "fontsize": str(s["fontsize"]),
        },
    )

    header_node(dot, "hdr_id", "Identification", s)
    header_node(dot, "hdr_scr", "Screening", s)
    header_node(dot, "hdr_elig", "Eligibility", s)
    header_node(dot, "hdr_inc", "Included", s)

    dot.edge("hdr_id", "hdr_scr", style="invis")
    dot.edge("hdr_scr", "hdr_elig", style="invis")
    dot.edge("hdr_elig", "hdr_inc", style="invis")

    main_node(dot, "identified", _gv_label(d["identified"]), s)
    main_node(dot, "screened", _gv_label(d["screened"]), s)
    main_node(dot, "sought", _gv_label(d["sought"]), s)
    main_node(dot, "assessed", _gv_label(d["assessed"]), s)
    main_node(dot, "included", _gv_label(d["included"]), s)

    dot.edge("identified", "screened")
    dot.edge("screened", "sought")
    dot.edge("sought", "assessed")
    dot.edge("assessed", "included")

    excl_node(dot, "excl_removed", _gv_label(d["excl_removed"]), s)
    excl_node(dot, "excl_ta", _gv_label(d["excl_ta"]), s)
    excl_node(dot, "excl_ft", _gv_label(d["excl_ft"]), s)

    dot.edge("identified", "excl_removed", style="dashed", arrowhead="open")
    dot.edge("screened", "excl_ta", style="dashed", arrowhead="open")
    dot.edge("assessed", "excl_ft", style="dashed", arrowhead="open")

    if d["n_not_retrieved"]:
        excl_node(dot, "excl_notret", _gv_label(d["excl_notret"]), s)
        dot.edge("sought", "excl_notret", style="dashed", arrowhead="open")
        same_rank(dot, "sought", "excl_notret")

    same_rank(dot, "hdr_id", "identified", "excl_removed")
    same_rank(dot, "hdr_scr", "screened", "excl_ta")
    same_rank(dot, "hdr_elig", "assessed", "excl_ft")
    same_rank(dot, "hdr_inc", "included")

    out_path = dot.render(output_stem, cleanup=True)
    return Path(out_path)


_TEX_SPECIAL = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "#": r"\#",
    "_": r"\_",
    "$": r"\$",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def _tex_label(text: str) -> str:
    """Escape LaTeX specials and turn ``\\n`` breaks into TikZ ``\\\\``.

    Blank lines (from ``\\n\\n``) become extra vertical space rather than a
    bare ``\\\\`` on an empty line, which LaTeX rejects ("no line here to end").
    """
    rendered: list[tuple[int, str]] = []
    gap = 0
    for line in text.split("\n"):
        esc = "".join(_TEX_SPECIAL.get(ch, ch) for ch in line)
        esc = esc.replace("•", r"\textbullet{}")
        esc = re.sub(r"\*\*([^*]+)\*\*", r"\\textbf{\1}", esc)
        if not esc.strip():
            gap += 1
            continue
        rendered.append((gap, esc))
        gap = 0

    out = ""
    for i, (gap_before, esc) in enumerate(rendered):
        if i == 0:
            out = esc
        elif gap_before:
            out += rf"\\[{3 * gap_before + 2}pt] " + esc
        else:
            out += r"\\ " + esc
    return out


def build_tikz(d: dict, cfg: dict, output_stem: str, standalone: bool = True) -> Path:
    r"""Write a ``.tex`` PRISMA diagram.

    If not *standalone*, the host document must load ``xcolor``, ``tikz`` and
    ``\usetikzlibrary{positioning, arrows.meta}``.
    """
    s = cfg["style"]

    def hexcol(key):
        return s[key].lstrip("#")

    L: list[str] = []
    if standalone:
        L.append(r"\documentclass[border=6pt]{standalone}")
        L.append(r"\usepackage{xcolor}")
        L.append(r"\usepackage{tikz}")
        L.append(r"\usetikzlibrary{positioning, arrows.meta}")
        L.append("")
    else:
        L.append(
            r"% Requires in preamble: \usepackage{xcolor,tikz}"
            r" + \usetikzlibrary{positioning,arrows.meta}"
        )
        L.append("")
    L.append(f"\\definecolor{{prismaMain}}{{HTML}}{{{hexcol('main_fill')}}}")
    L.append(f"\\definecolor{{prismaExcl}}{{HTML}}{{{hexcol('excl_fill')}}}")
    L.append(f"\\definecolor{{prismaSection}}{{HTML}}{{{hexcol('section_fill')}}}")
    L.append("")
    L.append(r"\tikzset{")
    L.append(r"  font=\sffamily\small,")
    L.append(r"  main/.style={rectangle, draw=black, fill=prismaMain,")
    L.append(r"    align=left, inner sep=5pt, minimum height=12mm, text width=58mm},")
    L.append(r"  excl/.style={rectangle, draw=black, fill=prismaExcl,")
    L.append(r"    align=left, inner sep=5pt, minimum height=12mm, text width=58mm},")
    L.append(
        f"  hdr/.style={{rectangle, draw=black, fill=prismaSection,"
        f" text={s['section_font_color']},"
    )
    L.append(
        r"    align=center, inner sep=5pt, minimum height=12mm, text width=20mm,"
        r" font=\sffamily\bfseries\small},"
    )
    L.append(
        r"  flow/.style={-{Stealth[length=2mm]}, line width=0.8pt, draw=black!70},"
    )
    L.append(
        r"  side/.style={-{Latex[length=2.4mm, open]}, dashed,"
        r" line width=0.7pt, draw=black!70},"
    )
    L.append(r"}")
    L.append("")
    if standalone:
        L.append(r"\begin{document}")
    L.append(r"\begin{tikzpicture}[node distance=10mm and 18mm]")

    L.append(f"  \\node[main] (identified) {{{_tex_label(d['identified'])}}};")
    L.append(
        f"  \\node[main, below=of identified] (screened)"
        f" {{{_tex_label(d['screened'])}}};"
    )
    L.append(
        f"  \\node[main, below=of screened] (sought) {{{_tex_label(d['sought'])}}};"
    )
    L.append(
        f"  \\node[main, below=of sought] (assessed) {{{_tex_label(d['assessed'])}}};"
    )
    L.append(
        f"  \\node[main, below=of assessed] (included) {{{_tex_label(d['included'])}}};"
    )

    L.append(
        f"  \\node[excl, right=of identified] (exclRemoved)"
        f" {{{_tex_label(d['excl_removed'])}}};"
    )
    L.append(
        f"  \\node[excl, right=of screened] (exclTa) {{{_tex_label(d['excl_ta'])}}};"
    )
    L.append(
        f"  \\node[excl, right=of assessed] (exclFt) {{{_tex_label(d['excl_ft'])}}};"
    )
    if d["n_not_retrieved"]:
        L.append(
            f"  \\node[excl, right=of sought] (exclNotret)"
            f" {{{_tex_label(d['excl_notret'])}}};"
        )

    L.append(r"  \node[hdr, left=of identified] (hdrId) {Identification};")
    L.append(r"  \node[hdr, left=of screened] (hdrScr) {Screening};")
    L.append(r"  \node[hdr, left=of assessed] (hdrElig) {Eligibility};")
    L.append(r"  \node[hdr, left=of included] (hdrInc) {Included};")

    L.append(r"  \draw[flow] (identified) -- (screened);")
    L.append(r"  \draw[flow] (screened) -- (sought);")
    L.append(r"  \draw[flow] (sought) -- (assessed);")
    L.append(r"  \draw[flow] (assessed) -- (included);")
    L.append(r"  \draw[side] (identified) -- (exclRemoved);")
    L.append(r"  \draw[side] (screened) -- (exclTa);")
    L.append(r"  \draw[side] (assessed) -- (exclFt);")
    if d["n_not_retrieved"]:
        L.append(r"  \draw[side] (sought) -- (exclNotret);")

    L.append(r"\end{tikzpicture}")
    if standalone:
        L.append(r"\end{document}")

    out_path = Path(output_stem).with_suffix(".tex")
    out_path.write_text("\n".join(L) + "\n")
    return out_path


@app.command()
def main(
    config: Path = typer.Argument(
        "config.toml",
        help="TOML config file",
        exists=True,
        file_okay=True,
        dir_okay=False,
    ),
    output: Path = typer.Option(
        "prisma_diagram", "--output", "-o", help="Output stem (no extension)"
    ),
    fmt: Format = typer.Option(Format.pdf, "--format", "-f", help="Output format"),
    macros: Path | None = typer.Option(
        None,
        "--macros",
        "-m",
        help="Also write the counts as LaTeX \\newcommand macros to this file.",
    ),
    standalone: bool = typer.Option(
        True,
        "--standalone/--no-standalone",
        help=(
            "TikZ only: emit a complete compilable document (default) or a"
            " fragment suitable for \\input{} in an existing document."
        ),
    ),
):
    with open(config, "rb") as f:
        cfg = tomllib.load(f)
    counts = count_corpus(cfg, config)
    rows = count_rows(cfg, counts)
    typer.echo(report(rows))
    if macros is not None:
        write_macros(rows, macros)
        typer.echo(f"Written: {macros}")
    d = derive(cfg, counts)
    if fmt is Format.tikz:
        out = build_tikz(d, cfg, str(output), standalone=standalone)
    else:
        out = build_graphviz(d, cfg, str(output), fmt.value)
    typer.echo(f"Written: {out}")


if __name__ == "__main__":
    app()
