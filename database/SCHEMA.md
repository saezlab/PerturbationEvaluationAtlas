# Evaluation-protocol ontology v4.0

Version 3 separated the scientific construction of an atomic evaluation score
from the pipeline used to normalize, aggregate, or combine scores for reporting.
It also makes observed and predicted representation construction explicit and
links implementation review directly to every atomic protocol.

Version 4 replaces the overloaded `perturbation_modality × generalization_target`
pair with an explicit intervention composition and the task-specific data
available from the target biological context. Dose and time geometry,
combination-component support, and split provenance remain optional structured
details rather than multiplying the public task vocabulary.

The YAML records in `data/` are canonical. Generated CSV files in `outputs/`
are public, denormalized views. `build.py` is the strict validator and generator.

## Entity model

```text
ScholarlyRecord
  ├── EvaluationContext
  ├── Evidence
  ├── AtomicProtocol
  │     ├── ObservedRepresentation
  │     ├── PredictedRepresentation
  │     ├── ComparisonFeatures
  │     ├── FeatureWeighting
  │     ├── optional CellSampleSize (required on single_cell)
  │     ├── optional DEConstruction
  │     └── CodeReview
  └── ReportingPipeline ── consumes one or more AtomicProtocols
```

There is no separate `ReportedResult` entity. A paper figure, table, or
leaderboard occurrence is evidence attached to an AtomicProtocol or
ReportingPipeline. There are no identity pipelines: when an atomic score is
reported unchanged, its evidence remains directly on the AtomicProtocol.

## Scholarly record

```yaml
paper:
  work_id: lit_...
  citekey: example2026
  display_name: Example Challenge  # optional concise public name
  record_type: paper        # paper | challenge | model_release
  role: model_paper         # model_paper | model_release | independent_benchmark
coverage: complete_reported_protocols
```

`record_type` says what the row represents. `role` says what contribution it
makes. A `model_release` is a searchable, pre-publication source record and may
have no contexts or protocols; it does not contribute matrix cells until exact
evaluation evidence is curated. A challenge remains an independent benchmark;
challenge is not a third paper role. One challenge should have one canonical
record even when its evidence comes from several specifications, webpages, or
reports. `display_name` is an optional Atlas-curated name for named entities
such as challenges; bibliographic titles and creator names remain unchanged.

A Model Release also carries the reviewed software identity and the trigger for
revisiting its curation:

```yaml
model_release:
  repository_url: https://github.com/example/model
  version: 0.1.0
  source_commit: 0123456789abcdef0123456789abcdef01234567
  license: Apache-2.0
  curation_status: awaiting_evaluation_evidence
  reviewed_at: 2026-11-20
  review_trigger: First public manuscript or official model score artifact.
  availability_note: Public execution limitations or required private inputs.
```

The bibliographic source and release metadata make the model searchable. The
ordinary `evidence` list stays empty until evidence can be linked to an Atomic
Protocol, Evaluation Context, or Reporting Pipeline.

## Evaluation context

```yaml
contexts:
  - id: k562_unseen_gene
    datasets: [replogle2022_k562_essential]
    intervention_compositions:
      - genetic: 1
    target_context_data: perturbation_responses_available
    evaluation_sampling: all_pairs       # optional
    evidence: [context_definition]
    details: ...
```

Each intervention composition is a non-empty mapping from `genetic`, `chemical`,
or `biological` to a positive integer component count. A context normally has
one composition. Several compositions are allowed only for an irreducibly
pooled reported result and require `composition_reporting: pooled`. If the
source reports intervention or support strata separately, create separate
Evaluation Contexts instead of using a pooled composition.

`target_context_data` is exactly one of:

- `no_target_context_data`: neither controls nor perturbation responses from the
  target context are available;
- `controls_only`: target-context controls are available but perturbed responses
  are not;
- `perturbation_responses_available`: at least one non-evaluated perturbed
  response from the target context is available.

The field is not subdivided by example counts or percentages. Classification
follows the task design, not whether a particular model chooses to use all
available observations.

Combinatorial targets may record constituent-singleton support:

```yaml
target_context_combination_component_support:
  available:
    genetic: 0
```

The support mapping must explicitly contain every component kind in the single
target composition. Counts are non-negative and cannot exceed the target
composition. An explicit zero records known 0/2 support; absence of the complete
field means that support is not applicable or has not been curated. The exact
combination response never counts as support.

Measured dose and time holdouts may additionally record:

```yaml
dose_generalization: interpolation
time_generalization: extrapolation
```

Both fields use `interpolation`, `extrapolation`, or `position_unspecified`.
Populate them only when another experimental coordinate of the same relevant
intervention and biological context is available. A completely unseen compound
is not dose generalization, and a generated latent trajectory is not time
generalization.

Two optional, evidence-backed free-text fields preserve scientifically useful
split details without creating public filter categories:

```yaml
split_provenance: Bemis-Murcko scaffold-disjoint compound split.
external_training_provenance: Evaluation compounds were removed from Tahoe pretraining.
```

An evaluation is admitted only when the exact evaluated response is absent from
task-specific training and adaptation data. Random cell or replicate holdouts
from an observed exact condition are outside scope. Removed or evidence-unclear
contexts live in `task_taxonomy_migration_ledger.yaml`, not canonical records.

Active curated protocols are restricted to **transcriptomic readouts**—gene
expression profiles or transcriptome-derived representations (such as gene
expression embeddings, pathway or gene-program scores, differential-expression
summaries, or transcriptome-defined cell-state compositions). Multimodal assays
(such as CITE-seq, ECCITE-seq, CAT-ATAC, or Perturb-multiome) remain in scope
whenever the evaluated outcome is transcriptomic, even if non-transcriptomic
modalities serve as model inputs. Non-transcriptomic readouts (such as mass
cytometry / CyTOF, surface-protein / ADT-only endpoints, chromatin-accessibility
/ ATAC-only endpoints, or imaging-only endpoints) are excluded.

Migration rules are normative:

- create separate Evaluation Contexts only for separately reported strata;
- retain one context when the result is irreducibly pooled;
- never manufacture stratum-specific protocol incidence from a pooled result;
- keep excluded or unresolved contexts in the migration ledger rather than
  adding an eligibility flag to canonical YAML.

