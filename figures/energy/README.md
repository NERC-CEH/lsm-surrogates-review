# Energy and carbon estimates

Generates Table 3 of the paper, the order-of-magnitude energy and carbon estimates for the land-model runs of the studies that can be costed.
The inputs, with a source for every hardware and grid value, are in `energy.toml`.
Appendix D of the paper describes the method.

Needs [uv](https://docs.astral.sh/uv/) and [just](https://github.com/casey/just).

```sh
just                                # write ../_outputs/tab3_energy_estimates.tex
uv run energy_estimates.py --help
```

`just` also prints a per-study breakdown, and checks the costed studies against `../charting/Table.csv` first.
