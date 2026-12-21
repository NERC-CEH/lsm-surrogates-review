# Charting codebook

Definitions and coding rules for the charting data of the scoping review *Data-driven surrogate modelling for land surface models and computational sustainability*.
The codebook was developed during charting, recording rules as they were needed (see the review protocol, "Content analysis").
Studies are cited by their charting key, e.g. `Ajami2014`.

Each included study was charted in its own Markdown file, with a YAML header of structured fields and free-text sections following the charting template (`templates/Template.md`).
Tags were written into the free text.
The free-text notes themselves are not deposited.

## Value conventions

| Value | Meaning |
|---|---|
| `NR` | Not reported by the study. In booleans, `NR` and "not reported" read as `false`. |
| `NA` | Not applicable to the study; kept as a value. |
| empty | In booleans: not applicable (read as missing, not false). Elsewhere: not charted. |
| `true` / `false` | Booleans; the template's Y / N. |

## `Table.csv` columns

Structured fields keep their names, except that the charting key is in `name`.
Each tag becomes a boolean column, `true` when the study carries the tag:

| Tag | Column |
|---|---|
| `#tradition/x` | `tradition-x` |
| `#tradition-secondary/x` | `secondary-tradition-x` |
| `#motivation/x` | `motivation-x` |
| `#costeq/x` | `costeq-x` |
| `#deposit/x` | `deposit-x` |
| `#spinup` | `spinup` |
| `#dispexp/displacement`, `#dispexp/expansion` | `displacement`, `expansion` |
| `#dispexp/indeterminate` | `de_indeterminate` |
| `#dispexp/offaxis/x` | `offaxis_x` (hyphens become underscores) |

`de_na` is a consistency check that is `false` for every study.
The `exclude-*` columns are `false` throughout.

## Structured fields

Type is the YAML shape in the charting files: **scalar**, **boolean**, **integer** or **list**.

### Bibliographic

`citekey`, `title`, `authors`, `journal`, `year`, `citation`, `abstract` were imported from the bibliography, not charted; `title` and `authors` are single strings.
Only `year`, `title` and `authors` are exported; full bibliographic records for every study, included or excluded at full text, are in the accompanying BibTeX file (`corpus.bib`), keyed by `name`.

### Context (DC1–DC2)

| Field | Type | Meaning and rule |
|---|---|---|
| `author_region` | list | Regions of the authors' affiliations, one entry per distinct region (e.g. `USA`, `China`, `Europe`, `UK`). |
| `publication_type` | scalar | `article`, `conference_proceedings`, `letter`, `technical note`, `technical advance`. |
| `lsm` | scalar | The host LSM, by canonical name (`NCAR CLM`, `E3SM-ELM`, `Noah`, `JULES`, …). `New/bespoke model` when the host is structurally different from any named LSM (e.g. a simplified model with its own process structure, such as sELM); a component re-implemented with the same equations as a named LSM's module is charted as that LSM, with the module in `lsm_component`. `Multiple (intercomparison)` when the study spans several LSMs as an intercomparison, and `A + B` when two named LSMs are treated separately. |
| `lsm_component` | scalar | The part of the LSM the surrogate stands in for: `whole model`, or the component (`soil moisture`, `hydrology`, `fire`, `carbon`, …). |
| `lsm_region` | list | Geographic region of the LSM application (`global`, a country or region, `various`). |
| `lsm_land_cover` | scalar | Land-cover type(s) of the application (`various`, `forest`, `agriculture`, …). |
| `lsm_domain` | scalar | Spatial scale: `single site`, `multi site`, `single basin`, `multi basin`, `regional`, `global`. Grouped for analysis into single site, multi site, regional/basin and global. |

### Application (DC3)

| Field | Type | Meaning and rule |
|---|---|---|
| `use_case` | list | The workflow the surrogate is embedded in; see *Use case* below. |
| `surrogate_is_coupled` | boolean | The surrogate runs online inside *any* host model's computational loop at runtime (the LSM itself, or another model it is coupled to), rather than offline. A study that builds the surrogate to the host model's interface with coupling as its explicit aim is charted as coupled even if the paper itself runs it offline (Zhu2022). |

### Surrogate and training (DC5–DC6)