`evaluation_sampling` is optional and controlled as `all_pairs`,
`non_de_downsampled`, or `other`. It records which evaluation cases were
sampled, not which genes were evaluated. Dataset identifiers resolve through
the canonical dataset catalog; source-reported aliases remain visible in the
generated long table.

An evaluation context may describe a source subset without inventing another
dataset identity:

```yaml
datasets: [xatlas_pisces_ipsc_200]
dataset_selections:
  xatlas_pisces_ipsc_200:
    subset_scope: selected
    subset_details: 200 held-out validation perturbations
```

`dataset_selections` is keyed by the source-reported identifier in `datasets`,
so one context can describe different selections from several datasets.
`subset_scope` is controlled as `complete`, `selected`, or `unknown`.
`subset_details` is a free-text description of a paper-specific selection (such
as a cell-line arm, treatment arm, donor group, dose, or held-out perturbation
panel) and is required whenever `subset_scope` is `selected`. The legacy
`dataset_subsets` mapping is accepted as migration input, but generated tables
always expose `subset_scope` and `subset_details`. If several reported aliases
of one canonical dataset occur in a context, their explicit scopes must agree;
`subset_details` are then merged deterministically.

Each `(context, dataset)` row automatically projects `intervention_compositions`
onto the dataset's curated `intervention_mechanisms` using the coarse parent
kind (`genetic`, `chemical`, `biological`). For example, a context with
`intervention_compositions: [{genetic: 1}]` evaluated on a dataset declaring
`intervention_mechanisms: [crispri, small_molecule]` resolves automatically to
`intervention_mechanisms: crispri` and
`intervention_mechanism_compositions: [{"crispri":1}]`. If a dataset declares
two or more mechanisms under the same coarse parent kind needed by the context,
validation fails unless `dataset_selections.<ds>` provides an explicit
`intervention_mechanism_compositions` override (a non-empty list of
`{mechanism: count}` mappings whose coarse parent-kind projection matches
`intervention_compositions`).

A selected collection may additionally declare `reported_identifier`. This
preserves a paper-local label for the selected constituent without falsely
registering that constituent label as an alias of the enclosing collection.
Generated rows mark this case as `contextual_label`; it is a provenance
relation, not a dataset-identity relation.

## Dataset catalog

Reconciled datasets use dataset schema version 3:

```yaml
schema_version: 3
slug: srivatsan2020_sciplex3
short_name: Srivatsan sci-Plex 3
name: Srivatsan 2020 · sci-Plex 3 compound-dose screen
status: canonical
source_year: 2020
organism_taxonomy_ids: [9606]
intervention_mechanisms: [small_molecule]
cell_system: A549, K562, and MCF7 cell lines
source_urls: [https://doi.org/10.1126/science.aax6234]
identifiers:
  - identifier: sciplex3
    relation: alias_of
    details: Source shorthand for the same experimental screen.
    evidence_urls: [https://doi.org/10.1126/science.aax6234]
```

One canonical dataset represents one experimentally distinct screen. Ordinary
processing differences and paper-specific selections (including cell-line arms,
biological conditions, time points, or held-out perturbation panels) remain on
the Evaluation Context's `dataset_selections.<ds>.subset_details` rather than
becoming datasets or separate subset registries. Collections may group several
screens without replacing their identities. Collection records set
`record_kind: collection`, list known members in `constituent_dataset_ids`, and
declare `constituent_scope: complete | partial`. `partial` is reserved for
externally integrated resources whose complete source catalog has not yet been
registered locally. When `constituent_scope` is `complete`, the collection's
`intervention_mechanisms` must match the union of its constituents'
`intervention_mechanisms`. Ordinary records default to `record_kind: dataset`.

`intervention_mechanisms` is a non-empty list drawn from the controlled
mechanism vocabulary (each experimental mechanism maps to a coarse parent kind
in `intervention_compositions`):

- `genetic`: `crispri`, `crispra`, `crispr_ko`, `rna_knockdown`,
  `orf_overexpression`, `engineered_or_coding_variant`
- `chemical`: `small_molecule`
- `biological`: `cytokine_or_ligand`, `antibody`,
  `infection_or_microbial_stimulus`
- non-screen / fallback (no coarse parent kind):
  `differentiation_or_disease_state`, `unperturbed_reference`, `unspecified`

Dataset YAMLs do not store hand-maintained `used_by_papers`, `collection_id`,
`related_datasets`, `perturbation_modalities`, or `named_subsets` fields; paper
usage and reverse relationships are derived from curated records at build time.

Canonical slugs normally include the year of the first identifiable public
release or originating preprint. Stable branded resource identifiers may
remain yearless to preserve public traceability, but their independently known
`source_year` must still be recorded. A collection spanning sources from
several years may use `source_year: null` and remain yearless. Organisms use
positive NCBI Taxonomy identifiers. `cell_system` remains curated free text in
version 3.

`alias_of` is the only identity relation in reconciled records. It means the
identifier denotes the same underlying experiment; it does not assert identical
processing. Generic aliases may declare `source_work_ids`, in which case they
resolve only for those scholarly records. Every canonical identity and alias
must cite public source evidence. Unresolved labels remain in
`provisional_datasets.yaml` until adjudicated rather than being guessed.
Generated context rows distinguish `canonical`, `alias_of`, `provisional`, and
the collection-selection provenance relation `contextual_label`; `unregistered`
is reserved for an identifier used outside the source scope of a registered
alias and should not occur in a valid curated context.

## Atomic protocol

An AtomicProtocol is one representation × metric construction. An ordinary
atomic protocol produces one scalar per evaluated perturbation–context case.
A metric calculated jointly from several perturbations must declare a
cross-perturbation group.

```yaml
protocols:
  - id: pearson_delta_top20
    contexts: [k562_unseen_gene]
    observed_representation: {...}
    predicted_representation: {...}
    comparison_features: {...}
    feature_weighting: {scheme: unweighted}
    metric_family: centroid
    metric_reported: Pearson delta
    metric_canonical: pearson
    reference_population: control
    comparison_axis: across_features_per_condition
    code_review: {...}
    evidence: [metric_definition]
    confidence: explicit
```

### Observed and predicted representations

Both sides use the same structure and are never implicitly assumed equal:

