# Feasibility of a computer-only study

**Feasible for candidate prioritization and retrospective evaluation. Causal validation depends on direct functional evidence.**

| Goal | Feasibility | Evidence needed |
| --- | --- | --- |
| Reproduce silicon-responsive expression or conservation | High | Public data, versioned gene IDs, replicate-aware analysis and explicit contrasts |
| Rank uncharacterized *T. pseudonana* genes | Good | Independent expression, SDV or frustule proteomics, homology and a record of missing evidence |
| Assess added value from machine learning | Conditional | Sufficient independent labels, comparable simple baselines, family- and study-aware holdouts and uncertainty intervals |
| Transfer rankings across diatom lineages | Exploratory | Comparable phenotype or localization evidence, credible orthology, matched conditions and adequate sampling |
| Establish a new gene’s causal role | Requires direct functional evidence | A relevant perturbation with controlled phenotyping, or equivalent existing evidence specific to the candidate |

The data are strongest in *T. pseudonana*. Measure uptake, cellular silica amount, valve or girdle-band architecture, and mechanical properties as distinct endpoints. A silicon transporter response can rank highly for uptake while contributing little information about pore patterning. In the dAnk double mutant, architecture changed even when measured uptake and silica production were similar to controls. [Shrestha and Hildebrand, 2015](https://doi.org/10.1128/ec.00209-14), [Görlich et al., 2019](https://doi.org/10.1038/s42003-019-0436-0), [Aram et al., 2026](https://doi.org/10.1038/s42003-026-10583-4)

A small evidence-ranked shortlist is already a defensible research output when each association is traceable to a public dataset. For evaluation, start with known perturbation-supported genes, ensure the evidence that selected those genes stays out of any independent test, and compare the combined ranking with simpler evidence sources. Hold out whole gene families when feasible. Cross-study tests should hold out the study that contributes the validation label or assay. With few positives and many unknowns, top-rank recovery and stability are interpretable. Absolute precision for novel genes remains uncertain. A future perturbation or a published independent phenotype would be needed to turn a prioritized gene into a causal assignment. [Heintze et al., 2022](https://doi.org/10.1073/pnas.2211549119), [Nenasheva et al., 2025](https://doi.org/10.1038/s41597-025-05306-z)

The survey found clustering, homology and comparative proteomics already used successfully for discovery. It did not establish that a more complex supervised model would outperform a transparent evidence ranking. [Brembu et al., 2017](https://doi.org/10.1038/s41598-017-04921-0), [Skeffington et al., 2022](https://doi.org/10.1111/tpj.15765), [Heintze et al., 2022](https://doi.org/10.1073/pnas.2211549119)