| Field | Type | Meaning and rule |
|---|---|---|
| `surr_model_family` | list | Surrogate family, grouped for analysis into Gaussian process, finite basis, shallow ML, deep learning and physics-based. Lists every family the study uses; a composite (e.g. PCE + GP) lists both. `Multiple (comparison)` is added when comparing families is an aim of the study. |
| `surr_is_data_driven` | boolean | The surrogate's free parameters are selected predominantly by algorithmic fitting to data, rather than by manual tuning or analytical approximation (the review's definition of a data-driven surrogate). |
| `surr_is_interpolation` | boolean | The fitted surrogate exactly interpolates its training data, e.g. a GP with no nugget. Not used in the analysis. |
| `bespoke_training_data` | boolean | Training data were produced specifically for training or calibrating this surrogate. |
| `data_sources` | list | Where training data came from: `LSM runs`, `LSM component runs`, `LSM spin-up`, `hydrological model runs`, `ground-based observations`, `meteorological observations`, `EO`, `microwave EO`, `reanalysis`, `model-observation data products`, `wildfire data`, `synthetic data`. |
| `dataset_size` | scalar | Size of the training set as charted (numeric, a range, or `NR`). **Not** a reliable proxy for `N_T`: it may hold the full ensemble rather than the training split, a spatial sample count, `N_E`, or the final rather than total adaptive budget. |
| `nt_runs` | integer | `N_T` as defined under `#costeq/*` below. |
| `nt_extra_runs` | integer | Full-model runs in the workflow beyond `nt_runs`: screening, validation, exploratory, failed or discarded runs. `0` when none are reported. |
| `ne_runs` | integer | Full-model runs the same analysis would need without the surrogate. See *Run counts* under `#costeq/*`. |
| `ntne_comparable` | boolean | `nt_runs` and `ne_runs` count the same unit, so their ratio estimates the relative cost of the training data. |
| `data_variables` | list | Key variables the surrogate is trained on or predicts. Not used in the analysis. |
| `training_algorithm` | scalar | Algorithm used to fit the surrogate (`ADAM`, `BFGS`, `Bayesian compressive sensing`, …), `NR` or `NA`. |
| `periodic_retraining` | boolean | The surrogate is trained many times rather than once (e.g. adaptive designs that refit after each batch of new model runs). Not used in the analysis. |
| `metrics` | list | Evaluation metrics reported (`RMSE`, `R squared`, `MAE/relative error`, …). |

### Hardware and software (DC9–DC10)

| Field | Type | Meaning and rule |
|---|---|---|
| `platform` | scalar | `HPC`, `Google Colab`, `HPC + laptop`, or `NR`. |
| `hardware` | list | `CPU`, `GPU`, or `NR`. |
| `languages` | list | Programming languages used (`python`, `Matlab`, `C/C++`, `R`, `Fortran`, …) or `NR`. |
| `software` | list | Key software packages (`scikit-learn`, `GEM`, `UQtoolkit`, …) or `NR`. |

### Reporting checklist (a–n)

All boolean.
Item wording follows the review protocol, which records the amendment admitting relative figures for j–l.

*Were the following described, in writing or via open-access source code, in sufficient detail to reproduce the work, specifically for the purpose of estimating energy/carbon costs?*

| Field | Item |
|---|---|
| `a_architecture` | Surrogate model architecture. |
| `b_data` | Acquisition/production of training data. |
| `c_training` | Training/calibration of the surrogate. |
| `d_application` | Application of the surrogate to produce the reported results. |
| `e_hardware` | Hardware used. |
| `f_software` | Key software used, including versions. |

*Were any of the following comparisons with a non-surrogate comparator or baseline made?*

| Field | Item |
|---|---|
| `g_speed_comparison` | Speed of model evaluation. |
| `h_optimisation_comparison` | Use/optimisation of available resources. |
| `i_resources_comparison` | Overall resource requirements (memory, number of processors, category of device). |

*Did the study report quantitative metrics from which energy/carbon use, absolute or relative to a non-surrogate baseline, might be inferred, for:*

| Field | Item |
|---|---|
| `j_data_metrics` | Training-data acquisition/production. |
| `k_training_metrics` | Training/calibration. |
| `l_application_metrics` | Inference/application. |

*Energy/carbon focus:*

