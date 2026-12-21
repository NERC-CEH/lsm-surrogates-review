# Figures, tables and corpus statistics

Generates Figures 2–5, 12 and 13, Table 4, and the corpus statistics quoted in the paper, from `Table.csv`.
`../../charting/codebook.md` defines its columns.

Needs [uv](https://docs.astral.sh/uv/) and [just](https://github.com/casey/just).

```sh
just        # write everything to ../_outputs/
just test   # check the field types against Table.csv and the codebook
```

To generate one output, `uv run figures COMMAND Table.csv`:

| Command | Output | In the paper |
| --- | --- | --- |
| `fig2` | `fig2_temporal_overview.pdf` | Figure 2 |
| `fig3` | `fig3_usecase_spine.pdf` | Figure 3 |
| `fig4` | `fig4_reporting_scorecard.pdf` | Figure 4 |
| `fig5` | `fig5_cost_coverage.pdf` | Figure 5 |
| `fig12` | `fig12_family_usecase_heatmap.pdf` | Figure 12 |
| `fig13` | `fig13_motivation_usecase_heatmap.pdf` | Figure 13 |
| `tab4` | `tab4_corpus_overview.tex` | Table 4 |
| `counts` | `corpus_counts.tex`, as LaTeX macros | Statistics in the text |
| `motivations` | `motivation_temporal.pdf` | Not used |

`uv run figures COMMAND --help` lists the options, including `-f png` for raster output.
