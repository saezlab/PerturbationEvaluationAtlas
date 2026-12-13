# Canonical uncertainty report

This is the single human-readable uncertainty report for the public
evaluation-protocol database. The structured YAML records remain the
source of truth. Catalog-wide entries are generated from
`database/catalog_uncertainties.yaml`; the record-level appendix is
generated from explicit uncertainty fields in `database/records/*.yaml`.
Resolved history is kept in `database/DATASET_RECONCILIATION_REPORT.md`.

## Active dataset-identity uncertainty

### GrnPFN combination-screen panel

GrnPFN evaluates several genetic, drug-combination, and drug-gene screens. Their constituent identities must be reconciled individually before replacing this paper-local provisional collection.

### WFR-MFM synthetic perturbation benchmark

The WFR-MFM paper establishes a synthetic benchmark with 5,100 parameter-triplet conditions, but it does not define a biological organism or a separately archived dataset identity suitable for the canonical dataset schema.

### `otf` (AlphaCell)

AlphaCell describes OTF as a transcription-factor-overexpression corpus, but neither the paper nor a recoverable official code release identifies an accession or originating experiment. The label is insufficient to map it to the Joung TF Atlas or another public screen.

### VCLMU Replogle K562 panel

VCLMU reports a K562 screen from Replogle et al. The source provides no accession, target count or processed manifest distinguishing the essential-gene and genome-wide panels.

### STAMP K562 direct-capture arm

STAMP identifies BioProject PRJNA609688. It includes separate CRISPRi and CRISPRa K562 experiments. The challenge grouping and supplementary assay label disagree, and the public evaluation code does not identify the selected sample.

## Deferred catalog limitations

### X-Atlas/Pisces provenance

The five screens are scientifically distinguished and canonicalized, but no GEO, SRA, or BioProject accession has been recovered. The official Hugging Face release remains the deepest public provenance locator.

### sci-Plex-GxE scholarly link

Dataset identity is established by DOI 10.1016/j.xgen.2023.100487 and GEO GSE225775, but the originating paper still lacks an Atlas work_id link.

### DCM K562 processed artifact

DCM reports both the four-cell-line Replogle resource and a K562-only evaluation, but the paper and released repository do not expose the processed artifact needed to independently distinguish the exact K562 screen variant. The source label is therefore retained contextually rather than registered as an alias of the collection.

### Broad obesity challenge release year

The public challenge page establishes the adipocyte CRISPR resource but does not expose a stable dated release or originating scholarly work. Its source_year therefore remains null rather than being inferred from the date of a downstream benchmark.

## Record-level uncertainty index

Generated from **184 records** containing **1487 flagged objects**:

- `confidence=uncertain`: 1412
- `status=not_publicly_documented`: 39
- `status=unresolved`: 99

The index intentionally excludes `pipeline_completeness: partial`. Those
labels describe documentation coverage, not a discrete unresolved claim.

### [EB-MoCAVI.yaml](records/EB-MoCAVI.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — 20 largest absolute measured changes.
- `protocols[0].reference_construction` — **confidence=uncertain** — Measured and imputed effects are given as log fold changes.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — All available RNA effect coordinates.
- `protocols[1].reference_construction` — **confidence=uncertain** — Measured and imputed effects are given as log fold changes.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — All available RNA effect coordinates.
- `protocols[2].reference_construction` — **confidence=uncertain** — Measured and imputed effects are given as log fold changes.

### [SynthPert.yaml](records/SynthPert.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[1].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[2].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[3].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[4].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[5].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[6].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[7].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[8].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[9].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[10].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.
- `protocols[11].reference_construction` — **confidence=uncertain** — Observed labels derive from PerturbQA differential-expression tests against within-screen non-targeting control (NTC) cells (with K562* NTCs subsampled to 5,000 cells); SynthPert predicts discrete labels directly without a predicted control.

### [aligned.yaml](records/aligned.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — experimental baseline used to assign decreased, unchanged, and increased labels

### [alphaCell.yaml](records/alphaCell.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `reporting_pipelines[0]` — **status=unresolved** — The figure establishes profile-level comparison but the paper passage does not state the exact cell-to-condition aggregation or score reducer.
- `reporting_pipelines[1]` — **status=unresolved** — The required score reduction could not be fully encoded.
- `reporting_pipelines[2]` — **status=unresolved** — The required score reduction could not be fully encoded.
- `reporting_pipelines[3]` — **status=unresolved** — The required score reduction could not be fully encoded.
- `reporting_pipelines[4]` — **status=unresolved** — The required score reduction could not be fully encoded.
- `reporting_pipelines[5]` — **status=unresolved** — Direction classes are up- versus down-regulation; the treatment of unchanged genes and the exact top-DEG construction are not stated in the cited passage.

### [ambrosia.yaml](records/ambrosia.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].reference_construction` — **confidence=uncertain** — batch-matched control mean
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — batch-matched control mean
- `protocols[2].reference_construction` — **confidence=uncertain** — batch-matched control-derived biological score
- `protocols[3].reference_construction` — **confidence=uncertain** — batch-matched control-derived biological score
- `protocols[4].reference_construction` — **confidence=uncertain** — batch-matched control-derived biological score

### [anPopulationlevelLearningNonadditive2026.yaml](records/anPopulationlevelLearningNonadditive2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[9].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[10].reference_construction` — **confidence=uncertain** — Equal-weight mean response of all singleton and combination perturbations in the training fold.
- `protocols[11].reference_construction` — **confidence=uncertain** — Equal-weight mean response of all singleton and combination perturbations in the training fold.
- `protocols[12].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[13].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [annFlux.yaml](records/annFlux.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — 0-hour control cells
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].reference_construction` — **confidence=uncertain** — disjoint halves of the held-out evaluation-control pool
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].reference_construction` — **confidence=uncertain** — held-out evaluation-control cells
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.

### [attentionPert.yaml](records/attentionPert.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — all control cells
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [baekGPOVAE2025.yaml](records/baekGPOVAE2025.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [baiScLongBillionparameterFoundation2026.yaml](records/baiScLongBillionparameterFoundation2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods define D_c as the 20 genes with highest within-condition variance without stating a target-gene rule, while the pinned GEARS_reduce evaluator defines separate top-20 ranked-DE and non-dropout-DE branches and Figure 2b reads a precomputed pickle.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods define D_c as the 20 genes with highest within-condition variance without stating a target-gene rule, while the pinned GEARS_reduce evaluator defines separate top-20 ranked-DE and non-dropout-DE branches and Figure 2b reads a precomputed pickle.
- `protocols[1].reference_construction` — **confidence=uncertain** — Methods (L246-L250) subtract each sample's randomly paired pre-perturbation input control cell `x` (`GEARS/gears_reduce/pertdata.py#L378-L385`), whereas pinned `GEARS/gears_reduce/inference.py#L678-L693` subtracts a single global control centroid `ctrl[0]` (`no_matching`, `shared_observed`), and `norman_mse_pearson.py#L29` reads an unshipped pickle (`pkls/norman_mse_pod_pearson.pkl`).
- `protocols[2].reference_construction` — **confidence=uncertain** — Precomputed LINCS L1000 Level-5 moderated differential z-scores; no additional control subtraction occurs at scoring time.
- `protocols[3].reference_construction` — **confidence=uncertain** — Precomputed LINCS L1000 Level-5 moderated differential z-scores; no additional control subtraction occurs at scoring time.
- `protocols[4].reference_construction` — **confidence=uncertain** — Precomputed LINCS L1000 Level-5 moderated differential z-scores; no additional control subtraction occurs at scoring time.
- `protocols[5].reference_construction` — **confidence=uncertain** — Precomputed LINCS L1000 Level-5 moderated differential z-scores; no additional control subtraction occurs at scoring time.
- `protocols[6].reference_construction` — **confidence=uncertain** — Precomputed LINCS L1000 Level-5 moderated differential z-scores; no additional control subtraction occurs at scoring time.

### [bendidiOCCAMImprovedSingleCell2026.yaml](records/bendidiOCCAMImprovedSingleCell2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Half-A measured perturbation delta using A controls; the prediction delta uses the disjoint B controls.
- `protocols[2].reference_construction` — **confidence=uncertain** — Half-A measured deltas form the retrieval candidates; each predicted B delta is the query.
- `protocols[3].reference_construction` — **confidence=uncertain** — Half-A perturbation versus half-A controls defines the truth-sized reference DEG set; predictions use measured B controls.

### [bounouaDRIFTDisentangledResponsiveInvariant2026.yaml](records/bounouaDRIFTDisentangledResponsiveInvariant2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[11].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[12].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[16].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[17].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [brilliRetrievalNotPretraining2026.yaml](records/brilliRetrievalNotPretraining2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[0].reference_construction` — **confidence=uncertain** — Correlate the predicted and observed perturbation mean shifts relative to query-context controls.
- `protocols[1].reference_construction` — **confidence=uncertain** — Correlate the predicted and observed perturbation mean shifts relative to query-context controls.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[2].reference_construction` — **confidence=uncertain** — Mean squared difference of the predicted and observed control-relative responses across the query line’s output genes.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[10].cell_sample_size` — **confidence=uncertain** — The upstream distance evaluator can subsample each group independently.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[11].cell_sample_size` — **confidence=uncertain** — The upstream distance evaluator can subsample each group independently.
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[12].cell_sample_size` — **confidence=uncertain** — The upstream distance evaluator can subsample each group independently.
- `protocols[13].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[13].reference_construction` — **confidence=uncertain** — Rank predicted significant genes by absolute log-fold change and compare with the observed list at its size. Table 2 or 3 uses the named Cell-Eval endpoint; the exact scorer configuration is unavailable in the Zo-1 release.
- `protocols[14].reference_construction` — **confidence=uncertain** — Rank predicted significant genes by absolute log-fold change and compare with the observed list at its size. Table 2 or 3 uses the named Cell-Eval endpoint; the exact scorer configuration is unavailable in the Zo-1 release.
- `protocols[15].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[15].reference_construction` — **confidence=uncertain** — Observed significant genes define the evaluation panel. Table 2 or 3 uses the named Cell-Eval endpoint; the exact scorer configuration is unavailable in the Zo-1 release.
- `protocols[16].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[16].reference_construction` — **confidence=uncertain** — Observed significant genes define the evaluation panel. Table 2 or 3 uses the named Cell-Eval endpoint; the exact scorer configuration is unavailable in the Zo-1 release.

### [broad_obesity_ml_competition_2025.yaml](records/broad_obesity_ml_competition_2025.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — In competitions/broad-obesity-1/scoring/scoring.py (lines 172-206), the scorer slices both observed and predicted matrices using the static mask gtruth_adata.uns['scoring_gene_mask'] embedded in the private evaluation file tf150_gtruth.h5ad without per-perturbation target removal, but the script that constructs scoring_gene_mask is not included in the repository.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — In competitions/broad-obesity-1/scoring/scoring.py (lines 172-206), the scorer slices both observed and predicted matrices using the static mask gtruth_adata.uns['scoring_gene_mask'] embedded in the private evaluation file tf150_gtruth.h5ad without per-perturbation target removal, but the script that constructs scoring_gene_mask is not included in the repository.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Fixed scoring_gene_mask in private ground truth. Submitted columns are matched by name. The live phase instructions specify 1,000 validation genes, the frozen starter specifies 500, and both withhold the test count.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Fixed scoring_gene_mask in private ground truth. Submitted columns are matched by name. The live phase instructions specify 1,000 validation genes, the frozen starter specifies 500, and both withhold the test count.

### [brouwerDrugResponsePrediction2025.yaml](records/brouwerDrugResponsePrediction2025.yaml)

- `protocols[4]` — **confidence=uncertain** — Extended Data Fig. 2c plots per-perturbation MSE across the top-20 DE genes stratified into single perturbations and 2/2, 1/2, and 0/2 seen double perturbations; whether computed on post-treatment profiles or LFCs (invariant under shared control subtraction) is undocumented.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Extended Data Fig. 2c evaluates MSE across the top-20 DE genes without documenting target-gene handling.
- `protocols[5]` — **confidence=uncertain** — Extended Data Fig. 2b plots the distribution across double perturbations of linear-regression slopes comparing predicted vs measured gene-level log fold changes (with y=x ideal slope 1.0).
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Extended Data Fig. 2b evaluates LFC regression slopes across all genes without documenting target-gene handling.
- `protocols[5].reference_construction` — **confidence=uncertain** — Extended Data Fig. 2b computes linear regression slopes of predicted vs measured log fold changes across genes for each double perturbation in Norman 2019.

### [c2s.yaml](records/c2s.yaml)

- `protocols[0].cell_sample_size` — **confidence=uncertain** — Cell budgets used for the Dong comparisons are unspecified.
- `protocols[1].cell_sample_size` — **confidence=uncertain** — Cell budgets used for the Dong comparisons are unspecified.
- `protocols[2].cell_sample_size` — **confidence=uncertain** — Cell budgets used for the Dong comparisons are unspecified.

### [c3tl.yaml](records/c3tl.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.

### [calabroSPECTRAPredictingCellular2026.yaml](records/calabroSPECTRAPredictingCellular2026.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [caoScButterflyVersatileSinglecell2024.yaml](records/caoScButterflyVersatileSinglecell2024.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [cascade.yaml](records/cascade.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — unperturbed-control centroid
- `protocols[1].reference_construction` — **confidence=uncertain** — unperturbed-control centroid
- `protocols[2].reference_construction` — **confidence=uncertain** — unperturbed-control centroid
- `protocols[3].reference_construction` — **confidence=uncertain** — unperturbed-control centroid
- `protocols[4].reference_construction` — **confidence=uncertain** — unperturbed-control centroid
- `protocols[5].reference_construction` — **confidence=uncertain** — unperturbed-control centroid
- `protocols[6].reference_construction` — **confidence=uncertain** — unperturbed-control centroid
- `protocols[7].reference_construction` — **confidence=uncertain** — unperturbed-control centroid

### [cellflow.yaml](records/cellflow.yaml)

- `reporting_pipelines[13]` — **status=not_publicly_documented** — Figure S6A displays Sinkhorn divergence across all four sciPlex3 doses, but allocate_results_ood_competing_methods.ipynb#L699-L700 drops sinkhorn_div_{1,10,100} and OOD_metrics_plots_5_*.ipynb lacks the Sinkhorn plotting cell.

### [cfm-gp.yaml](records/cfm-gp.yaml)

- `protocols[0]` — **confidence=uncertain** — Cross-species R2 reported across 12 directed source-target species pairs in Table 16. Prose (line 56) defines R2 as proportion of variance explained (r2), whereas Table 16 benchmarks directly against CoupleVAE whose released calc_R2 computes squared Pearson correlation (squared_pearson); this ambiguity and exact pseudobulk/resampling steps cannot be resolved because the cited repository returns HTTP 404.

### [cgc.yaml](records/cgc.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Pearson between predicted and observed post-perturbation states conditional on the held donor.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Double-center each intervention × stimulation tensor within gene to isolate held-donor response geometry.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — One minus pooled error relative to an equally weighted shared-response prediction from the three training donors; double-center each intervention × stimulation tensor.
- `protocols[3].reference_construction` — **confidence=uncertain** — Compare compact predicted and observed response means across features.
- `protocols[4].reference_construction` — **confidence=uncertain** — Mean squared error across compact response-vector coordinates.
- `protocols[5].reference_construction` — **confidence=uncertain** — Spearman of observed and predicted inter-context distances across 10 context pairs and 90 cytokines.
- `protocols[6].reference_construction` — **confidence=uncertain** — One minus residual-to-truth signal energy. Independently reproduced Tahoe response geometry is evaluated across five held contexts.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — Double-center each intervention × stimulation tensor within gene to isolate held-donor response geometry.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — Double-center each intervention × stimulation tensor within gene to isolate held-donor response geometry.

### [chenHarmonisedBenchmarkingFoundation2026.yaml](records/chenHarmonisedBenchmarkingFoundation2026.yaml)

- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Pinned scGPT-spatial/run_perturbation.py and CellPLM/pipeline/perturbation_prediction.py slice precomputed batch.de_idx or top_non_dropout_de_20 from external GEARS PertData and delegate DE scoring to external gears.inference and scgpt_spatial.utils packages, without pinning upstream DE-list construction or multi-model gene-intersection projection.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Pinned scGPT-spatial/run_perturbation.py and CellPLM/pipeline/perturbation_prediction.py slice precomputed batch.de_idx or top_non_dropout_de_20 from external GEARS PertData and delegate DE scoring to external gears.inference and scgpt_spatial.utils packages, without pinning upstream DE-list construction or multi-model gene-intersection projection.
- `protocols[4].reference_construction` — **confidence=uncertain** — corresponding control expression profile (scGPT-spatial/run_perturbation.py#L334-336 passes ctrl_adata = pert_data.adata[pert_data.adata.obs['condition'] == 'ctrl'] to compute_perturbation_metrics and calls subgroup_report, while CellPLM/pipeline/perturbation_prediction.py#L565-566 calls external gears.inference.deeper_analysis)
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Pinned scGPT-spatial/run_perturbation.py and CellPLM/pipeline/perturbation_prediction.py slice precomputed batch.de_idx or top_non_dropout_de_20 from external GEARS PertData and delegate DE scoring to external gears.inference and scgpt_spatial.utils packages, without pinning upstream DE-list construction or multi-model gene-intersection projection.
- `protocols[5].reference_construction` — **confidence=uncertain** — corresponding control expression profile (scGPT-spatial/run_perturbation.py#L334-336 passes ctrl_adata and subgroup_report, while CellPLM/pipeline/perturbation_prediction.py#L565-566 calls external gears.inference.deeper_analysis)

### [cisTransCell.yaml](records/cisTransCell.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — control cells
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Although the inherited PRESCRIBE dataset panel unions the top 2,000 HVGs with all perturbed genes, neither CisTransCell nor the inherited PRESCRIBE paper prose specifies target-gene handling inside the top-20 DEG selection.
- `protocols[2].reference_construction` — **confidence=uncertain** — control cells
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Although the inherited PRESCRIBE dataset panel unions the top 2,000 HVGs with all perturbed genes, neither CisTransCell nor the inherited PRESCRIBE paper prose specifies target-gene handling inside the top-20 DEG selection.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `reporting_pipelines[0]` — **status=unresolved** — CisTransCell explicitly inherits the score definition, but its paper does not release the perturbation-level reducer; the row therefore does not borrow PRESCRIBE's code-backed aggregation as if it were executed unchanged.
- `reporting_pipelines[1]` — **status=unresolved** — CisTransCell explicitly inherits the score definition from PRESCRIBE, but neither paper prose specifies the perturbation-level reducer and CisTransCell releases no code; the row therefore does not borrow PRESCRIBE code-backed aggregation as if executed unchanged.
- `reporting_pipelines[2]` — **status=unresolved** — CisTransCell explicitly inherits the score definition from PRESCRIBE, but neither paper prose specifies the perturbation-level reducer and CisTransCell releases no code; the row therefore does not borrow PRESCRIBE code-backed aggregation as if executed unchanged.
- `reporting_pipelines[3]` — **status=unresolved** — CisTransCell explicitly inherits the score definition from PRESCRIBE, but neither paper prose specifies the perturbation-level reducer and CisTransCell releases no code; the row therefore does not borrow PRESCRIBE code-backed aggregation as if executed unchanged.

### [clmX.yaml](records/clmX.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — mean control profile in the same dataset
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Pinned cellstory/inference/inference_rna.py (lines 224-242) slices precomputed adata.uns['top_non_zero_de_20'] without evaluation-time target masking, but the pinned HIM-AIM/CLM-X repository omits the upstream script that constructs top_non_zero_de_20.
- `protocols[1].reference_construction` — **confidence=uncertain** — mean control profile in the same dataset
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7]` — **confidence=uncertain** — Figure 6 shows one rank statistic per perturbation for the observed top-k genes in the predicted ordering, but the article and pinned repository do not expose whether that statistic is the mean, median, or another reduction of the k individual ranks.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[8]` — **confidence=uncertain** — Figure 6 shows one rank statistic per perturbation for the observed top-k genes in the predicted ordering, but the article and pinned repository do not expose whether that statistic is the mean, median, or another reduction of the k individual ranks.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[9]` — **confidence=uncertain** — Figure 6 shows one rank statistic per perturbation for the observed top-k genes in the predicted ordering, but the article and pinned repository do not expose whether that statistic is the mean, median, or another reduction of the k individual ranks.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[9].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[10]` — **confidence=uncertain** — Figure 6 shows one rank statistic per perturbation for the observed top-k genes in the predicted ordering, but the article and pinned repository do not expose whether that statistic is the mean, median, or another reduction of the k individual ranks.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[10].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[11]` — **confidence=uncertain** — Figure 6 shows one rank statistic per perturbation for the observed top-k genes in the predicted ordering, but the article and pinned repository do not expose whether that statistic is the mean, median, or another reduction of the k individual ranks.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript reports Figure 6a top-k DE overlap ratios and predicted ranks of true top-k DE genes, but does not state how the top-k DE rankings handle perturbed target genes.
- `protocols[11].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [compass.yaml](records/compass.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].reference_construction` — **confidence=uncertain** — disjoint random halves of matched non-targeting controls on observed and predicted sides
- `protocols[1].reference_construction` — **confidence=uncertain** — matched non-targeting controls
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [condOT.yaml](records/condOT.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper states that top 50 marker genes per perturbation are selected from the 1,500-HVG Norman panel (or 1,000-HVG sci-Plex panel) via Scanpy rank_genes_groups against unperturbed controls, while the pinned metric helpers condot/losses/mmd.py and condot/losses/wasserstein.py score pre-sliced arrays.
- `protocols[0].cell_sample_size` — **confidence=uncertain** — Reviewed paper and bunnech/condot repository do not establish cell sample-size handling for the reported top-50 marker-gene evaluations.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper states that top 50 marker genes per perturbation are selected from the 1,500-HVG Norman panel (or 1,000-HVG sci-Plex panel) via Scanpy rank_genes_groups against unperturbed controls, while the pinned metric helpers condot/losses/mmd.py and condot/losses/wasserstein.py score pre-sliced arrays.
- `protocols[1].cell_sample_size` — **confidence=uncertain** — Reviewed paper and bunnech/condot repository do not establish cell sample-size handling for the reported top-50 marker-gene evaluations.
- `protocols[2].reference_construction` — **confidence=uncertain** — Appendix E.2 defines PS(nu, mu) = mean(nu) - mean(mu) and PS(nu_hat, mu) = mean(nu_hat) - mean(mu) using the same observed unperturbed control population mu on both sides (observed_only, canceling algebraically to ||mean(nu) - mean(nu_hat)||_2); whether Table 1 stratified controls by cell line or pooled across lines is not verified because the post-hoc decoded evaluation script is absent.
- `reporting_pipelines[0]` — **status=not_publicly_documented** — Mean across six RBF-kernel MMD estimates with gamma values 2, 1, 0.5, 0.1, 0.01, and 0.005. The public helper includes kernel diagonals; the paper instead calls the estimate unbiased. The final condition/split and replicate reduction is not publicly documented.
- `reporting_pipelines[1]` — **status=not_publicly_documented** — Paper formula uses squared-Euclidean ground cost and epsilon=0.1. The released helper calls GeomLoss SamplesLoss(loss='sinkhorn', p=2, blur=0.1), whose default debiasing is not reconciled with the paper formula. The final condition/split and replicate reduction is not publicly documented.
- `reporting_pipelines[2]` — **status=not_publicly_documented** — Euclidean distance between observed and predicted control-centered condition means. Because the identical control mean cancels, this equals Euclidean distance between the two uncentered condition means. The final dose and replicate reduction is not publicly documented.

### [cpa.yaml](records/cpa.yaml)

- `protocols[5].cell_sample_size` — **confidence=uncertain** — Legacy CPA evaluate_emd and notebooks/SuppFig_7.ipynb pass all observed OOD cells at dose 1000 and all loaded predicted cells directly to scipy.stats.wasserstein_distance without subsampling or matching, but the script that generated the pre-saved preds_{model}_{ct}.h5ad files is missing from released repositories.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — Legacy CPA evaluate_emd and notebooks/SuppFig_7.ipynb pass all observed OOD cells at dose 1000 and all loaded predicted cells directly to scipy.stats.wasserstein_distance without subsampling or matching, but the script that generated the pre-saved preds_{model}_{ct}.h5ad files is missing from released repositories.

### [cradleVAE.yaml](records/cradleVAE.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [csendesBenchmarkingFoundationCell2025.yaml](records/csendesBenchmarkingFoundationCell2025.yaml)

- `protocols[4]` — **confidence=uncertain** — Paper reports this protocol across benchmarks. Released code executes pearson_delta_de_no_knockout cleanly in Adamson, Norman, Replogle RPE1, and bulk_models.ipynb (with a documented two-gene Norman target-exclusion bug under is_norman=True), while Tutorial_PerturbationReplogle.ipynb hits an IndexError in eval_perturb and scFoundation target-excluded execution cannot be independently verified from LiteratureDB because Supplementary Materials 1-2 are absent.
- `protocols[5]` — **confidence=uncertain** — Unresolved source limitation in released artifacts: precomputed Wilcoxon DE tables (data/DE_anal/*_DE.csv) are absent from the repository, alternative_DE.ipynb passes sc_model_dir_map={} (bulk baselines only), and Supplementary Table 2 is absent from LiteratureDB.
- `reporting_pipelines[4]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[5]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.

### [cuiPerturbMapCrossContextTransfer2026.yaml](records/cuiPerturbMapCrossContextTransfer2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Mean squared error on the fixed 5,000-gene Frangieh response axis.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Mean squared error over the 20 genes with largest absolute observed recipient effects.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Pearson correlation across full effect vectors.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Cosine similarity across full effect vectors.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Compare the 20 largest absolute predicted and observed gene effects. Both sets contain 20 genes; the manuscript gives percentages without an explicit denominator formula.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Compare predicted and observed effect signs on the 20 strongest observed effects.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Compare the query profile with candidate effect vectors using cosine similarity; report the fraction with the matching perturbation ranked in the top ten. Candidate set composition and tie handling are unspecified.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — Squared error in completing the recipient response using five measured source contexts.
- `protocols[7].reference_construction` — **confidence=uncertain** — Model outputs a recipient effect under the secondary frozen protocol.

### [cupaioliWhereSinglecellFoundation2026.yaml](records/cupaioliWhereSinglecellFoundation2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — Observed shift subtracts batch-matched (primary in S18) or pooled K562 control centroid; predicted shift subtracts unperturbed centroid of the 500 sampled K562 control cells.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — Matched K562 GEARS control pseudobulk mean is subtracted for observed and supervised GEARS/scGPT+GEARS/train-mean models (CPA additionally reports counterfactual and self-input variants on 500 control cells, S25).
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — Matched GEARS K562 control pseudobulk mean subtracted on the 410 Norman / 999 Adamson STATE output gene universe (S26).
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[11].reference_construction` — **confidence=uncertain** — Matched GEARS Adamson control pseudobulk mean subtracted for observed and supervised predictions (S21, S25; CPA additionally reports 500-cell counterfactual and self-input variants).
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[12].reference_construction` — **confidence=uncertain** — Matched GEARS K562 control pseudobulk mean subtracted on STATE-supported top-20 DE genes (S26).
- `protocols[14].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[15].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[19].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[20].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[21].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[22].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[23].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.

### [davidReliFlowReliabilityCalibratedResidual2026.yaml](records/davidReliFlowReliabilityCalibratedResidual2026.yaml)

- `protocols[0]` — **confidence=uncertain** — Elementwise expression reconstruction error is reported without the cell-pairing rule required by MAE on two unpaired single-cell populations.
- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1]` — **confidence=uncertain** — Elementwise expression reconstruction error is reported without the cell-pairing rule required by MSE on two unpaired single-cell populations.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2]` — **confidence=uncertain** — Spearman gene-rank agreement is reported for differential-expression effects; all unreported DE and aggregation choices remain explicit uncertainty.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — Matched untreated controls are implied by differential-expression evaluation, but the exact construction is not reported.
- `protocols[3]` — **confidence=uncertain** — Pearson agreement of perturbation effects is explicit, while the precise effect, correlation, and reduction axes are not reported.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5]` — **confidence=uncertain** — Maximum mean discrepancy compares generated and observed A549 cell populations; the evaluation kernel, estimator, and aggregation order are not reported.
- `protocols[5].cell_sample_size` — **confidence=uncertain** — Manuscript refers to generating trajectories from a batch of control cells without stating cell counts or count-matching for ComboSciPlex MMD, and no code is released.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[6].reference_construction` — **confidence=uncertain** — Additive reference xa + xb - c from independently measured constituent single perturbations and matched control.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[7].reference_construction` — **confidence=uncertain** — Additive reference xa + xb - c from independently measured constituent single perturbations and matched control.
- `protocols[8]` — **confidence=uncertain** — F1 compares predicted and observed top-k interaction-associated gene sets, but K and the residual-ranking implementation are not reported.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[8].reference_construction` — **confidence=uncertain** — Additive reference xa + xb - c from independently measured constituent single perturbations and matched control.

### [dbDiffusion.yaml](records/dbDiffusion.yaml)

- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods select the 1,500 genes with the highest total expression for the Replogle expression and effect-size matrices, but no Replogle scoring script is released in the pinned repository.

### [dcaf.yaml](records/dcaf.yaml)

- `protocols[4]` — **confidence=uncertain** — Binary classification of genes with matched-control LFC >= 2, reported in Fig. 3i (all Fig. 3f datasets) and Fig. 5c (mouse brain PFC). The LFC threshold is explicit in L405-L461, but per-cell averaging versus pooled cell-by-gene F1 and optional remain-silenced gene removal (L428) are unresolved because no F1 code is present in DCAF@9390ea2.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods define the three LFC regulation-class F1 scores on matched-control cell-by-gene matrices (and note optional removal of remain-silenced elements), while the pinned BGIResearch/DCAF repository implements only silent/non-silent MSE, MAE, and R2.
- `protocols[5]` — **confidence=uncertain** — Binary classification of genes with strict -2 < LFC < 2, reported in Fig. 3i (all Fig. 3f datasets). The LFC thresholds are explicit in L405-L461, but per-cell averaging versus pooled cell-by-gene F1 and optional remain-silenced gene removal (L447) are unresolved because no F1 code is present in DCAF@9390ea2.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods define the three LFC regulation-class F1 scores on matched-control cell-by-gene matrices (and note optional removal of remain-silenced elements), while the pinned BGIResearch/DCAF repository implements only silent/non-silent MSE, MAE, and R2.
- `protocols[6]` — **confidence=uncertain** — Binary classification of genes with matched-control LFC <= -2, reported in Fig. 3i (all Fig. 3f datasets). The LFC threshold is explicit in L405-L461, but per-cell averaging versus pooled cell-by-gene F1 and optional remain-silenced gene removal (L461) are unresolved because no F1 code is present in DCAF@9390ea2.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods define the three LFC regulation-class F1 scores on matched-control cell-by-gene matrices (and note optional removal of remain-silenced elements), while the pinned BGIResearch/DCAF repository implements only silent/non-silent MSE, MAE, and R2.
- `protocols[7]` — **confidence=uncertain** — Precision of predicted vs. observed up-regulated genes (LFC >= 2) reported in Fig. 3i across all Fig. 3f datasets; per-cell vs. pooled-matrix axis and optional remain-silenced removal are unresolved because no precision code is released in DCAF@9390ea2.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — Fig. 3i plots Mean precision for up-regulated genes (LFC >= 2), while the pinned BGIResearch/DCAF repository implements only silent/non-silent MSE, MAE, and R2.
- `protocols[8]` — **confidence=uncertain** — Recall of predicted vs. observed up-regulated genes (LFC >= 2) reported in Fig. 3i across all Fig. 3f datasets; per-cell vs. pooled-matrix axis and optional remain-silenced removal are unresolved because no recall code is released in DCAF@9390ea2.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — Fig. 3i plots Mean recall for up-regulated genes (LFC >= 2), while the pinned BGIResearch/DCAF repository implements only silent/non-silent MSE, MAE, and R2.
- `protocols[9]` — **confidence=uncertain** — Precision of predicted vs. observed non-significantly regulated genes (-2 < LFC < 2) reported in Fig. 3i across all Fig. 3f datasets; per-cell vs. pooled-matrix axis and optional remain-silenced removal are unresolved because no precision code is released in DCAF@9390ea2.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — Fig. 3i plots Mean precision for non-significantly regulated genes (-2 < LFC < 2), while the pinned BGIResearch/DCAF repository implements only silent/non-silent MSE, MAE, and R2.
- `protocols[10]` — **confidence=uncertain** — Recall of predicted vs. observed non-significantly regulated genes (-2 < LFC < 2) reported in Fig. 3i across all Fig. 3f datasets; per-cell vs. pooled-matrix axis and optional remain-silenced removal are unresolved because no recall code is released in DCAF@9390ea2.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — Fig. 3i plots Mean recall for non-significantly regulated genes (-2 < LFC < 2), while the pinned BGIResearch/DCAF repository implements only silent/non-silent MSE, MAE, and R2.
- `protocols[11]` — **confidence=uncertain** — Precision of predicted vs. observed down-regulated genes (LFC <= -2) reported in Fig. 3i across all Fig. 3f datasets; per-cell vs. pooled-matrix axis and optional remain-silenced removal are unresolved because no precision code is released in DCAF@9390ea2.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — Fig. 3i plots Mean precision for down-regulated genes (LFC <= -2), while the pinned BGIResearch/DCAF repository implements only silent/non-silent MSE, MAE, and R2.
- `protocols[12]` — **confidence=uncertain** — Recall of predicted vs. observed down-regulated genes (LFC <= -2) reported in Fig. 3i across all Fig. 3f datasets; per-cell vs. pooled-matrix axis and optional remain-silenced removal are unresolved because no recall code is released in DCAF@9390ea2.
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — Fig. 3i plots Mean recall for down-regulated genes (LFC <= -2), while the pinned BGIResearch/DCAF repository implements only silent/non-silent MSE, MAE, and R2.
- `reporting_pipelines[5]` — **status=unresolved, confidence=uncertain** — Methods (L405-L461) define F1 on N_cell x N_gene DIR matrices without resolving whether per-cell F1 scores are averaged across cells or computed on flattened global matrices, Fig. 3i plots distributions across all Fig. 3f datasets, and BGIResearch/DCAF@9390ea2 implements no F1 metric.
- `reporting_pipelines[6]` — **status=unresolved, confidence=uncertain** — Methods (L405-L461) define F1 on N_cell x N_gene DIR matrices without resolving whether per-cell F1 scores are averaged across cells or computed on flattened global matrices, Fig. 3i plots distributions across all Fig. 3f datasets, and BGIResearch/DCAF@9390ea2 implements no F1 metric.
- `reporting_pipelines[7]` — **status=unresolved, confidence=uncertain** — Methods (L405-L461) define F1 on N_cell x N_gene DIR matrices without resolving whether per-cell F1 scores are averaged across cells or computed on flattened global matrices, Fig. 3i plots distributions across all Fig. 3f datasets, and BGIResearch/DCAF@9390ea2 implements no F1 metric.
- `reporting_pipelines[8]` — **status=unresolved, confidence=uncertain** — Fig. 3i reports Mean precision for up-regulated genes across all Fig. 3f datasets, but Methods (L405-L461) do not specify per-cell vs. pooled-matrix averaging or dataset-level aggregation, and BGIResearch/DCAF@9390ea2 implements no precision metric.
- `reporting_pipelines[9]` — **status=unresolved, confidence=uncertain** — Fig. 3i reports Mean recall for up-regulated genes across all Fig. 3f datasets, but Methods (L405-L461) do not specify per-cell vs. pooled-matrix averaging or dataset-level aggregation, and BGIResearch/DCAF@9390ea2 implements no recall metric.
- `reporting_pipelines[10]` — **status=unresolved, confidence=uncertain** — Fig. 3i reports Mean precision for non-significantly regulated genes across all Fig. 3f datasets, but Methods (L405-L461) do not specify per-cell vs. pooled-matrix averaging or dataset-level aggregation, and BGIResearch/DCAF@9390ea2 implements no precision metric.
- `reporting_pipelines[11]` — **status=unresolved, confidence=uncertain** — Fig. 3i reports Mean recall for non-significantly regulated genes across all Fig. 3f datasets, but Methods (L405-L461) do not specify per-cell vs. pooled-matrix averaging or dataset-level aggregation, and BGIResearch/DCAF@9390ea2 implements no recall metric.
- `reporting_pipelines[12]` — **status=unresolved, confidence=uncertain** — Fig. 3i reports Mean precision for down-regulated genes across all Fig. 3f datasets, but Methods (L405-L461) do not specify per-cell vs. pooled-matrix averaging or dataset-level aggregation, and BGIResearch/DCAF@9390ea2 implements no precision metric.
- `reporting_pipelines[13]` — **status=unresolved, confidence=uncertain** — Fig. 3i reports Mean recall for down-regulated genes across all Fig. 3f datasets, but Methods (L405-L461) do not specify per-cell vs. pooled-matrix averaging or dataset-level aggregation, and BGIResearch/DCAF@9390ea2 implements no recall metric.

### [decant.yaml](records/decant.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — matched control bag by cell line and treatment time
- `protocols[1].reference_construction` — **confidence=uncertain** — matched control bag by cell line and treatment time
- `protocols[2].reference_construction` — **confidence=uncertain** — matched control bag by cell line and treatment time
- `protocols[3].reference_construction` — **confidence=uncertain** — matched control bag by cell line and treatment time

### [dengPerturbAlignAdaptiveMultiReference2026.yaml](records/dengPerturbAlignAdaptiveMultiReference2026.yaml)

- `protocols[3]` — **confidence=uncertain** — Compare predicted and observed response distributions. Kernel, bandwidth, estimator and feature encoding used for this score are unspecified.
- `protocols[3].cell_sample_size` — **confidence=uncertain** — The paper supplies eight control prompts per condition. The numbers of observed and generated responses entering each distributional distance are unresolved.
- `protocols[4]` — **confidence=uncertain** — Compare predicted and observed response distributions. The ground metric, projection and numerical estimator are unspecified.
- `protocols[4].cell_sample_size` — **confidence=uncertain** — The paper supplies eight control prompts per condition. The numbers of observed and generated responses entering each distributional distance are unresolved.

### [devarakondaScDEFTDeepLearning2026.yaml](records/devarakondaScDEFTDeepLearning2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — matched pre-treatment donor-neighborhood mean
- `protocols[1].reference_construction` — **confidence=uncertain** — matched pre-treatment donor-neighborhood mean
- `protocols[2].reference_construction` — **confidence=uncertain** — matched pre-treatment donor-neighborhood mean
- `protocols[3].reference_construction` — **confidence=uncertain** — matched pre-treatment donor-neighborhood mean

### [dibaeiniaVirtualCellsNeed2026.yaml](records/dibaeiniaVirtualCellsNeed2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The downstream HVG universe is given. No separate treatment of the directly perturbed gene at scoring is reported.
- `protocols[0].reference_construction` — **confidence=uncertain** — Non-targeting control for the same donor and activation timepoint. The paper does not resolve whether observed control profiles are reused on the predicted side.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The downstream HVG universe is given. No separate treatment of the directly perturbed gene at scoring is reported.
- `protocols[1].reference_construction` — **confidence=uncertain** — Non-targeting control for the same donor and activation timepoint. The paper does not resolve whether observed control profiles are reused on the predicted side.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The downstream HVG universe is given. No separate treatment of the directly perturbed gene at scoring is reported.
- `protocols[2].reference_construction` — **confidence=uncertain** — Non-targeting control for the same donor and activation timepoint. The paper does not resolve whether observed control profiles are reused on the predicted side.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The downstream HVG universe is given. No separate treatment of the directly perturbed gene at scoring is reported.
- `protocols[3].reference_construction` — **confidence=uncertain** — Non-targeting control for the same donor and activation timepoint, subsampled to match the number of perturbed cells per triplet (Appendix C.7, L379). The paper does not resolve whether observed control profiles are reused on the predicted side.

### [doFormer.yaml](records/doFormer.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].reference_construction` — **confidence=uncertain** — matched control cells in the target cell line
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[9].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[10].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[11].reference_construction` — **confidence=uncertain** — matched control cells in the target cell line
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[12].reference_construction` — **confidence=uncertain** — matched control cells in the target cell line
- `protocols[13].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[13].reference_construction` — **confidence=uncertain** — matched control cells in the target cell line

### [dongCausallyStructuredDifferential2026.yaml](records/dongCausallyStructuredDifferential2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper does not establish how directly targeted genes enter the final score in this arm.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper does not establish how directly targeted genes enter the final score in this arm.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper does not establish how directly targeted genes enter the final score in this arm.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper does not establish how directly targeted genes enter the final score in this arm.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper does not establish how directly targeted genes enter the final score in this arm.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper does not establish how directly targeted genes enter the final score in this arm.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper does not establish how directly targeted genes enter the final score in this arm.
- `protocols[13].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper does not establish how directly targeted genes enter the final score in this arm.
- `protocols[14].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper does not establish how directly targeted genes enter the final score in this arm.

### [dynamo.yaml](records/dynamo.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].reference_construction` — **confidence=uncertain** — dataset-specific observed non-targeting-control mean
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — dataset-specific observed non-targeting-control mean
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — dataset-specific observed non-targeting-control mean

### [eVAE.yaml](records/eVAE.yaml)

- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].reference_construction` — **confidence=uncertain** — cytokine-matched control population
- `protocols[7].reference_construction` — **confidence=uncertain** — subtract observed control log1p(CP10K) pseudobulk mean (ctrl_pb_real)
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[9].reference_construction` — **confidence=uncertain** — Observed: subtract observed control log1p(CP10K) mean (true_ctrl_mean). Predicted: subtract predicted control log1p(CP10K) mean (pred_ctrl_mean, falling back to true_ctrl_mean if absent).

### [fanCARDCausalRepresentation2026.yaml](records/fanCARDCausalRepresentation2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Mean squared error on the 20 non-dropout DE genes divided by error of the unperturbed mean on the same genes.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Pearson between perturbed expression means on the observed top-20 non-dropout DE genes.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Pearson after subtracting the same control-gene means from predicted and measured profiles.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Fraction of genes assigned an incorrect direction relative to the control. The code exposes both opposite-sign and zero-versus-nonzero cases; the plotted combination is unspecified.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Observed positive genes satisfy differential expression and concordant regulatory direction across G0/G1, S and G2/M. Among the 20 largest predicted changes, count correct identity and direction.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Observed positive genes satisfy differential expression and concordant regulatory direction across G0/G1, S and G2/M. Among stable experimental response genes, count predicted calls passing the same threshold and recovering the true direction.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — Pearson correlation of observed and predicted log2 fold changes relative to the non-diabetic baseline.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — Pearson correlation of observed and predicted log2 fold changes relative to the non-diabetic baseline.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — Overlap of the predicted and measured DEG rankings at 50 genes.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — Pearson correlation of observed and predicted log2 fold changes relative to the non-diabetic baseline.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — Overlap of the predicted and measured DEG rankings at 100 genes.
- `protocols[13].reference_construction` — **confidence=uncertain** — Agreement of response direction on the top 20 DE genes.

### [fanD2R2DiscreteDiffusion2026.yaml](records/fanD2R2DiscreteDiffusion2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Predicted and observed condition means are both centered by the control mean.
- `protocols[0].reference_construction` — **confidence=uncertain** — Both observed and predicted changes use the common control mean from the evaluation definition.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Compute log2 fold change relative to control with pseudocount 0.1.
- `protocols[1].reference_construction` — **confidence=uncertain** — Both observed and predicted changes use the common control mean from the evaluation definition.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Project into the reference PCA space and compare condition centroids.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Symmetrized KL in reference PCA space. The distributional estimator is unspecified.
- `protocols[3].cell_sample_size` — **confidence=uncertain** — Symmetrized KL in reference PCA space. The distributional estimator is unspecified.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Compute log2 fold change relative to control with pseudocount 0.1.
- `protocols[4].reference_construction` — **confidence=uncertain** — Both observed and predicted changes use the common control mean from the evaluation definition.

### [fangCellGraphCompassModelingSingle2025.yaml](records/fangCellGraphCompassModelingSingle2025.yaml)

- `protocols[6]` — **confidence=uncertain** — Pearson correlation computed per gene across all test cells between predicted and ground-truth expression profiles (Fig. 5c scatter comparison against GEARS and scGPT).
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Fig. 5c plots per-gene correlation coefficients across test cells; pinned src/test_pert.py does not contain the per-gene plotting/scoring callsite so target-gene exclusions or zero-variance gene filters cannot be verified.

### [fengKnowledgedrivenFrameworkPredicting2026.yaml](records/fengKnowledgedrivenFrameworkPredicting2026.yaml)

- `reporting_pipelines[1]` — **status=unresolved** — Released evaluators disagree; Tahoe averages per-condition top-50 correlations, whereas the multi-cell path flattens condition-by-gene values before one correlation (and eval_combosciplex.py omits pearson_delta_de). The five-run mean/95% CI path is also not released.
- `reporting_pipelines[4]` — **status=unresolved** — The Tahoe and ComboSciPlex evaluators compute uncentered condition-by-HVG MSE (and Tahoe equally averages cell-line values), whereas eval_multi_cell.py omits mse_hvg and the five-run mean/95% CI reporting script is not released.
- `reporting_pipelines[5]` — **status=unresolved** — The Tahoe evaluator computes MSE on top-50 response deltas, but complete matching paths are absent from the released multi-cell and combination evaluators; the DEG-selection and five-run reporting conflicts remain unresolved.
- `reporting_pipelines[6]` — **status=unresolved** — Released evaluators split on distance metric (eval_tahoe.py uses euclidean, eval_multi_cell.py uses cityblock, and eval_combosciplex.py omits PDS), Supplementary Section A.9 is missing, and the five-run reporting script is unreleased, so the shared reporting pipeline remains unresolved.

### [fuBenchmarkingGeneExpression2026.yaml](records/fuBenchmarkingGeneExpression2026.yaml)

