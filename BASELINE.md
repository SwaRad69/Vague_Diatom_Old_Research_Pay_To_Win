# iTps1432 baseline feasibility

**Final decision: NO-GO for validated optimization of carbon fixation under silicon limitation. GO for a bounded, retrospective study of silicon-limited growth and cellular silica quota.** All three light-acclimation baselines replay within 0.35% of the authors’ saved growth rates. The historical experiments provide growth and quota checks. Direct carbon fixation across graded silicon supply remains unmeasured in the available data.

## File and provenance checks

| Resource | Verification |
| --- | --- |
| Low- and high-light SBML | The local PLOS S1 and S3 file names, SBML identifiers and acclimation labels match the publisher descriptions (5 and 200 µmol photons m⁻² s⁻¹). Both files parse in libSBML/COBRApy and match the recorded local SHA-256 checksums. [Model provenance](models/SOURCE.md), [PLOS supporting information](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0241960#sec020) |
| Medium-light SBML and notebook | The 60 µmol photons m⁻² s⁻¹ SBML matches the pinned author-repository file. The notebook matches its pinned SHA-256. The exact PLOS S2 medium-light bytes and the notebook’s three `_n.xml` revisions are unavailable for byte comparison. [Model provenance](models/SOURCE.md), [Notebook provenance](data/SOURCE.md) |
| Experimental and model data | The cyclostat CSV matches the BCO-DMO version 1 registry MD5. Both XLSX files open, match their logged SHA-256 values, and have sheets consistent with the PLOS S2 and S3 dataset descriptions. The Guillard and Paasche scans match publisher titles, authors and journal pagination. [Data provenance](data/SOURCE.md), [Guillard publisher record](https://doi.org/10.1111/j.1529-8817.1973.tb04086.x), [Paasche publisher record](https://doi.org/10.1007/BF00353582) |

## Reproduction of the published light-acclimation baselines

The three SBML files each loaded with 6,079 reactions, 2,792 metabolites and 1,432 genes. Stored FBA returned optimal zero growth for each variant, with photon and silicic acid uptake closed. The stored biomass objective coefficients are 2, 3 and 4 for low, medium and high light. The Fig. 3A replay maximizes `DM_biomass_c` with unit coefficient, applies the matching notebook recipe to an in-memory copy, and then runs pFBA. Values below use biomass flux × 24. The measured growth rates enter nutrient uptake bounds, so these runs are reproductions of a published setup. [Author notebook, cells 4 and 8](data/LDR_constraints.ipynb), [Model paper, Fig. 3A](https://doi.org/10.1371/journal.pone.0241960.g003)

| Acclimation (µmol photons m⁻² s⁻¹) | Measured growth (d⁻¹) | Saved notebook (d⁻¹) | Local replay (d⁻¹) | Local minus saved (d⁻¹) | pFBA Si uptake / cap (mmol Si gDW⁻¹ h⁻¹) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 0.20 | 0.199290 | 0.199980 | +0.000690 | 0.023722 / 0.027564 |
| 60 | 0.85 | 0.847011 | 0.849912 | +0.002901 | 0.042062 / 0.102155 |
| 200 | 1.54 | 1.534409 | 1.539604 | +0.005196 | 0.031569 / 0.244361 |

All prepared runs reached an optimum and PSII’s upper bound. Si uptake remained below its cap. Per-variant silica demand was **2.847, 1.188 and 0.492 mmol Si gDW⁻¹** at 5, 60 and 200 µmol photons m⁻² s⁻¹, respectively. Those demands come from fixed biomass compositions for each light acclimation. They provide no measured response to changing silicon at a fixed light level. The differences from the saved results are 0.339–0.346%, above the exact-replay tolerance of 1×10⁻⁵ d⁻¹. The local SBML and solver provenance differ from what can be established for the notebook run, so the cause of the residual remains unverified. Source hashes and audited bounds, equations and objectives were checked before and after the runs. [Model audit outputs](.research-cache/baseline-low.json), [Medium-light output](.research-cache/baseline-medium.json), [High-light output](.research-cache/baseline-high.json)

## Experimental columns, units and conditions

| Data | Contents and limitations |
| --- | --- |
| [BCO-DMO 746398](data/Tp_cyclostat.csv) conditions | 45 rows, 25 columns, with 38 rows complete for growth, `PI` and `PM_mean` (15 nitrate-limited and 23 nutrient-replete). The paper describes 54 steady states. Fields give temperature (°C), irradiance (µmol photons m⁻² s⁻¹), gas pCO₂ (ppmv in the registry), treatment and date. The file includes 5–32 °C, light values of 50, 60 or 300, and pCO₂ values or ranges around nominal low and high treatments. Nitrate feeds were 20 or 882 µM and the photoperiod was 14 h light and 10 h dark. All five nitrate-limited, high-light/high-CO₂ rows lack growth and carbon endpoints. Silicon was outside the treatment design. |
| Cyclostat endpoints | Growth and dark respiration are in d⁻¹. `PI` is the productivity index derived from particulate-carbon change and dilution during the photoperiod. `PM_*` is the fitted light-saturated rate from 5-minute ¹⁴C assays. Both are in g C (g Chl a)⁻¹ h⁻¹. `Ek_*` uses µmol photons m⁻² s⁻¹, and `min_quanta_*` uses mol photons per mol C. `C_to_N` and `C_to_Chl` are mass ratios, and `Fv_Fm` (20 numeric rows) and `P_to_Pm` are dimensionless. The latter compares two assays and exceeds 1 in four rows. The registry describes a Hill fit and the accepted manuscript gives a hyperbolic tangent for the ¹⁴C fit. Use the endpoints as deposited with their assay provenance. |
| [PLOS biomass workbook](data/journal.pone.0241960.s008.xlsx) | `Biomass` compiles pg C, N and dry mass per cell and mass fractions by light acclimation. `Frustule` computes composition and uses growth-linked Si:C relationships assembled from published data. These values supplied model biomass coefficients. |
| [PLOS constraint workbook](data/journal.pone.0241960.s009.xlsx) | `Halsey` records the three measured growth rates and per-cell chlorophyll and carbon. `PE_curves` tabulates irradiance and chlorophyll-normalized gross and net O₂. `C_uptake` records DIC uptake input data and fitted bounds. `Media`, `Liefer_cellsmL` and `PSII flux` document the separate nitrogen-starvation setup, including media nutrients and cells per mL. |

[BCO-DMO fields and methods](https://www.bco-dmo.org/dataset/746398/description), [Laws et al., PDF pp. 4–9](papers/jpy.13048.pdf#page=7), [PLOS calculation sources](data/SOURCE.md)

## Numerical silicon-growth observations

**Guillard et al.** Clone 3H (CCMP1335 lineage) was grown in batch flasks at 20 °C and 6,500 lux. Fig. 1 rates below were read from square markers in dose order and rounded to 0.1 divisions d⁻¹. The Methods give initial Si from duplicate analytical flasks. Each growth treatment had one flask per clone. The final two columns are transcribed from Table 2 and describe day 4 near growth cessation. The fitted 3H half-saturation was **0.98 µM** (95% CI 0.28–1.95), with a maximum of **3.64 divisions d⁻¹** (95% CI 2.9–4.4), or **2.52 d⁻¹** on an exponential scale after multiplication by ln(2). At 0.3 µM the fitted curve gives about 0.85 divisions d⁻¹, consistent with the Discussion. The lowest plotted observation is about 1.4 divisions d⁻¹. [Guillard et al., printed pp. 233–235, Fig. 1 and Tables 1–2](papers/guillard1973.pdf#page=2), [NCMA strain record](https://ncma.bigelow.org/CCMP1335)

| Initial Si (µM) | Growth from Fig. 1 (divisions d⁻¹, approx.) | Day-4 Si removal (µM) | Day-4 population increase (10⁴ cells mL⁻¹) |
| ---: | ---: | ---: | ---: |
| 0.32 | 1.4 | 0.02 | 1.17 |
| 1.06 | 1.8 | 0.86 | 3.17 |
| 1.50 | 2.1 | 1.36 | 4.24 |
| 2.52 | 2.2 | 2.38 | 5.85 |
| 4.5 | 3.1 | — | — |
| 8.5 | 3.6 | — | — |
| 16.5 | 3.3 | — | — |

**Paasche.** Two 3H chemostats used the same **16.5 µM nominal reactive Si feed** at 20 °C under continuous light (25,000 erg cm⁻² s⁻¹). Dilution was the experimental variable. Total Si recoveries averaged 17.3 µM, with possible Si leaching from tubing. Fig. 2 shows residual dissolved Si and Fig. 3 gives cellular silica across growth regimes. The ranges below approximate the plotted marker centres grouped by dilution. Scan precision and overlapping symbols preclude raw replicate recovery or exact matching of points across the two figures. The legacy unit µg-at Si L⁻¹ is numerically equivalent to µmol Si L⁻¹. [Paasche, printed pp. 118–123, Figs. 2–3 and Tables 2–3](papers/paasche1973.pdf#page=4)

| Dilution / steady-state growth (d⁻¹, approx.) | Residual Si, vessel I (µM, approx.) | Residual Si, vessel II (µM, approx.) |
| --- | ---: | ---: |
| 0.5 | 2.0–2.7 | 1.9–2.2 |
| 1.0 | 1.1–2.2 | 1.4–2.3 |
| 1.5–1.7 | 1.1–2.0 | 1.5–2.7 |
| 2.0–2.3, lower high-rate cluster | 1.4–2.5 | 3.6–5.7 |
| Highest-rate cluster | 4.1–5.8 | 11.3–14.3 |

Fig. 3 places cellular silica around **0.6–0.9 pg Si cell⁻¹** near 1 d⁻¹, **0.8–1.0** near 1.6 d⁻¹ and **1.1–1.7** in the highest-rate cluster. Table 2 reports uncorrected growth half-saturation of **0.83 ± 0.26** and **1.36 ± 0.24 µM** for vessels I and II (95% confidence limits, fits above 1.25 d⁻¹). Using an offset of 0.70 µM and a lower dilution cutoff gives **0.48 ± 0.72** and **1.24 ± 0.22 µM**. Table 3’s uncorrected uptake half-saturations, **2.59 ± 0.76** and **5.86 ± 1.54 µM**, were calculated using dilution times fitted cell quota (`v = D × Q`). The vessel differences and contemporaneous bacterial contamination in vessel I limit generalization. [Paasche, printed pp. 120–124, Figs. 2–5 and Tables 2–3](papers/paasche1973.pdf#page=5)

## Calibration and independent evaluation

| Evidence | Suitable role |
| --- | --- |
| Author notebook and PLOS workbooks | Reproduce and calibrate the published light regimes. The growth, biomass, spectral absorption and other measurements used to set bounds belong to the published calibration. The N-starvation run checks a different regime and used measured composition and generic Si kinetics. |
| Paasche chemostats | Calibrate or bound an empirical relation between growth, residual Si and cellular silica at steady state. At a specified dilution, residual Si or cell quota can be an evaluation target if a whole vessel or regime is withheld. Those comparisons carry vessel and digitization uncertainty. The calculated uptake values share the quota observations. |
| Guillard batch cultures | Hold out the 3H dose–response and day-4 Si depletion as checks on a separate batch mass balance when Paasche is used for calibration. The measured initial Si cannot be equated to the chemostat residual, and day-4 removal cannot be equated to an exponential-phase uptake flux. |
| Laws/BCO-DMO cyclostats | Independent condition blocks for growth and assay-specific carbon checks across light, nitrate, temperature and pCO₂, provided the measured outcomes are held out of the constraints. A comparison to mmol C gDW⁻¹ h⁻¹ needs a matched chlorophyll-to-dry-mass conversion and the appropriate carbon and time basis. The three existing light models have yet to be externally evaluated against these blocks. |

**What blocks independent validation of the original joint objective.** The available data provide no strain-matched experiment with graded Si and paired growth, dissolved Si balance, dry biomass or dry mass per cell, cellular silica, and direct carbon assimilation in the same conditions. A held-out series with these measurements under controlled light and nutrients is needed to estimate the silicon-limited carbon response separately from changes in cell size, silica quota and growth. The historical growth studies also lack the spectral and dry-mass measurements needed to map their conditions directly to the model’s photon and mass-specific Si bounds. The cyclostat provides carbon endpoints without a Si gradient. The Smith et al. acute-withdrawal series provides timing and a carbon response at one no-Si treatment. [Evidence on historical Si limitation and acute withdrawal](EVIDENCE.md), [BCO-DMO 746398](https://www.bco-dmo.org/dataset/746398/description)

## Reproduce

Run with Python 3.13.14, COBRApy 0.32.1, libSBML 5.22.0, optlang 1.9.1 and GLPK at feasibility tolerance `1e-8`. The script reports JSON and uses a temporary COBRApy cache. The local shell could not resolve RTK, so the checks used PowerShell and the installed Python 3.13 executable. [COBRApy workflow reference](https://doi.org/10.48550/arXiv.2609.00065)

```powershell
$python313 = Join-Path $env:LOCALAPPDATA 'Programs/Python/Python313/python.exe'
& $python313 baseline.py --model data/journal.pone.0241960.s012.xml
& $python313 baseline.py
& $python313 baseline.py --model data/journal.pone.0241960.s014.xml
```
