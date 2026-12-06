# Perturbation Evaluation Atlas

The Atlas is the public, evidence-backed description of how the literature
evaluates perturbation-response models.

## Language

**Atomic Protocol**:
The most specific curated representation–metric construction reported by a source.

**Evaluation Context**:
One canonical dataset paired with one prediction task. Matrix incidence is always conditioned on exactly one context.

**Intervention Composition**:
The typed components of an evaluated intervention, expressed with the broad component kinds Genetic, Chemical, and Biological and a positive count for each kind. A single reported result may list several alternative Intervention Compositions only when the source irreducibly pools them.
_Avoid_: Perturbation modality, mixed modality

**Intervention Mechanism**:
The experimental perturbation mechanism(s) present in a Canonical Dataset (for example, CRISPRi, CRISPRa, CRISPR-KO, RNA knockdown, ORF overexpression, engineered/coding variant, small molecule, cytokine/ligand, antibody, or infection/microbial stimulus). Each experimental mechanism belongs to one coarse parent kind (`genetic`, `chemical`, or `biological`), allowing Evaluation Contexts to auto-project coarse Intervention Compositions onto fine-grained mechanism compositions unless a dataset has multiple mechanisms of the same parent kind and requires a context-level override.

**Target-Context Data**:
What task-specific observations from the biological context being evaluated are available to the model. Its public values are No Target-Context Data, Controls Only ("Zero-Shot"), and Perturbation Responses Available ("Few-Shot").

**No Target-Context Data**:
Neither control cells nor perturbed responses from the target context are available in task-specific training or adaptation data.

**Controls Only ("Zero-Shot")**:
The model may use control cells from the target context but no perturbed responses from that context.
_Avoid_: Zero-shot

**Perturbation Responses Available ("Few-Shot")**:
The model may use non-evaluated perturbed responses from the target context, while every evaluated condition remains withheld. The category is not subdivided by the number or percentage available.
_Avoid_: Few-shot, partially observed context

**Target-Context Combination Component Support**:
For a combinatorial target, the typed non-negative count of constituent singleton responses available in task-specific training or adaptation data from the same target biological context and at matching relevant dose and time. The exact combination response never counts. A zero count is explicit; absence of the complete field means that support is not applicable or has not been curated.
_Avoid_: Seen components, component support

**Dose Generalization**:
A task that withholds an experimentally measured dose while another measured dose of the same relevant intervention and biological context is available. The target is classified as interpolation, extrapolation, or position unspecified relative to the available doses. A completely withheld intervention is not Dose Generalization merely because it is evaluated at a particular dose.

**Time Generalization**:
A task that withholds an experimentally measured time point while another measured time point of the same relevant intervention and biological context is available. The target is classified as interpolation, extrapolation, or position unspecified. Generated latent or pseudotime trajectories do not qualify.

**Split Provenance**:
Free-text, evidence-backed detail about how evaluation conditions were separated from task-specific training data, such as compound-identity, scaffold, or mechanism-of-action holdouts. It preserves scientifically useful split design without turning every design into a public task category.

**External Training Provenance**:
Free-text, evidence-backed detail about whether evaluation interventions were present in or explicitly removed from external pretraining resources. It documents leakage controls without changing Target-Context Data, which concerns task-specific training and adaptation.

**Current Readout Focus**:
Prioritize evaluation panels whose observed response comes from non-spatial single-cell RNA sequencing. Defer panels that score spatial transcriptomic readouts, including assays with single-cell resolution. The score can use individual RNA profiles or quantities derived from those profiles, including pseudobulk changes, differentially expressed genes, and cell-state proportions. For multimodal experiments, identify which measured modality supplies the response being scored. A paper can qualify through its RNA panel even when it also reports other readouts.

**Prediction-Task Admission Rule**:
An evaluation enters the Atlas only when the response for the exact evaluated condition is absent from task-specific training and adaptation data. The exact condition includes every applicable intervention, biological-context, dose, and time coordinate. Holding out cells or replicates from an otherwise observed exact condition is reconstruction or interpolation over observations, not perturbation-response prediction.

**Canonical Dataset**:
One experimentally distinct screen with a stable Atlas identifier, regardless of ordinary downstream processing differences.
_Avoid_: Processed dataset

**Dataset Alias**:
A source-reported identifier that denotes the same underlying experiment as one Canonical Dataset. An alias may be restricted to the scholarly source in which it is unambiguous.
_Avoid_: Processed version, distinct screen

**Evaluation Subset**:
A paper-specific selection from a Canonical Dataset used in one Evaluation Context, recorded as free-text `subset_details`. It may describe a cell-line arm, treatment arm, biological condition, benchmark split, held-out perturbation panel, dose, top-K selection, or other restriction without creating a separate dataset or subset registry entry.
_Avoid_: Dataset, named subset

**Subset Scope**:
Whether an Evaluation Context uses the `complete` Canonical Dataset, a `selected` subset, or an `unknown` extent. Dataset selections are attached separately to each source-reported dataset in a context.

**Contextual Dataset Label**:
A paper-local label retained on a selected Dataset Collection constituent when
the label cannot truthfully be registered as an alias of the entire collection.
It preserves source provenance without inventing a new Canonical Dataset.

**Dataset Collection**:
A named evaluation resource grouping several Canonical Datasets while preserving
each constituent screen's identity. A collection declares whether its registered
constituent list is `complete` or `partial`; selecting a collection never implies
that its members are one experimental screen.
_Avoid_: Composite dataset