```yaml
observed_representation:
  input_state:
    population: single_cell
    space: gene_expression
    expression_scale: counts
  steps:
    - operation: normalize_counts
      method: total_count
      target:
        strategy: fixed
        value: 10000
      evidence: [preprocessing_code]
    - operation: log_transform
      base: e
      pseudocount: 1
      evidence: [preprocessing_code]
    - operation: mean_expression_across_cells
      group_by: [context, perturbation]
    - operation: subtract_reference
      reference_population: control
  output:
    population: pseudobulk
    space: gene_expression
  pipeline_completeness: complete
  evidence: [preprocessing_code]
  details: ...
```

All canonical database enumerations use uniform `lowercase_snake_case` tokens
(while dense matrix headers render compact display labels such as `PBULK`, `SC`,
`DE`, `COMP`, `VAR`, `STAT`, `GEX`, `PCA`, `HVG`, `DEG`).

Population values are:

- `single_cell` (`SC`): cell-level vectors remain represented;
- `pseudobulk` (`PBULK`): one aggregated expression vector per condition;
- `gene_var` (`VAR`): one gene-wise dispersion vector (variance or SD) per condition;
- `gene_other_stat` (`STAT`): one non-mean, non-dispersion per-gene statistic
  vector (`skewness`, `excess_kurtosis`, or `zero_count`) per condition;
- `differential_expression` (`DE`): differential-expression evidence, rankings, calls, or classes;
- `cell_composition` (`COMP`): cell-state/type composition, whose values normally sum to one within a
  condition. As a temporary schema approximation, U-Pert population-mass outputs
  are also encoded as `cell_composition`; their record details explicitly state that these
  values are unconstrained abundance rather than true composition.

Spaces are `gene_expression` (`GEX`), `pca` (`PCA`), `nonlinear_latent` (`NLE`),
`foundation_model` (`FM`), `biological_program` (`BIO`), `other`, and
`not_applicable`.

The input `expression_scale` is `counts`, `linear_normalized_expression`,
`log_expression`, `standardized_expression`, `not_applicable`, `other`, or
`unknown`. It records only the pipeline's starting measurement or
transformation scale (`not_applicable` is used for non-expression objects such
as binary/categorical DE calls, DE probabilities, gene-ranking scores, or
cell-state compositions; `other` is reserved for documented non-standard
quantitative expression scales such as dense ranks or multiplicative
fold-change ratios). The output scale is derived from ordered steps rather than
duplicated.

An optional `input_state.reference_population` (`none`, `control`,
`training_perturbations`, `additive_single_perturbations`, `other`, or `unknown`;
omitted defaults to `none`) records whether the starting input already arrives
referenced to a baseline (for example, precomputed control-relative deltas,
log-fold changes, ATE/ITE vectors, or moderated differential z-scores). Keeping
`reference_population` orthogonal to `expression_scale` preserves the
underlying scale (such as `log_expression` or `standardized_expression`) while
explicitly capturing observed-versus-predicted pipeline asymmetries (for
example, observed counts that run `subtract_reference: control` compared
against predicted control-relative deltas with `steps: []`). A pipeline whose
`input_state.reference_population` is already `control`,
`training_perturbations`, or `additive_single_perturbations` must not repeat a
redundant `subtract_reference` step for that same reference, though a
subsequent `subtract_reference` against a distinct second reference (such as
`training_perturbations` on top of control-referenced `log2FC` inputs) is
valid. Derived protocol `centering` combines
`observed_representation.input_state.reference_population` (when non-`none`)
with any `subtract_reference` steps on `observed_representation`. `subtract_reference`
steps carry only `operation`, `reference_population` (non-`none`), and optional
`details` and `evidence`; protocol-level matching, pairing, and subsampling
semantics live under `reference_construction`.

Controlled representation operations are:

- `sum_counts_across_cells`
- `mean_expression_across_cells`
- `normalize_counts`
- `log_transform`
- `z_score_features`
- `subtract_reference`
- `embed`
- `compute_differential_expression`
- `compute_gene_variance`
- `compute_gene_other_stat` (`statistic: skewness | excess_kurtosis | zero_count`)
- `compute_cell_state_composition`
- `other`

The order is scientifically meaningful. For example, summing raw counts and
then normalizing is not interchangeable with normalizing each cell and then
averaging.

Count normalization uses:

```yaml
operation: normalize_counts
method: total_count  # total_count | transcripts_per_million |
                     # deseq2_median_of_ratios | other
target:
  strategy: median_input_total  # fixed | median_input_total |
                                # not_applicable | unknown | other
  value: null                   # numeric only for fixed; null otherwise
```

Use `target.strategy: unknown` (`value: null`) when the source reports count
normalization without establishing a target total, and reserve `other`
(`value: null`) for a documented non-standard or context-varying target scheme.

`transcripts_per_million` remains distinct from total-count scaling because it
also adjusts for feature length. `log1p` and `log2p1` are represented by one
parameterized operation:

```yaml
operation: log_transform
base: e          # e | 2 | 10 | other
pseudocount: 1
```

Embedding and biological-scoring projections use:

```yaml
operation: embed
target_space: pca            # pca | nonlinear_latent | foundation_model |
                             # biological_program | other
method: pca                  # pca | foundation_model | nonlinear_latent |
                             # aucell | gsea | ora | scanpy_score_genes |
                             # ulm | waggr | other | unknown
resource: PROGENy            # optional prior-knowledge network or gene-set resource
dimensions: 50               # optional positive integer when fixed and known
fit_scope: training_split    # training_split | controls_only | observed_data |
                             # pooled_observed_and_predicted | pretrained |
                             # not_applicable | other | unknown
details: ...                 # required when method or fit_scope is other/unknown
evidence: [pca_code]         # optional evidence IDs
```

`embed.method` disambiguates the scoring or projection algorithm from any
prior-knowledge gene-set or network collection (`resource`, such as `PROGENy`,
`MSigDB Hallmark`, `KEGG 2021 Human`, `Reactome`, or `Gene Ontology`), keeping
controlled tokens only for enrichment algorithms observed in the curated
literature (use `other` with `details` for custom or unattested scoring rules).
`dimensions` is populated only when the output dimensionality is a fixed, known
positive integer; adaptive rank caps (such as `min(100, n_cells - 1, n_genes)`)
or additional post-projections (such as covariance-shrunk sphering or graph
clustering) remain in `details`. `fit_scope` records where any data-fitted
embedding was estimated to make geometry leakage explicit (`training_split`,
`controls_only`, `observed_data`, `pooled_observed_and_predicted`, `pretrained`,
`not_applicable` for fixed/parameter-free enrichment maps, `other`, or
`unknown`).