| Field | Item |
|---|---|
| `m_energy_carbon` | The study directly estimates energy or carbon use for any relevant step or piece of infrastructure. |
| `n_datacentre_region` | A data-centre region is reported, or there is enough information to locate the HPC facilities used. |

A named facility or supercomputer without a CPU, node or core specification counts for `n_datacentre_region`, not `e_hardware` (Dagon2020, Elkouk2025, Mueller2015).
An acknowledged facility counts as named.

## The three axes

Tradition, motivation and use case each answer one question, and are meant to be orthogonal: a tag whose value would change with the choice of counterfactual, rather than with the workflow itself, is on the wrong axis.

| Axis | Question | Recorded as |
|---|---|---|
| Tradition | *How* is the surrogate built; which lineage does it draw on? | `#tradition/*` |
| Motivation | *Why* did the authors reach for a surrogate? | `#motivation/*` |
| Use case | *What workflow* is the surrogate embedded in? | `use_case` field |

### Use case

**Rule: tag what the surrogate itself does** — not what the surrounding system does, not how the surrogate was built, and not the outcome it achieves.

| Aspect of the study | Where it is charted |
|---|---|
| "the surrogate is more accurate than the incumbent" | `#motivation/accuracy` |
| "the surrogate's own weights are fitted end-to-end / by differentiable programming" | `#tradition/*` (fitting the surrogate is building it, not a workflow) |

Values fall into two mutually exclusive groups; a study may carry several values within its group.

**Analysis & tuning** — the object of interest is the process model; the surrogate stands in for it to analyse or improve it.

| Value | Meaning |
|---|---|
| `sensitivity analysis` | Surrogate used to apportion output variance to inputs. |
| `uncertainty quantification` | Surrogate used to propagate or sample uncertainty (e.g. MCMC posterior sampling). |
| `parameter calibration` | Surrogate used to estimate the *host model's* parameters. |
| `state optimisation` | Surrogate is the vehicle of a state inversion: the cheap forward operator inside a state-estimation / data-assimilation loop. Not used when a separate DA engine does the inversion and the surrogate is only a coupled forward component. |
| `design/scenario optimisation` | Surrogate searched over designs or scenarios rather than model parameters. |

**Model replacement** — the object of interest is the model's output; the surrogate takes over part or all of producing it.

| Value | Meaning |
|---|---|
| `faster prediction` | Surrogate replaces the model for cheaper standalone prediction. |
| `speed up solver` | Surrogate accelerates an inner numerical solver. |
| `reduce spin-up time` | Surrogate shortcuts model spin-up. |
| `general-purpose emulator` | Reusable emulator not tied to one downstream task. |
| `online coupled surrogate` | Surrogate replaces or augments a component inside *the LSM's own* computational loop. Implies `surrogate_is_coupled: true`; a surrogate coupled only to another model (e.g. an LSM emulator driving an erosion model) is not this. |

Values outside these lists fall into "Other" in the figures.

### `#tradition/*`

Each study carries exactly one primary tradition tag, which decides its section in the review and its tradition count.
A study whose workflow genuinely spans two traditions also carries one `#tradition-secondary/*` tag (e.g. `#tradition-secondary/engineering`), mentioned in the review but not counted.

| Tag | Definition |
|---|---|
| `#tradition/statistical` | Statistical emulation (DACE, BACCO): the simulator is treated as an unknown function and the surrogate is fitted once to a designed set of runs, then used. The tradition's founding emphasis is a calibrated uncertainty (extending to Kennedy–O'Hagan calibration), but membership is by workflow: a one-shot fit is statistical whatever the surrogate family. A design chosen by another algorithm followed by a single fit (e.g. Calibrate–Emulate–Sample) is one-shot. |
| `#tradition/engineering` | Engineering design optimisation: the surrogate is refitted within the procedure on new full-model runs that the procedure chooses (where to run, not only how many), to locate an optimum or posterior (ASMO and relatives) or to improve its own accuracy by sequential design. History matching in waves is statistical primary, engineering secondary. |
| `#tradition/rom` | Reduced-order modelling: the model state is projected onto a lower-dimensional subspace (POD/EOF, or an autoencoder), most often to make data assimilation tractable. |
| `#tradition/climate` | Climate emulation: a reduced-form model, often retaining mechanistic structure, calibrated to reproduce selected behaviour of a more complex model at far lower cost (MAGICC, FaIR). Defined by its relationship to the target, not the fitting technique. |
| `#tradition/hybrid` | Hybrid modelling: the process model is retained and a data-driven component operates inside its computational loop, whatever it is trained on (model output, high-fidelity simulation, observations, or a mix). An observation-only model is out of scope; see `#exclude/*`. |
| `#tradition/dd-forecasting` | Data-driven forecasting: an autoregressive surrogate advances the model state, `(x_t, u_t) ↦ x_{t+1}`, aiming to replace the model for forecasting; in scope only when trained on output of a specific LSM. |

