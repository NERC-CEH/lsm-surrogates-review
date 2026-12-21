# PRISMA-ScR flow diagram

Draws the PRISMA-ScR flow diagram and writes its counts as LaTeX macros.
Counts up to "reports sought" are entered in `config.toml`; the rest are counted from `../../bibliography/records.csv`.

Needs [uv](https://docs.astral.sh/uv/), [just](https://github.com/casey/just) and a TeX distribution with LuaLaTeX, `latexmk` and the `standalone` class, or Graphviz for PNG.

```sh
just        # write ../_outputs/prisma_diagram.pdf and prisma_counts.tex
just png    # PNG via Graphviz instead of PDF
uv run prisma_scr.py --help
```
