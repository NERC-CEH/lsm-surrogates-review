# Data-driven surrogate modelling for land surface models

Data and code for the scoping review *Data-driven surrogate modelling for land surface models and computational sustainability: a scoping review*, by Marsh Rossney, Gouldsbrough, Blair, Lord, Friday and Widdicks (2026).

The review maps how data-driven surrogate and hybrid models have been used with land surface models, and what studies report about the computational cost of their workflows.
It covers 75 studies published between 2000 and 2025.

The various components of this project are published at the following locations:

| | DOI |
| --- | --- |
| Prospective protocol, registered on OSF before the review began | [10.17605/OSF.IO/PG7W4](https://doi.org/10.17605/OSF.IO/PG7W4) |
| Retrospective (amended) protocol, on Zenodo | [10.5281/zenodo.25466919](https://doi.org/10.5281/zenodo.25466919) |
| This repository (release 1.0), archived on Zenodo | [10.5281/zenodo.25459066](https://doi.org/10.5281/zenodo.25459066) |
| The review, as a preprint on EarthArXiv | [10.31223/X56N97](https://doi.org/10.31223/X56N97) |

## Contents

| Folder | Contents |
| --- | --- |
| [`bibliography/`](bibliography/) | Search results, screening outcomes and BibTeX for the studies assessed at full text |
| [`charting/`](charting/) | The codebook and charting template |
| [`figures/charting/`](figures/charting/) | The charting data (`Table.csv`) and the code for the figures, the corpus overview table and the statistics quoted in the paper |
| [`figures/energy/`](figures/energy/) | Inputs and code for the energy and carbon estimates |
| [`figures/prisma/`](figures/prisma/) | Code for the PRISMA-ScR flow diagram |
| [`figures/workflows/`](figures/workflows/) | TikZ source of the workflow diagrams |
| [`protocol/`](protocol/) | Quarto source of the retrospective protocol |

The raw database exports are not included because their terms of use do not allow redistribution.
The charting notes are not included because they quote the papers at length, and I'm not 100% sure whether publishing these would violate copyright (AI seems to think so).

## Reproducing the outputs

Needs [uv](https://docs.astral.sh/uv/), [just](https://github.com/casey/just) and a TeX distribution with LuaLaTeX, `latexmk`, TikZ and the `standalone` class.

```sh
just        # write every figure, table and count to figures/_outputs/
just test   # check the field types against Table.csv and the codebook
```

The `README.md` file in each folder describes things in more detail.

## Citation

**You should almost certainly cite the review itself,** which is currently available as a preprint on EarthArXiv:

> Marsh Rossney, J., Gouldsbrough, L., Blair, G. S., Lord, C., Friday, A. and Widdicks, K. (2026).
> Data-driven surrogate modelling for land surface models and computational sustainability: a scoping review.
> EarthArXiv (preprint).
> https://doi.org/10.31223/X56N97

```bibtex
@misc{MarshRossney2026,
  author    = {Marsh Rossney, Joe and Gouldsbrough, Lily and Blair, Gordon S. and Lord, Carolynne and Friday, Adrian and Widdicks, Kelly},
  title     = {Data-driven surrogate modelling for land surface models and computational sustainability: a scoping review},
  year      = {2026},
  publisher = {EarthArXiv},
  note      = {Preprint},
  doi       = {10.31223/X56N97},
}
```

In the (unlikely) event that you want to cite the data or code, please cite the [Zenodo record](https://doi.org/10.5281/zenodo.25459066).
You can also use the "cite this repository" button on GitHub, which pulls the same metadata from [`CITATION.cff`](CITATION.cff).

## Licence

The code in `figures/charting/`, `figures/energy/` and `figures/prisma/` is under the MIT licence.
Everything else, including `Table.csv`, is under [CC BY 4.0](LICENSE).

## Funding

This work was supported by the Engineering and Physical Sciences Research Council (EPSRC), grant no. EP/Z533774/1, *Reimagining digital research infrastructure in environmental science for a sustainable future*.

Further details can be found on the [UKRI Gateway to Research](https://gtr.ukri.org/find-research-and-innovation/project/754d7c12-8992-4e6c-8947-1a12e531a391).