For the other traditions, classify by where the method's ideas come from, not by the surrogate family and not by the use case.
When method and aim point to different traditions, the method decides (a neural network fitted to a fixed ensemble of LSM runs is statistical even when the aim is a general-purpose emulator, as in Lu2019a).
Hybrid is a placement (inside the loop), so a component built in another lineage's style but deployed inside the loop is `hybrid`.

### `#motivation/*`

The authors' *stated* reasons for using a surrogate or hybrid model.
Only motivations that are explicit, or unambiguous from context (e.g. Bayesian MCMC with a global LSM is unambiguously infeasible without a surrogate), are tagged; a motivation the paper does not give is not inferred.
A study carries every motivation that applies.

**Cost / speed**

| Tag | Definition |
|---|---|
| `#motivation/reduce-runs` | Reducing the number of full-model runs is a stated aim. Co-occurs with `enable-infeasible` or `fixed-budget` where those also apply. |
| `#motivation/enable-infeasible` | Make feasible an analysis that is infeasible or prohibitive with the full model ("infeasible", "prohibitive", "intractable", or run counts that cannot be afforded). A binary barrier, not a matter of degree. |
| `#motivation/fixed-budget` | Get a better result (better-converged optimum or posterior) from a fixed, limited budget of full-model runs. |
| `#motivation/throughput` | Fast repeated or online evaluation: per-call cost paid many times, e.g. coupling into a larger model, inner-loop acceleration, interactive tools. |

**Non-cost**

| Tag | Definition |
|---|---|
| `#motivation/accuracy` | Better predictive skill or fidelity than the incumbent process representation. |
| `#motivation/interpretability` | Process understanding or insight as an end: factor separation, attribution, an integrative view of model behaviour. |
| `#motivation/method-enabler` | Remove a methodological obstacle to the chosen method: no adjoint or gradient, non-differentiability or discontinuities, model crashes; or unlock a capability such as differentiability. |
| `#motivation/usability` | Lower barriers for people: fewer specialist skills, easier to run or deploy, actionable for stakeholders. |

## `#spinup`

The study explicitly presents the cost of model spin-up (equilibration) as a large or problematic burden.
It is orthogonal to the motivation tags and to the use case: most `#spinup` studies target something else (calibration, SA, UQ) and cite spin-up as what makes the full model too expensive.
`use_case: reduce spin-up time` is different: the surrogate itself targets spin-up.
A study that merely reports a spin-up length, without framing it as a problem, is not tagged.

## `#deposit/*`

Whether the study makes LSM output public, and how much of it.
A study carries at most one tag; no tag means no LSM output is public (code, parameters, inputs or figure data only, output "on request", or no statement).

| Tag | Definition |
|---|---|
| `#deposit/ensemble-full` | Every training run, as the model wrote it: the model's own output files (e.g. CLM history files, the archive of an IFS experiment), not reduced to the study's variables, sites or aggregates. Which variables and frequencies the run saved does not matter. |
| `#deposit/ensemble` | Every training run, reduced to the variables, sites or aggregates the study needed. |
| `#deposit/output` | Some LSM output, but not the training runs (e.g. only the reference and calibrated runs, or coupled simulations). |