**Reporting Pipeline**:
The ordered processing that turns one or more Atomic Protocol scores into a reported result, such as normalization and aggregation.

**Cell Composition**:
A vector of cell-type or cell-state proportions constrained to sum to one within a condition. It is conceptually distinct from population abundance.

**Population Abundance**:
An absolute or relative amount of a cell population whose components are not required to sum to one. Normalization against a control or total may be part of its derivation without turning it into Cell Composition.

**Evidence Record**:
A public excerpt or immutable code reference supporting a specific curated entity, kept separate from the curator interpretation.

**Target-Gene Policy**:
The controlled operation applied to perturbation targets in the final comparison-feature panel: ordinary treatment, removal of the current target, removal of the complete target panel, forced inclusion, not applicable, or unresolved. It records scope and ordering and is part of Atomic Protocol identity. A target present only in a model-input vocabulary does not establish evaluation-feature handling.

**Reported Metric Name**:
The source's own wording for a score. It is retained for provenance and may be ambiguous, abbreviated, or historically inconsistent.

**Feature Weighting**:
Whether an Atomic Protocol scores all included features without unequal importance weights (`unweighted`) or applies explicit unequal numeric weights (`weighted`, derived from differential-expression statistics, effect magnitude, variance ratios, or prespecified importance). Weighted evaluations retain their base Canonical Metric.
_Avoid_: Uniform weights, continuous weighting

**Gene Dispersion**:
A per-gene expression-variability vector across cells within a condition (such as sample variance or standard deviation), distinct from a central-tendency pseudobulk vector and from higher-order or zero-count gene statistics.

**Other Gene Statistic**:
A non-mean, non-dispersion per-gene summary across cells within a condition, such as sample skewness, excess kurtosis, or zero-expression cell count.

**Compact Display Label**:
The short reader-facing wording used inside the dense matrix. It preserves recognized scientific abbreviations such as PBULK, SC, DE, COMP, VAR, STAT, GEX, HVG, DEG, MSE, and MAE while canonical database values remain uniform lowercase identifiers. Its Expanded Display Label remains available through hover text and accessible names.

**Expanded Display Label**:
The explanatory reader-facing wording used in protocol titles, details, tooltips, and accessible names. It expands a Compact Display Label while retaining the abbreviation in parentheses where useful, such as “Pseudobulk (PBULK).” Both labels denote the same controlled database value and never change protocol identity.

**Canonical Metric**:
The evidence-backed mathematical comparison operator assigned to an Atomic Protocol, kept orthogonal to upstream representation, axis, feature weighting, and post-metric baseline normalization. Scientific synonyms share one canonical name when the evidence resolves them; a generic name is retained when a defining choice such as kernel, estimator, or transport correction is unknown. Each Canonical Metric is classified by whether it is a general within-condition/profile operator or an intrinsically cross-perturbation discrimination/relational operator.

**Wide Display Family**:
A reader-facing metric group used as one matrix column. Every non-discrimination Canonical Metric maps deterministically to one Wide Display Family (merging rank-equivalent parameterizations such as MSE, RMSE, and L2 distance, or closely related estimators such as AUPRC and average precision), while perturbation-discrimination protocols derive their Wide Display Family from the query direction, inner distance metric, and any Top-K cutoff. Exact reported and canonical metrics remain visible inside the implementation drawer even when they share a matrix heading.

**Top-K Set Overlap**:
The symmetric intersection construction for independently selected observed and predicted sets that both contain exactly K items. It is usually reported as `|A_K intersection B_K| / K`; a fixed-K intersection count differs only by a constant scale. Source names such as top-K precision or top-K recall belong here when their formulas reduce to this construction.

**Precision@K**:
The fraction of the predicted top-K or effective predicted prefix that belongs to the observed truth set. It remains distinct from Top-K Set Overlap when the predicted and observed sets can have different effective sizes.

**Recall@K**:
The fraction of an observed truth set recovered among the top-K predictions. Its denominator is the full or effective truth set and need not equal K.

**Per-Gene Marginal NLL**:
Mean negative log predictive density when each expression feature is modeled as an independent marginal distribution. The distribution family and expression scale must be stated by the Atomic Protocol; the name alone does not imply a Poisson or negative-binomial count likelihood.

**Relative L2 / Frobenius Error**:
The Euclidean or Frobenius norm of prediction error divided by the norm of the uncentered observed signal. Control- or additive-baseline-referenced error ratios belong instead in a Reporting Pipeline's baseline normalization over MSE or RMSE.

**Publication Role**:
The mutually exclusive public role `benchmark_paper`, `model_paper`,
`model_release`, or `competition`.

**Model Release**:
A public, first-party model source backed by versioned software or documentation
but not yet by a scholarly paper with curatable evaluation protocols. It is
searchable in the source catalogue but contributes no Evaluation Atlas matrix
cells until protocol evidence is available.
_Avoid_: Model paper, empty paper

**Private Source Library**:
LiteratureDB papers, extracted Markdown, PDFs, and local artifact paths used during curation but never published by the Atlas.

**Public Work Registry**:
The sanitized bibliographic metadata and immutable document identities needed to validate public Evidence Records.

**Atlas Release**:
A deliberately versioned public snapshot of the curated Atlas and its website. Atlas releases use `MAJOR.MINOR.PATCH` independently of the database schema version; the preview website may display the shortened `MAJOR.MINOR` form.

**Database Schema Version**:
The compatibility version of the Atlas data structures and exported file formats. A schema version does not identify an Atlas Release.