`pipeline_completeness` is `complete`, `partial`, or `unknown`. A mechanically
migrated paper-level normalization statement is `partial` until protocol-level
paper/code review verifies it.

### Comparison features

Feature selection applies to the comparison, not solely to the observed or
predicted representation:

```yaml
comparison_features:
  feature_set: deg        # all | hvg | heg | deg | curated | other
  feature_ranking_basis: effect  # significance | effect | expression | other
  k: 20                   # exact integer or source-reported dynamic rule
  details: ranked by absolute observed log-fold change
  target_gene_policy:
    policy: exclude_own_target
    exclusion_stage: before_feature_selection   # before_feature_selection | after_feature_selection | not_applicable | unknown
    backfill: 'yes'                             # 'yes' | 'no' | not_applicable | unknown
    confidence: code_backed
    evidence:
    - target_filter_code
    details: remove the query target from the full ranking before top-20 truncation so 20 non-target genes remain
```

`feature_k_bin` is derived only for the readable wide table and is never source
ontology. `feature_set: all` never receives a top-K bin.

Every comparison-feature block must declare a nested `target_gene_policy`
sub-object. Controlled values for `target_gene_policy.policy` are:

- `ordinary`: the target has no target-specific operation and competes like any
  other feature;
- `exclude_own_target`: remove or give zero effective weight to the current
  perturbation target or targets;
- `exclude_all_panel_targets`: remove the complete perturbation-target panel
  from every comparison;
- `force_include_target`: union the applicable target into an otherwise
  selected panel such as HVGs or DEGs;
- `not_applicable`: the protocol has no gene-target context; and
- `unspecified`: reviewed evidence does not resolve final-panel target handling.

Within `target_gene_policy`, `policy`, `confidence`, `evidence`, and `details`
are required (flat legacy `target_policy_*` keys on `comparison_features` are
rejected). A substantive policy (`ordinary`, an exclusion policy, or
`force_include_target`) requires non-empty `evidence`. `unspecified` also
requires a non-empty `unresolved_reason`; no other policy permits an
`unresolved_reason` key (omit it completely for resolved policies).

Exclusion policies (`exclude_own_target` and `exclude_all_panel_targets`)
additionally require two controlled string fields—strictly forbidden on all
other policies:

- `exclusion_stage`:
  - `before_feature_selection`: target(s) are removed from the candidate pool or
    ranking before selecting the final subset (for example, before top-K DEG or
    HVG truncation);
  - `after_feature_selection`: the feature panel is selected first (for example,
    top-K HVGs/DEGs or thresholded significant DEGs) and target(s) are
    removed or masked afterward;
  - `not_applicable`: there is no subset selection or truncation step (for
    example, `feature_set: All` with no `k`, or removing targets from a full
    assayed gene matrix); and
  - `unknown`: reviewed evidence establishes target exclusion, but does not
    establish whether removal occurs before or after feature selection.
- `backfill`:
  - `'yes'`: panel size `k` is preserved by backfilling or replacing excluded
    target(s) with the next-ranked feature(s);
  - `'no'`: panel size shrinks by the number of excluded targets present in the
    selected panel (for example, 19 instead of 20 DEGs or 1,999 instead of
    2,000 HVGs) without replacement;
  - `not_applicable`: no fixed-size `k` panel exists (for example,
    `feature_set: All`, threshold-only significant DEGs, or expression-threshold
    panels with dynamic count); and
  - `unknown`: reviewed evidence does not resolve whether excluded targets are
    backfilled.

When `feature_set: All` and `k` is unset, `exclusion_stage` and `backfill` must
be `not_applicable` (there is no subset selection or fixed-`k` truncation).
Details state the scope and selection order, including whether removal happens
before or after top-K truncation and whether a replacement fills the panel.
Model-input vocabularies do not establish evaluation-feature policy unless the
source shows that the same feature matrix is scored.

Target policy is part of semantic protocol identity. Otherwise identical
protocols with different policies occupy different matrix families; wide-matrix
identity remains keyed on `target_gene_policy.policy`.

When an inner feature selection is evaluated inside a distinct outer feature
universe, the universe is encoded separately rather than left only in prose:

```yaml
comparison_features:
  feature_set: deg
  feature_ranking_basis: effect
  k: 20
  feature_universe_set: hvg
  feature_universe_k: 200
  feature_universe_ranking: control_variance
```

The three `feature_universe_*` fields are all-or-none. The universe set uses the
same controlled feature-set vocabulary; its size is a positive integer and may
not be smaller than an integer inner `k`. Controlled universe rankings are
`control_variance`, `expression_variance`, `other`, and `unknown`.

### Feature weighting

```yaml
feature_weighting:
  scheme: weighted            # unweighted | weighted
  weight_source: de_statistic # de_statistic | effect_magnitude |
                              # variance_ratio | other
  reference_population: control
  data: observed
  transform: absolute → minmax → square
```

Unweighted protocols set `feature_weighting: {scheme: unweighted}` and cannot
set weight metadata keys; `scheme: weighted` requires `weight_source`,
`reference_population`, `data`, and `transform`. Weighted metrics retain their
base canonical metric and display family; weighting is an orthogonal construction.

### Cell sample-size control

Single-cell distributional scores (such as biased MMD, Wasserstein/Sinkhorn,
and energy distance) can exhibit substantial finite-sample bias when observed
and predicted cell counts differ or are subsampled. Every `single_cell`
AtomicProtocol must declare a top-level `cell_sample_size` sub-object; the block
is optional on `pseudobulk`, `gene_var`, `gene_other_stat`,
`differential_expression`, and `cell_composition` protocols.

```yaml
cell_sample_size:
  policy: independent_cap     # matched_equal | independent_cap | fixed_predicted |
                              # no_subsampling | other | not_applicable | unspecified
  n_cells: 2000               # optional positive integer (see rules below)
  confidence: code_backed     # explicit | code_backed | inferred | uncertain
  evidence: [code_eval]       # non-empty for substantive policies
  details: Independently subsamples observed and predicted cells to at most 2,000 per group.
```