- `protocols[0]` — **confidence=uncertain** — For each held-out condition, compare predicted and measured mean log-normalized expression across the modeled genes, without control subtraction. This coefficient penalizes absolute level and scale errors.
- `protocols[1]` — **confidence=uncertain** — Canonical protocol encodes the manuscript Methods definition (Spearman correlation of Scanpy Wilcoxon rank_genes_groups log-fold changes across genes with defined values on both sides). Released plotting code and api.py instead surface pred_mean_genediff_spearman across all 5,412 HVGs (documented in code_review.discrepancy), and the shared latent-shift STPerturbationEvaluator driver is absent from the public repository.
- `protocols[1].reference_construction` — **confidence=uncertain** — CellFlow (eval_cf.py) uses observed PBS controls for measured treated cells and decoded PBS controls for predicted treated cells matched by donor and cell type; STATE (eval_st.py) delegates control handling to missing STPerturbationEvaluator (st_pert.py).
- `protocols[2]` — **confidence=uncertain** — Measure recovery of the observed condition’s responsive genes using twice the set intersection divided by the combined list lengths. This is binary F1 for gene membership. Opposite effect directions can overlap because the ranking uses absolute LFC.
- `protocols[2].reference_construction` — **confidence=uncertain** — CellFlow (eval_cf.py) uses observed PBS controls for measured treated cells and decoded PBS controls for predicted treated cells matched by donor and cell type; STATE (eval_st.py) delegates control handling to missing STPerturbationEvaluator (st_pert.py).
- `protocols[3]` — **confidence=uncertain** — Euclidean energy distance between observed and decoded single-cell distributions in a shared 50-PC space fitted on ground-truth cells.
- `protocols[3].cell_sample_size` — **confidence=uncertain** — eval_cf.py (CellFlow, Fig. 4g) caps perturbed cells at max_cells=1,000 (min_cells=30 in st_pert.yaml), resamples predictions to n_pert, and slices X_pred and X_true_sub to equal count n_eval = min(len(X_pred), len(X_true_sub)) <= 1,000; STATE's STPerturbationEvaluator (st_pert.py) is absent from ReconEval@ec515810.
- `protocols[4]` — **confidence=uncertain** — Spearman correlation across cell-type-applicable Immune Dictionary cytokine activity scores between observed and decoded condition populations.
- `protocols[5]` — **confidence=uncertain** — Mean across valid PROGENy pathways of the per-pathway Spearman correlation between observed and reconstructed cell-level ULM pathway activity scores (intended across corresponding cells; in latent shift eval_cf.py slices unpaired random cell clouds to equal length while st_pert.py is absent).
- `protocols[5].cell_sample_size` — **confidence=uncertain** — In CellFlow latent shift (eval_cf.py#L326-L378,L404-L410), independently sampled X_pred and X_true_sub (no 1-to-1 cell correspondence) are sliced to equal length n_eval <= 1,000 (max_cells=1,000), feeding arbitrary unpaired rows into _pathway.py; STATE's STPerturbationEvaluator (st_pert.py) is absent from ReconEval@ec515810.
- `protocols[6]` — **confidence=uncertain** — Manuscript defines Cell cycle as the proportion of paired cells whose discrete G1, S, or G2/M cell-cycle phase assignment matches between observed and reconstructed cells; in latent shift eval_cf.py slices independently sampled unpaired cell clouds to equal length [:n_eval], while STATE's st_pert.py is absent.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — _cellcycle.py#L383-L391 returns NaN unless n_cells_true == n_cells_recon (intended for paired end-to-end cells); however, in CellFlow latent shift eval_cf.py#L326-L378,L404-L410 independently samples X_true_sub and X_pred (no 1-to-1 cell correspondence) and slices both to equal length n_eval <= 1,000, bypassing the NaN guard, while STATE's st_pert.py is absent from ReconEval@ec515810.
- `reporting_pipelines[0]` — **confidence=uncertain** — Apply the same sequence separately for STATE in Figure 4d and CellFlow in Figure 4g. Their displayed model sets define separate numeric scales; base_eval_st.yaml and base_eval_cf.yaml default to test_fraction=1.0, train_fraction=0.10, and no_ctrl=false (without CLI overrides or regenerate_summary_csvs.py), and fig4_clean.ipynb consumes unreleased ../frozen/figs/decoder_only_{st,cf}.csv files while st_pert.py is absent.
- `reporting_pipelines[1]` — **confidence=uncertain** — Apply the same sequence separately for STATE in Figure 4d and CellFlow in Figure 4g. Their displayed model sets define separate numeric scales; base_eval_st.yaml and base_eval_cf.yaml default to test_fraction=1.0, train_fraction=0.10, and no_ctrl=false (without CLI overrides or regenerate_summary_csvs.py), and fig4_clean.ipynb consumes unreleased ../frozen/figs/decoder_only_{st,cf}.csv files while st_pert.py is absent.
- `reporting_pipelines[2]` — **confidence=uncertain** — Apply the same sequence separately for STATE in Figure 4d and CellFlow in Figure 4g. Their displayed model sets define separate numeric scales; base_eval_st.yaml and base_eval_cf.yaml default to test_fraction=1.0, train_fraction=0.10, and no_ctrl=false (without CLI overrides or regenerate_summary_csvs.py), and fig4_clean.ipynb consumes unreleased ../frozen/figs/decoder_only_{st,cf}.csv files while st_pert.py is absent.
- `reporting_pipelines[3]` — **confidence=uncertain** — Apply the same sequence separately for STATE in Figure 4d and CellFlow in Figure 4g; base_eval_st.yaml and base_eval_cf.yaml default to test_fraction=1.0, train_fraction=0.10, and no_ctrl=false (without CLI overrides or regenerate_summary_csvs.py), and fig4_clean.ipynb consumes unreleased ../frozen/figs/decoder_only_{st,cf}.csv files while st_pert.py is absent.
- `reporting_pipelines[4]` — **confidence=uncertain** — Apply the same sequence separately for STATE in Figure 4d and CellFlow in Figure 4g; base_eval_st.yaml and base_eval_cf.yaml default to test_fraction=1.0, train_fraction=0.10, and no_ctrl=false (without CLI overrides or regenerate_summary_csvs.py), and fig4_clean.ipynb consumes unreleased ../frozen/figs/decoder_only_{st,cf}.csv files while st_pert.py is absent.
- `reporting_pipelines[5]` — **confidence=uncertain** — Apply the same sequence separately for STATE in Figure 4d and CellFlow in Figure 4g; base_eval_st.yaml and base_eval_cf.yaml default to test_fraction=1.0, train_fraction=0.10, and no_ctrl=false (without CLI overrides or regenerate_summary_csvs.py), and fig4_clean.ipynb consumes unreleased ../frozen/figs/decoder_only_{st,cf}.csv files while st_pert.py is absent.
- `reporting_pipelines[6]` — **confidence=uncertain** — Apply the same sequence separately for STATE in Figure 4d and CellFlow in Figure 4g; base_eval_st.yaml and base_eval_cf.yaml default to test_fraction=1.0, train_fraction=0.10, and no_ctrl=false (without CLI overrides or regenerate_summary_csvs.py), and fig4_clean.ipynb consumes unreleased ../frozen/figs/decoder_only_{st,cf}.csv files while st_pert.py is absent.

### [gallone2026.yaml](records/gallone2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Per-perturbation top 20 DE genes, from study HVGs; DE test and target-gene masking are unspecified.

### [gandhiTahoex1ScalingPerturbationTrained2025.yaml](records/gandhiTahoex1ScalingPerturbationTrained2025.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Same-line DMSO controls pooled without matching the treatment plate.
- `protocols[1].reference_construction` — **confidence=uncertain** — Same-line DMSO controls from the same plate as the treated cells.

### [gears.yaml](records/gears.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — controls
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [genePert.yaml](records/genePert.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — all control cells
- `protocols[1].reference_construction` — **confidence=uncertain** — all control cells

### [ghajariPlateDesignConfounds2026.yaml](records/ghajariPlateDesignConfounds2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — PBS control pseudobulk matched within each (donor, cell_type) context.

### [hasanajMultimodalBenchmarkingFoundation2025.yaml](records/hasanajMultimodalBenchmarkingFoundation2025.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1]` — **confidence=uncertain** — The paper states that this sensitivity analysis was computed but gives neither its DE procedure nor exact gene count; those fields remain unresolved rather than being borrowed from the separate GO-function task.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4]` — **confidence=uncertain** — Macro-F1 evaluates multi-label GO-term predictions, not gene-level expression reconstruction; it is retained because the labels are explicitly derived from the observed transcriptomic perturbation response. The comparison axis is unresolved because the paper reports "macro-F1" for MultiOutputClassifier without specifying whether F1 is macro-averaged across the 966 GO-term labels (across_conditions_per_feature) or per perturbation across GO terms (across_features_per_condition).
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — Section 4 (64d1b05b:L70) states "average l2 error on per-perturbation DE genes" and that "All test metrics are computed using 5-fold cross validation", implying per-perturbation averaging within a fold, but does not plot or tabulate this sensitivity metric or specify whether per-perturbation scores are averaged per fold and then across the 5 folds or pooled across folds.
- `reporting_pipelines[2]` — **status=unresolved** — The sensitivity metric is named and its conclusions reported, but the paper does not state whether per-perturbation cosine values are averaged within folds.
- `reporting_pipelines[3]` — **status=unresolved, confidence=uncertain** — Metric identity is resolved as Spearman correlation; only the reduction across test perturbations and folds remains unresolved.
- `reporting_pipelines[4]` — **status=unresolved, confidence=uncertain** — Section 4 and Figure 4 report 5-fold cross-validated Macro-F1 sorted by average performance across folds with error bars, without specifying the exact fold-averaging formula or whether Macro-F1 is computed per fold or pooled.

### [hePredictingCellspecificGene2025.yaml](records/hePredictingCellspecificGene2025.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — For Perturb-seq, DKO removes the target gene from binary presence input (forcing its predicted expression to 0), but the manuscript does not state whether the target gene is excluded from the Bray-Curtis comparison vector.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Manuscript does not state whether the perturbed target gene is masked when computing Perturb-seq Bray-Curtis dissimilarities.

### [hoEMBERContextualizedGene2026.yaml](records/hoEMBERContextualizedGene2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because the DESeq2 construction script is unreleased.
- `protocols[1].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because the DESeq2 construction script is unreleased.
- `protocols[2].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because the DESeq2 construction script is unreleased.
- `protocols[3].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because the DESeq2 construction script is unreleased.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods describe ranking the full pool of eligible readout genes per perturbation and computing precision and recall at top 10, 20, 50, and 100, without specifying whether self-target (pert == gene) pairs are excluded or retained.
- `protocols[4].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because both the DESeq2 construction script and top-K budget evaluator are unreleased.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods describe ranking the full pool of eligible readout genes per perturbation and computing precision and recall at top 10, 20, 50, and 100, without specifying whether self-target (pert == gene) pairs are excluded or retained.
- `protocols[5].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because both the DESeq2 construction script and top-K budget evaluator are unreleased.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods describe ranking the full pool of eligible readout genes per perturbation and computing precision and recall at top 10, 20, 50, and 100, without specifying whether self-target (pert == gene) pairs are excluded or retained.
- `protocols[6].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because both the DESeq2 construction script and top-K budget evaluator are unreleased.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods describe ranking the full pool of eligible readout genes per perturbation and computing precision and recall at top 10, 20, 50, and 100, without specifying whether self-target (pert == gene) pairs are excluded or retained.
- `protocols[7].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because both the DESeq2 construction script and top-K budget evaluator are unreleased.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods describe ranking the full pool of eligible readout genes per perturbation and computing precision and recall at top 10, 20, 50, and 100, without specifying whether self-target (pert == gene) pairs are excluded or retained.
- `protocols[8].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because both the DESeq2 construction script and top-K budget evaluator are unreleased.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods describe ranking the full pool of eligible readout genes per perturbation and computing precision and recall at top 10, 20, 50, and 100, without specifying whether self-target (pert == gene) pairs are excluded or retained.
- `protocols[9].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because both the DESeq2 construction script and top-K budget evaluator are unreleased.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods describe ranking the full pool of eligible readout genes per perturbation and computing precision and recall at top 10, 20, 50, and 100, without specifying whether self-target (pert == gene) pairs are excluded or retained.
- `protocols[10].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because both the DESeq2 construction script and top-K budget evaluator are unreleased.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods describe ranking the full pool of eligible readout genes per perturbation and computing precision and recall at top 10, 20, 50, and 100, without specifying whether self-target (pert == gene) pairs are excluded or retained.
- `protocols[11].reference_construction` — **confidence=uncertain** — Binary DE labels are derived via pseudobulk DESeq2 against non-targeting controls; exact control-matching covariates are omitted because both the DESeq2 construction script and top-K budget evaluator are unreleased.
- `protocols[13].reference_construction` — **confidence=uncertain** — The input atlas is already control-referenced DESeq2 log2 fold change; the evaluator applies no further control subtraction.
- `protocols[15].reference_construction` — **confidence=uncertain** — The input atlas is already control-referenced DESeq2 log2 fold change; the evaluator applies no further control subtraction.
- `protocols[17].reference_construction` — **confidence=uncertain** — The input atlas is already control-referenced DESeq2 log2 fold change; the evaluator applies no further control subtraction.
- `protocols[19].reference_construction` — **confidence=uncertain** — The input atlas is already control-referenced DESeq2 log2 fold change; the evaluator applies no further control subtraction.

### [houAccessibleReproducibleDeployment2026.yaml](records/houAccessibleReproducibleDeployment2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The sources do not specify a separate rule for scoring the directly perturbed gene.
- `protocols[0].reference_construction` — **confidence=uncertain** — Mean expression in matched control cells.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The sources do not specify a separate rule for scoring the directly perturbed gene.
- `protocols[1].reference_construction` — **confidence=uncertain** — Mean expression in matched control cells.
- `reporting_pipelines[0]` — **status=unresolved, confidence=uncertain** — Figure 5e reports retrieval results; the main-text methods do not establish the exact study-level AUROC reducer.
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — Results (8055c63e:L120) report "mean AUPRC lifts" across the 570 single-TF CRISPR perturbations (Norman n=43, Replogle K562 n=249, Replogle RPE1 n=278), while Methods §4.6.4 (8055c63e:L663) explicitly delegates "study-level aggregation" (whether perturbations are pooled uniformly across the 570 perturbations or averaged per cohort/study first) to unavailable Supplementary Methods (10.64898/2026.01.06.698060v2).

### [huangEscapingCellsDilute2026.yaml](records/huangEscapingCellsDilute2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — same-replicate non-targeting control cells; hESC ground truth uses all guide-assigned cells
- `protocols[1].reference_construction` — **confidence=uncertain** — same-replicate non-targeting controls; hESC ground truth restricted to effectively knocked-down cells
- `protocols[2].reference_construction` — **confidence=uncertain** — same-replicate non-targeting control cells; hESC ground truth uses all guide-assigned cells
- `protocols[3].reference_construction` — **confidence=uncertain** — same-replicate non-targeting controls; hESC ground truth restricted to effectively knocked-down cells
- `protocols[4].reference_construction` — **confidence=uncertain** — same-replicate non-targeting control cells; hESC ground truth uses all guide-assigned cells
- `protocols[5].reference_construction` — **confidence=uncertain** — same-replicate non-targeting controls; hESC ground truth restricted to effectively knocked-down cells

### [hyperMap.yaml](records/hyperMap.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Example notebooks pass precomputed top_20_*.pkl Wilcoxon gene dictionaries into _resolve_idx without releasing the builder script, while evaluate.py:top_genes_global explicitly excludes the perturbed target gene (mean_delta[pert_idx] = 0).
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Example notebooks pass precomputed top_20_*.pkl Wilcoxon gene dictionaries into _resolve_idx without releasing the builder script, while evaluate.py:top_genes_global explicitly excludes the perturbed target gene (mean_delta[pert_idx] = 0).
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods define MAE over the top-20 Wilcoxon-ranked genes without stating target-gene handling, and pinned hypermap/hypermap/evaluate.py does not implement MAE or construct the precomputed Wilcoxon top_genes_dict pickles.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Hypermap_ipsc.ipynb cell 13 passes precomputed top_20_ipsc.pkl Wilcoxon gene dicts to plot_context_boxplot without releasing the builder script, while evaluate.py:top_genes_global explicitly excludes the perturbed target gene (mean_delta[pert_idx] = 0).
- `protocols[5]` — **confidence=uncertain** — Extended Data Fig. 2e plots 'Precision of true vs. predicted DE genes' across all donors on ipsc_unseen_donor (median HyperMap ~0.68), while the caption phrasing 'fraction of correctly predicted DE genes relative to observed DE genes' vs the y-axis label 'Precision' and the absence of DE threshold/test specification or evaluate.py code leave the exact denominator and DE call rule uncertain.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Neither Extended Data Fig. 2e nor evaluate.py documents whether perturbed target genes are retained or excluded in DE precision.
- `reporting_pipelines[4]` — **status=unresolved, confidence=uncertain** — Extended Data Fig. 2e displays one 'All donors' distribution ('aggregated across all donors'), but evaluate.py omits DE precision and it is unresolved whether per-perturbation values were averaged across donors as in get_donor_averaged_metrics or pooled across (donor, perturbation) pairs.

### [inouePerturbRxLearningTreatmentConditioned2026.yaml](records/inouePerturbRxLearningTreatmentConditioned2026.yaml)

- `protocols[0].cell_sample_size` — **confidence=uncertain** — The stated 128 cells per population applies to training. The held-out MMD sampling budget is unspecified.

### [jiangLearningLatentDynamical2026.yaml](records/jiangLearningLatentDynamical2026.yaml)

- `protocols[0]` — **confidence=uncertain** — Root mean squared error (RMSE) between the observed and predicted condition–time expression means; the order of the outer root and pooling is unspecified.
- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 2 and Table 5 all-gene evaluation view. The primary screen also has a training-HVG pipeline; the scored all-gene dimension is not stated for Table 2.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 2 and Table 5 all-gene evaluation view. The primary screen also has a training-HVG pipeline; the scored all-gene dimension is not stated for Table 2.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 2 and Table 5 all-gene evaluation view. The primary screen also has a training-HVG pipeline; the scored all-gene dimension is not stated for Table 2.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Fold-specific training-only top-100 DE evaluation panel.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Fold-specific training-only top-100 DE evaluation panel.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Fold-specific training-only top-100 DE evaluation panel.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Time-matched cardiac DE reference sets against SCR, selected under a top-100 rule; the reported union contains 729 genes.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — Time-matched cardiac DE reference sets against SCR, selected under a top-100 rule; the reported union contains 729 genes.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — Time-matched cardiac DE reference sets against SCR, selected under a top-100 rule; the reported union contains 729 genes.

### [kalyginaWhereSimpleBaselines.yaml](records/kalyginaWhereSimpleBaselines.yaml)

- `protocols[0]` — **confidence=uncertain** — Per-condition weighted MSE over the full evaluation panel; lower is better. Observed absolute t statistics are min-max scaled across genes and squared, but Appendix A.1 (line 336) states the first half supplies DEG masks, directions, and weights whereas Appendix C.1 (line 654) states DEGs and t-scores are computed from the second-half single-cell split; with no author code released, split-half weight provenance and all-zero-weight denominator behavior remain unresolved. Headline Table 1 reports the median over reliability-filtered conditions pooled across datasets within scenario; Figure 4 reports the mean on jiang24 and replogle22 UnseenPert.
- `protocols[1]` — **confidence=uncertain** — Per-condition weighted Pearson correlation over the full evaluation panel; higher is better. Appendix A.1 (line 336) states the first half supplies DEG masks, directions, and weights whereas Appendix C.1 (line 654) states DEGs and t-scores are computed from the second-half single-cell split; with no author code released, split-half weight provenance, numerical epsilon, and all-zero-weight behavior remain unresolved. Headline Table 1 reports the median over reliability-filtered conditions pooled across datasets within scenario; Figure 4 reports the mean on jiang24 and replogle22 UnseenPert.
- `protocols[2]` — **confidence=uncertain** — Per-condition Lin concordance correlation coefficient with weighted covariance, weighted variances, and weighted means; higher is better. Appendix A.1 (line 336) states the first half supplies DEG masks, directions, and weights whereas Appendix C.1 (line 654) states DEGs and t-scores are computed from the second-half single-cell split; with no author code released, split-half weight provenance, numerical epsilon, and all-zero-weight behavior remain unresolved. Headline Table 1 reports the median over reliability-filtered conditions pooled across datasets within scenario; Figure 4 reports the mean on jiang24 and replogle22 UnseenPert.
- `protocols[3]` — **confidence=uncertain** — For observed significant DEGs, compare the sign of the predicted control-centered response with the observed DEG direction. Appendix A.1 (line 336) assigns DEG masks and directions to the first half whereas Appendix C.1 (line 654) computes DEGs from the second-half single-cell split; additionally, Appendix B.6.4 says rows with fewer than five signed genes return NaN, while Table 1 says perturbations with no reproducible DEGs contribute zero (behavior for one to four DEGs and split-half DEG provenance remain unresolved without released code). Headline Table 1 reports the median over reliability-filtered conditions pooled across datasets within scenario; Figure 4 reports the mean on jiang24 and replogle22 UnseenPert.
- `protocols[4]` — **confidence=uncertain** — The observed positive-direction DEG set is evaluated by an unweighted GSEA running-sum enrichment score (one-sided KS deviation) over all G panel genes ranked by predicted control-centered response in descending order. Appendix A.1 (line 336) vs Appendix C.1 (line 654) conflict on whether DEGs come from the first or second split-half, Appendix B.6.6 (y_{k,g} > 0) vs C.1 (positive t-score) differ on sign definition, and sets with fewer than five genes return NaN without stating the subsequent NaN reduction behavior. Headline Table 1 takes the median over the fixed reliability-filtered conditions pooled across datasets within scenario.
- `protocols[5]` — **confidence=uncertain** — The observed negative-direction DEG set is evaluated by an unweighted GSEA running-sum enrichment score (one-sided KS deviation) over all G panel genes ranked by predicted control-centered response in ascending order. Appendix A.1 (line 336) vs Appendix C.1 (line 654) conflict on whether DEGs come from the first or second split-half, Appendix B.6.6 (y_{k,g} < 0) vs C.1 (negative t-score) differ on sign definition, and sets with fewer than five genes return NaN without stating the subsequent NaN reduction behavior. Headline Table 1 takes the median over the fixed reliability-filtered conditions pooled across datasets within scenario.
- `protocols[6]` — **confidence=uncertain** — The headline panel and raw tables report a lower-is-better cosine rank, but the submission's metric appendix defines cosine-distance PDS rather than cosine rank. Candidate direction, rank normalization, tie handling, and per-row reduction therefore remain unresolved. Headline reporting is nevertheless explicit: median over the fixed reliability-filtered conditions pooled across datasets within scenario.
- `protocols[7]` — **confidence=uncertain** — Figure 2A and Appendix D apply the control-bounded Baseline Saturation construction to DEG-weighted Pearson. The per-condition metric uses observed absolute-t min-max-square weights (split-half provenance unresolved between Appendix A.1 line 336 and Appendix C.1 line 654, and all-zero-weight denominator handling unstated); Baseline Saturation selects the positive control by metric-wide median, selects the best simple baseline by mean saturation, clips each value to [0,1], and reports the median over retained perturbations.
- `reporting_pipelines[0]` — **confidence=uncertain** — Table 1 reports the median raw per-condition metric pooled across datasets separately within each scenario; however, Appendix G Tables 5-13 report per-dataset raw scores without explicitly stating whether per-dataset entries are medians or means.
- `reporting_pipelines[1]` — **confidence=uncertain** — Table 1 reports the median raw per-condition metric pooled across datasets separately within each scenario; however, Appendix G Tables 5-13 report per-dataset raw scores without explicitly stating whether per-dataset entries are medians or means.
- `reporting_pipelines[2]` — **confidence=uncertain** — Section 4.2 and Table 1 caption describe scenario-level medians across the seven metrics, but Table 1 prints only MSE_wt, Pears_wt, and Dir. acc.; raw CCC_wt values appear in Appendix G Tables 5-13 without explicitly stating whether per-dataset entries are medians or means.
- `reporting_pipelines[3]` — **confidence=uncertain** — The median headline reduction is explicit. Appendix B.6.4 returns NaN below five signed genes, whereas Table 1 assigns zero when no reproducible DEGs exist; handling of one-to-four-DEG rows is not stated.
- `reporting_pipelines[4]` — **confidence=uncertain** — Section 4.2 and Table 1 caption describe scenario-level medians across the seven metrics, but Table 1 prints only MSE_wt, Pears_wt, and Dir. acc. while raw GSEA scores appear in Appendix G Tables 5-13 (per-dataset aggregation unstated), and the submission does not state whether GSEA rows returning NaN for DEG sets smaller than five are omitted or otherwise handled.
- `reporting_pipelines[5]` — **confidence=uncertain** — Section 4.2 and Table 1 caption describe scenario-level medians across the seven metrics, but Table 1 prints only MSE_wt, Pears_wt, and Dir. acc. while raw GSEA scores appear in Appendix G Tables 5-13 (per-dataset aggregation unstated), and the submission does not state whether GSEA rows returning NaN for DEG sets smaller than five are omitted or otherwise handled.
- `reporting_pipelines[6]` — **confidence=uncertain** — Section 4.2 and Table 1 caption describe scenario-level medians across the seven metrics, but Table 1 prints only MSE_wt, Pears_wt, and Dir. acc. while raw Cos. rank scores appear in Appendix G Tables 5-13 (per-dataset aggregation unstated); the underlying cosine-rank construction remains not publicly documented.
- `reporting_pipelines[11]` — **confidence=uncertain** — Figure 4 reports the mean over SNR-kept perturbations on jiang24 and replogle22 UnseenPert; handling of one-to-four-DEG NaN rows in that mean remains unstated without released code.
- `reporting_pipelines[12]` — **confidence=uncertain** — Figure 4 and Section 4.3 report the mean over SNR-kept perturbations on jiang24 and replogle22 UnseenPert; the underlying cosine-rank construction remains not publicly documented.

### [kawsarTransferringCRISPRiKnockdown2026.yaml](records/kawsarTransferringCRISPRiKnockdown2026.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — Observed: 500 reference control cells disjoint from model inputs. Predicted: same disjoint 500-cell reference mean as the observed side.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7].reference_construction` — **confidence=uncertain** — Observed: 500 reference control cells disjoint from model inputs. Predicted: same disjoint 500-cell reference mean as the observed side.
- `protocols[8].reference_construction` — **confidence=uncertain** — Observed: 500 reference control cells disjoint from model inputs. Predicted: same disjoint 500-cell reference mean as the observed side.
- `protocols[10].reference_construction` — **confidence=uncertain** — Observed: 500 reference control cells disjoint from model inputs. Predicted: same disjoint 500-cell reference mean as the observed side.
- `protocols[12].reference_construction` — **confidence=uncertain** — Observed: 500 reference control cells disjoint from model inputs. Predicted: same disjoint 500-cell reference mean as the observed side.
- `protocols[13].reference_construction` — **confidence=uncertain** — Observed: 500 reference control cells disjoint from model inputs. Predicted: same disjoint 500-cell reference mean as the observed side.
- `protocols[14].reference_construction` — **confidence=uncertain** — Observed: 500 reference control cells disjoint from model inputs. Predicted: same disjoint 500-cell reference mean as the observed side.

### [langPert.yaml](records/langPert.yaml)

- `reporting_pipelines[0]` — **status=not_publicly_documented** — The current official evaluator defines a gene mean within each perturbation and an equal perturbation mean within each invocation. The paper says the reported result covers the union of all five held-out folds, but the released code does not show whether fold outputs are pooled or fold means receive equal weight. The final cross-fold reduction is not publicly documented. MAE and L1 are ranking-equivalent here because top-20 fixes the gene count.
- `reporting_pipelines[1]` — **status=not_publicly_documented** — The current official evaluator defines a gene mean within each perturbation and an equal perturbation mean within each invocation. Subtracting the same control reference from prediction and observation does not change squared error. The final reduction across the five independently executed folds is not publicly documented.
- `reporting_pipelines[2]` — **status=not_publicly_documented** — The current official evaluator defines Pearson per perturbation and an equal perturbation mean within each invocation. The final reduction across the five independently executed folds is not publicly documented.

### [lcd.yaml](records/lcd.yaml)

- `protocols[2].reference_construction` — **confidence=uncertain** — average observed training-perturbation condition mean, called the perturbed centroid in the final publication

### [leeImmuneVirtualCells2026.yaml](records/leeImmuneVirtualCells2026.yaml)

- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — The replay consumes saved cell arrays.

### [leiPredictingTranscriptionalResponses2026.yaml](records/leiPredictingTranscriptionalResponses2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — vehicle-control pseudobulk used by the Tahoe response release

### [liControlAnchoredResidualFlow2026.yaml](records/liControlAnchoredResidualFlow2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.

### [liMVCBenchMultimodalBenchmark2026.yaml](records/liMVCBenchMultimodalBenchmark2026.yaml)

- `protocols[0]` — **confidence=uncertain** — Despite the reported DEG prefix, all 965 landmark genes are used. Canonical representation encodes the manuscript's intended control-centered delta definition (delta = x - x_c); pinned v1.0.0 code computes uncentered PCC (documented in code_review.discrepancy), and concrete control matching factors are unspecified.
- `protocols[0].reference_construction` — **confidence=uncertain** — Manuscript formulas define delta_true = x_p - x_c and delta_pred = xhat_p - x_c relative to the same matched control centroid x_c (shared_observed pairing), without specifying concrete matching factors in the text; pinned v1.0.0 code (src/metrics.py#L46-L61) omits control subtraction altogether.
- `protocols[1]` — **confidence=uncertain** — Despite the reported DEG prefix, all 965 landmark genes are used. Canonical representation encodes the manuscript's intended control-centered delta definition (delta = x - x_c); pinned v1.0.0 code computes per-profile RMSE directly on uncentered profiles before averaging across perturbations.
- `protocols[1].reference_construction` — **confidence=uncertain** — Manuscript formulas define delta_true = x_p - x_c and delta_pred = xhat_p - x_c relative to the same matched control centroid x_c (shared_observed pairing), without specifying concrete matching factors; pinned v1.0.0 code omits control subtraction.
- `protocols[4]` — **confidence=uncertain** — MVCBench defines Direction_ACC in its general five-metric evaluation framework (theta > 0 unspecified) and reports it explicitly on cpg0016 morphology (Fig. 3a); sign agreement is evaluated on control-centered PBULK deltas restricted to observed features |delta_true,j| > theta (comparison_features.de_definition). Whether Tahoe Direction_ACC results appear in missing Supplementary Figs. 2 or 4 is unresolved because Supplementary Figs. 1-6 are absent from LiteratureDB.
- `protocols[4].reference_construction` — **confidence=uncertain** — Both delta_true and delta_pred subtract the same matched control centroid x_c (shared_observed pairing), but concrete control matching factors are not stated in the manuscript.
- `protocols[5]` — **confidence=uncertain** — Main-text line 88 explicitly states that the LINCS2020 Fig. 4b top-100 HEG benchmark (12 gene representation methods under leave-SMILES-out) was also evaluated on Tahoe_mini plate P1 in Supplementary Fig. 4a, which is missing from LiteratureDB.
- `protocols[5].reference_construction` — **confidence=uncertain** — Evaluated on Tahoe_mini plate P1 using the manuscript's DEG_PCC formulation (shared matched control centroid x_c), without stated control matching factors or access to Supplementary Fig. 4a.
- `reporting_pipelines[6]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[7]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[7].steps[0]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.

### [liMechanismannotatedBenchmarkReveals2026.yaml](records/liMechanismannotatedBenchmarkReveals2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Observed side uses ctrl_real and predicted side uses ctrl_pred (separate_predicted) in run_vc_eval.py and compute_pathway_metrics.py. Methods 4.2.3 and Supp. A.4 specify dataset-matched controls, while run_vc_eval.py uses one control_pert centroid per input AnnData unless --cellline-col is passed.
- `protocols[2].reference_construction` — **confidence=uncertain** — Observed side uses ctrl_real and predicted side uses ctrl_pred (separate_predicted) in run_vc_eval.py and compute_pathway_metrics.py. Methods 4.2.3 and Supp. A.4 specify dataset-matched controls, while run_vc_eval.py uses one control_pert centroid per input AnnData unless --cellline-col is passed.
- `protocols[3].reference_construction` — **confidence=uncertain** — Observed side uses ctrl_real and predicted side uses ctrl_pred (separate_predicted) in run_vc_eval.py and compute_pathway_metrics.py. Methods 4.2.3 and Supp. A.4 specify dataset-matched controls, while run_vc_eval.py uses one control_pert centroid per input AnnData unless --cellline-col is passed.
- `protocols[4].reference_construction` — **confidence=uncertain** — Observed side uses ctrl_real and predicted side uses ctrl_pred (separate_predicted) in run_vc_eval.py and compute_pathway_metrics.py. Methods 4.2.3 and Supp. A.4 specify dataset-matched controls, while run_vc_eval.py uses one control_pert centroid per input AnnData unless --cellline-col is passed.
- `protocols[5].reference_construction` — **confidence=uncertain** — Observed side uses ctrl_real and predicted side uses ctrl_pred (separate_predicted) in run_vc_eval.py and compute_pathway_metrics.py. Methods 4.2.3 and Supp. A.4 specify dataset-matched controls, while run_vc_eval.py uses one control_pert centroid per input AnnData unless --cellline-col is passed.
- `protocols[7]` — **confidence=uncertain** — Paper/code discrepancies: (1) Eq. (S1)-(S2) define atomic gene-dose units (g, d), whereas precompute.py and run_pcs_evaluation.py pool all treatment conditions of a test_id before k=20 random pseudobulking (sample_col=None, min 20 cells) and Hedges' g; (2) Eq. (S4)-(S10) exclude predicted 95% bootstrap CIs crossing zero and weight cases by |C_i|, whereas pinned code maps zero-crossing CIs to NS and weights cases by n_evaluable. Note: the layer-1 unit-level mean of PCS_{g,d} ('Atomic-level PCS', plotted in Fig. 4b/f, 5b, S4 and exported as 'Gene Direction Acc (Layer 1)' in run_all_metrics.py) is an unaggregated sub-component of this PCS protocol rather than a separate 14th metric.
- `protocols[7].reference_construction` — **confidence=uncertain** — Both delta_pred and delta_true subtract the exact same observed pb_ctrl pseudobulk replicates from control.h5ad (shared_observed). Controls are filtered per benchmark_id, tc['control'] (orig.ident), and cell_type on patient_sample datasets (sample_col=None disables replicate/batch grouping).
- `protocols[8]` — **confidence=uncertain** — Ratio of predicted to observed pseudobulk-replicate Hedges' g on confident, directionally concordant UP/DOWN key-gene/dose units with |observed Hedges' g| > 0.2. Paper/code discrepancy: precompute.py and run_esr_evaluation.py pool all treatment conditions of a test_id before k=20 pseudobulking (sample_col=None) and Hedges' g rather than evaluating per gene-dose unit (g, d); standalone run_esr_evaluation.py also defaults tau=0.5 rather than tau_esr=0.2.
- `protocols[8].reference_construction` — **confidence=uncertain** — Both delta_pred and delta_true subtract the exact same observed pb_ctrl pseudobulk replicates from control.h5ad (shared_observed). Controls are filtered per benchmark_id, tc['control'] (orig.ident), and cell_type on patient_sample datasets (sample_col=None disables replicate/batch grouping).
- `protocols[9]` — **confidence=uncertain** — Paper/code discrepancy: manuscript Eq. (S20)-(S23) define within-test-case Spearman correlation across curated gene sets G_i reduced by median across test cases and datasets, whereas pinned gcs_calculator.py pools all valid UP units and all valid DOWN units across test cases within each benchmark (m_min=5) after sign normalization (s_u * delta_u), computes pooled Spearman correlations dGCS_UP and dGCS_DOWN, and takes their median per benchmark.
- `protocols[9].reference_construction` — **confidence=uncertain** — Both delta_pred and delta_true subtract the exact same observed pb_ctrl pseudobulk replicates from control.h5ad (shared_observed). Controls are filtered per benchmark_id, tc['control'] (orig.ident), and cell_type on patient_sample datasets (sample_col=None disables replicate/batch grouping).
- `protocols[10]` — **confidence=uncertain** — Mean absolute predicted Hedges-g on mechanism genes minus the random-set median, divided by the random-set MAD.
- `protocols[10].reference_construction` — **confidence=uncertain** — Predicted representation subtracts observed control.h5ad pseudobulk replicates (sample_col=None), whereas observed representation is curated target-set membership with no control reference.
- `protocols[11].reference_construction` — **confidence=uncertain** — Observed side uses ctrl_real and predicted side uses ctrl_pred (separate_predicted) in run_vc_eval.py and compute_pathway_metrics.py. Methods 4.2.3 and Supp. A.4 specify dataset-matched controls, while run_vc_eval.py uses one control_pert centroid per input AnnData unless --cellline-col is passed.
- `protocols[12].reference_construction` — **confidence=uncertain** — Observed side uses ctrl_real and predicted side uses ctrl_pred (separate_predicted) in run_vc_eval.py and compute_pathway_metrics.py. Methods 4.2.3 and Supp. A.4 specify dataset-matched controls, while run_vc_eval.py uses one control_pert centroid per input AnnData unless --cellline-col is passed.

### [liangKiPERTPredictsResponses2026.yaml](records/liangKiPERTPredictsResponses2026.yaml)

- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[11].reference_construction` — **confidence=uncertain** — Compute row-wise similarity or error on the 6,642-dimensional observed and predicted expression changes, using the corresponding control means.
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — The final scoring panel is described without a metric-specific target-gene rule.
- `protocols[12].reference_construction` — **confidence=uncertain** — Compute row-wise similarity or error on the 6,642-dimensional observed and predicted expression changes, using the corresponding control means.

### [lingshuCell.yaml](records/lingshuCell.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — shared unperturbed pseudobulk
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — shared unperturbed pseudobulk
- `protocols[4]` — **confidence=uncertain** — The prose calls this a per-perturbation Spearman correlation of predicted and observed log-fold changes over observed FDR<0.05 genes, but the printed equation uses the previously defined absolute-delta vectors. The signed-versus-absolute construction is therefore unresolved.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].reference_construction` — **confidence=uncertain** — shared unperturbed pseudobulk
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].reference_construction` — **confidence=uncertain** — shared unperturbed pseudobulk
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[6].reference_construction` — **confidence=uncertain** — shared unperturbed pseudobulk
- `reporting_pipelines[2]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.

### [liuBisonCrossDatasetLearning2026.yaml](records/liuBisonCrossDatasetLearning2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Training controls matched by context, plate, and time with native TRAIN-only fallback.

### [liuCycSeqLeveragingCyclic2025.yaml](records/liuCycSeqLeveragingCyclic2025.yaml)

- `protocols[0]` — **confidence=uncertain** — Table 2 reports higher-is-better R² per drug. Whether the paper uses squared Pearson or a residual-based coefficient and how cells enter the reduction remain unspecified.
- `protocols[0].cell_sample_size` — **confidence=uncertain** — Table 2 does not specify sampling of test cells.
- `protocols[1].cell_sample_size` — **confidence=uncertain** — Table 2 does not specify sampling of test cells.
- `protocols[2].cell_sample_size` — **confidence=uncertain** — Table 2 does not specify sampling of test cells.

### [liuEffectsDistanceMetrics2025.yaml](records/liuEffectsDistanceMetrics2025.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Observed hESC and transferred K562 deltas each use their own cell line controls.
- `protocols[1].reference_construction` — **confidence=uncertain** — Observed hESC and transferred K562 deltas each use their own cell line controls.
- `protocols[2].reference_construction` — **confidence=uncertain** — Observed hESC and transferred K562 deltas each use their own cell line controls.
- `protocols[3].reference_construction` — **confidence=uncertain** — Observed hESC and transferred K562 deltas each use their own cell line controls.

### [liuEvaluatingUtilitiesFoundation2024.yaml](records/liuEvaluatingUtilitiesFoundation2024.yaml)

- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — DE indices supplied in each GEARS batch. When gene indices differ by perturbation the paper does not explain alignment before computing MPC.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — DE indices supplied in each GEARS batch. When gene indices differ by perturbation the paper does not explain alignment before computing MPC.

### [liuPerturbBridgeConditionalLatent2026.yaml](records/liuPerturbBridgeConditionalLatent2026.yaml)

- `protocols[2].reference_construction` — **confidence=uncertain** — matched dataset controls; the dated Cell-Eval proxy subtracts the corresponding observed or predicted control mean from each perturbation mean
- `protocols[3].reference_construction` — **confidence=uncertain** — matched dataset controls inherited from the Cell-Eval preprocessing
- `protocols[4].reference_construction` — **confidence=uncertain** — matched dataset controls inherited from the Cell-Eval preprocessing
- `protocols[5].reference_construction` — **confidence=uncertain** — corresponding observed or predicted control mean is subtracted from each perturbation mean
- `protocols[6].reference_construction` — **confidence=uncertain** — corresponding observed or predicted control mean is subtracted from each perturbation mean
- `protocols[7].reference_construction` — **confidence=uncertain** — corresponding observed or predicted control mean is subtracted from each perturbation mean

### [lopezLargeScaleDifferentiableCausal2022.yaml](records/lopezLargeScaleDifferentiableCausal2022.yaml)

- `protocols[1]` — **confidence=uncertain** — Mean absolute deviation of predicted and observed held-out responses. The feature-wise errors use cell-level expression as the source. The order of averaging over genes and cells is unresolved.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — 1000 selected genes.
- `protocols[1].cell_sample_size` — **confidence=uncertain** — The scoring description does not resolve within-condition aggregation or sampling.

### [lpm.yaml](records/lpm.yaml)

- `protocols[4]` — **confidence=uncertain** — Pearson correlation of predicted and measured changes in log-normalized expression. The released scores do not establish whether entries were pooled before correlation or correlations were first computed per condition.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The published panel and score workbook do not specify whether the perturbed gene was removed before scoring.
- `protocols[4].reference_construction` — **confidence=uncertain** — The caption specifies a control-relative change. It does not identify the exact control means used on the two sides.
- `protocols[5]` — **confidence=uncertain** — Pearson correlation of predicted and measured changes in log-normalized expression. The released scores do not establish whether entries were pooled before correlation or correlations were first computed per condition.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The published panel and score workbook do not specify whether the perturbed gene was removed before scoring.
- `protocols[5].reference_construction` — **confidence=uncertain** — The caption specifies a control-relative change. It does not identify the exact control means used on the two sides.
- `reporting_pipelines[0]` — **status=unresolved, confidence=uncertain** — One value is available per model, dataset and seed. The reduction from held-out perturbation responses to each value, including the ordering of correlation and aggregation, could not be verified.

### [luanCenteredCrosscontextPerturbation2026.yaml](records/luanCenteredCrosscontextPerturbation2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — independently processed observed and predicted non-targeting controls
- `protocols[1].reference_construction` — **confidence=uncertain** — separate observed and predicted non-targeting-control pseudobulks

### [luoCrossmodalTransferEnables2026.yaml](records/luoCrossmodalTransferEnables2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[1].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[2].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[3].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[4].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[5].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[6].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[7].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[8].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[9].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[10].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[11].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[12].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[13].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[14].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[15].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[16].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[17].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[18].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[19].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[20].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[21].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[22].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[23].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[24].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.
- `protocols[25].reference_construction` — **confidence=uncertain** — Prepared signed Level-5 response profile; no additional scoring-stage reference population.

### [luoDirectionConstrained2025.yaml](records/luoDirectionConstrained2025.yaml)

- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Section 3.3 and Fig. 3 define the +/- 5% top-20 DEG diagnostic without publishing implementation code.
- `reporting_pipelines[2]` — **status=unresolved** — For each held-out response, count the selected genes whose predicted mean expression lies within five percent of the observed mean and divide by twenty. The paper does not publish the implementation or exact across-condition reducer for this diagnostic.

### [luoForecastingCellState2026.yaml](records/luoForecastingCellState2026.yaml)

- `protocols[4].cell_sample_size` — **confidence=uncertain** — Paper defines ED_PCC via energy distance without specifying cell sample sizes, and the official CellTempo repository omits the energy-distance evaluation script.

### [maPredictingContextAwareTranscriptional2026.yaml](records/maPredictingContextAwareTranscriptional2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The reported gene panel does not establish special handling of a perturbation target.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The reported gene panel does not establish special handling of a perturbation target.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [maoBenchmarkingVirtualCell2026.yaml](records/maoBenchmarkingVirtualCell2026.yaml)

- `protocols[20].reference_construction` — **confidence=uncertain** — Single-cell-line K562 Norman evaluation; exact observed-vs-predicted control pairing for Fig. 3c-d is not in released VCBench code.
- `protocols[21].reference_construction` — **confidence=uncertain** — Single-cell-line K562 Norman evaluation; exact observed-vs-predicted control pairing for Fig. 3c-d is not in released VCBench code.
- `protocols[22].reference_construction` — **confidence=uncertain** — Single-cell-line K562 Norman evaluation; exact observed-vs-predicted control pairing for Fig. 3c-d is not in released VCBench code.

### [martellMechPertMechanisticConsensus2026.yaml](records/martellMechPertMechanisticConsensus2026.yaml)

- `protocols[0]` — **confidence=uncertain** — Per held-out query, compare the predicted RNA-response vector with its measured counterpart by C20 Pearson. The publication leaves control subtraction, feature ranking and target handling unspecified.
- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper reports C20 without the target-gene handling rule.
- `protocols[0].reference_construction` — **confidence=uncertain** — The scoring reference or centering convention is unspecified.
- `reporting_pipelines[0]` — **status=unresolved, confidence=uncertain** — Table 1 reports a pooled mean and SEM for each training budget. Appendix B.4 reports per-line means and SEM. At N=50 the four published confidence-weighted means average to 0.5396, whereas Table 1 gives 0.583. The weighting and SEM units cannot be recovered.

### [martensEnhancingGenerativePerturbation2024a.yaml](records/martensEnhancingGenerativePerturbation2024a.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].reference_construction` — **confidence=uncertain** — control cells
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — control cells
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — control cells
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — control cells
- `reporting_pipelines[0]` — **status=not_publicly_documented** — The paper reports one value with uncertainty but does not state the exact perturbation- and fold-level reduction; retain the atomic protocol but exclude it from aggregation-scheme comparisons.
- `reporting_pipelines[1]` — **status=not_publicly_documented** — The paper does not state the exact DE test/ranking statistic or the score reduction.
- `reporting_pipelines[2]` — **status=not_publicly_documented** — The paper reports one value with uncertainty but does not state the exact perturbation- and fold-level reduction.
- `reporting_pipelines[3]` — **status=not_publicly_documented** — The paper does not state the exact DE test/ranking statistic or the score reduction.

### [mejjadScDisentangleSequentialDisentanglement2026.yaml](records/mejjadScDisentangleSequentialDisentanglement2026.yaml)

- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — matched control or source-state cells within the evaluated context
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — matched control cells within each held-out context
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[6]` — **confidence=uncertain** — The supplementary Wasserstein-accuracy diagnostic is explicitly gene-wise marginal, making marginal-distribution the strongest available interpretation for the ordinary Wasserstein score. No public code is accessible and the paper still does not publish the order, ground cost, estimator, or ordinary score's exact across-gene reducer, so those implementation details remain unresolved.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — No public code is released and Methods does not specify cell-count matching or subsampling for Wasserstein distance on top-k DEGs.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[9].reference_construction` — **confidence=uncertain** — mean profile across training perturbations
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[11]` — **confidence=uncertain** — Official source tables establish a binary 0/100 score per perturbation rather than a continuous normalized rank. The pattern is consistent with top-1 retrieval of the matching prediction using an observed response as query and MAE as distance. Query direction, candidate pool, centering, strictness, and tie handling remain inferred because the linked scDisentangle repository is private/unavailable and no archive was found.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — The supplementary Wasserstein-accuracy diagnostic is explicitly gene-wise marginal, making marginal-distribution the strongest available interpretation for the ordinary Wasserstein score. No public code is accessible and the paper still does not publish the order, ground cost, estimator, or ordinary score's exact across-gene reducer, so those implementation details remain unresolved.
- `reporting_pipelines[3]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.

### [miaoCytoWavePerturbationCentricPretraining2026.yaml](records/miaoCytoWavePerturbationCentricPretraining2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].reference_construction` — **confidence=uncertain** — one matched control cell sampled from the same experimental condition and metadata group for each perturbed test cell
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — one matched control cell sampled from the same experimental condition and metadata group for each perturbed test cell
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.

### [miaoVCLMUMechanismCentricVirtual2026.yaml](records/miaoVCLMUMechanismCentricVirtual2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — All evaluated genes.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The 20 observed non-dropout DE genes.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Candidate gene universe for recovering the two distinct sets of 20. Restriction to the observed top 20 would preclude false positives.

### [millerDeepLearningPerturbation2026.yaml](records/millerDeepLearningPerturbation2026.yaml)

- `protocols[19].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods describe computing the k=20 Euclidean kNN graph over dataset-mean-baseline deltas from the 8,192-HVG-plus-perturbed-genes dataset, but the pinned repository implements kNN Jaccard (code_csb_rev_knn_jaccard) rather than Rank-Biased Overlap (RBO).
- `protocols[20]` — **confidence=uncertain** — Fraction of top-100 observed DEGs per perturbation where np.sign(pred_deltas_mean) matches get_deg_directions (+1/-1/0). Reported in published Extended Data Fig. 8B on Norman19 (unseen_gene_combination); Supplementary Table 2 is absent from LiteratureDB so whether it also appeared for wessels23, replogle22k562, or nadig25hepg2 is an unresolved source limitation (scripts/combine_summary_tables.py#L134-L138 drops DEG Recovery(Delta Pert) from summary CSV tables).

### [mylliaEchoesSilencedGenes2026.yaml](records/mylliaEchoesSilencedGenes2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Participants submit precomputed log2 delta-expression vectors directly while observed responses and limma weights are computed against wild-type cells with non-targeting sgRNAs (observed_only pairing at scoring time); plate, batch, or lane stratification for the 200-perturbation Kaggle dataset is not documented.
- `protocols[1].reference_construction` — **confidence=uncertain** — Participants submit precomputed log2 delta-expression vectors directly while observed responses are computed against wild-type cells with non-targeting sgRNAs (observed_only pairing at scoring time); plate, batch, or lane stratification for the 200-perturbation Kaggle dataset is not documented.

### [ouScCADESuperiorTool2024.yaml](records/ouScCADESuperiorTool2024.yaml)

- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — main.py#L109 specifies input_dim=2048 (>2,000 HVGs) for L008, suggesting extra targeted genes analogous to MarsonPrep.ipynb, but L008Prep.ipynb is absent from the repository.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Although utils/data_utils.py#L281-L306 provides rank_genes_groups without target filtering, L008Prep.ipynb is absent so whether L008 pre-filtered or overrode target genes before/during DE selection is unverified.

### [pallaTabularFoundationModels2026.yaml](records/pallaTabularFoundationModels2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Observed: matched control pseudobulk mean. Predicted: same matched control pseudobulk mean used for the observed response.
- `protocols[1].reference_construction` — **confidence=uncertain** — equal-weight mean of control-referenced training-perturbation pseudobulks
- `protocols[2].reference_construction` — **confidence=uncertain** — Observed: matched control pseudobulk mean. Predicted: same matched control pseudobulk mean used for the observed response.
- `protocols[3].reference_construction` — **confidence=uncertain** — Observed: matched control pseudobulk mean. Predicted: same matched control pseudobulk mean used for the observed response.
- `protocols[9].cell_sample_size` — **confidence=uncertain** — cell-eval computes per-drug energy distance E(P, C) between single perturbed cells P and same-donor DMSO control cells C; internal cell subsampling cannot be verified because cell-eval is not pinned in pyproject.toml.

### [panGlobalCellstateGeneprogram2026.yaml](records/panGlobalCellstateGeneprogram2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — non-targeting-control sgRNA pseudobulk in the evaluation dataset

### [pengScVDMDiffusionModel2026.yaml](records/pengScVDMDiffusionModel2026.yaml)

- `protocols[0].cell_sample_size` — **confidence=uncertain** — Official repository contains only Task 1 conditional generation without Task 3 perturbation inference or MMD evaluation code, and the manuscript omits cell sample-size details for MMD.

### [pengSparseKGFlowVirtualCell2026.yaml](records/pengSparseKGFlowVirtualCell2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[1]` — **confidence=uncertain** — Mean squared error across genes of matched-control deltas. Eqs. 1–6 imply the same errors as absolute expression when the same control is subtracted. Tahoe Table 3 gives different values.
- `protocols[1].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[2]` — **confidence=uncertain** — Fraction of genes with matching effect signs. Eqs. 16–17 give full-panel and DE-only variants. The unqualified label suggests the full panel, with zero handling unresolved.
- `protocols[2].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[3].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[5].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[7].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[9].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[11].reference_construction` — **confidence=uncertain** — Matched DMSO from the same patient-derived culture.
- `protocols[12]` — **confidence=uncertain** — Mean squared error across genes of matched-control deltas. Eqs. 1–6 imply the same errors as absolute expression when the same control is subtracted. Tahoe Table 3 gives different values.
- `protocols[12].reference_construction` — **confidence=uncertain** — Matched DMSO from the same patient-derived culture.
- `protocols[13]` — **confidence=uncertain** — Fraction of genes with matching effect signs. Eqs. 16–17 give full-panel and DE-only variants. The unqualified label suggests the full panel, with zero handling unresolved.
- `protocols[13].reference_construction` — **confidence=uncertain** — Matched DMSO from the same patient-derived culture.
- `protocols[14]` — **confidence=uncertain** — Rank genes independently by absolute control-relative effect, intersect the two top sets and divide by K. Table 6 does not give the numerical cutoff.
- `protocols[14].reference_construction` — **confidence=uncertain** — Matched DMSO from the same patient-derived culture.
- `protocols[15]` — **confidence=uncertain** — MSE compares two condition profiles across genes. Subtracting a shared control cancels in the error formulas, but the published absolute and delta rows differ. Table-producing code is unavailable.
- `protocols[16]` — **confidence=uncertain** — MAE compares two condition profiles across genes. Subtracting a shared control cancels in the error formulas, but the published absolute and delta rows differ. Table-producing code is unavailable.
- `protocols[17]` — **confidence=uncertain** — MAE–Δ compares two condition profiles across genes. Subtracting a shared control cancels in the error formulas, but the published absolute and delta rows differ. Table-producing code is unavailable.
- `protocols[17].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[18].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[20]` — **confidence=uncertain** — PR-AUC across genes within a condition. Observed DE status supplies the labels and absolute predicted delta provides the continuous score. Numerical integration is unspecified.
- `protocols[21].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[22]` — **confidence=uncertain** — Figure 2c labels both axes logFC for gemcitabine in three lines at 5 µM. The caption describes mean expression. The figure-specific transformation and selected genes are unresolved.
- `protocols[22].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[23]` — **confidence=uncertain** — Figure 2d compares predicted and measured changes on significant-response genes in SW480 after gemcitabine at 5 µM. Exact plotted indices are unavailable.
- `protocols[23].reference_construction` — **confidence=uncertain** — Mean DMSO for the matched cell line and batch.
- `protocols[24].reference_construction` — **confidence=uncertain** — Untreated A549 sets the origin. Matched DMSO defines the vehicle direction.
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — The tables give one value per method per primary split. Table S2 pairs line summaries for four scores. The reductions over doses, drugs and lines are unspecified.
- `reporting_pipelines[2]` — **confidence=uncertain** — The upstream reduction within each line is unspecified. Applies to Test-NewCell only.
- `reporting_pipelines[3]` — **confidence=uncertain** — Figure S3 adds a t-based 95% interval. The within-seed reduction to each split score is unspecified.
- `reporting_pipelines[6]` — **status=unresolved, confidence=uncertain** — Figure 2a displays normalized scores for each method and split. Exact transformations for the individual axes are unspecified.

### [pengUnbalancedPerturbationDynamics2026.yaml](records/pengUnbalancedPerturbationDynamics2026.yaml)

- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Uncentered pseudobulk Pearson correlation is reported in Figure 3c, but neither the manuscript nor the pinned QiangweiPeng/UPT repository (commit 276fee77a01ac5ced13f14864df0ca6664275093) documents how perturbed target genes are handled in its final scoring panel.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Fig. 3c reports Sinkhorn W1 without releasing the Sinkhorn evaluation script or stating target-gene handling for the W1 panel.
- `protocols[5].cell_sample_size` — **confidence=uncertain** — Fig. 3c reports Sinkhorn W1 without stating cell subsampling caps or Sinkhorn regularization.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Fig. 3c reports Sinkhorn W2 without releasing the Sinkhorn evaluation script or stating target-gene handling for the W2 panel.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — Fig. 3c reports Sinkhorn W2 without stating cell subsampling caps or Sinkhorn regularization.
- `protocols[7].cell_sample_size` — **confidence=uncertain** — Fig. 4e and Fig. 6e report Latent energy distance without documenting latent cell-count caps or Monte Carlo resampling.
- `protocols[8].cell_sample_size` — **confidence=uncertain** — Fig. 4e and Fig. 6e report Latent Wasserstein distance without documenting cell-count caps, order (W1 vs W2), or entropic regularization.
- `reporting_pipelines[1]` — **status=not_publicly_documented, confidence=uncertain** — Fig. 3e reports one Pearson and one Spearman correlation between observed and predicted mass ratios across conditions per dataset (Adamson, Norman, Replogle K562), without released evaluation code documenting condition filtering or multi-split handling.
- `reporting_pipelines[2]` — **status=not_publicly_documented, confidence=uncertain** — Fig. 4c,e display boxplots and text L86 reports mean values across 124 held-out sciPlex3 (drug, cell_line, dose, time) tuples without released sciPlex3 evaluation/aggregation scripts.
- `reporting_pipelines[4]` — **status=not_publicly_documented, confidence=uncertain** — Fig. 6e summarizes PBMC metrics across cell types, 3 donor-subset repeats, and held-out cytokine-donor conditions at the 8-donor setting without a released PBMC cell-type/repeat aggregation script.

### [pertMind.yaml](records/pertMind.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Tahoe treated-control pseudobulk DE comparison
- `protocols[1].reference_construction` — **confidence=uncertain** — Tahoe treated-control pseudobulk DE comparison
- `protocols[2].reference_construction` — **confidence=uncertain** — Tahoe treated-control pseudobulk DE comparison
- `protocols[3].reference_construction` — **confidence=uncertain** — Tahoe treated-control pseudobulk DE comparison
- `reporting_pipelines[0]` — **status=not_publicly_documented** — Accuracy for detecting changed versus strong-no-effect target-gene labels over eligible held-out-cell-line triplets. The paper reports standard deviation over five runs, but neither the paper nor the released project/inference repository exposes the exact reduction order over examples, held-out cell lines, and runs.
- `reporting_pipelines[1]` — **status=not_publicly_documented** — Unweighted mean of class-wise F1 for differential-expression detection.
- `reporting_pipelines[2]` — **status=not_publicly_documented** — Accuracy for Up-versus-Down direction among experimentally changed target genes.
- `reporting_pipelines[3]` — **status=not_publicly_documented** — Unweighted mean of Up and Down class-wise F1 among experimentally changed target genes.

### [pertTF.yaml](records/pertTF.yaml)

- `protocols[0]` — **confidence=uncertain** — CellEval-derived observed-versus-predicted DEG overlap for each perturbation-by-cell-type condition. The paper does not expose the exact CellEval version, DE implementation, N rule, or final reduction across conditions.
- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods specify that pertTF, scGPT, and GEARS predict over the top 5,000 HVGs plus perturbed genes and cite CellEval for DEG-based metrics, but do not specify target-gene handling within DEG calling or DEG-based scoring.
- `protocols[0].reference_construction` — **confidence=uncertain** — wild-type cells of the same annotated cell type
- `protocols[1]` — **confidence=uncertain** — CellEval-derived agreement of observed and predicted differential-expression direction; exact significance-set construction and final reduction are not publicly specified.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods specify that pertTF, scGPT, and GEARS predict over the top 5,000 HVGs plus perturbed genes and cite CellEval for DEG-based metrics, but do not specify target-gene handling within DEG calling or DEG-based scoring.
- `protocols[1].reference_construction` — **confidence=uncertain** — wild-type cells of the same annotated cell type
- `protocols[2]` — **confidence=uncertain** — Observed DEG status versus a continuous prediction-derived effect score for each condition. Exact label threshold and score construction are not stated in the paper.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods specify that pertTF, scGPT, and GEARS predict over the top 5,000 HVGs plus perturbed genes and cite CellEval for DEG-based metrics, but do not specify target-gene handling within DEG calling or DEG-based scoring.
- `protocols[2].reference_construction` — **confidence=uncertain** — wild-type cells of the same annotated cell type
- `protocols[3]` — **confidence=uncertain** — Observed DEG status versus a continuous prediction-derived effect score for each condition. Exact label threshold and score construction are not stated in the paper.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Methods specify that pertTF, scGPT, and GEARS predict over the top 5,000 HVGs plus perturbed genes and cite CellEval for DEG-based metrics, but do not specify target-gene handling within DEG calling or DEG-based scoring.
- `protocols[3].reference_construction` — **confidence=uncertain** — wild-type cells of the same annotated cell type
- `protocols[4].reference_construction` — **confidence=uncertain** — wild-type cells of the same annotated cell type
- `protocols[6].reference_construction` — **confidence=uncertain** — wild-type cells of the same annotated cell type
- `protocols[7].reference_construction` — **confidence=uncertain** — wild-type cells of the same annotated cell type
- `reporting_pipelines[0]` — **status=unresolved, confidence=uncertain** — CellEval-derived observed-versus-predicted DEG overlap for each perturbation-by-cell-type condition. The paper does not expose the exact CellEval version, DE implementation, N rule, or final reduction across conditions.
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — CellEval-derived agreement of observed and predicted differential-expression direction; exact significance-set construction and final reduction are not publicly specified.
- `reporting_pipelines[2]` — **status=unresolved, confidence=uncertain** — Observed DEG status versus a continuous prediction-derived effect score for each condition. Exact label threshold and score construction are not stated in the paper.
- `reporting_pipelines[3]` — **status=unresolved, confidence=uncertain** — Observed DEG status versus a continuous prediction-derived effect score for each condition. Exact label threshold and score construction are not stated in the paper.
- `reporting_pipelines[4]` — **status=unresolved** — Pearson across genes between predicted and observed control-relative pseudobulk effects for each perturbation-by-cell-type condition; final condition reduction is not stated.
- `reporting_pipelines[5]` — **status=unresolved** — Mean absolute error between predicted and observed pseudobulk expression for each condition; final condition reduction is not stated.
- `reporting_pipelines[6]` — **status=unresolved** — Mean absolute error between predicted and observed control-relative pseudobulk effects.
- `reporting_pipelines[7]` — **status=unresolved** — Direct comparison of predicted and observed perturbed population embeddings; final aggregation across cell types and genotypes is not stated.

### [perturbDiff.yaml](records/perturbDiff.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[2].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[3].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[4].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[5].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[6].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[7].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[8].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[9].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[10].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[11].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[12].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.
- `protocols[13].reference_construction` — **confidence=uncertain** — Pinned sampling_generation.py#L219-L220 concatenates identical observed X_ctrl into pred_adata and true_adata (shared_observed), and cell-eval v0.6.6 pools all controls by pert_col alone; load_ctrl_adata filters Replogle controls to HepG2 non-targeting cells, while PBMC/Tahoe control h5ad files are external.

### [perturbGen.yaml](records/perturbGen.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].reference_construction` — **confidence=uncertain** — matched experimentally unperturbed and in-silico unperturbed states
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — matched experimentally unperturbed and in-silico unperturbed states

### [perturbNet.yaml](records/perturbNet.yaml)

- `reporting_pipelines[0].steps[0]` — **confidence=uncertain** — The paper reports a mean across test perturbation scores from five splits but does not state whether scores are pooled or split summaries are first computed.
- `reporting_pipelines[1].steps[0]` — **confidence=uncertain** — The paper reports a median across test perturbation scores from five splits but does not state whether scores are pooled or split summaries are first computed.
- `reporting_pipelines[2].steps[0]` — **confidence=uncertain** — The paper reports a mean across test perturbation scores from repeated splits but does not state whether scores are pooled or split summaries are first computed.
- `reporting_pipelines[3].steps[0]` — **confidence=uncertain** — The paper reports a median across test perturbation scores from repeated splits but does not state whether scores are pooled or split summaries are first computed.
- `reporting_pipelines[4].steps[0]` — **confidence=uncertain** — The paper reports a mean across test perturbation scores from repeated splits but does not state whether scores are pooled or split summaries are first computed.
- `reporting_pipelines[5].steps[0]` — **confidence=uncertain** — The paper reports a median across test perturbation scores from repeated splits but does not state whether scores are pooled or split summaries are first computed.

### [perturbODE.yaml](records/perturbODE.yaml)

- `protocols[0].cell_sample_size` — **confidence=uncertain** — Reviewed paper and public repository do not specify whether observed and predicted cell counts are matched or subsampled prior to Sinkhorn W2 evaluation.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — mCherry controls
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [perturbVAE.yaml](records/perturbVAE.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix H.2 describes the 5,000-gene Norman expression vectors and RMSE/fitted-regression R2 metrics without stating target-gene handling, and the pinned repository only exposes placeholder evaluation stubs.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix H.2 describes the 5,000-gene Norman expression vectors and RMSE/fitted-regression R2 metrics without stating target-gene handling, and the pinned repository only exposes placeholder evaluation stubs.

### [perturbench.yaml](records/perturbench.yaml)

- `protocols[8].reference_construction` — **confidence=uncertain** — controls

### [pie.yaml](records/pie.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — matched controls within each cell-line context

### [prNet.yaml](records/prNet.yaml)

- `protocols[2].reference_construction` — **confidence=uncertain** — Paired unperturbed control profile from the same cell line (paired_control_index in data/Dataset.py); Methods write x_hat_i^u for predicted fold change without an implemented compound-level script in analysis_lincs.py.

### [prePR-CT.yaml](records/prePR-CT.yaml)

- `reporting_pipelines[0]` — **status=unresolved** — Coefficient of determination across genes between predicted and observed post-perturbation mean-expression vectors. Figures variously show bootstrap means or distributions across held-out cell-type/compound cases, so no single post-metric reduction is asserted across all contexts.
- `reporting_pipelines[1]` — **status=unresolved** — Coefficient of determination between predicted and observed mean-expression vectors on the observed-data top-100 DEG panel.
- `reporting_pipelines[2]` — **status=unresolved** — Coefficient of determination across genes between predicted and observed per-gene standard-deviation vectors.
- `reporting_pipelines[3]` — **status=unresolved** — Coefficient of determination between predicted and observed per-gene standard-deviation vectors on the observed-data top-100 DEG panel.

### [rhaister.yaml](records/rhaister.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — batch- and context-matched negative controls
- `protocols[1].reference_construction` — **confidence=uncertain** — batch- and context-matched negative controls
- `protocols[2].reference_construction` — **confidence=uncertain** — batch- and context-matched negative controls
- `protocols[3].reference_construction` — **confidence=uncertain** — batch- and context-matched negative controls
- `protocols[4].reference_construction` — **confidence=uncertain** — batch- and context-matched negative controls
- `protocols[5].reference_construction` — **confidence=uncertain** — batch- and context-matched negative controls

### [ruanScBIGLearningGenes2026.yaml](records/ruanScBIGLearningGenes2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [ruanTranscriptomeChromatinInformedPrediction2026.yaml](records/ruanTranscriptomeChromatinInformedPrediction2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix B.5 defines Pearson_Delta over all 2,018 canonical RNA genes (whereas PDS explicitly excludes the target gene), and Table 11 lists 18 targets and 2,018 canonical RNA genes on K562 (and 19 targets / 2,013 canonical RNA genes on GSE274113), but Appendix B never specifies how the canonical gene list was constructed.
- `protocols[0].reference_construction` — **confidence=uncertain** — Fixed pool of 1,024 global DMSO control cells in K562.

### [saabCrispyDrugCausalFramework2026.yaml](records/saabCrispyDrugCausalFramework2026.yaml)

- `protocols[0]` — **confidence=uncertain** — Mean absolute error (MAE) between predicted and observed post-perturbation expression of the held-out perturbations (Table 2). Whether values are pooled over cells and genes or averaged per perturbation is not stated.
- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.
- `protocols[0].cell_sample_size` — **confidence=uncertain** — Not stated.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.
- `protocols[2]` — **confidence=uncertain** — Mean squared error (MSE) between predicted and observed post-perturbation expression of the held-out perturbations (Table 2). Whether values are pooled over cells and genes or averaged per perturbation is not stated.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.
- `protocols[2].cell_sample_size` — **confidence=uncertain** — Not stated.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.
- `protocols[4]` — **confidence=uncertain** — R2-score between predicted and observed post-perturbation expression of the held-out perturbations (Table 2). Whether values are pooled over cells and genes or averaged per perturbation is not stated.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.
- `protocols[4].cell_sample_size` — **confidence=uncertain** — Not stated.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.
- `protocols[6]` — **confidence=uncertain** — Pearson correlation (r) between predicted and observed post-perturbation expression of the held-out perturbations (Table 2). Whether values are pooled over cells and genes or averaged per perturbation is not stated.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — Not stated.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.
- `protocols[8]` — **confidence=uncertain** — Spearman correlation (rho) between predicted and observed post-perturbation expression of the held-out perturbations (Table 2). Whether values are pooled over cells and genes or averaged per perturbation is not stated.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.
- `protocols[8].cell_sample_size` — **confidence=uncertain** — Not stated.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — All shared genes are scored.

### [sadriaScVAEDerIntegratingDeep2025.yaml](records/sadriaScVAEDerIntegratingDeep2025.yaml)

- `protocols[0]` — **confidence=uncertain** — Best-guess Pearson correlation between predicted and observed cell-type mean expression across genes, inferred from the literal "correlation" / "Correlation Value" wording in Figs. 3c, 4b, 5d, and S3b; uncertain because the scoring function is omitted from MehrshadSD/scVAEDer and squared Pearson (R², used in adapted scGen/scPreGAN baselines) cannot be ruled out.

### [saltPeper.yaml](records/saltPeper.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].reference_construction` — **confidence=uncertain** — control distribution
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — control distribution

### [samsVAE.yaml](records/samsVAE.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [scCVAE.yaml](records/scCVAE.yaml)

- `protocols[2]` — **confidence=uncertain** — Final PLOS 2026 Table 1 Pearson correlation of expression change across all essential K562 genes (Control -0.002). Kept uncertain because the PLOS 2026 expression-change Pearson code was never pushed to uhlerlab/sccvae@3fe62d4e (which implements raw-mean Pearson with np.random.choice resampling at metrics.py#L228-L229) and S1 Text Note B.4 is missing from LiteratureDB.
- `protocols[2].reference_construction` — **confidence=uncertain** — Final PLOS 2026 Table 1 evaluates Pearson correlation of expression change from control, whereas pinned uhlerlab/sccvae@3fe62d4e predates that revision and omits control subtraction in predict_pearsonr.
- `protocols[3]` — **confidence=uncertain** — Final PLOS 2026 Table 1 Pearson correlation of expression change on the top-50 gene panel (Control 0.005). Kept uncertain because the PLOS 2026 expression-change Pearson code was never pushed to uhlerlab/sccvae@3fe62d4e (which implements raw-mean Pearson on top_50_marker with np.random.choice resampling at metrics.py#L228-L229) and S1 Text Note B.4 is missing from LiteratureDB.
- `protocols[3].reference_construction` — **confidence=uncertain** — Final PLOS 2026 Table 1 evaluates Pearson correlation of expression change from control, whereas pinned uhlerlab/sccvae@3fe62d4e predates that revision and omits control subtraction in predict_pearsonr.
- `protocols[4]` — **confidence=uncertain** — Uncentered Pearson correlation between observed and predicted per-perturbation mean expression across all essential genes in preprint Appendix Tables 5-6 (Control 0.989 on full K562, 0.988 on RPE1). Kept uncertain because S1 Text Note C.7 is missing from LiteratureDB (leaving unresolved whether PLOS final Note C.7 also switched Tables 5-6 to expression-change Pearson) and uhlerlab/sccvae@3fe62d4e lacks full-K562/RPE1 scripts while implementing raw-mean Pearson at metrics.py#L215-L248.
- `protocols[5]` — **confidence=uncertain** — Uncentered Pearson correlation between observed and predicted per-perturbation mean expression on the top-50 gene subset in preprint Appendix Tables 5-6 (Control 0.995 on full K562 and RPE1). Kept uncertain because S1 Text Note C.7 is missing from LiteratureDB (leaving unresolved whether PLOS final Note C.7 also switched Tables 5-6 to expression-change Pearson) and uhlerlab/sccvae@3fe62d4e lacks full-K562/RPE1 scripts while implementing raw-mean Pearson at metrics.py#L215-L248.
- `reporting_pipelines[4]` — **confidence=uncertain** — Reports equal-weight mean and SD across test perturbations in preprint Appendix Tables 5-6 (full K562 and selected RPE1); full-K562 and RPE1 aggregation scripts are absent from uhlerlab/sccvae and S1 Text Note C.7 is missing from LiteratureDB.
- `reporting_pipelines[5]` — **confidence=uncertain** — Reports equal-weight mean and SD across test perturbations in preprint Appendix Tables 5-6 (full K562 and selected RPE1); full-K562 and RPE1 aggregation scripts are absent from uhlerlab/sccvae and S1 Text Note C.7 is missing from LiteratureDB.

### [scDCA.yaml](records/scDCA.yaml)

- `protocols[0]` — **confidence=uncertain** — The source defines DEGs relative to the cell-line-matched initial control profile. It does not document the DEG test or whether each run pools task conditions into one R-squared value versus reducing separate condition-level values.
- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `reporting_pipelines[0]` — **status=unresolved, confidence=uncertain** — The paper establishes five random data splits/runs and reports their mean plus standard error, but it does not identify the preceding within-run construction; conditions may be pooled into one R-squared value or scored separately and then reduced. The known seed aggregation therefore cannot be encoded as a complete ordered ReportingPipeline.

### [scDFM.yaml](records/scDFM.yaml)

- `protocols[0]` — **confidence=uncertain** — Euclidean distance between observed and predicted perturbation pseudobulk means. Remains uncertain because no standalone centroid-L2 implementation exists in AI4Science-WestlakeU/scDFM or cell-eval==0.5.42, Main 4.1 (1,000 HVGs) conflicts with Appendix A.4.1 (1,000 HEGs), and target-gene handling is unspecified.
- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix A.4.4 defines this metric on the Norman evaluation panel without specifying whether perturbed target genes are retained, excluded, or force-included, and the scoring script is absent from the pinned repository.
- `protocols[1]` — **confidence=uncertain** — Euclidean distance between observed and predicted perturbation pseudobulk means. Remains uncertain because no standalone centroid-L2 implementation exists in AI4Science-WestlakeU/scDFM or cell-eval==0.5.42, Appendix A.4.2 omits target_sum, and Main 4.1 (1,000 HVG) conflicts with Appendix A.4.2 (5,000 HEG).
- `protocols[12]` — **confidence=uncertain** — For every test-cell row, subtract the training centroid of that perturbation from both predicted and observed vectors, compute Pearson across genes, then average cells, perturbations, and four folds. The paper does not explain the predicted-to-observed cell pairing required by this row-wise comparison.
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix A.4.4 defines this metric on the Norman evaluation panel without specifying whether perturbed target genes are retained, excluded, or force-included, and the scoring script is absent from the pinned repository.
- `protocols[12].cell_sample_size` — **confidence=uncertain** — Eq. 22 averages row-wise cell Pearson correlations across N test cells, whereas run.py#L159 generates N=128 samples from random control cells and neither paper nor code specifies cell pairing or count equalization.
- `protocols[12].reference_construction` — **confidence=uncertain** — Appendix A.4.4 Eq. 21 subtracts the same training-set perturbation centroid from both predicted and observed test cell profiles (shared_observed), but Main 4.1 ('training-perturbation mean') conflicts with Eq. 21 (which requires a training centroid of perturbation p, undefined for held-out perturbations in Norman holdout contexts) and no evaluation code is released.
- `protocols[13]` — **confidence=uncertain** — The same perturbation-centered row-wise Pearson restricted to the 20 genes with greatest observed residual variance. This is not a DEG or HVG panel; selection is test-response-dependent.
- `protocols[13].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix A.4.4 defines this metric on the Norman evaluation panel without specifying whether perturbed target genes are retained, excluded, or force-included, and the scoring script is absent from the pinned repository.
- `protocols[13].cell_sample_size` — **confidence=uncertain** — Eq. 22 averages row-wise cell Pearson correlations across N test cells, whereas run.py#L159 generates N=128 samples from random control cells and neither paper nor code specifies cell pairing or count equalization.
- `protocols[13].reference_construction` — **confidence=uncertain** — Appendix A.4.4 Eq. 21 subtracts the same training-set perturbation centroid from both predicted and observed test cell profiles (shared_observed), but Main 4.1 ('training-perturbation mean') conflicts with Eq. 21 (which requires a training centroid of perturbation p, undefined for held-out perturbations in Norman holdout contexts) and no evaluation code is released.
- `reporting_pipelines[0]` — **confidence=uncertain** — Reported L2 averaged across perturbations and 4 random Norman splits; confidence is uncertain because no standalone centroid-L2 scoring implementation is present in the pinned repository.
- `reporting_pipelines[1]` — **confidence=uncertain** — Equal mean across held-out ComboSciPlex conditions on the single fixed split (Appendix A.4.2, Fig. 6); confidence is uncertain because no standalone L2 script exists.
- `reporting_pipelines[11]` — **confidence=uncertain** — Per-cell Eq. 22 mean -> per-perturbation mean -> 4-fold mean on Norman; confidence is uncertain due to absent evaluation code, undefined cell pairing, and Main 4.1 vs Eq. 21 reference ambiguity.
- `reporting_pipelines[11].steps[0]` — **confidence=uncertain** — Per-cell arithmetic mean of residual Pearson correlations over N test cells (Eq. 22); cell pairing and sample count are undocumented and no code is released.
- `reporting_pipelines[12]` — **confidence=uncertain** — Per-cell Eq. 22 mean -> per-perturbation mean -> 4-fold mean on Norman; confidence is uncertain due to absent evaluation code, undefined cell pairing, and Main 4.1 vs Eq. 21 reference ambiguity.
- `reporting_pipelines[12].steps[0]` — **confidence=uncertain** — Per-cell arithmetic mean of residual Pearson correlations over N test cells (Eq. 22); cell pairing and sample count are undocumented and no code is released.

### [scLDM.yaml](records/scLDM.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 3 and Appendix I.8 evaluate 30-PC projections of 2,000 HVGs without stating whether perturbed target genes are retained, excluded, or force-included prior to PCA.
- `protocols[0].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[1]` — **confidence=uncertain** — Squared Gaussian-kernel discrepancy. Diagonal handling differs between the paper and the released helper.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 3 and Appendix I.8 evaluate 30-PC projections of 2,000 HVGs without stating whether perturbed target genes are retained, excluded, or force-included prior to PCA.
- `protocols[1].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 3 and Appendix I.8 evaluate 30-PC projections of 2,000 HVGs without stating whether perturbed target genes are retained, excluded, or force-included prior to PCA.
- `protocols[2].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 3 and Appendix I.8 evaluate 30-PC projections of 2,000 HVGs without stating whether perturbed target genes are retained, excluded, or force-included prior to PCA.
- `protocols[3].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 3 and Appendix I.8 evaluate 30-PC projections of 2,000 HVGs without stating whether perturbed target genes are retained, excluded, or force-included prior to PCA.
- `protocols[4].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 3 and Appendix I.8 evaluate 30-PC projections of 2,000 HVGs without stating whether perturbed target genes are retained, excluded, or force-included prior to PCA.
- `protocols[5].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 22 and Appendix K.7 evaluate per-perturbation Scanpy Wilcoxon DEGs directly in gene space without stating whether perturbed target genes are retained, excluded, or force-included.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[7]` — **confidence=uncertain** — Squared Gaussian-kernel discrepancy. Diagonal handling differs between the paper and the released helper.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 22 and Appendix K.7 evaluate per-perturbation Scanpy Wilcoxon DEGs directly in gene space without stating whether perturbed target genes are retained, excluded, or force-included.
- `protocols[7].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 22 and Appendix K.7 evaluate per-perturbation Scanpy Wilcoxon DEGs directly in gene space without stating whether perturbed target genes are retained, excluded, or force-included.
- `protocols[8].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 22 and Appendix K.7 evaluate per-perturbation Scanpy Wilcoxon DEGs directly in gene space without stating whether perturbed target genes are retained, excluded, or force-included.
- `protocols[9].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 22 and Appendix K.7 evaluate per-perturbation Scanpy Wilcoxon DEGs directly in gene space without stating whether perturbed target genes are retained, excluded, or force-included.
- `protocols[10].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 22 and Appendix K.7 evaluate per-perturbation Scanpy Wilcoxon DEGs directly in gene space without stating whether perturbed target genes are retained, excluded, or force-included.
- `protocols[11].cell_sample_size` — **confidence=uncertain** — While released inference code generates one conditional cell per test cell (n_pred == n_obs in the generated AnnData), the Table 3 and Table 22 evaluation scoring script is omitted from the repository, so downstream per-condition subsampling or baseline count handling cannot be verified.
- `protocols[12]` — **confidence=uncertain** — Best-guess DEG set overlap (matching cell-eval's default overlap_at_N significant-DEG overlap), with uncertain confidence because Figure 16 does not pin the cell-eval revision, cutoff, or denominator.
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — Figure 16 and Appendices I.8/K.6 invoke cell-eval on the 2,000-HVG test sets, but neither the exact cell-eval revision nor the Figure 16 invocation script is pinned.
- `protocols[12].reference_construction` — **confidence=uncertain** — Uses control cells as the reference population. While public cell-eval@1164b792 (PerturbationAnndataPair / MetricsEvaluator) contrasts perturbation and control cells separately on real and predicted AnnData objects, neither the Figure 16 invocation script nor the exact cell-eval release or control-cell stratification/construction passed for adata_pred is documented.
- `protocols[13].comparison_features.target_gene_policy` — **confidence=uncertain** — Figure 16 and Appendices I.8/K.6 invoke cell-eval on the 2,000-HVG test sets, but neither the exact cell-eval revision nor the Figure 16 invocation script is pinned.
- `protocols[13].reference_construction` — **confidence=uncertain** — Uses control cells as the reference population. While public cell-eval@1164b792 (PerturbationAnndataPair / MetricsEvaluator) contrasts perturbation and control cells separately on real and predicted AnnData objects, neither the Figure 16 invocation script nor the exact cell-eval release or control-cell stratification/construction passed for adata_pred is documented.
- `protocols[14].comparison_features.target_gene_policy` — **confidence=uncertain** — Figure 16 and Appendices I.8/K.6 invoke cell-eval on the 2,000-HVG test sets, but neither the exact cell-eval revision nor the Figure 16 invocation script is pinned.
- `protocols[15]` — **confidence=uncertain** — Normalized rank of the matched measured response among candidates for a predicted response under L1 distance. The May 2026 upstream implementation uses signed effects; release 0.5.42 takes absolute effects. Figure 16 does not identify its revision.
- `protocols[15].comparison_features.target_gene_policy` — **confidence=uncertain** — Figure 16 and Appendices I.8/K.6 invoke cell-eval on the 2,000-HVG test sets, but neither the exact cell-eval revision nor the Figure 16 invocation script is pinned.
- `protocols[15].reference_construction` — **confidence=uncertain** — Uses control cells as the reference population. While public cell-eval@1164b792 (PerturbationAnndataPair / MetricsEvaluator) contrasts perturbation and control cells separately on real and predicted AnnData objects, neither the Figure 16 invocation script nor the exact cell-eval release or control-cell stratification/construction passed for adata_pred is documented.
- `protocols[16]` — **confidence=uncertain** — Cross-gene R^2 on per-gene mean expression in Table 19 (perturbation conditional generation). Appendix I.7 writes C x G cell matrices without specifying whether Table 19 pools all held-out cells or averages per-condition R^2, and the offline evaluation driver is omitted (caveat that models.py#L52-L55,L877-L928 swaps r2_score arguments only in the unconditional FlowMatching.on_validation_epoch_end training hook).
- `protocols[16].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 19 evaluates 2,000-HVG perturbation conditional generation matrices without stating whether perturbed target genes are retained, excluded, or force-included (and Appendix G notes scGPT genetic is evaluated on 1,962 vocabulary HVGs).
- `protocols[17]` — **confidence=uncertain** — Cross-gene R^2 on per-gene expression variance in Table 19 (perturbation conditional generation). Appendix I.7 writes C x G cell matrices without specifying whether Table 19 pools all held-out cells or averages per-condition R^2, and the offline evaluation driver is omitted (caveat that models.py#L52-L55,L877-L928 uses Bessel-corrected .var(0) and swaps r2_score arguments in the unconditional FlowMatching.on_validation_epoch_end training hook).
- `protocols[17].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 19 evaluates 2,000-HVG perturbation conditional generation matrices without stating whether perturbed target genes are retained, excluded, or force-included (and Appendix G notes scGPT genetic is evaluated on 1,962 vocabulary HVGs).
- `protocols[18]` — **confidence=uncertain** — Cross-gene R^2 on per-gene zero counts (sparsity) in Table 19 (perturbation conditional generation). Appendix I.7 writes C x G cell matrices without specifying whether Table 19 pools all held-out cells or averages per-condition R^2, and the offline evaluation driver is omitted.
- `protocols[18].comparison_features.target_gene_policy` — **confidence=uncertain** — Table 19 evaluates 2,000-HVG perturbation conditional generation matrices without stating whether perturbed target genes are retained, excluded, or force-included (and Appendix G notes scGPT genetic is evaluated on 1,962 vocabulary HVGs).

### [scLambda.yaml](records/scLambda.yaml)

- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper states that top-20 DE genes per perturbation are selected using Scanpy's t-test pipeline, but the released repository (commit a5be849797eb26e098c7002b819a5261f51dbead) only implements full-panel PCC and nonzero-variance W2 in demos/Norman_tutorial.ipynb and demos/multi_cell_line_for_jurkat_eval.ipynb.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper states that top-20 DE genes per perturbation are selected using Scanpy's t-test pipeline, but the released repository (commit a5be849797eb26e098c7002b819a5261f51dbead) only implements full-panel PCC and nonzero-variance W2 in demos/Norman_tutorial.ipynb and demos/multi_cell_line_for_jurkat_eval.ipynb.

### [scPPDM.yaml](records/scPPDM.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[1].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[2].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[3].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[4].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[5].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[6].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[7].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[12].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[13].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[14].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk
- `protocols[15].reference_construction` — **confidence=uncertain** — same-plate matched DMSO pseudobulk

### [scPerb.yaml](records/scPerb.yaml)

- `protocols[1]` — **confidence=uncertain** — Four-way conflict on top-100 DEG selection for mean R2 across Paper L170-171 (control vs perturbed top 100), jupyters/draw_csv.ipynb and utils/draw_csv.py (50 real_stim + 50 ctrl), jupyters/plot_bar_violin.ipynb and jupyters/scatter_violin.ipynb (100 real_stim), and utils/utils.py (unsliced ~7,000 genes).
- `protocols[3]` — **confidence=uncertain** — Conflicting top-100 DEG selection across utils/utils.py (unsliced ~7,000-gene list with type='variance'), jupyters/scatter_violin.ipynb (100 stim_key genes with type='variance' commented out), jupyters/plot_bar_violin.ipynb (100 real_stim genes, mean R2 only), and jupyters/draw_csv.ipynb / utils/draw_csv.py (50+50, mean R2 only). Numerical variance R2 values are omitted from main Figs. 2-5.
- `reporting_pipelines[1]` — **confidence=uncertain** — Equal-weight mean across held-out cell types without cell resampling; remains uncertain because the underlying top-100 DEG panel conflicts four ways across Paper L170-171, jupyters/draw_csv.ipynb, jupyters/plot_bar_violin.ipynb, jupyters/scatter_violin.ipynb, and utils/utils.py.
- `reporting_pipelines[2]` — **confidence=uncertain** — Equal-weight mean across held-out cell types per leave-one-cell-type-out design; remains uncertain because numerical variance R2 summary tables or bar plots are omitted from main Figs. 2-5 (and Supplement Figs. 1-3 are absent from LiteratureDB).
- `reporting_pipelines[3]` — **confidence=uncertain** — Equal-weight mean across held-out cell types; remains uncertain because the underlying top-100 DEG panel for variance R2 conflicts across utils/utils.py, jupyters/scatter_violin.ipynb, jupyters/plot_bar_violin.ipynb, and jupyters/draw_csv.ipynb, and numerical variance R2 values are omitted from main Figs. 2-5.

### [scale.yaml](records/scale.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — matched unperturbed control pseudobulk
- `protocols[1].reference_construction` — **confidence=uncertain** — matched unperturbed control pseudobulk
- `protocols[2].reference_construction` — **confidence=uncertain** — matched unperturbed control pseudobulk
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [sccausalvi.yaml](records/sccausalvi.yaml)

- `protocols[1]` — **confidence=uncertain** — MMD between predicted and observed cell populations in their joint 50-PC space; kernel and final cell-type reduction are not specified in the canonical artifact.
- `protocols[1].cell_sample_size` — **confidence=uncertain** — Reviewed paper and available repositories do not establish whether observed and predicted cell counts are matched or subsampled before computing 50-PC MMD.
- `reporting_pipelines[0]` — **status=unresolved** — Pearson correlation across genes between mean predicted and observed stimulated-cell expression for each held-out cell type; the final reduction over cell types is not documented explicitly.
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — MMD between predicted and observed cell populations in their joint 50-PC space; kernel and final cell-type reduction are not specified in the canonical artifact.

### [scgpt.yaml](records/scgpt.yaml)

- `protocols[2].reference_construction` — **confidence=uncertain** — all control cells
- `protocols[3].reference_construction` — **confidence=uncertain** — all control cells

### [schrodCODEXCOunterfactualDeep2024.yaml](records/schrodCODEXCOunterfactualDeep2024.yaml)

- `reporting_pipelines[0]` — **status=unresolved** — Figure 3 plots per-drug withheld-dose R^2 values individually (for_plot=True in CODEX_Dose.py#L129) while Section 3.2.1 cites median gains across drugs (Supplementary Fig. S1) and CODEX_Dose.py#L133 returns unweighted condition means; exact aggregation script for Fig. 3/S1 is not published.
- `reporting_pipelines[1]` — **status=unresolved** — Figure 4 plots R^2 per held-out drug combination while Section 3.3.1 reports median R^2 (Supplementary Fig. S2) and evaluate_r2_v2 returns np.mean across conditions; exact aggregation script for Fig. 4/S2 is not published.
- `reporting_pipelines[2]` — **status=unresolved** — Figures 6-8 show distributions across conditions/subgroups and Section 3.4.1 reports median PCC values across conditions/5 GEARS splits, whereas evaluate_mse computes np.mean(s); exact figure plotting/aggregation code across 5 splits is not published.
- `reporting_pipelines[3]` — **status=unresolved** — Figures 6A, 7A, and 8A divide top-20 DEG MSE by the reconstruction error of an external random baseline (Sec. 3.4, line 168); evaluate_mse returns raw unnormalized mean_squared_error and the random-baseline normalization and 5-split aggregation code is external to the pinned repository.

### [screen.yaml](records/screen.yaml)

- `protocols[0]` — **confidence=uncertain** — The primary article does not expose the supplement's kernel, estimator, or reduction across held-out cell types.
- `protocols[0].cell_sample_size` — **confidence=uncertain** — Official code translates all held-out control cells to save predicted AnnData, but omits the MMD and Wasserstein evaluation scripts and the manuscript defers metric details to unavailable Supplementary Text S5.
- `protocols[1]` — **confidence=uncertain** — The primary article does not expose the supplement's kernel, estimator, DE test for this feature restriction, or reduction across held-out cell types.
- `protocols[1].cell_sample_size` — **confidence=uncertain** — Official code translates all held-out control cells to save predicted AnnData, but omits the MMD and Wasserstein evaluation scripts and the manuscript defers metric details to unavailable Supplementary Text S5.
- `protocols[2]` — **confidence=uncertain** — The primary article does not expose the supplement's Wasserstein order, ground cost, estimator, or reduction across held-out cell types.
- `protocols[2].cell_sample_size` — **confidence=uncertain** — Official code translates all held-out control cells to save predicted AnnData, but omits the MMD and Wasserstein evaluation scripts and the manuscript defers metric details to unavailable Supplementary Text S5.
- `protocols[3]` — **confidence=uncertain** — The primary article does not expose the supplement's Wasserstein order, ground cost, estimator, DE test for this feature restriction, or reduction across held-out cell types.
- `protocols[3].cell_sample_size` — **confidence=uncertain** — Official code translates all held-out control cells to save predicted AnnData, but omits the MMD and Wasserstein evaluation scripts and the manuscript defers metric details to unavailable Supplementary Text S5.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `reporting_pipelines[0]` — **status=unresolved, confidence=uncertain** — The primary article does not expose the supplement's kernel, estimator, or reduction across held-out cell types.
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — The primary article does not expose the supplement's kernel, estimator, DE test for this feature restriction, or reduction across held-out cell types.
- `reporting_pipelines[2]` — **status=unresolved, confidence=uncertain** — The primary article does not expose the supplement's Wasserstein order, ground cost, estimator, or reduction across held-out cell types.
- `reporting_pipelines[3]` — **status=unresolved, confidence=uncertain** — The primary article does not expose the supplement's Wasserstein order, ground cost, estimator, DE test for this feature restriction, or reduction across held-out cell types.
- `reporting_pipelines[4]` — **status=unresolved** — The main article does not state how condition-level intersection counts are reduced for Figure 1.
- `reporting_pipelines[5]` — **status=unresolved** — The main article does not state how condition-level intersection counts are reduced for Supplementary Figure S1.
- `reporting_pipelines[6]` — **status=unresolved** — The main article does not state how condition-level intersection counts are reduced for Figure 1.

### [shankarCellTarNetSingleCellPerturbation2026.yaml](records/shankarCellTarNetSingleCellPerturbation2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Euclidean distance on expression, reported as reconstruction error.
- `protocols[0].cell_sample_size` — **confidence=uncertain** — Alignment or sample sizes for pointwise reconstructions are unspecified.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Mean squared error on predicted versus observed expression.
- `protocols[1].cell_sample_size` — **confidence=uncertain** — Alignment or sample sizes for pointwise reconstructions are unspecified.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Mean absolute error on predicted versus observed expression.
- `protocols[2].cell_sample_size` — **confidence=uncertain** — Alignment or sample sizes for pointwise reconstructions are unspecified.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Spearman rank correlation. Table 1 labels this DE-Spearman. The ranking universe and DE selection method are unspecified.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Pearson correlation of expression changes relative to control.
- `protocols[4].reference_construction` — **confidence=uncertain** — Pearson correlation of expression changes relative to control.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The manuscript does not specify a target-gene exception.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Perturbation discrimination score of predicted expression profiles. The text cites Wu et al. but does not specify the scoring distance or candidate-pool construction.

### [sharmaHowFarCan2026.yaml](records/sharmaHowFarCan2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Full control pool for residual-code recovery.
- `protocols[3]` — **confidence=uncertain** — Best-guess Pearson correlation for GenePert unseen-condition agreement after removing the mean perturbation effect (inferred from Figure S3a's correlation wording and pearson_rows in BiPert_transfer.ipynb; exact formula and script are unreported).
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix D (Figure S3a) reports mean-centered knockdown-effect agreement using model-specific gene sets without documenting whether perturbed target genes are retained, excluded, or force-included.
- `protocols[3].reference_construction` — **confidence=uncertain** — Knockdown effects are centered across knockdowns. The exact pool for each side is unreported.
- `protocols[4]` — **confidence=uncertain** — Best-guess Pearson correlation for State unseen-condition agreement after removing the mean perturbation effect (inferred from Figure S3a's correlation wording and pearson_rows in BiPert_transfer.ipynb; exact formula and script are unreported).
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix D (Figure S3a) reports mean-centered knockdown-effect agreement using model-specific gene sets without documenting whether perturbed target genes are retained, excluded, or force-included.
- `protocols[4].reference_construction` — **confidence=uncertain** — Knockdown effects are centered across knockdowns. The exact pool for each side is unreported.
- `reporting_pipelines[2]` — **status=unresolved, confidence=uncertain** — One value is plotted per model and seen/unseen stratum. The order and weighting across target knockdowns and lines are not documented.

### [shengS1PertScalableTargetSpecific2026.yaml](records/shengS1PertScalableTargetSpecific2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[9].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[10].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [slim.yaml](records/slim.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — matched observed control mean expression (`adata_real_ctrl`)

### [songPertDiffBenchBenchmarkingDiffusion2026.yaml](records/songPertDiffBenchBenchmarkingDiffusion2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Shared observed control centroid ctrl_pb is subtracted from both observed and generated centroids. Kang unseen-cell-type contexts match controls by cell_type (task2_unseen_celltype_plus_loo.py#L6-L8), and cao_a549_unseen_time uses the 0h A549 training baseline (eval_fig4_time_conditioned.py#L71-L74), whereas sciplex_unseen_drug loads control_merged.h5ad built from off-repo dfcontrol_exp.csv/dfcontrol_meta.csv (merge_control_with_each_ifn.py#L55-L100). Manuscript Eq. (af94cb5d:L266) writes \mu_{\widehat{B}} to denote this same shared observed baseline because evaluated conditional models do not generate control cells (no formula/code discrepancy).
- `protocols[1].reference_construction` — **confidence=uncertain** — Shared observed control centroid ctrl_pb is subtracted from both observed and generated centroids. Kang unseen-cell-type contexts match controls by cell_type (task2_unseen_celltype_plus_loo.py#L6-L8), and cao_a549_unseen_time uses the 0h A549 training baseline (eval_fig4_time_conditioned.py#L71-L74), whereas sciplex_unseen_drug loads control_merged.h5ad built from off-repo dfcontrol_exp.csv/dfcontrol_meta.csv (merge_control_with_each_ifn.py#L55-L100). Manuscript Eq. (af94cb5d:L266) writes \mu_{\widehat{B}} to denote this same shared observed baseline because evaluated conditional models do not generate control cells (no formula/code discrepancy).
- `protocols[2].reference_construction` — **confidence=uncertain** — Shared observed control centroid ctrl_pb is subtracted from both observed and generated centroids. Kang unseen-cell-type contexts match controls by cell_type (task2_unseen_celltype_plus_loo.py#L6-L8), and cao_a549_unseen_time uses the 0h A549 training baseline (eval_fig4_time_conditioned.py#L71-L74), whereas sciplex_unseen_drug loads control_merged.h5ad built from off-repo dfcontrol_exp.csv/dfcontrol_meta.csv (merge_control_with_each_ifn.py#L55-L100). Manuscript Eq. (af94cb5d:L266) writes \mu_{\widehat{B}} to denote this same shared observed baseline because evaluated conditional models do not generate control cells (no formula/code discrepancy).
- `protocols[3].reference_construction` — **confidence=uncertain** — Shared observed control centroid ctrl_pb is subtracted from both observed and generated centroids. Kang unseen-cell-type contexts match controls by cell_type (task2_unseen_celltype_plus_loo.py#L6-L8), and cao_a549_unseen_time uses the 0h A549 training baseline (eval_fig4_time_conditioned.py#L71-L74), whereas sciplex_unseen_drug loads control_merged.h5ad built from off-repo dfcontrol_exp.csv/dfcontrol_meta.csv (merge_control_with_each_ifn.py#L55-L100). Manuscript Eq. (af94cb5d:L266) writes \mu_{\widehat{B}} to denote this same shared observed baseline because evaluated conditional models do not generate control cells (no formula/code discrepancy).

### [squidiff.yaml](records/squidiff.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — While squidiff_on_genepertb.ipynb (lines 82-131, 924-1241) scores all 203 genes of datasets/gears_test_data.h5ad without per-perturbation target masking at metric time, prep_pertb_data.ipynb (lines 132-146) produces a 1,000-HVG-plus-7-curated-gene dataset and the script that constructs the 203-gene evaluation subset is omitted from the repository.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — While squidiff_on_genepertb.ipynb (lines 82-131, 924-1241) scores all 203 genes of datasets/gears_test_data.h5ad without per-perturbation target masking at metric time, prep_pertb_data.ipynb (lines 132-146) produces a 1,000-HVG-plus-7-curated-gene dataset and the script that constructs the 203-gene evaluation subset is omitted from the repository.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — While squidiff_on_genepertb.ipynb (lines 82-131, 924-1241) scores all 203 genes of datasets/gears_test_data.h5ad without per-perturbation target masking at metric time, prep_pertb_data.ipynb (lines 132-146) produces a 1,000-HVG-plus-7-curated-gene dataset and the script that constructs the 203-gene evaluation subset is omitted from the repository.
- `reporting_pipelines[5]` — **status=not_publicly_documented** — Pearson correlation between predicted and observed mean-expression profiles. The exact retained HVG-plus-marker panel and reduction across drug-by-cell-type conditions are not stated in the paper and are not exposed by the released figure notebook.

### [stack.yaml](records/stack.yaml)

- `reporting_pipelines[0]` — **status=unresolved** — Fig. 3C,E,F and Fig. S7A-C average cell-eval Pearson Delta across held-out cell types per condition (and across donors a/b in Setting 2), then summarize across conditions; remains unresolved because the number and reduction order of random prompt/query draws are not stated.
- `reporting_pipelines[1]` — **status=unresolved** — Fig. 3C,E,F and Fig. S7A-C average cell-eval DE Spearman LFC across held-out cell types per condition (and across donors a/b in Setting 2), then summarize across conditions; remains unresolved because the number and reduction order of random prompt/query draws are not stated.
- `reporting_pipelines[2]` — **status=unresolved** — Fig. 3C,E,F and Fig. S7A-C average cell-eval PR-AUC (using -log10(FDR) in cell-eval v0.6.6 vs stated -log10(p-values) in Methods 4.6.3) across held-out cell types per condition (and across donors a/b in Setting 2), then summarize across conditions; remains unresolved because random prompt/query draw count and reduction order are not stated.
- `reporting_pipelines[3]` — **status=unresolved** — Fig. 3C,E,F and Fig. S7A-C average cell-eval DE Overlap Accuracy across held-out cell types per condition (and across donors a/b in Setting 2), then summarize across conditions; remains unresolved because the number and reduction order of random prompt/query draws are not stated.
- `reporting_pipelines[4]` — **status=unresolved** — Fig. S7A-C summarize DEG Jaccard similarity across held-out cell types and conditions; remains unresolved because the exact cell-type, condition, and random prompt/query draw reduction order is not stated.
- `reporting_pipelines[5]` — **status=unresolved** — Fig. 3F and Fig. S7C average DE Precision-at-N across donors a/b per condition in Setting 2; remains unresolved because random prompt/query draw count and reduction order are not stated.
- `reporting_pipelines[7]` — **status=unresolved, confidence=uncertain** — Fig. S14A,C plot distributions across immune cell-type/perturbation evaluations (and Fig. S14B,D plot per-cytokine and per-drug DE overlap accuracy); exact summary aggregation weighting across immune cell classes vs perturbations is not explicitly stated in text.
- `reporting_pipelines[8]` — **status=unresolved, confidence=uncertain** — Fig. S14A plots distributions across Parse immune cell-type/cytokine evaluations (90 cytokines, Donor 2 biological replicate); exact summary aggregation weighting across immune cell classes vs perturbations is not explicitly stated in text.
- `reporting_pipelines[9]` — **status=unresolved, confidence=uncertain** — Fig. S14C plots distributions across OpenProblems immune cell-type/drug evaluations (111 drugs, Donors 0 and 1 biological replicates); exact summary aggregation weighting across immune cell classes vs perturbations is not explicitly stated in text.
- `reporting_pipelines[10]` — **status=unresolved, confidence=uncertain** — Fig. S14A plots distributions across Parse immune cell-type/cytokine evaluations (90 cytokines, Donor 2 biological replicate); exact summary aggregation weighting across immune cell classes vs perturbations is not explicitly stated in text.
- `reporting_pipelines[11]` — **status=unresolved, confidence=uncertain** — Fig. S14C plots distributions across OpenProblems immune cell-type/drug evaluations (111 drugs, Donors 0 and 1 biological replicates); exact summary aggregation weighting across immune cell classes vs perturbations is not explicitly stated in text.
- `reporting_pipelines[12]` — **status=unresolved, confidence=uncertain** — Fig. S14A plots distributions across Parse immune cell-type/cytokine evaluations (90 cytokines, Donor 2 biological replicate); exact summary aggregation weighting across immune cell classes vs perturbations is not explicitly stated in text.
- `reporting_pipelines[13]` — **status=unresolved, confidence=uncertain** — Fig. S14C plots distributions across OpenProblems immune cell-type/drug evaluations (111 drugs, Donors 0 and 1 biological replicates); exact summary aggregation weighting across immune cell classes vs perturbations is not explicitly stated in text.
- `reporting_pipelines[14]` — **status=unresolved, confidence=uncertain** — Fig. S14A plots distributions across Parse immune cell-type/cytokine evaluations and Fig. S14B plots per-cytokine DE overlap accuracy (n=90, Donor 2 biological replicate); exact summary aggregation weighting across immune cell classes vs perturbations is not explicitly stated in text.
- `reporting_pipelines[15]` — **status=unresolved, confidence=uncertain** — Fig. S14C plots distributions across OpenProblems immune cell-type/drug evaluations and Fig. S14D plots per-drug DE overlap accuracy (n=111, Donors 0 and 1 biological replicates); exact summary aggregation weighting across immune cell classes vs perturbations is not explicitly stated in text.

### [stamp.yaml](records/stamp.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[1].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[2].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[3].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[4].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[5].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[6].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[7].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[8].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[9].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[10].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[11].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[12].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[13].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[14].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[15].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[16].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[17].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[18].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[19].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[20].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[21].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[22].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[23].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[24].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[25].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[26].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[27].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[28].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[29].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[30].reference_construction` — **confidence=uncertain** — Observed perturbation calls compare against pooled CTRL cells (no_matching), while predicted-vs-observed comparator reference pairing across baselines (GEARS, Random) is unspecified.
- `protocols[31].reference_construction` — **confidence=uncertain** — Observed perturbation calls compare against pooled CTRL cells (no_matching), while predicted-vs-observed comparator reference pairing across baselines (GEARS, Random) is unspecified.
- `protocols[32].reference_construction` — **confidence=uncertain** — Observed perturbation calls compare against pooled CTRL cells (no_matching), while predicted-vs-observed comparator reference pairing across baselines (GEARS, Random) is unspecified.
- `protocols[33].reference_construction` — **confidence=uncertain** — Observed perturbation calls compare against pooled CTRL cells (no_matching), while predicted-vs-observed comparator reference pairing across baselines (GEARS, Random) is unspecified.
- `protocols[34].reference_construction` — **confidence=uncertain** — Observed perturbation calls compare against pooled CTRL cells (no_matching), while predicted-vs-observed comparator reference pairing across baselines (GEARS, Random) is unspecified.
- `protocols[35].reference_construction` — **confidence=uncertain** — Observed perturbation calls compare against pooled CTRL cells (no_matching), while predicted-vs-observed comparator reference pairing across baselines (GEARS, Random) is unspecified.
- `protocols[36].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[37].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[38].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[39].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[40].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[41].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[42].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[43].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[44].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[45].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[46].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[47].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[48].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[49].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[50].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[51].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[52].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[53].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[54].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[55].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[56].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[57].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[58].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[59].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[60].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[61].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[62].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[63].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[64].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `protocols[65].reference_construction` — **confidence=uncertain** — Observed Scanpy t-test ground truth compares each perturbation against all pooled CTRL cells (reference='CTRL', no covariate matching: no_matching), while predicted-versus-observed baseline reference pairing across GEARS and CPA comparators remains heterogeneous/unspecified.
- `reporting_pipelines[30]` — **status=not_publicly_documented** — Reported accuracy is computed directly across the 7 held-out PD-L1 regulatory perturbations (Fig. 4g and Supplementary Fig. 22a-c) with no additional post-metric fold aggregation documented.
- `reporting_pipelines[31]` — **status=not_publicly_documented** — Reported accuracy is computed directly across the 7 held-out PD-L1 regulatory perturbations (Fig. 4g and Supplementary Fig. 22a-c) with no additional post-metric fold aggregation documented.
- `reporting_pipelines[32]` — **status=not_publicly_documented** — Reported accuracy is computed directly across the 7 held-out PD-L1 regulatory perturbations (Fig. 4g and Supplementary Fig. 22a-c) with no additional post-metric fold aggregation documented.
- `reporting_pipelines[33]` — **status=not_publicly_documented** — Reported accuracy is computed directly across the 7 held-out PD-L1 regulatory perturbations (Fig. 4g and Supplementary Fig. 22a-c) with no additional post-metric fold aggregation documented.
- `reporting_pipelines[34]` — **status=not_publicly_documented** — Reported accuracy is computed directly across the 7 held-out PD-L1 regulatory perturbations (Fig. 4g and Supplementary Fig. 22a-c) with no additional post-metric fold aggregation documented.
- `reporting_pipelines[35]` — **status=not_publicly_documented** — Reported accuracy is computed directly across the 7 held-out PD-L1 regulatory perturbations (Fig. 4g and Supplementary Fig. 22a-c) with no additional post-metric fold aggregation documented.

### [state.yaml](records/state.yaml)

- `protocols[16].reference_construction` — **confidence=uncertain** — Observed: control-referenced log2-fold-change drug fingerprint per held-out Tahoe cell line (Methods 4.7.4); exact pseudocount is not specified. Predicted: cell-line-matched control pairing is unresolved because the Fig. 4G script is not released.
- `reporting_pipelines[16]` — **status=not_publicly_documented** — Fig. 4G reports a single ARI over the k=5 hierarchical clustering of drug fingerprints across the five held-out Tahoe-100M cell lines, but no script implementing Fig. 4G or any additional reporting aggregation is publicly released.

### [stateXDiff.yaml](records/stateXDiff.yaml)

- `protocols[2].reference_construction` — **confidence=uncertain** — matched controls
- `protocols[3].reference_construction` — **confidence=uncertain** — matched controls
- `protocols[4].cell_sample_size` — **confidence=uncertain** — Reviewed manuscript text does not specify whether or how observed and predicted cell counts are matched or subsampled during evaluation.
- `protocols[5].cell_sample_size` — **confidence=uncertain** — Reviewed manuscript text does not specify whether or how observed and predicted cell counts are matched or subsampled during evaluation.
- `protocols[6]` — **confidence=uncertain** — The supplement writes asymmetric D_KL(P||Q), while the stated scPerturBench protocol uses gene-wise symmetric Gaussian KL. No StateXDiff evaluation code or pinned inherited evaluator establishes the executed estimator, direction, or final reduction.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — Reviewed manuscript text does not specify whether or how observed and predicted cell counts are matched or subsampled during evaluation.
- `protocols[7]` — **confidence=uncertain** — KL divergence on the truth-ranked top-5,000 panel. The supplement writes asymmetric D_KL(P||Q), but the stated scPerturBench protocol uses gene-wise symmetric Gaussian KL; the executed estimator, direction, and final reduction are not publicly established.
- `protocols[7].cell_sample_size` — **confidence=uncertain** — Reviewed manuscript text does not specify whether or how observed and predicted cell counts are matched or subsampled during evaluation.
- `protocols[8]` — **confidence=uncertain** — The supplement defines 1-Wasserstein distance between observed and predicted populations, but no released evaluator establishes whether the execution used exact OT, entropic Sinkhorn as in scPerturBench, another approximation, or a particular subsampling scheme. Exact final reduction is also unresolved.
- `protocols[8].cell_sample_size` — **confidence=uncertain** — Reviewed manuscript text does not specify whether or how observed and predicted cell counts are matched or subsampled during evaluation.
- `protocols[9].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `reporting_pipelines[0]` — **status=not_publicly_documented** — MSE between observed and predicted group-average expression vectors. Tables report means and deviations, but the public manuscript does not specify the exact reduction order across test conditions, repetitions, and split strata.
- `reporting_pipelines[1]` — **status=not_publicly_documented** — MSE between observed and predicted group-average expression vectors on the truth-ranked top-5,000 panel; this equals all retained genes for datasets preprocessed to 5,000 HVGs. Exact final reduction remains unresolved.
- `reporting_pipelines[2]` — **status=not_publicly_documented** — Pearson correlation between observed and predicted group-average expression changes relative to matched controls. Exact final reduction remains unresolved.
- `reporting_pipelines[3]` — **status=not_publicly_documented** — Control-centered Pearson correlation on the truth-ranked top-5,000 panel; this equals all retained genes for datasets preprocessed to 5,000 HVGs. Exact final reduction remains unresolved.
- `reporting_pipelines[4]` — **status=not_publicly_documented** — Empirical Energy distance between observed and predicted single-cell populations using the paper's between-population minus within-population construction. Exact norm implementation and final reduction are not released.
- `reporting_pipelines[5]` — **status=not_publicly_documented** — Empirical Energy distance on the truth-ranked top-5,000 panel; this equals all retained genes for datasets preprocessed to 5,000 HVGs. Exact norm implementation and final reduction are not released.
- `reporting_pipelines[6]` — **status=not_publicly_documented, confidence=uncertain** — The supplement writes asymmetric D_KL(P||Q), while the stated scPerturBench protocol uses gene-wise symmetric Gaussian KL. No StateXDiff evaluation code or pinned inherited evaluator establishes the executed estimator, direction, or final reduction.
- `reporting_pipelines[7]` — **status=not_publicly_documented, confidence=uncertain** — KL divergence on the truth-ranked top-5,000 panel. The supplement writes asymmetric D_KL(P||Q), but the stated scPerturBench protocol uses gene-wise symmetric Gaussian KL; the executed estimator, direction, and final reduction are not publicly established.
- `reporting_pipelines[8]` — **status=not_publicly_documented, confidence=uncertain** — The supplement defines 1-Wasserstein distance between observed and predicted populations, but no released evaluator establishes whether the execution used exact OT, entropic Sinkhorn as in scPerturBench, another approximation, or a particular subsampling scheme. Exact final reduction is also unresolved.
- `reporting_pipelines[9]` — **status=not_publicly_documented** — Fixed top-100 overlap |TopDEGs_predicted intersection TopDEGs_observed| / |TopDEGs_observed| between separately derived observed and predicted differential-expression rankings. Exact predicted-data DE procedure and final reduction are not released.

### [strand.yaml](records/strand.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix F.2 and H.1 define the metric and dataset gene spaces without specifying target-gene handling, and the pinned STRAND repository does not pin the benchmark scoring implementation.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix F.2 and H.1 define the metric and dataset gene spaces without specifying target-gene handling, and the pinned STRAND repository does not pin the benchmark scoring implementation.
- `protocols[1].reference_construction` — **confidence=uncertain** — held-out test controls from the corresponding cell line
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix F.2 and H.1 define the metric and dataset gene spaces without specifying target-gene handling, and the pinned STRAND repository does not pin the benchmark scoring implementation.
- `protocols[2].reference_construction` — **confidence=uncertain** — held-out test controls from the corresponding cell line
- `protocols[3]` — **confidence=uncertain** — The printed formula is |topN_true intersection topN_pred|/|topN_pred|. Because both sets have size N, it is algebraically identical to the paper's Overlap@N formula. The value of N is not specified publicly, so feature_k remains unset.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix F.2 and H.1 define the metric and dataset gene spaces without specifying target-gene handling, and the pinned STRAND repository does not pin the benchmark scoring implementation.
- `protocols[3].reference_construction` — **confidence=uncertain** — held-out test controls from the corresponding cell line
- `protocols[4]` — **confidence=uncertain** — The printed formula is |topN_true intersection topN_pred|/N, algebraically identical to the paper's Precision@N formula because the predicted set also has size N. The source nevertheless reports both columns. N is not specified publicly, so feature_k remains unset.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix F.2 and H.1 define the metric and dataset gene spaces without specifying target-gene handling, and the pinned STRAND repository does not pin the benchmark scoring implementation.
- `protocols[4].reference_construction` — **confidence=uncertain** — held-out test controls from the corresponding cell line
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix F.2 and H.1 define the metric and dataset gene spaces without specifying target-gene handling, and the pinned STRAND repository does not pin the benchmark scoring implementation.
- `protocols[5].reference_construction` — **confidence=uncertain** — held-out test controls from the corresponding cell line
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Pinned mims-harvard/STRAND helpers (src/diffusion_ot/evaluation/metrics.py and strand/metrics.py) define the unbiased unsquared energy-distance formula on already-projected arrays, but the repository omits the benchmark 50-PC PCA fitting and evaluation driver script.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix F.2 and H.1 define the metric and dataset gene spaces without specifying target-gene handling, and the pinned STRAND repository does not pin the benchmark scoring implementation.
- `reporting_pipelines[3]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[4]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.

### [sugimotoTranscriptionFactorRegulatory2026.yaml](records/sugimotoTranscriptionFactorRegulatory2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].reference_construction` — **confidence=uncertain** — matched control pseudobulk for the same cell-line experiment
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — matched control pseudobulk for the same cell-line experiment
- `reporting_pipelines[0]` — **status=unresolved** — Pearson correlation across all genes represented in the evaluated regulatory/embedding model, computed separately for each TF-knockdown experiment; Figure 4 shows the resulting distributions rather than one universal reduced score.
- `reporting_pipelines[1]` — **status=unresolved** — MSE across all modeled genes between predicted and observed knockdown-minus-control vectors, computed per TF-knockdown experiment and transformed with log2 for Figure 4. The monotone display transform is not treated as a separate wide-table metric family.

### [sunNeuralNetworkFreeCalibrationMatches2026.yaml](records/sunNeuralNetworkFreeCalibrationMatches2026.yaml)

- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].cell_sample_size` — **confidence=uncertain** — Manuscript specifies equal subsampling only for C2ST and does not state cell sample-size handling for MMD.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — Manuscript specifies equal subsampling only for C2ST and does not state cell sample-size handling for energy distance.
- `protocols[7].cell_sample_size` — **confidence=uncertain** — Manuscript specifies equal subsampling only for C2ST and does not state cell sample-size handling for sliced Wasserstein distance.

### [sunRELAYRelationalInContext2026.yaml](records/sunRELAYRelationalInContext2026.yaml)

- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [sunSinglecellDisentangledRepresentations2026.yaml](records/sunSinglecellDisentangledRepresentations2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — directly estimated combination CATE from measured combination-treated and matched control cells

### [sungScDEBARTPredictingSilico2026.yaml](records/sungScDEBARTPredictingSilico2026.yaml)

- `protocols[29].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix A.6.2 describes DESeq2 pseudobulk analysis without specifying target-gene inclusion or exclusion.
- `protocols[30].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix A.6.2 describes DESeq2 pseudobulk analysis without specifying target-gene inclusion or exclusion.
- `protocols[31].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix A.6.2 describes DESeq2 pseudobulk analysis without specifying target-gene inclusion or exclusion.
- `protocols[32].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix A.6.2 describes DESeq2 pseudobulk analysis without specifying target-gene inclusion or exclusion.
- `protocols[33].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix A.6.2 describes DESeq2 pseudobulk analysis without specifying target-gene inclusion or exclusion.
- `protocols[34].comparison_features.target_gene_policy` — **confidence=uncertain** — Appendix A.6.2 describes DESeq2 pseudobulk analysis without specifying target-gene inclusion or exclusion.
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — Figures 2, 4, 14, and 15 report mean performance with 95% confidence intervals across three random seeds (while Appendix Tables 3-4 report median +/- SD on Norman K562). Released evaluate_scDEBART.py only performs single-seed perturbation averaging and no multi-seed plotting/summarization script is released, leaving seed-vs-perturbation nesting vs pooling unresolved.

### [tajOmniPertDeepLearning2025.yaml](records/tajOmniPertDeepLearning2025.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].cell_sample_size` — **confidence=uncertain** — Linked repository is not publicly accessible and the manuscript does not actually report or specify an Energy distance evaluation.

### [tanBioDSNN2025.yaml](records/tanBioDSNN2025.yaml)

- `protocols[1]` — **confidence=uncertain** — Fraction of truth-selected top-20 response-gene predictions lying within 5% of the observed mean expression value (stratified across Norman 0/2, 1/2, 2/2 unseen, K562, and RPE1 in Fig. 4); exact zero-denominator handling and final reduction are not documented.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The article reports the proportion of top-20 DE predictions within +/-5% of true mean expression (Fig. 4) without specifying target-gene handling, and no script in the pinned repository implements this metric.
- `reporting_pipelines[1]` — **status=not_publicly_documented, confidence=uncertain** — Fraction of truth-selected top-20 response-gene predictions lying within 5% of the observed mean expression value; exact zero-denominator handling and final reduction are not documented.

### [tangCellForgeAgenticDesign2025.yaml](records/tangCellForgeAgenticDesign2025.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — All retained gene coordinates.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Observed top 20 absolute changes from control.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — All retained gene coordinates.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Observed top 20 absolute changes from control.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — All retained gene coordinates.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Observed top 20 absolute changes from control.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Classify evaluated genes as DE or non-DE.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — Classify evaluated genes as DE or non-DE.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — Classify evaluated genes as DE or non-DE.

### [tangScVAEATIntegrativeAttentionAugmented2026.yaml](records/tangScVAEATIntegrativeAttentionAugmented2026.yaml)

- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — Results text reports overall dataset mean R^2 scores across the seven held-out PBMC cell types (scVAEAT Kang 0.937, Zheng 0.935) after averaging ten runs per condition, but neither the manuscript nor main.py specifies whether those dataset means summarize squared_pearson_all, squared_pearson_top100_de, or both.

### [tarikereExploringRepresentationAwareModel2026.yaml](records/tarikereExploringRepresentationAwareModel2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The sources do not specify a separate rule for scoring the directly perturbed gene.
- `protocols[1]` — **confidence=uncertain** — Mean absolute error on absolute post-perturbation expression for the auxiliary 17-perturbation GEARS OOD split; comparison axis is unresolved because the paper does not state whether MAE is averaged per perturbation or pooled over perturbation-gene entries.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Sources do not state whether perturbed target genes are retained or excluded in MAE scoring.
- `protocols[2]` — **confidence=uncertain** — Root mean squared error on absolute post-perturbation expression for the auxiliary 17-perturbation GEARS OOD split; comparison axis is unresolved because the paper does not state whether RMSE is computed per perturbation or pooled over perturbation-gene entries.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Sources do not state whether perturbed target genes are retained or excluded in RMSE scoring.
- `protocols[3]` — **confidence=uncertain** — Coefficient of determination (R²) on absolute post-perturbation expression for the auxiliary 17-perturbation GEARS OOD split; comparison axis is unresolved because Table 2 does not confirm whether GEARS uses the per-perturbation R² of §3.6 or a pooled R².
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Sources do not state whether perturbed target genes are retained or excluded in R² scoring.
- `protocols[4]` — **confidence=uncertain** — Pearson correlation coefficient (PCC) on absolute post-perturbation expression for the auxiliary 17-perturbation GEARS OOD split; comparison axis is unresolved because the paper does not state whether PCC is averaged per perturbation or pooled over perturbation-gene entries.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Sources do not state whether perturbed target genes are retained or excluded in PCC scoring.
- `protocols[5]` — **confidence=uncertain** — Precision@20 for Top-K responsive-gene identification using perturbation effect relative to control; comparison axis is unresolved because per-perturbation vs pooled aggregation is unstated.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Sources do not state whether perturbed target genes are retained or excluded in Precision@20.
- `protocols[5].reference_construction` — **confidence=uncertain** — Perturbation effect relative to control expression.
- `protocols[6]` — **confidence=uncertain** — Precision@50 for Top-K responsive-gene identification using perturbation effect relative to control; comparison axis is unresolved because per-perturbation vs pooled aggregation is unstated.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Sources do not state whether perturbed target genes are retained or excluded in Precision@50.
- `protocols[6].reference_construction` — **confidence=uncertain** — Perturbation effect relative to control expression.
- `protocols[7]` — **confidence=uncertain** — Precision@100 for Top-K responsive-gene identification using perturbation effect relative to control; comparison axis is unresolved because per-perturbation vs pooled aggregation is unstated.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — Sources do not state whether perturbed target genes are retained or excluded in Precision@100.
- `protocols[7].reference_construction` — **confidence=uncertain** — Perturbation effect relative to control expression.
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — Table 2 reports the equal-weight mean ± SD (0.2246 ± 0.0023) across three random seeds (42, 123, 2026) on the 17-perturbation OOD split, but the complete ordered reduction is unresolved because within-seed perturbation reduction across the 17 OOD conditions (per-perturbation mean vs pooled over 17 × 5,060 entries) is unspecified.
- `reporting_pipelines[2]` — **status=unresolved, confidence=uncertain** — Table 2 reports the equal-weight mean ± SD (0.4392 ± 0.0006) across three random seeds (42, 123, 2026) on the 17-perturbation OOD split, but the complete ordered reduction is unresolved because within-seed perturbation reduction across the 17 OOD conditions (per-perturbation mean vs pooled over 17 × 5,060 entries) is unspecified.
- `reporting_pipelines[3]` — **status=unresolved, confidence=uncertain** — Table 2 reports the equal-weight mean ± SD (0.5074 ± 0.0013) across three random seeds (42, 123, 2026) on the 17-perturbation OOD split, but the complete ordered reduction is unresolved because within-seed perturbation reduction across the 17 OOD conditions (per-perturbation mean vs pooled over 17 × 5,060 entries) is unspecified.
- `reporting_pipelines[4]` — **status=unresolved, confidence=uncertain** — Table 2 reports the equal-weight mean ± SD (0.7430 ± 0.0002) across three random seeds (42, 123, 2026) on the 17-perturbation OOD split, but the complete ordered reduction is unresolved because within-seed perturbation reduction across the 17 OOD conditions (per-perturbation mean vs pooled over 17 × 5,060 entries) is unspecified.
- `reporting_pipelines[5]` — **status=unresolved, confidence=uncertain** — Section 4.3 reports only the min-max range across three seeds (42, 123, 2026) without a cross-seed mean or explicit statement of within-seed perturbation aggregation.
- `reporting_pipelines[6]` — **status=unresolved, confidence=uncertain** — Section 4.3 reports only the min-max range across three seeds (42, 123, 2026) without a cross-seed mean or explicit statement of within-seed perturbation aggregation.
- `reporting_pipelines[7]` — **status=unresolved, confidence=uncertain** — Section 4.3 reports only the min-max range across three seeds (42, 123, 2026) without a cross-seed mean or explicit statement of within-seed perturbation aggregation.

### [trVAE.yaml](records/trVAE.yaml)

- `protocols[10]` — **confidence=uncertain** — Squared Pearson correlation between predicted and observed condition-mean expression across 2,000 HVGs for each of eight PBMC cell types held out from IFN-beta stimulation (Fig. 6f). Unresolved without the Fig. 6f script; paper describes 2,000 dimensions while methodComparison-Kang.ipynb (NK holdout) silently restricts to 1,000 Wilcoxon DEGs.
- `protocols[11]` — **confidence=uncertain** — Squared Pearson correlation between predicted and observed per-gene expression variance across 2,000 HVGs for each of eight PBMC cell types held out from IFN-beta stimulation (Fig. 6f). Unresolved without the Fig. 6f script; paper describes 2,000 dimensions while methodComparison-Kang.ipynb (NK holdout) silently restricts to 1,000 Wilcoxon DEGs.
- `reporting_pipelines[6]` — **status=unresolved, confidence=uncertain** — Paper reports n=100 random subsamples per cell type in Fig. 6f without stating the subsample fraction or replacement rule, and no Fig. 6f script is present in trvae_reproducibility@2a594b6c (competing repo conventions: 90%-size with-replacement resamples at n_trial=100 in methodComparison-Haber.ipynb Fig. 5f vs. full-size 1,000 bootstrap replicates in methodComparison-Kang.ipynb Fig. 6e).
- `reporting_pipelines[7]` — **status=unresolved, confidence=uncertain** — Paper reports n=100 random subsamples per cell type in Fig. 6f without stating the subsample fraction or replacement rule, and no Fig. 6f script is present in trvae_reproducibility@2a594b6c (competing repo conventions: 90%-size with-replacement resamples at n_trial=100 in methodComparison-Haber.ipynb Fig. 5f vs. full-size 1,000 bootstrap replicates in methodComparison-Kang.ipynb Fig. 6e).

### [velez-arceSignalsCellsMultimodal2024.yaml](records/velez-arceSignalsCellsMultimodal2024.yaml)

- `reporting_pipelines[1]` — **status=unresolved** — Table 3 reports mean +/- SD per held-out drug (BMS, Dex, Nutlin, SAHA) across A549, K562, and MCF7 cell lines or repeats using an external Google Drive script (run_chemical_sc.py, Appendix 7.3.5) outside pinned mims-harvard/TDC, leaving the exact aggregation order unresolved.

### [wangGraphstructuredJointembeddingPrediction2026.yaml](records/wangGraphstructuredJointembeddingPrediction2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Target-specific handling in the evaluated feature panel is unresolved.
- `protocols[0].reference_construction` — **confidence=uncertain** — Observed and predicted profiles subtract the same observed control mean for each gene.

### [wangPredictingDrugResponses2025.yaml](records/wangPredictingDrugResponses2025.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — matched cell-type control mean; in cross-platform transfer, the observed reference response comes from the matching Open Problems PBMC cell type
- `protocols[2].reference_construction` — **confidence=uncertain** — matched cell-type control mean; in cross-platform transfer, the observed reference response comes from the matching Open Problems PBMC cell type
- `protocols[3].reference_construction` — **confidence=uncertain** — matched cell-type control mean; in cross-platform transfer, the observed reference response comes from the matching Open Problems PBMC cell type
- `reporting_pipelines[2]` — **status=unresolved** — Spearman correlation on top-50 observed DEGs is annotated only on individual drug-by-cell-type scatter plots (Figs. 2d and 4f) and is not computed in CRISP/eval.py; no cross-condition summary reducer is documented or released.
- `reporting_pipelines[3]` — **status=unresolved** — Direction accuracy on top-50 observed DEGs is not computed in CRISP/eval.py and is presented heterogeneously across figures—as per-condition box plots with medians (Figs. 2e, 4c, 4e) and as mean with 95% CI across drug-batch combinations (Fig. 4d)—so no single universal reporting reducer applies across all contexts.

### [wangRegVeloGeneregulatoryinformedDynamics2026.yaml](records/wangRegVeloGeneregulatoryinformedDynamics2026.yaml)

- `protocols[0]` — **confidence=uncertain** — One overlap fraction per knockout, as plotted in Figure S9C (bottom). The numerator counts overlapping DEGs; whether it requires the same direction and which list size supplies the denominator remain unresolved. The upper panel is a separate enrichment test.
- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Filtering requires knockout TFs to be present in model fitting. The sources do not establish how those genes enter the final DEG comparison.
- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [wangScOTMDeepLearning2025.yaml](records/wangScOTMDeepLearning2025.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [wangSpeciesformerLearnsConserved2026.yaml](records/wangSpeciesformerLearnsConserved2026.yaml)

- `protocols[0]` — **confidence=uncertain** — Full-gene mean-expression MSE delegated to an unpinned Cell-Eval implementation.
- `protocols[1]` — **confidence=uncertain** — Full-gene mean-expression MAE delegated to unpinned Cell-Eval.
- `protocols[2]` — **confidence=uncertain** — Pearson correlation across genes between predicted and observed perturbation-minus-control mean responses.
- `protocols[2].reference_construction` — **confidence=uncertain** — matched observed and predicted controls
- `protocols[3]` — **confidence=uncertain** — Per perturbation, Spearman correlation compares observed and predicted log-fold changes only over genes that are significant in the observed data; predicted significance is not a selection requirement.
- `protocols[3].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are each compared with their respective controls.
- `protocols[4]` — **confidence=uncertain** — DE overlap accuracy at k=50 compares the independently significance-filtered, absolute-LFC-ranked observed and predicted prefixes. The exact SpeciesFormer package revision and behavior when fewer than k genes pass the threshold are not pinned.
- `protocols[4].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[5]` — **confidence=uncertain** — DE overlap accuracy at k=100 compares the independently significance-filtered, absolute-LFC-ranked observed and predicted prefixes. The exact SpeciesFormer package revision and behavior when fewer than k genes pass the threshold are not pinned.
- `protocols[5].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[6]` — **confidence=uncertain** — DE overlap accuracy at k=200 compares the independently significance-filtered, absolute-LFC-ranked observed and predicted prefixes. The exact SpeciesFormer package revision and behavior when fewer than k genes pass the threshold are not pinned.
- `protocols[6].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[7]` — **confidence=uncertain** — DE overlap accuracy at k=500 compares the independently significance-filtered, absolute-LFC-ranked observed and predicted prefixes. The exact SpeciesFormer package revision and behavior when fewer than k genes pass the threshold are not pinned.
- `protocols[7].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[8]` — **confidence=uncertain** — DE overlap at all DE genes uses the observed significant-set size N as the denominator and as the predicted ranked-prefix length; both lists are adjusted-P<0.05 filtered and absolute-LFC ranked.
- `protocols[8].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[9]` — **confidence=uncertain** — DE precision at k=50 compares the independently significance-filtered, absolute-LFC-ranked observed and predicted prefixes. The exact SpeciesFormer package revision and behavior when fewer than k genes pass the threshold are not pinned.
- `protocols[9].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[10]` — **confidence=uncertain** — DE precision at k=100 compares the independently significance-filtered, absolute-LFC-ranked observed and predicted prefixes. The exact SpeciesFormer package revision and behavior when fewer than k genes pass the threshold are not pinned.
- `protocols[10].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[11]` — **confidence=uncertain** — DE precision at k=200 compares the independently significance-filtered, absolute-LFC-ranked observed and predicted prefixes. The exact SpeciesFormer package revision and behavior when fewer than k genes pass the threshold are not pinned.
- `protocols[11].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[12]` — **confidence=uncertain** — DE precision at k=500 compares the independently significance-filtered, absolute-LFC-ranked observed and predicted prefixes. The exact SpeciesFormer package revision and behavior when fewer than k genes pass the threshold are not pinned.
- `protocols[12].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[13]` — **confidence=uncertain** — DE precision at all DE genes divides recovered observed-significant genes by the number of predicted-significant genes. The exact SpeciesFormer package revision is unpinned, so package-specific scarcity and tie behavior remain unresolved.
- `protocols[13].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[14]` — **confidence=uncertain** — Predicted-query normalized inverse rank of the matching observed response under Euclidean distance. SpeciesFormer does not pin the Cell-Eval revision or state whether perturbation deltas are signed or absolute (Cell-Eval changed PDS from absolute to signed effects across revisions), and per-dataset normalization/gene-universe defaults remain unreported.
- `protocols[14].reference_construction` — **confidence=uncertain** — matched observed and predicted controls
- `protocols[15]` — **confidence=uncertain** — ROC-AUC uses observed adjusted-P<0.05 status as the binary truth label and predicted -log10(adjusted P) as the continuous gene-ranking score. SpeciesFormer does not pin the Cell-Eval revision or report per-dataset gene-universe and normalization defaults.
- `protocols[15].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `protocols[16]` — **confidence=uncertain** — PR-AUC/AUPRC uses observed adjusted-P<0.05 status as the binary truth label and predicted -log10(adjusted P) as the continuous gene-ranking score. SpeciesFormer does not pin the Cell-Eval revision; for AUPRC, the exact numerical PR-area convention therefore remains source-limited.
- `protocols[16].reference_construction` — **confidence=uncertain** — Observed and predicted profiles are tested independently against their respective controls.
- `reporting_pipelines[0]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[1]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[2]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[3]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[4]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[5]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[6]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[7]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[8]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[9]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[10]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[11]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[12]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[13]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[14]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[15]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[16]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.

### [wangWFRMFMOneStepInference2026.yaml](records/wangWFRMFMOneStepInference2026.yaml)

- `reporting_pipelines[0]` — **status=unresolved, confidence=uncertain** — Paper Section 5.4 (line 380) reports a single scalar W_1 = 0.115 across 5,000 unseen test conditions without specifying the across-condition aggregation reducer (candidate interpretations are uniform arithmetic mean vs median), and docs/RELEASE_AUDIT.md#L13-L21 confirms experiment-level evaluation drivers were excluded from the clean code release (wfr_mfm/cli.py#L142-L166 only outputs per-condition rollouts).
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — Paper Section 5.4 (line 380) reports a single scalar RME = 0.069 across 5,000 unseen test conditions without specifying the across-condition aggregation reducer (candidate interpretations are uniform arithmetic mean vs median), and docs/RELEASE_AUDIT.md#L13-L21 confirms experiment-level evaluation drivers were excluded from the clean code release (wfr_mfm/cli.py#L142-L166 only outputs per-condition rollouts).

### [weiBenchmarkingAlgorithmsGeneralizable2025.yaml](records/weiBenchmarkingAlgorithmsGeneralizable2025.yaml)

- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The pinned scPerturBench repository provides observed t-test DEG ranking (myUtil.py) and the precomputed DEG_score column in Results/Genetic_perturbation/genetic_single_performance_top100.csv, but omits the helper script that calls predicted top-100 DEGs and computes Common-DEGs overlap.
- `protocols[7].reference_construction` — **confidence=uncertain** — Both observed and predicted top-100 DEG lists are defined against unperturbed controls using Scanpy's default rank_genes_groups procedure (5e70154d:L273). Pinned scPerturBench code (myUtil.py and myUtil1.py) runs t-tests against observed controls per dataset or held-out outSample for the observed DEG list, but omits the helper script that calls predicted DEGs and computes Common-DEGs (retaining only precomputed DEG_score values in Results/*_top100.csv), leaving predicted-side control pairing and stratification unverified.

### [weiCAPRAPredictsSinglecell2026.yaml](records/weiCAPRAPredictsSinglecell2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[9].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[10].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[13].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[14].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[14].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[15].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[15].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[16].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[16].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[17].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[17].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[18].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[18].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[19].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[19].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[20].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[20].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[21].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[21].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[22].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[22].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[23].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[23].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[24].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[24].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [weiGeneralizableSinglecellPerturbation2026.yaml](records/weiGeneralizableSinglecellPerturbation2026.yaml)

- `protocols[8].reference_construction` — **confidence=uncertain** — predicted Level-3 treated mean minus matched Level-3 control mean; truth sign from matched Level-5 moderated z-score

### [weiHowMuchCan2026.yaml](records/weiHowMuchCan2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[0].cell_sample_size` — **confidence=uncertain** — Paper specifies a deterministic matched 32-cell cap only for the native gene-drug combination context, leaving cell-count handling unspecified across the other seven pooled contexts, and the released UPM repository contains inference code only.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].reference_construction` — **confidence=uncertain** — observed and predicted matched controls centered separately unless a benchmark shares one observed control
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — observed and predicted matched controls centered separately unless a benchmark shares one observed control
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — observed and predicted matched controls centered separately unless a benchmark shares one observed control
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].cell_sample_size` — **confidence=uncertain** — Neither the manuscript nor the inference-only UPM repository specifies cell-count matching or subsampling for HVG200 test energy distance.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].cell_sample_size` — **confidence=uncertain** — Neither the manuscript nor the inference-only UPM repository specifies cell-count matching or subsampling for HVG2000 test energy distance.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[6].reference_construction` — **confidence=uncertain** — observed and predicted matched controls centered separately unless a benchmark shares one observed control
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[7].reference_construction` — **confidence=uncertain** — observed and predicted matched controls centered separately unless a benchmark shares one observed control
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[8].reference_construction` — **confidence=uncertain** — observed and predicted matched controls centered separately unless a benchmark shares one observed control
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[9].reference_construction` — **confidence=uncertain** — observed and predicted matched controls centered separately unless a benchmark shares one observed control
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[10].reference_construction` — **confidence=uncertain** — observed and predicted matched controls centered separately unless a benchmark shares one observed control
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[11].reference_construction` — **confidence=uncertain** — observed and predicted matched controls centered separately unless a benchmark shares one observed control

### [weidenerVCBenchMultiDimensionalBenchmark2026.yaml](records/weidenerVCBenchMultiDimensionalBenchmark2026.yaml)

- `protocols[2]` — **confidence=uncertain** — Secondary Dimension A metric described as Mean Absolute Error (MAE) on pseudobulk profiles in Methods 2.4 (6810e8bf:L91) and Supplementary Note 3 (6810e8bf:L694); no separate Dimension A MAE table or formula appears in the manuscript text (Supplementary Table 3 reports Dimension E temporal ordering). Released table2_with_baselines.csv (column A:MAE) and subset_analysis.json instead store mean_mse_delta populated via table_builder.py#L348-L354 (documented in code_review.discrepancy).
- `reporting_pipelines[2]` — **confidence=uncertain** — Secondary Dimension A error metric published in VCBench@9890bca:results/tables/table2_with_baselines.csv (A:MAE) and subset_analysis.json from mean_mse_delta; no separate Dimension A MAE table or formula appears in manuscript 6810e8bf...md.
- `reporting_pipelines[2].steps[0]` — **confidence=uncertain** — Equal-weight average of per-condition errors published in VCBench@9890bca:results/tables/table2_with_baselines.csv (column A:MAE) and subset_analysis.json (shared/novel subsets), populated from mean_mse_delta by table_builder.py#L343-L355 without a Dimension A MAE table or formula in the manuscript text.

### [wenCellPLMPretrainingCell2023.yaml](records/wenCellPLMPretrainingCell2023.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Nonzero ground-truth expression entries.
- `protocols[0].cell_sample_size` — **confidence=uncertain** — The report gives no test-cell subsampling rule.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Top 20 DE genes.
- `protocols[1].cell_sample_size` — **confidence=uncertain** — The report gives no test-cell subsampling rule.

### [wuPerturbCellRLVerifierGuidedReinforcement2026.yaml](records/wuPerturbCellRLVerifierGuidedReinforcement2026.yaml)

- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The paper defines observed-significant genes; the exact mask in the executed runner is unavailable.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the manuscript or released code.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The documented Cell-Eval release can mask a gene when its name equals the condition label. Runtime version, flags and mapped labels are unspecified.
- `protocols[8].reference_construction` — **confidence=uncertain** — Form treated-minus-control pseudobulk effects.

### [wuScLDMConditionalDiffusion2026.yaml](records/wuScLDMConditionalDiffusion2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The scored panel is described, but the full upstream inclusion or removal rule for the perturbed gene is not established.

### [wuSynergyAwareResidualFlow2026.yaml](records/wuSynergyAwareResidualFlow2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The reported gene panel does not establish special handling of a perturbation target.
- `protocols[0].reference_construction` — **confidence=uncertain** — Subtract an additive prediction for the same pair based on the two component single-perturbation effects relative to control. The paper does not say whether identical empirical or model-specific single-effect estimates entered the scoring residuals.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The reported gene panel does not establish special handling of a perturbation target.
- `protocols[1].reference_construction` — **confidence=uncertain** — Subtract an additive prediction for the same pair based on the two component single-perturbation effects relative to control. The paper does not say whether identical empirical or model-specific single-effect estimates entered the scoring residuals.

### [x-pert.yaml](records/x-pert.yaml)

- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation for the R2 evaluator.
- `reporting_pipelines[0]` — **status=not_publicly_documented** — PCC is computed across genes within each test perturbation. The paper reports a bar mean with replicate variability but does not release the exact score-reduction code, so aggregation is excluded from scheme comparisons.
- `reporting_pipelines[1]` — **status=not_publicly_documented** — PCC is computed across observed DEGs within each perturbation; the exact perturbation/replicate reduction is not released.

### [xcell.yaml](records/xcell.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — controls
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — controls
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [xiongLLMGuidedRetrievalPrediction2026.yaml](records/xiongLLMGuidedRetrievalPrediction2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Mean vehicle-control expression from control wells in the target line. Appendix B does not specify matching by plate or dose.
- `protocols[1].reference_construction` — **confidence=uncertain** — Mean vehicle-control expression from control wells in the target line. Appendix B does not specify matching by plate or dose.
- `protocols[2].reference_construction` — **confidence=uncertain** — Mean vehicle-control expression from control wells in the target line. Appendix B does not specify matching by plate or dose.
- `protocols[3].reference_construction` — **confidence=uncertain** — Mean vehicle-control expression from control wells in the target line. Appendix B does not specify matching by plate or dose.
- `protocols[4].reference_construction` — **confidence=uncertain** — Mean vehicle-control expression from control wells in the target line. Appendix B does not specify matching by plate or dose.
- `protocols[5].reference_construction` — **confidence=uncertain** — Mean vehicle-control expression from control wells in the target line. Appendix B does not specify matching by plate or dose.
- `reporting_pipelines[1]` — **status=unresolved, confidence=uncertain** — The manuscript identifies the gene-level metrics and shows summary bars. Only sign accuracy has an explicit final averaging rule; pooling and weighting for the other five summaries could not be verified.

### [xuCellBenchTaskdependentPerformance2026.yaml](records/xuCellBenchTaskdependentPerformance2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — Mean predicted and measured profiles relative to the same within-cell-type control.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — Mean predicted and measured profiles relative to the same within-cell-type control.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Mean predicted and measured profiles relative to the same within-cell-type control.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — Mean predicted and measured profiles relative to the same within-cell-type control.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — Overlap of predicted and observed significant genes, normalized by observed set size.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — Seed 41 evaluation on the top 20 differentially expressed genes within each test condition.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Seed 41 evaluation on the top 100 differentially expressed genes within each test condition.

### [yanCellRFTReinforcementFineTuning2026.yaml](records/yanCellRFTReinforcementFineTuning2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].reference_construction` — **confidence=uncertain** — matched control cells
- `protocols[3]` — **confidence=uncertain** — Overlap between predicted and observed significant-DE sets; the paper delegates exact thresholds and overlap formula to an unpinned Cell-Eval implementation.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4]` — **confidence=uncertain** — Precision of the predicted significant-DE set against the observed significant-DE set; exact calling defaults are inherited from unpinned Cell-Eval.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5]` — **confidence=uncertain** — Agreement of observed and predicted up/down directions over Cell-Eval's eligible DE genes.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6]` — **confidence=uncertain** — Spearman rank agreement of predicted and observed log-fold changes over Cell-Eval's eligible DE genes.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7]` — **confidence=uncertain** — AUROC for distinguishing observed DE from non-DE genes using the predicted response score; exact Cell-Eval score construction is unpinned.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[8]` — **confidence=uncertain** — AUPRC for identifying observed DE genes from the predicted response score; exact Cell-Eval score construction is unpinned.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[9]` — **confidence=uncertain** — Spearman correlation across perturbations between observed and predicted counts of significant DE genes.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[9].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[10].reference_construction` — **confidence=uncertain** — matched control cells
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[11].reference_construction` — **confidence=uncertain** — matched control cells
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[12].reference_construction` — **confidence=uncertain** — matched control cells
- `reporting_pipelines[3]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[4]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[5]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[6]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[7]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.
- `reporting_pipelines[8]` — **confidence=uncertain** — No additional structured explanation; inspect the linked YAML record.

### [yangMRFlowMechanismStructuredResidual2026.yaml](records/yangMRFlowMechanismStructuredResidual2026.yaml)

- `protocols[0].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[1].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].cell_sample_size` — **confidence=uncertain** — Manuscript acknowledges cell-subsampling sensitivity in Appendix F but omits the actual cell sample-size rule and releases no code.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].cell_sample_size` — **confidence=uncertain** — Manuscript acknowledges cell-subsampling sensitivity in Appendix F but omits the actual cell sample-size rule and releases no code.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.

### [youCorrelationalLagrangianSchrodinger2024.yaml](records/youCorrelationalLagrangianSchrodinger2024.yaml)

- `protocols[0].cell_sample_size` — **confidence=uncertain** — No public evaluation code is available and Section 4.2 does not specify generated cell counts or cell-count matching/subsampling for per-gene Wasserstein distance.

### [yuInDyVAEInteractionDependencyaware2027.yaml](records/yuInDyVAEInteractionDependencyaware2027.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[8].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.
- `protocols[9].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [yuPerturbLDMConditionalLatent2026.yaml](records/yuPerturbLDMConditionalLatent2026.yaml)

- `protocols[24]` — **confidence=uncertain** — Jaccard similarity between predicted and observed top-20 enriched Enrichr GO Biological Process 2023 terms (Supplementary Fig. S10); DEG and Enrichr adjusted P < 0.05 multiple-testing procedure is unstated at 950091fc...:L312, no PBMC GO enrichment script is released (no_verifiable_code), and Supplementary Fig. S10 is absent from LiteratureDB.
- `protocols[25]` — **confidence=uncertain** — Spearman rank correlation of predicted vs observed -log10 adjusted P enrichment-strength vectors across Enrichr GO Biological Process 2023 terms (Supplementary Fig. S10); DEG and Enrichr adjusted P multiple-testing procedure is unstated at 950091fc...:L312, no PBMC GO enrichment script is released (no_verifiable_code), and Supplementary Fig. S10 is absent from LiteratureDB.
- `protocols[26]` — **confidence=uncertain** — Count of the 7 selected ground-truth Enrichr GO Biological Process 2023 terms recovered at adjusted P < 0.05 (Fig. 5g); DEG and Enrichr adjusted P < 0.05 multiple-testing procedure is unstated at 950091fc...:L312, no PBMC GO enrichment script is released (no_verifiable_code), and Supplementary Table S3 (listing the 7 selected terms) is absent from LiteratureDB.
- `reporting_pipelines[3]` — **status=unresolved, confidence=uncertain** — Methods (L266) designate energy distance and sliced Wasserstein-1 as secondary Tahoe distributional analyses and Supplementary Table S4 is cited at L48/L319, but Supplementary Tables are absent from LiteratureDB and main text does not specify whether secondary manuscript summaries report unweighted means, medians, or paired differences across n=13,942 conditions.
- `reporting_pipelines[5]` — **confidence=uncertain** — Condition-level difference relative to AdditiveMean (PerturbLDM minus AdditiveMean for effect Spearman; AdditiveMean minus PerturbLDM for centred RMSE) summarized within 898 drug-dose and 131 cell-line-dose strata (median dots in Fig. 2e) and reported as cross-stratum win fractions (L39, L412); whether stratum win fractions threshold within-stratum medians or means is unresolved without Fig. 2e code or absent Supplementary Fig. S5.
- `reporting_pipelines[5].steps[1]` — **confidence=uncertain** — Summarize condition-level gains within each of the 898 drug-dose and 131 cell-line-dose strata (Fig. 2e dots show medians) and compute the unweighted fraction of strata where PerturbLDM outperforms AdditiveMean; exact stratum threshold summary (median vs mean) is unverified without code or Supplementary Fig. S5.
- `reporting_pipelines[7]` — **status=unresolved, confidence=uncertain** — exp_pbmc_ifn.py computes per-lineage MSE (pbmc_mse_hvg2000) and main text reports monocyte top-20 GO Jaccard (L81) while citing Supplementary Table S6 (L77) and Supplementary Fig. S10 (L312); both SI items are absent from LiteratureDB, leaving any cross-lineage aggregation across the 3 PBMC lineages unresolved.

### [zengBaiZeMultiViewDynamic2026.yaml](records/zengBaiZeMultiViewDynamic2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — The available sources identify the comparison feature construction but do not resolve a target-specific inclusion or exclusion operation.

### [zengCellFMLargescaleFoundation2024.yaml](records/zengCellFMLargescaleFoundation2024.yaml)

- `protocols[2]` — **confidence=uncertain** — Supplementary Fig. S4 and Results L58. Coefficient of determination (R²) between predicted and actual gene-expression changes (delta) on top differentially expressed genes in Adamson and Norman.
- `protocols[2].comparison_features.target_gene_policy` — **confidence=uncertain** — Supplementary Fig. S4 reports `De ΔR²` on top DEGs without releasing the executed R² evaluation script, so target-gene handling cannot be independently verified.
- `protocols[2].reference_construction` — **confidence=uncertain** — Evaluates changes in gene expression relative to control (`De ΔR²`), but the R² scoring script is missing from `biomed-AI/CellFM`.

### [zhangDELPHAIPredictsHeterogeneous2026.yaml](records/zhangDELPHAIPredictsHeterogeneous2026.yaml)

- `protocols[2].cell_sample_size` — **confidence=uncertain** — No DELPHAI evaluation code is released, and the paper pools scPerturBench and scArchon contexts without specifying the executed cell sample-size rule.
- `protocols[3].cell_sample_size` — **confidence=uncertain** — No DELPHAI evaluation code is released, and the paper pools scPerturBench and scArchon contexts without specifying the executed cell sample-size rule.
- `protocols[4].cell_sample_size` — **confidence=uncertain** — No DELPHAI evaluation code is released, and the paper pools scPerturBench and scArchon contexts without specifying the executed cell sample-size rule.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].cell_sample_size` — **confidence=uncertain** — No DELPHAI evaluation code is released, and the paper pools scPerturBench and scArchon contexts without specifying the executed cell sample-size rule.

### [zhangDeepGenerativeFramework2026.yaml](records/zhangDeepGenerativeFramework2026.yaml)

- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [zhangMeasurementAllocationLimits2026.yaml](records/zhangMeasurementAllocationLimits2026.yaml)

- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — Final target-gene handling is unspecified for this comparison.
- `protocols[9].comparison_features.target_gene_policy` — **confidence=uncertain** — Final target-gene handling is unspecified for this comparison.
- `protocols[10].comparison_features.target_gene_policy` — **confidence=uncertain** — Final target-gene handling is unspecified for this comparison.
- `protocols[11].comparison_features.target_gene_policy` — **confidence=uncertain** — Final target-gene handling is unspecified for this comparison.
- `protocols[12].comparison_features.target_gene_policy` — **confidence=uncertain** — Final target-gene handling is unspecified for this comparison.

### [zhangPredictingTranscriptionalInteractions2026.yaml](records/zhangPredictingTranscriptionalInteractions2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses training perturbations as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [zhengTransferringDenseResponse2026.yaml](records/zhengTransferringDenseResponse2026.yaml)

- `protocols[0].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[1].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[2].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[3].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[4].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[5].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[6].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[7].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[8].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[9].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[10].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[11].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[12].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[13].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[14].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[15].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[16].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[17].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[18].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[19].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[20].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[21].comparison_features.target_gene_policy` — **confidence=uncertain** — The panel is defined by the two decoders' shared genes.
- `protocols[22].comparison_features.target_gene_policy` — **confidence=uncertain** — The panel is defined by the two decoders' shared genes.
- `protocols[23].comparison_features.target_gene_policy` — **confidence=uncertain** — The panel is defined by the two decoders' shared genes.
- `protocols[24].comparison_features.target_gene_policy` — **confidence=uncertain** — The panel is defined by the two decoders' shared genes.
- `protocols[25].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[26].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[27].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.
- `protocols[28].reference_construction` — **confidence=uncertain** — Uses control as the reference population; exact stratification factors and observed-versus-predicted pairing are not specified in the migrated protocol summary.

### [zhouReferencecellDesignShapes2026.yaml](records/zhouReferencecellDesignShapes2026.yaml)

- `protocols[4].comparison_features.target_gene_policy` — **confidence=uncertain** — S and M share the observed and predicted reference, while model-input sharing varies. Errors are divided by training-control gene scales before squaring and negated for utility.
- `protocols[5].comparison_features.target_gene_policy` — **confidence=uncertain** — P, O and D separate observation and prediction controls; model input can coincide with either or neither. Errors are divided by training-control gene scales before squaring and negated for utility.
- `protocols[6].comparison_features.target_gene_policy` — **confidence=uncertain** — The observed effect uses the designated observed control. The model directly emits an effect, without a second reference subtraction. Errors are divided by training-control gene scales before squaring and negated for utility.
