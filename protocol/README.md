# Protocol

Quarto source of the retrospective protocol, which amends the prospective protocol registered on OSF ([doi:10.17605/OSF.IO/PG7W4](https://doi.org/10.17605/OSF.IO/PG7W4)).
The rendered protocol is on Zenodo ([doi:10.5281/zenodo.25466919](https://doi.org/10.5281/zenodo.25466919)).

Needs [just](https://github.com/casey/just), [Quarto](https://quarto.org/) ≥ 1.8 and `curl`.

```sh
just   # render HTML and PDF into _output/
```

`just` first downloads the UKCEH logos and `apa.csl` from pinned commits (they are not covered by this repository's licenses).
Run it from inside `protocol/`: `quarto render` at the repository root rewrites the root `.gitignore`.