Controlled values for `cell_sample_size.policy` are:

- `matched_equal`: observed and predicted cell counts are equalized
  (`n_pred = n_obs`, `min(n_obs, n_pred)`, `min(n_obs, n_pred, cap)`, adaptive
  equal-size grids, or fixed equal `N` on both sides), guaranteeing
  `n_obs == n_pred`; `n_cells` is optional (set to the fixed target or cap
  when a single integer applies);
- `independent_cap`: each population is independently capped at most `n_cells`
  (`min(n_obs, C)` and `min(n_pred, C)`), which does **not** guarantee
  `n_obs == n_pred` when either side falls below `C`; `n_cells` is required;
- `fixed_predicted`: all natural observed cells are compared against a fixed
  `n_cells` generated/predicted cells; `n_cells` is required;
- `no_subsampling`: reviewed sources verify that the evaluator runs on all
  supplied observed and predicted cells without subsampling or cell-count
  matching; `n_cells` is forbidden;
- `other`: a documented non-standard cell-count or sampling construction (such
  as equalized mini-batching or mass-weighted Monte Carlo resampling) explained
  in `details`; `n_cells` is optional;
- `not_applicable`: the protocol is not an unpaired two-sample cell-cloud
  comparison (for example, paired 1-to-1 cell-level reconstruction, predictive
  log-likelihood/NLL, or trained-classifier scoring); `n_cells` is forbidden;
- `unspecified`: reviewed sources do not resolve how cell counts or subsampling
  are handled; `n_cells` is forbidden and a non-empty `unresolved_reason` is
  required (no other policy permits `unresolved_reason`).

Within `cell_sample_size`, `policy`, `confidence`, `evidence`, and `details`
are required. Substantive policies (`matched_equal`, `independent_cap`,
`fixed_predicted`, `no_subsampling`, and `other`) require non-empty `evidence`,
and `confidence: code_backed` requires at least one pinned code evidence item.
Generated CSV and JSON exports also expose a derived
`cell_sample_size_equal_guaranteed` column (`true` for `matched_equal`; `false`
for `independent_cap`, `fixed_predicted`, and `no_subsampling`; empty
otherwise).

`cell_sample_size` stays outside `matrix_column` wide-protocol identity, and
averaging across multiple random cell draws remains strictly in
`reporting_pipelines` (`operation: aggregation`, `unit: resample`) rather than
duplicating repeat counts inside `cell_sample_size`.

### Metric family and registries

`metric_family` describes the scientific object compared:

- `centroid`
- `marginal_distribution`
- `joint_distribution`
- `differential_expression`
- `composition`

U-Pert's population-mass comparisons temporarily use `composition`. This is a
documented schema approximation, not a claim that unconstrained abundance is
mathematically compositional.

`metric_reported` preserves author terminology as free-text provenance.
`metric_canonical` is a controlled `lowercase_snake_case` mathematical metric
key defined in `metric_registry.yaml` (version `4.0`), where every entry carries
a clear human-readable `label`, a concise mathematical `definition` (placeholder
definitions are rejected by `build.py`), `default_orientation`, and
`scope_kind` (`within_or_general` vs. `cross_perturbation`).

Every non-discrimination canonical metric maps deterministically to one scalar
`lowercase-kebab-case` `wide_display_family` in `metric_registry.yaml`,
coarsening rank-equivalent parameterizations (such as `mse`, `rmse`, and
`l2_distance` → `mse`) and closely related estimators (such as
`average_precision` and `pr_auc_trapezoidal` → `auprc`) into Atlas matrix
columns. The four `perturbation_discrimination` canonical metrics declare
`wide_display_derivation: perturbation_discrimination` and derive their
`wide_display_family` deterministically from query direction
(`predicted_query_rank`, `observed_query_rank`, or `unspecified_query_rank`),
`perturbation_discrimination.distance_metric`, and (for `topk_retrieval_accuracy`)
`perturbation_discrimination.top_k`. Baseline-normalized ratios (such as
no-change or additive-baseline MSE/RMSE ratios) and cross-condition score
averaging remain strictly in `ReportingPipeline`.

In `matrix_column`, `single_cell` protocols append `marginal` or `joint`,
`differential_expression` protocols append `de-score`, `de-ranking`, `deg-set`,
or `deg-direction`, and `gene_other_stat` protocols append their `statistic`
(`skewness`, `excess_kurtosis`, or `zero_count`) so distinct evaluated objects
never collide.

### Public prose style

Public `details`, `interpretation`, and dataset `notes` must explain the
evaluation directly rather than narrating an internal curation phase. Start
with what is computed, state the comparison unit and direction when relevant,
and describe uncertainty plainly. Avoid internal labels such as “pilot,” raw
controlled identifiers, and phrases such as “operational reference” when a
specific implementation or unavailable revision can be named directly.

### Reference population and construction

`reference_population` is categorical:

- `none`
- `control`
- `training_perturbations`
- `additive_single_perturbations`
- `other`

`additive_single_perturbations` denotes the additive baseline constructed from
constituent single-perturbation responses (e.g., $\Delta_A + \Delta_B$ or
$x_A + x_B - c$) used to isolate non-additive synergy or genetic interaction in
combinatorial screens.

Every `AtomicProtocol` with `reference_population != "none"` **must** declare a
nested top-level `reference_construction` block (forbidden when
`reference_population == "none"`; legacy top-level `reference_details` is
rejected in canonical YAML):

```yaml
reference_population: control
reference_construction:
  matching_policy: matched            # matched | no_matching | unspecified
  matching_factors: [plate, cell_line]  # required non-empty unique list iff matching_policy == matched
  pairing: split_observed             # shared_observed | split_observed | separate_predicted | observed_only | unspecified
  sampling: fixed_count               # optional: fixed_count | sampled_unspecified (omit when unsubsampled)
  sample_size: 500                    # required positive int iff sampling == fixed_count
  confidence: code_backed
  evidence: [direct_metric_definitions, pearson_delta_code]
  details: Disjoint random halves of plate- and cell-line-matched DMSO controls.
```

Controlled vocabularies inside `reference_construction`:

- `matching_policy`:
  - `matched`: reference is stratified/matched to the evaluated condition along
    explicit `matching_factors` (`batch`, `plate`, `replicate`, `cell_line`,
    `cell_type`, `donor`, `timepoint`, `cell_level`, `other`);
  - `no_matching`: reference is explicitly unstratified across available
    experimental strata or drawn from a global screen-wide control pool;
  - `unspecified`: reviewed evidence does not establish whether or along which
    concrete factors the reference was matched.
- `pairing` (observed vs. predicted reference coupling):
  - `shared_observed`: both observed and predicted sides subtract or contrast
    the exact same observed reference estimate;
  - `split_observed`: observed and predicted (or calibration vs. evaluation)
    sides use independent disjoint splits/halves of observed reference cells;
  - `separate_predicted`: the observed side uses observed controls while the
    predicted side uses its own model-predicted, generated, decoded, or
    synthetic reference;
  - `observed_only`: the reference enters only on the observed side at scoring
    time (e.g., models outputting pre-centered deltas directly, precomputed
    control-referenced targets, observed-only DE truth labels, or a
    metric-denominator reference);
  - `unspecified`: reviewed evidence does not resolve how observed and
    predicted references are paired.
- `sampling` *(optional; omit when no reference subsampling is applied or
  reported)*: `fixed_count` (requires positive integer `sample_size`) or
  `sampled_unspecified`.

Within `reference_construction`, `matching_policy`, `pairing`, `confidence`,
`evidence`, and `details` are required. `evidence` must be a non-empty unique
list of valid evidence IDs (`confidence: code_backed` requires at least one
pinned code evidence record). `unresolved_reason` is required whenever
`matching_policy == "unspecified"` or `pairing == "unspecified"`, and forbidden
when both are resolved. Reversed delta signs (e.g., `control - perturbed`),
control reagent labels (DMSO, PBS, non-targeting), precomputed-input provenance,
and `training_perturbations` / `additive_single_perturbations` algebraic rules
belong in `reference_construction.details`.

`reference_construction` qualifiers stay out of wide `matrix_column` identity
(which keys its reference segment directly from `reference_population` so
distinct reference populations never collide in the matrix) and are exported as
flat `reference_*` columns in `protocols.csv` for filtering and audit.

### Structured DE construction

DE semantics no longer use `de_calling: threshold/top_k`. They are explicit:

```yaml
de_definition:
  method: wilcoxon_mann_whitney
  reference_population: control
  covariates: []
  multiple_testing: benjamini_hochberg
  evidence_basis: adjusted_p_value
  evaluated_object: binary_calls
  target_class: up                 # optional on protocol-level signed_classes: up | down | unchanged
  thresholds:
    - quantity: adjusted_p_value
      operator: lt
      value: 0.05
  threshold_combination: all
  ranking_basis: effect_size
  ranking_direction: descending
  top_k: 20
  top_k_rule: fixed
  tie_handling: ordinal            # optional: best_rank | worst_rank | average_rank | ordinal | random | other | unspecified
  applies_to: both
  details: ...
```

