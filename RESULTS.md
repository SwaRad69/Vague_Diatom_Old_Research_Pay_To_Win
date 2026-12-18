# Growth prediction on held-out cyclostat conditions

The regularized response surface improved prediction at held-out temperatures. Its error rose when an entire light × CO₂ × nitrogen regime was withheld. **Use the additive regression as the benchmark for new treatment combinations. The response surface is a candidate for prediction at new temperatures within the represented treatment regimes.** The data do not support a general improvement across both kinds of holdout.

## Data and evaluation

The local BCO-DMO 746398 v1 CSV matched the registry MD5. **38 of 45 rows** had measured growth and all four candidate inputs. The seven excluded rows lacked growth, including all five high-light/high-CO₂ rows under nitrate limitation. The retained rows represent 38 distinct temperature × treatment cells on 38 distinct dates, with growth from **0.13 to 2.33 d⁻¹**. There were 15 nitrate-limited rows and 23 nutrient-replete rows. The deposit has one retained observation per cell and gives no basis for estimating within-cell experimental variation. [Local CSV](data/Tp_cyclostat.csv), [Dataset provenance](data/SOURCE.md), [Assay and treatment audit](BASELINE.md#experimental-columns-units-and-conditions)

The four predictors were temperature (°C), recorded irradiance (50, 60 or 300 µmol photons m⁻² s⁻¹), nominal CO₂ treatment (low or high from the second character of the treatment code), and nitrate feed regime (limited or replete). Nominal CO₂ retained two rows reported as gas CO₂ ranges without assigning them point concentrations. Dates and the measured physiology columns were excluded. Growth is the reported steady-state rate, which equals dilution in this continuous-culture setup. The target thus reflects how the experiment was run, particularly in the nitrate-limited cultures. [Dataset fields](https://www.bco-dmo.org/dataset/746398/description), [Laws et al., Methods](papers/jpy.13048.pdf#page=4)

- **Temperature holdout.** Leave one of eight temperature blocks out at a time. Each block includes all measured light, CO₂ and nitrogen treatments at that temperature. Training folds contained 31–37 rows.
- **Treatment regime holdout.** Leave one of seven observed nominal light × CO₂ × nitrogen blocks out at a time, across all its temperatures. The observed regimes omit nitrate-limited high light/high CO₂. Training folds contained 30–34 rows.
- **Models.** Compare the training-fold mean, additive ordinary least squares (OLS), additive ridge, and ridge on a response surface with the four main effects, squared temperature and all six pairwise interactions. Both ridge fits used fixed `alpha=1.0`. All scaling was fitted within each training fold. There was no hyperparameter search, outcome imputation or prediction clipping.

Each row is scored once in each split. These are held-out condition tests within one study. The CSV does not provide vessel identifiers for testing transfer across independent culture runs.

## Held-out errors

Pooled MAE and RMSE use all 38 out-of-fold predictions in each split. All errors are in d⁻¹.

| Model | Temperature MAE | Temperature RMSE | Regime MAE | Regime RMSE |
| --- | ---: | ---: | ---: | ---: |
| Training mean | 0.495 | 0.597 | 0.513 | 0.635 |
| Additive OLS | 0.352 | 0.469 | **0.296** | 0.400 |
| Additive ridge | 0.349 | 0.466 | 0.297 | **0.399** |
| Response-surface ridge | **0.275** | **0.360** | 0.408 | 0.469 |

Compared with additive OLS, response-surface ridge reduced temperature-holdout MAE by **22%** and RMSE by **23%**, with smaller MAE in six of eight blocks. On regime holdouts, it increased MAE by **38%** and RMSE by **17%**, with smaller MAE in three of seven blocks. Equal weighting of blocks gave the same direction of change in MAE (temperature 0.434 to 0.321, regime 0.272 to 0.397). Ridge on the additive features changed little. The response surface produced two negative growth estimates per split, outside the observed target range.

### Temperature blocks

| Withheld °C | Rows | OLS MAE / RMSE | Response-surface ridge MAE / RMSE |
| ---: | ---: | ---: | ---: |
| 5 | 2 | 0.898 / 0.903 | 0.300 / 0.301 |
| 10 | 5 | 0.285 / 0.309 | 0.231 / 0.283 |
| 15 | 7 | 0.202 / 0.232 | 0.130 / 0.164 |
| 20 | 7 | 0.274 / 0.358 | 0.137 / 0.170 |
| 25 | 7 | 0.372 / 0.496 | 0.267 / 0.314 |
| 30 | 7 | 0.274 / 0.301 | 0.423 / 0.449 |
| 31 | 1 | 0.032 / 0.032 | 0.152 / 0.152 |
| 32 | 2 | 1.139 / 1.145 | 0.927 / 0.953 |

### Treatment regime blocks

`LL`, `LH`, `HL` and `HH` give nominal irradiance and CO₂ in that order. Both rows at 5 °C and both rows at 32 °C belong to high irradiance, so coverage of the temperature extremes is narrow even within this study.

| Withheld regime | Rows | OLS MAE / RMSE | Response-surface ridge MAE / RMSE |
| --- | ---: | ---: | ---: |
| Nitrate-limited HL | 6 | 0.292 / 0.391 | 0.420 / 0.481 |
| Nitrate-limited LH | 4 | 0.154 / 0.194 | 0.713 / 0.720 |
| Nitrate-limited LL | 5 | 0.285 / 0.336 | 0.277 / 0.304 |
| Replete HH | 6 | 0.516 / 0.599 | 0.451 / 0.514 |
| Replete HL | 8 | 0.421 / 0.508 | 0.531 / 0.544 |
| Replete LH | 4 | 0.179 / 0.230 | 0.118 / 0.122 |
| Replete LL | 5 | 0.056 / 0.063 | 0.267 / 0.295 |

## iTps1432 and hybrid feasibility

The local iTps1432 runs replay the authors’ 5, 60 and 200 µmol photons m⁻² s⁻¹ acclimations. The nutrient exchange bounds use measured growth from the authors’ own experiment, together with feed concentrations and biomass density. Those runs are external to Laws’s study, but they supply no row-level predictions across its environmental conditions. For a cyclostat replay, using the held-out steady-state dilution would put measured test growth into the nutrient cap. The CSV lacks independently specified uptake capacities or mass-specific nutrient supply, as well as the spectral photon inputs, chlorophyll per dry mass and dissolved inorganic carbon measurements needed to match the published recipe. The local recipe gives no temperature response for these conditions. Consequently, iTps1432 provided no eligible mechanistic baseline or feature, and a residual-correction test was blocked. [Baseline inputs and provenance](BASELINE.md#reproduction-of-the-published-light-acclimation-baselines), [Nutrient-bound implementation](baseline.py)

**Recommendation.** Keep the additive benchmark for cross-regime comparisons. Carry the response surface forward only as a candidate for validation in a separate culture series with repeated condition blocks and better coverage of the missing regimes. An FBA hybrid would require row-matched inputs that generate growth predictions independently of measured dilution. Silicon was outside the experimental design.

## Reproduce

Run [growth_ml_feasibility.py](growth_ml_feasibility.py) with Python 3.13.14, NumPy 2.4.6 and scikit-learn 1.9.0. The script uses the local CSV and the existing baseline utilities. JSON output includes the dataset checksum, group counts, pooled and equal-block metrics, and errors for every held-out block. The shell could not resolve RTK, so the local checks used PowerShell and the installed Python executable.

```powershell
$python313 = Join-Path $env:LOCALAPPDATA 'Programs/Python/Python313/python.exe'
& $python313 -B growth_ml_feasibility.py
```
