# Silicon, growth and carbon fixation in diatoms

This project began by asking whether public data could identify genes involved in diatom biosilicification. It then focused on whether silicon availability constrains growth and carbon fixation in *Thalassiosira pseudonana* CCMP1335, and whether a metabolic model or lightweight machine learning could make useful predictions from the available measurements. [Research findings](findings.md), [Research decision](DECISION.md)

**Final assessment.** The evidence supports retrospective analysis of silicon-limited growth and cellular silica. It does not support independently validated optimization of carbon fixation under silicon limitation. The growth prediction experiment supports additive regression as the benchmark for new treatment combinations. [Metabolic baseline](BASELINE.md), [Prediction results](RESULTS.md)

## Literature investigation

The bounded scoping review screened abstracts, followed citations and checked selected primary-paper sections, DOIs and dataset accessions. The final catalog has 30 DOI-deduplicated records, including four physiology and model follow-ups. Two still require full-text retrieval. Partial index access limits coverage. [Search log](SEARCH_LOG.md), [Paper catalog](PAPERS.csv), [Outstanding full texts](PAPERS_REQUIRED.csv)

Perturbation studies support distinct roles for silicon transporters in uptake and for proteins such as Silicanin-1 and dAnks in silica deposition or frustule architecture. Transcriptomics and proteomics can prioritize candidates for functional testing. Guillard’s batch data relate growth to initial dissolved silicon. Paasche’s chemostats relate steady-state growth to residual silicon and cellular silica. These assays provide complementary benchmarks with different exposure and measurement bases. [Literature synthesis](LITERATURE_SURVEY.md), [Gene catalog](GENE_DATABASE.csv), [Dataset catalog](DATASETS.csv), [Quantitative evidence](EVIDENCE.md)

## Metabolic model reproduction

COBRApy reproduced the published iTps1432 light-acclimation setup using flux balance analysis and parsimonious FBA. All three source SBML files returned zero growth with their stored uptake bounds. The replay applied the published constraints to in-memory copies and verified the source checksums. [Baseline methods and provenance](BASELINE.md#reproduction-of-the-published-light-acclimation-baselines)

| Acclimation (µmol photons m⁻² s⁻¹) | Published notebook growth (d⁻¹) | Local replay (d⁻¹) |
| ---: | ---: | ---: |
| 5 | 0.199290 | 0.199980 |
| 60 | 0.847011 | 0.849912 |
| 200 | 1.534409 | 1.539604 |

The replays agreed within 0.35% of the saved notebook values. The source of the remaining discrepancy is unresolved. The notebook’s exact SBML revisions and solver provenance are unavailable for comparison. The authors’ measured growth rates entered the nutrient uptake bounds, so these runs establish reproducibility of the setup. [Baseline results](BASELINE.md), [Model sources](models/SOURCE.md)

## Machine learning

BCO-DMO 746398 provided 38 usable growth observations from 45 rows. The predictors were temperature, irradiance, nominal CO₂ treatment and nitrate regime. The comparison used a training-set mean, additive ordinary least squares (OLS), additive ridge, and a ridge response surface with a squared temperature term and pairwise interactions. Ridge used a fixed penalty and scaling fitted on each training fold. The evaluation held out whole temperature blocks and, in a separate test, whole light × CO₂ × nitrate regimes. [Methods and fold-level results](RESULTS.md), [Input provenance](data/SOURCE.md)

| Model | Eight temperature blocks MAE / RMSE (d⁻¹) | Seven regime blocks MAE / RMSE (d⁻¹) |
| --- | ---: | ---: |
| Training mean | 0.495 / 0.597 | 0.513 / 0.635 |
| Additive OLS | 0.352 / 0.469 | 0.296 / 0.400 |
| Additive ridge | 0.349 / 0.466 | 0.297 / 0.399 |
| Ridge response surface | 0.275 / 0.360 | 0.408 / 0.469 |

The response surface improved both metrics on held-out temperatures and had higher errors on held-out treatment regimes. The latter is the more relevant test for prediction under new treatment combinations. [Prediction results](RESULTS.md#held-out-errors)

## Negative findings and limitations

- **Silicon-dependent carbon fixation remains unvalidated.** A held-out CCMP1335 series needs graded silicon with direct carbon assimilation, growth, dissolved silicon balance, dry biomass and cellular silica measured under matched light and nutrients. The historical studies cover growth and silica. The cyclostat provides carbon endpoints without a silicon treatment. [Evidence and decision](BASELINE.md#calibration-and-independent-evaluation)
- **The FBA hybrid could not be evaluated.** The cyclostat inputs could not establish condition-specific uptake bounds independently of measured dilution. At steady state, that dilution is the growth target. The CSV also lacks vessel identifiers and has one usable observation per condition cell, so the growth results measure transfer within one study. [Hybrid assessment](RESULTS.md#itps1432-and-hybrid-feasibility), [Data limitations](RESULTS.md#data-and-evaluation)

## Reproduce from the repository root

The recorded environment used Python 3.13.14. The metabolic replay used COBRApy 0.32.1, libSBML 5.22.0, optlang 1.9.1 and GLPK. The prediction analysis used NumPy 2.4.6 and scikit-learn 1.9.0. With those dependencies available, the following commands use the local inputs and print JSON. [Metabolic script](baseline.py), [Prediction script](growth_ml_feasibility.py)

```powershell
python -B baseline.py --model data/journal.pone.0241960.s012.xml
python -B baseline.py
python -B baseline.py --model data/journal.pone.0241960.s014.xml
python -B growth_ml_feasibility.py
```

Use the Python 3.13 executable explicitly if `python` resolves to another version. The preserved inputs and audit trail are in [`data/`](data/), [`models/`](models/), [`papers/`](papers/) and [`.research-cache/`](.research-cache/).

## Lessons from the autonomous workflow

- Keep original inputs, checksums and source links together. The stored SBML, the published preparation and the resulting replay each answer a different reproducibility question.
- Check measurement units, conditions and data timing before pairing observations with model outputs. A growth rate may be a calibration input in one analysis and the held-out target in another.
- Choose holdouts that reflect the intended prediction. Withholding temperatures and withholding treatment combinations led to different conclusions from the same dataset.
- Record missing evidence and stop when it prevents a defensible test. Here the missing matched silicon–carbon series and the lack of independent FBA inputs set the limits of the project.