The current controlled methods are `wilcoxon_mann_whitney` (consolidating the
mathematically equivalent Wilcoxon rank-sum and Mann–Whitney U tests),
`t_test` (Welch's, Student's, or Scanpy default `t-test`),
`t_test_overestim_var` (Scanpy's variance-overestimating `t-test_overestim_var`),
`deseq2`, `edger`, `limma`, `effect_size_only` (deterministic control-relative
mean difference / ATE, log-fold change, cell-level delta, or non-additive
residual with no statistical hypothesis test), `unknown`, and `other` (reserved
for asymmetric, precomputed/upstream, bootstrap/CI, or non-gene-level
constructions such as pathway enrichment scores). Multiple-testing correction
is `benjamini_hochberg`, `bonferroni`, `none` (a statistical test was run
without adjustment), `not_applicable` (no hypothesis test was run), `unknown`,
or `other`. When `method` is `effect_size_only`, `multiple_testing` must be
`not_applicable`, `evidence_basis` must be `effect_size`, and statistical
significance/test-statistic quantities are disallowed in `ranking_basis` and
`thresholds`. Named statistical test methods cannot use `multiple_testing:
not_applicable`. Evidence bases cover effect size, test statistic, p-value,
adjusted p-value, signed score, class label, `mixed`, `unknown`, and `other`.
Use `mixed` only for a deliberate combination of at least two established
evidence types. Use `unknown` when the source does not establish the evidence
basis. Reserve `other` for a known evidence signal that the controlled
vocabulary does not yet model. Evaluated objects are continuous evidence,
ranked genes, binary calls, signed classes, and top-K sets. On protocol-level
`de_definition` (forbidden on `comparison_features.de_definition`),
`evaluated_object: signed_classes` may set `target_class` (`up`, `down`, or
`unchanged`); `target_class` is required when `metric_canonical` is `f1`,
`precision`, or `recall` on `signed_classes`, and forbidden on joint multi-class
metrics (`macro_f1`, `accuracy`, `balanced_accuracy`, `direction_accuracy`,
`opposite_direction_fraction`, `direction_fidelity_yield`, etc.). For `DE`
protocols, `matrix_column` includes the coarse DE object slot (`de-score`,
`de-ranking`, `deg-set`, or `deg-direction`) immediately after `DE` so unsigned
DEG-set and signed direction protocols never collide. Optional
`tie_handling` (from the shared `tie_handling` vocabulary: `best_rank`,
`worst_rank`, `average_rank`, `ordinal`, `random`, `other`, `unspecified`) may
be recorded when `top_k` is set or `evaluated_object` is `ranked_genes` /
`top_k_set`. `applies_to` is
`observed`, `predicted`, or `both`, enabling asymmetric DE evaluation.

### Comparison axis

Every `AtomicProtocol` must specify `comparison_axis` — the axis (or axes) over
which the atomic metric directly computes its score before any post-metric
`ReportingPipeline` aggregation:

**Per-condition axes** (each atomic score is evaluated inside one perturbation
condition, or on one cell conditioned on its perturbation):

- `across_features_per_condition`: compares predicted vs. observed features
  (genes, pathways, PCs, cell types) within one condition (`PBULK`, `DE`,
  `VAR`, `COMP`).
- `across_cells_and_features_per_condition`: compares predicted vs. observed
  cell populations (`cells × features`) within one condition (unpaired `SC`
  joint or marginal distributional comparisons, or flattened `cells × features`
  within a single held-out perturbation).
- `across_features_per_cell`: compares paired predicted vs. observed feature
  profiles for individual cells (for example, paired cell-level MSE/Pearson or
  per-cell IWELBO conditioned on the cell's perturbation).
- `unresolved`: reviewed sources do not resolve whether the metric is computed
  per condition or pooled across conditions.

**Cross-condition axes** (the atomic metric directly spans multiple conditions):

- `across_conditions`: compares perturbation-level summaries or rankings across
  multiple conditions (used by `perturbation_discrimination`,
  `relational_structure`, scalar `effect_size`, and scalar `hit_retrieval`).
- `across_conditions_per_feature`: for each fixed feature (gene, pathway, or
  gene set), compares predicted vs. observed values or rankings across
  conditions (for example, gene-wise Pearson across perturbations, per-gene
  macro-AUROC across perturbations, or per-gene-set `hit_retrieval`).
- `across_conditions_and_features`: flattens or jointly scores a 2D
  `conditions × features` (or multi-condition `cells × features`) matrix into a
  single pooled score (for example, pooled RMSE/R²/Pearson/macro-F1 across all
  test perturbation–gene pairs).
- `other`: non-standard cross-condition constructions that do not fit the three
  structured cross-condition axes above (for example, pooling cells from
  multiple perturbations into one distribution before computing MMD/W2/centroid
  correlation, or correlating scores across cell lines/types). Requires
  non-empty `details` explaining the exact axis.

Wide-matrix identity (`matrix_column`) appends `axis-<comparison_axis>`
whenever `comparison_axis` differs from the natural default (`across_cells_and_features_per_condition`
for unpaired `SC`, `across_features_per_condition` for non-`SC`, and
`across_conditions` when `cross_perturbation_group` is set).

### Cross-perturbation evaluation

Specialized multi-condition evaluation task groups are:

- `perturbation_discrimination`
- `relational_structure`
- `effect_size`
- `hit_retrieval`

Controlled long constructions include observed/predicted query rank,
neighborhood agreement, reference-cluster assignment agreement, independent
partition agreement, similarity-matrix agreement, cross-perturbation effect-size
agreement, and perturbation hit retrieval. Every protocol with a
`cross_perturbation_group` must set `cross_perturbation_method`, and must use
`comparison_axis: across_conditions` (except `hit_retrieval`, which allows
`across_conditions` or `across_conditions_per_feature`). Pooled-matrix and
per-feature cross-condition metrics are now modeled directly through
`comparison_axis` (`across_conditions_and_features`,
`across_conditions_per_feature`, or `other`) without a `cross_perturbation_group`
(replacing the retired `pooled_response` group). Kernfeld and STATE both receive
the readable family “cluster agreement” but remain distinct long constructions.

#### Perturbation discrimination sub-block

Every `AtomicProtocol` with `cross_perturbation_group: perturbation_discrimination`
uses one of four canonical metric keys (`perturbation_discrimination_score`,
`topk_retrieval_accuracy`, `retrieval_median_rank`, or
`retrieval_reciprocal_rank`) and **must** provide a top-level
`perturbation_discrimination` mapping (forbidden on all other protocols):

```yaml
perturbation_discrimination:
  distance_metric: l1_distance     # canonical metric_registry.yaml key (l1_distance | mae | l2_distance | squared_euclidean_distance | mse | rmse | cosine_distance | cosine_similarity | pearson | energy_distance | topk_overlap) | unspecified
  top_k: 5                         # required positive int iff metric_canonical == 'topk_retrieval_accuracy' (forbidden otherwise)
  candidate_pool: held_out_only    # held_out_only | held_out_plus_training | held_out_plus_controls | cross_context_pooled | subsampled | other | unspecified
  tie_handling: ordinal            # shared tie_handling: best_rank | worst_rank | average_rank | ordinal | random | other | unspecified
  rank_denominator: n              # n | n_minus_1 | not_applicable | unspecified
  details: ...                     # optional; required if candidate_pool or tie_handling is 'other'
```

Every resolved `distance_metric` token (everything other than `unspecified`) reuses
an authoritative canonical ID from `metric_registry.yaml`. `top_k` is required
on `topk_retrieval_accuracy` and forbidden on the other three discrimination
metrics; `rank_denominator: not_applicable` is required for
`topk_retrieval_accuracy`, `retrieval_median_rank`, and
`retrieval_reciprocal_rank`, and forbidden for
`perturbation_discrimination_score`. `wide_display_family` is derived
deterministically from `cross_perturbation_method`, `metric_canonical`,
`distance_metric`, and `top_k`. Target-gene masking remains orthogonal on
`comparison_features.target_gene_policy`. The `perturbation_discrimination`
fields are exported to `protocols.csv` as `discrimination_*` columns (including
`discrimination_top_k`) for
filtering and analysis, while `matrix_column` remains coarse-grained via
`wide_display_family` (grouping e.g. `l1_distance`/`mae`,
`l2_distance`/`squared_euclidean_distance`/`mse`/`rmse`, and
`cosine_distance`/`cosine_similarity` for visualization without splitting matrix
columns by candidate pool, tie handling, or rank denominator).

### Code review

Every AtomicProtocol has exactly one review outcome:

```yaml
code_review:
  outcome: code_evidence_linked  # or no_verifiable_code
  evidence: [metric_implementation_code]
  details: ...
  discrepancy:                   # optional; allowed only when outcome is code_evidence_linked
    kinds: [aggregation_axis_mismatch]
    ranking_impact: changes_rankings  # changes_rankings | rank_preserving | unknown
    evidence: [paper_metric_definition, metric_implementation_code]
    summary: >
      Paper states per-gene macro-AUROC, but pinned code pools all held-out
      perturbation-gene tuples into one micro/pooled AUROC, which can change
      model rankings.
```

When evaluation code is public, it must be inspected and linked using immutable
GitHub/Hugging Face permalinks. `no_verifiable_code` requires details explaining
whether no repository exists, evaluation code is absent, or the executed
revision cannot be recovered. There is no `pending` state in a frozen release.

### Paper–code discrepancies

The canonical protocol records the evaluation practice the authors intended to
use. Released code supplies exact implementation detail when it agrees with the
paper or resolves otherwise underspecified prose. If the paper/specification
clearly defines an intended metric, preprocessing step, feature set, reference
population, DE procedure, target-gene rule, or aggregation axis, **and**
inspected pinned code demonstrably contradicts that claim or contains a bug, the
intended construction remains canonical and the executed divergence is recorded
structurally under `code_review.discrepancy`:

- `metric_reported` preserves the authors' terminology;
- canonical representation/metric fields encode the intended construction and
  `matrix_column` wide-protocol identity is not altered;
- `code_review.discrepancy` is allowed **only** when
  `code_review.outcome == "code_evidence_linked"` and requires:
  - `kinds`: a non-empty list of unique controlled categories from:
    - `formula_bug`: mathematical formula, sign, denominator, argument order, or
      estimator bug vs. the stated equation/definition;
    - `feature_selection_mismatch`: different gene set, top-K rule, or DE filter
      than stated;
    - `preprocessing_mismatch`: different normalization, log base, scale,
      embedding dimensionality, or step order than stated;
    - `aggregation_axis_mismatch`: different contraction axis (e.g., pooled
      global vs. per-perturbation or per-cell vs. pseudobulk);
    - `target_policy_mismatch`: target gene excluded or included contrary to
      prose;
    - `reference_mismatch`: control/reference population or pairing differs from
      prose;
    - `de_method_mismatch`: different DE test, threshold, or multiple-testing
      rule than stated;
    - `other`: a genuine discrepancy that does not fit any controlled category
      above;
  - `ranking_impact`: one of `changes_rankings` (can alter relative model
    ordering), `rank_preserving` (strictly monotone or algebraically equivalent
    difference that preserves ordering), or `unknown` (cannot establish without
    empirical re-execution);
  - `evidence`: non-empty list of valid evidence IDs on the record, including at
    least one pinned `code` evidence record (and ideally both the contradicting
    paper/specification excerpt and the pinned code excerpt);
  - `summary`: a concise, plain-language statement of (a) what the paper or
    specification states, (b) what the pinned code actually executes, and (c)
    why model rankings can or cannot change.

Do **not** attach `code_review.discrepancy` for ordinary underspecification
resolved by code (e.g., prose saying “normalized expression” where code supplies
`normalize_total(1e4) + log1p`), unused helper functions, or speculation lacking
both a stated claim and pinned code evidence.

If author intent is ambiguous rather than merely implemented incorrectly, do not
guess: retain `partial`, `unknown`, `unresolved`, or
`not_publicly_documented` and exclude the record from analyses requiring that
missing detail.

## Reporting pipeline

A ReportingPipeline consumes AtomicProtocols and applies at least one ordered
operation. It cannot consume another ReportingPipeline.

```yaml
reporting_pipelines:
  - id: overall_rank
    label: Final model rank
    inputs: [pearson, mse, pds]
    status: encoded
    steps:
      - operation: aggregation
        unit: metric
        function: mean_rank
        tie_handling: average_rank     # required on mean_rank / median_rank (shared tie_handling vocabulary)
        evidence: [leaderboard_code]
        confidence: code_backed
      - operation: aggregation
        unit: dataset
        function: mean
        evidence: [leaderboard_code]
        confidence: code_backed
    evidence: [leaderboard_code]
    confidence: code_backed
```

Statuses are `encoded`, `unresolved`, and `not_publicly_documented`.
Aggregation units include `gene`, `perturbation`, `context`, `dataset`,
`metric`, `fold`, `seed`, `resample`, `replicate`, and `other`.
`replicate` is reserved for independently measured technical or biological
experiments, not model seeds or computational resamples. Unweighted aggregation
functions (`mean`, `median`, `sum`, `mean_rank`, `median_rank`) forbid
`weight_source`; `weighted_mean` requires `weight_source` in
`{"cell_count", "observed_perturbation_strength", "reliability", "prespecified", "other", "unknown"}`
(`composite` and `other` allow `weight_source` optionally when unequal weights
apply). Rank-based aggregation steps (`function: mean_rank` or `median_rank`)
must set `tie_handling` from the shared `tie_handling` vocabulary (`best_rank`,
`worst_rank`, `average_rank`, `ordinal`, `random`, `other`, `unspecified`);
non-rank aggregation functions cannot set `tie_handling`.

Baseline normalization retains controlled reference scope, negative reference
(`no_change`, `training_perturbation_mean`, `additive_single_perturbations`,
`random`, or `other`), positive reference, formula, score orientation, clipping,
and invalid-case handling. Operation order distinguishes
normalize-then-aggregate from aggregate-then-normalize.

## Evidence

Evidence records contain searchable excerpts, interpretations, and immutable
locators where possible. Code evidence requires repository URL, 40-character
commit, file path, and immutable permalink. Document evidence requires a
canonical SHA-256 and line range, or an explicit reason why only an external
source is available.

Generated `evidence.csv` exposes reverse links to `protocol_ids`, `context_ids`,
and `reporting_pipeline_ids`. Presentation layers must preserve these links
rather than merging all paper evidence into one undifferentiated panel.

## Generated outputs

- `protocols.csv`: public AtomicProtocol long table
- `protocol_contexts.csv`: explicit dataset–task expansion
- `reporting_pipelines.csv`: normalization/aggregation recipes
- `evidence.csv`: evidence and reverse claim links
- `paper_protocol_matrix.csv`: readable paper × protocol-family matrix
- `protocol_review_audit.csv`: lossless v2.2-to-v3.0 migration review
- `protocol_semantic_review.csv`: v3 semantic and code-review disposition for
  every AtomicProtocol
- `audit_outputs/paper_code_discrepancies.csv` and
  `PAPER_CODE_DISCREPANCY_AUDIT.md`: structured inventory of verified
  paper–code discrepancies

Run:

```bash
python database/build.py
python database/audit_v3_semantics.py
python database/audit_paper_code_discrepancies.py
```

The one-time v2-to-v3 migration parity audit was completed in the private
curation workbench before this database moved here. The Atlas retains its
validation helpers and adjudicated v3 records, while the runnable public audit
checks the current canonical semantics directly.

The builder rejects unregistered metric/equivalence pairs, invalid categorical
values, dangling evidence, orphan evidence, pipeline chaining, unverified code
outcomes without details, and incomplete reporting-tier rules.