- *Training runs* are the LSM runs the surrogate was trained or calibrated on, whoever made them (Breda2024 trains on Earth2Observe output) and however many there are (Wesselkamp2025 trains on one long run per resolution).
- Any public location counts, archival or not (Ricciuto2018 and Karagiannis2022 deposit on GitHub).
- Judged by what the deposit holds, not by the availability statement: a "data" deposit may hold only scripts (Elkouk2025's first version), and one cited for code may hold the training data (Zhu2022, Li2023a). Where a deposit points to an archive the paper does not cite, that archive was found and checked (Tang2025a).

## `#dispexp/*` — computational displacement vs expansion

*What does the surrogate do to the computational budget of the science being done?*
Every included study carries exactly one tag.
Not used in any figure, table or count; an interpretive lens in the review's discussion, read off the use case and stated motivations.

| Tag | Definition |
|---|---|
| `#dispexp/displacement` | The surrogate does an existing, bounded computation more cheaply; same task, same result. |
| `#dispexp/expansion` | The surrogate makes feasible a task that was computationally prohibitive with the full model. |
| `#dispexp/indeterminate` | On the cost axis (the paper argues cost or feasibility) but the reporting does not decide between displacement and expansion, or the demonstrated task and the stated target application decide differently. |
| `#dispexp/offaxis/skill-surrogate` | Observation-trained *replacement* of a model or component, deployed for skill rather than efficiency; cost effect unknown. |
| `#dispexp/offaxis/augmentation` | A data-driven component run *on top of* the full model, which removes nothing: an additive correction, or a state update that overwrites the model's own output while the model's own calculation still runs. Can only add cost. |
| `#dispexp/offaxis/methods` | No deployed use case; the surrogate is the object of study (methods or intercomparison). |

Rules:

1. Multi-evaluation analysis enabled (calibration, SA, UQ, ensemble or variational DA) → expansion; a single bounded computation replaced (an online component, a spin-up, a forward or solver pass) → displacement.
2. Replacement and augmentation are tagged separately: a replacement could lower cost, an augmentation cannot.
3. A surrogate trained on the model's own output to reproduce it is displacement.
4. Studies not about cost are `offaxis/*`.

## `#costeq/*` — cost-framework reporting

The cost of an external surrogate workflow decomposes as

$$C_{\text{total}} = N_T \cdot C_M + C_{\text{train}} + N_E \cdot C_S$$

| Term | Meaning |
|---|---|
| `N_T` | Number of full-model runs used to generate training data. |
| `C_M` | Cost of one full-model evaluation (any reasonable metric; typically wall-clock or CPU time). |
| `C_train` | Cost of fitting the surrogate. |
| `N_E` | Number of surrogate evaluations in the downstream analysis. |
| `C_S` | Cost of one surrogate evaluation. |

The tags record whether each term can be determined from the study.
A term is tagged only when the study gives a quantitative value; qualitative statements ("orders of magnitude faster", "several hours per simulation") do not count.

| Tag | Definition |
|---|---|
| `#costeq/nt` | `N_T` determinable. |
| `#costeq/nt_partial` | `N_T` only partially or ambiguously reported, e.g. an adaptive design whose total run budget is stated but whose relationship to a static training set is unclear. |
| `#costeq/ne` | `N_E` determinable. |
| `#costeq/ne_partial` | `N_E` only partially or ambiguously reported, e.g. the sampler or design is described but the evaluations consumed are not stated. |
| `#costeq/cm` | `C_M` determinable. |
| `#costeq/ctrain` | `C_train` determinable. |
| `#costeq/cs` | `C_S` determinable. |
| `#costeq/multi` | The study contains several distinct surrogate workflows, each with its own cost profile (e.g. an SA surrogate followed by a separate calibration surrogate). |
| `#costeq/na` | The decomposition cannot apply because there is no `N_T · C_M` term: the training data did not come from the model being emulated (observations, or a different model's output). A surrogate trained on *archived* runs of the model it emulates is not `na`, even though no new runs were commissioned. Carried alone; these studies are excluded from the denominator of the review's cost-coverage figure. |

`nt` and `nt_partial` (likewise `ne` and `ne_partial`) are mutually exclusive.

Counting rules:

- `N_T` counts runs that produced usable training data; crashed or failed runs are excluded.
- `N_T` counts model integrations, not training samples: many grid cells or time steps from a few runs are a sample count.
- Screening or sensitivity-analysis runs that precede the main ensemble are not counted in `N_T`; where reported, they are in `nt_extra_runs`.
- Adaptive designs: `N_T` is the total run budget, and `C_train` recurs per iteration.

### Run counts (`nt_runs`, `nt_extra_runs`, `ne_runs`)

These fields, and `ntne_comparable`, are set only for studies tagged both `#costeq/nt` and `#costeq/ne`, so that `N_T/N_E` can be computed from the charting data.

- `ne_runs` counts parameter sets, not surrogate calls: one full-model run yields every output, so per-output surrogates are not multiplied.
- Several downstream analyses (e.g. history matching then Monte Carlo filtering) are summed when each would be a separate full-model analysis.
- Where the study states a counterfactual run count, or a count is ambiguous, the lower reading is taken.
- Per-site or per-grid-cell designs: both counts per site/cell, or both global, never mixed. Spatially independent per-cell chains are taken to share global runs (Chen2023, Xu2022).
- `ntne_comparable: false` where the counts cannot be put in the same unit (Baker2022), where there is no full-model counterfactual (Sheikholeslami2019: the surrogate imputes crashed runs), or where the training runs are of other models (Tang2025).

### Energy-table selection

A study is costed in the review's illustrative energy and carbon table when it carries both `#costeq/nt` and `#costeq/cm`, or when the authors state a total cost for the full-model runs they produced (e.g. core-hours, or cores × wall-clock).
Only runs the study itself produced count: archived or borrowed runs, and costs quoted from earlier studies, do not.
Where the processor is not named, per-core power falls back to a generic 10 W; where the facility is not named, the grid region is the authors' country.
Studies that meet the tag rule but cannot be costed are listed, with the reason, in the inputs to the energy table.

## `#exclude/*`

Studies excluded at full text carry one tag naming the eligibility criterion failed, optionally with a sub-reason.
Sub-reasons are not exhaustive.
Each study is tagged by the first criterion it fails, in the protocol's order.
These tags are recorded with the screening records (`bibliography/records.csv`), not in `Table.csv`.

| Tag | Criterion and meaning |
|---|---|
| `#exclude/no-lsm` | Context criterion: no LSM in a substantive role. Sub-reasons: |
| `#exclude/no-lsm/climate-model` | The model is a climate model or GCM. |
| `#exclude/no-lsm/regional-climate-model` | The model is a regional climate model. |
| `#exclude/no-lsm/hydrological-model` | The model is a hydrological model from outside the LSM literature. |
| `#exclude/no-lsm/ecosystem-model` | The model is an ecosystem or terrestrial-biosphere model from outside the LSM literature. |
| `#exclude/no-surrogate` | Concept criterion: no surrogate or hybrid model of an LSM or LSM component. Sub-reasons: |
| `#exclude/no-surrogate/uses-lsm-outputs` | LSM output is used as input to an ML model rather than being emulated (e.g. gap-filling or downscaling a satellite product with LSM output as a feature). |
| `#exclude/no-surrogate/response-surface` | A response surface or variogram is fitted to model runs and interrogated directly (VARS), not used to replace model evaluations. |
| `#exclude/insufficient-information` | Not enough methodological detail to apply the criteria. |
| `#exclude/not-found` | Full text could not be retrieved. |

Boundary rules:

- **Is it an LSM?** Decided by the model's home literature as presented in the study, not by its structure. Structurally LSM-like models from other communities (VIC and other distributed hydrological models, DALEC and other ecosystem carbon models) are excluded, because the search does not cover their literatures.
- **What is substituted?** The model a surrogate stands in for must be an LSM, an LSM component, or an integrated framework in which an LSM provides the land–atmosphere exchange (ParFlow.CLM, MESH/CLASS). A model that only receives LSM output as boundary conditions does not qualify (Pau2014: `no-lsm/hydrological-model`). Where the LSM is coupled to a simulated atmosphere, only a surrogate of the land component, taking the atmospheric state as input, qualifies; a surrogate of the coupled model as a whole does not, even for land-surface outputs (McNeall2016/2020: `no-lsm/climate-model`). Training-data provenance does not bear on eligibility (Gim2024, Bacour2019).
- **Observation-only models** with no defined relationship to an LSM are out of scope, even when they predict LSM quantities, unless embedded in an LSM as a hybrid.
- **Pre-built emulators.** A study that applies a surrogate built and described elsewhere, without describing it, fails the contribution criterion (develop or describe, and apply or evaluate).
