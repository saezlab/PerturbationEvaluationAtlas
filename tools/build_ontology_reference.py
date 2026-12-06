#!/usr/bin/env python3
"""Generate public/data/ontology_reference.json from canonical Atlas v4 sources."""

from __future__ import annotations

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from database import build as db_build  # noqa: E402


DATABASE = ROOT / "database"
CONTENT = ROOT / "content"


def _parse_json_cell(value: str) -> Any:
    text = (value or "").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def _humanize_token(token: str) -> str:
    return token.replace("_", " ").replace("-", " ").strip().capitalize()


def _de_object_band(de_definition_raw: str, metric_family: str, population: str) -> str:
    if metric_family != "differential_expression" and population != "differential_expression":
        return "N/A"
    parsed = _parse_json_cell(de_definition_raw)
    if not isinstance(parsed, dict):
        return "N/A"
    mapping = {
        "continuous_score": "DE score",
        "continuous_evidence": "DE score",
        "ranked_genes": "DE ranking",
        "top_k_set": "DEG set",
        "binary_calls": "DEG set",
        "signed_classes": "DEG direction",
    }
    return mapping.get(str(parsed.get("evaluated_object") or ""), "Pending evidence review")


def _wide_bands_for_protocol(row: dict[str, str]) -> dict[str, str]:
    feature_set = row.get("feature_set", "")
    target_policy = row.get("target_gene_policy", "")
    if not target_policy or target_policy == "unspecified":
        target_policy = "ordinary"
    space = row.get("space", "")
    if space == "foundation_model":
        space = "nonlinear_latent"
    weighting = row.get("weighting", "")
    weighting_band = "weighted" if weighting == "weighted" else "unweighted"
    ref_pop = (row.get("reference_population") or "none").replace("_", " ").title()
    cross_group = (row.get("cross_perturbation_group") or "").strip()
    axis = (row.get("comparison_axis") or "").strip()
    if cross_group:
        cross_band = cross_group.replace("_", " ").title()
    elif axis in db_build.V3_CROSS_CONDITION_AXES:
        cross_band = axis.replace("_", " ").title()
    else:
        cross_band = "Per condition"
    metric_family_labels = {
        "centroid": "Expression centroid",
        "marginal_distribution": "Marginal distribution",
        "joint_distribution": "Joint distribution",
        "differential_expression": "Differential expression",
        "composition": "Cell composition",
    }
    return {
        "population": row.get("population", ""),
        "metricFamily": metric_family_labels.get(row.get("metric_family", ""), "Other"),
        "metric": row.get("wide_display_family") or row.get("metric_canonical", ""),
        "space": space,
        "referencePopulation": ref_pop,
        "featureSet": feature_set,
        "size": "N/A" if feature_set == "all" else (row.get("feature_k_bin") or "N/A"),
        "targetPolicy": target_policy,
        "weighting": weighting_band,
        "deObject": _de_object_band(
            row.get("de_definition", ""),
            row.get("metric_family", ""),
            row.get("population", ""),
        ),
        "crossPerturbation": cross_band,
    }


def _collect_vocabulary_counts(
    papers: list[dict[str, Any]],
    datasets: list[dict[str, Any]],
    protocols: list[dict[str, str]],
    contexts: list[dict[str, str]],
    evidence: list[dict[str, str]],
    reporting_pipelines: list[dict[str, str]],
) -> dict[str, dict[str, tuple[int, int]]]:
    """Return (counts_by_vocab, rep_side_counts) across Atlas tables."""
    item_counts: dict[str, Counter[str]] = defaultdict(Counter)
    paper_sets: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    rep_side_counts: dict[str, dict[str, list[int]]] = defaultdict(
        lambda: defaultdict(lambda: [0, 0])
    )

    def record(vocab_id: str, value: str, paper: str) -> None:
        if not value:
            return
        item_counts[vocab_id][value] += 1
        if paper:
            paper_sets[vocab_id][value].add(paper)

    def record_rep_side(vocab_id: str, value: str, side_idx: int) -> None:
        if not value:
            return
        rep_side_counts[vocab_id][value][side_idx] += 1

    for paper_item in papers:
        pkey = str(paper_item.get("paper") or "")
        pub_role = str(paper_item.get("publication_role") or "")
        if pub_role == "competition":
            record("record_type", "challenge", pkey)
            record("role", "independent_benchmark", pkey)
        elif pub_role == "model_release":
            record("record_type", "model_release", pkey)
            record("role", "model_release", pkey)
        elif pub_role == "benchmark_paper":
            record("record_type", "paper", pkey)
            record("role", "independent_benchmark", pkey)
        elif pub_role == "model_paper":
            record("record_type", "paper", pkey)
            record("role", "model_paper", pkey)

    for row in protocols:
        paper = row.get("paper", "")
        record("population", row.get("population", ""), paper)
        record("space", row.get("space", ""), paper)
        record("reference_population", row.get("reference_population", ""), paper)
        record("reference_matching_policy", row.get("reference_matching_policy", ""), paper)
        for factor in (row.get("reference_matching_factors") or "").split(";"):
            if factor.strip():
                record("reference_matching_factors", factor.strip(), paper)
        record("reference_pairing", row.get("reference_pairing", ""), paper)
        record("reference_sampling", row.get("reference_sampling", ""), paper)

        record("feature_set", row.get("feature_set", ""), paper)

        record("target_gene_policy", row.get("target_gene_policy", ""), paper)
        record("target_policy_exclusion_stage", row.get("target_policy_exclusion_stage", ""), paper)
        record("target_policy_backfill", row.get("target_policy_backfill", ""), paper)
        record("cell_sample_size_policy", row.get("cell_sample_size_policy", ""), paper)
        record("weighting", row.get("weighting", ""), paper)
        record("weight_source", row.get("weight_source", ""), paper)
        record("metric_family", row.get("metric_family", ""), paper)
        record("comparison_axis", row.get("comparison_axis", ""), paper)
        record("cross_perturbation_group", row.get("cross_perturbation_group", ""), paper)
        record("cross_perturbation_method", row.get("cross_perturbation_method", ""), paper)
        record("discrimination_distance_metric", row.get("discrimination_distance_metric", ""), paper)
        record("discrimination_candidate_pool", row.get("discrimination_candidate_pool", ""), paper)
        record("discrimination_rank_denominator", row.get("discrimination_rank_denominator", ""), paper)
        seen_proto_ties: set[str] = set()
        disc_tie = (row.get("discrimination_tie_handling") or "").strip()
        if disc_tie:
            seen_proto_ties.add(disc_tie)
            record("tie_handling", disc_tie, paper)
        record("code_review_outcome", row.get("code_review_outcome", ""), paper)
        for kind in (row.get("code_review_discrepancy_kinds") or "").split(";"):
            if kind.strip():
                record("code_review_discrepancy_kinds", kind.strip(), paper)
        record(
            "code_review_discrepancy_ranking_impact",
            row.get("code_review_discrepancy_ranking_impact", ""),
            paper,
        )
        record("confidence", row.get("confidence", ""), paper)

        obs = _parse_json_cell(row.get("observed_representation", ""))
        pred = _parse_json_cell(row.get("predicted_representation", ""))
        seen_scales: set[str] = set()
        seen_input_refs: set[str] = set()
        seen_ops: set[str] = set()
        seen_gene_other_stats: set[str] = set()
        seen_norm_targets: set[str] = set()
        seen_embed_target_spaces: set[str] = set()
        seen_embed_methods: set[str] = set()
        seen_embed_fit_scopes: set[str] = set()
        for side_idx, rep_block in enumerate((obs, pred)):
            if not isinstance(rep_block, dict):
                continue
            side_ops: set[str] = set()
            side_gene_other_stats: set[str] = set()
            side_norm_targets: set[str] = set()
            side_embed_target_spaces: set[str] = set()
            side_embed_methods: set[str] = set()
            side_embed_fit_scopes: set[str] = set()
            rep_input_state = rep_block.get("input_state")
            if isinstance(rep_input_state, dict):
                scale = str(rep_input_state.get("expression_scale") or "")
                if scale:
                    record_rep_side("expression_scale", scale, side_idx)
                    if scale not in seen_scales:
                        seen_scales.add(scale)
                        record("expression_scale", scale, paper)
                input_ref = str(rep_input_state.get("reference_population") or "none")
                record_rep_side("input_reference_population", input_ref, side_idx)
                if input_ref not in seen_input_refs:
                    seen_input_refs.add(input_ref)
                    record("input_reference_population", input_ref, paper)
            for step in rep_block.get("steps") or []:
                if not isinstance(step, dict) or not step.get("operation"):
                    continue
                op = str(step["operation"])
                if op not in side_ops:
                    side_ops.add(op)
                    record_rep_side("representation_operation", op, side_idx)
                if op not in seen_ops:
                    seen_ops.add(op)
                    record("representation_operation", op, paper)
                if op == "compute_gene_other_stat":
                    stat = str(step.get("statistic") or "")
                    if stat:
                        if stat not in side_gene_other_stats:
                            side_gene_other_stats.add(stat)
                            record_rep_side("gene_other_stat", stat, side_idx)
                        if stat not in seen_gene_other_stats:
                            seen_gene_other_stats.add(stat)
                            record("gene_other_stat", stat, paper)
                if op == "normalize_counts" and isinstance(step.get("target"), dict):
                    strategy = str(step["target"].get("strategy") or "")
                    if strategy:
                        if strategy not in side_norm_targets:
                            side_norm_targets.add(strategy)
                            record_rep_side("normalization_target_strategy", strategy, side_idx)
                        if strategy not in seen_norm_targets:
                            seen_norm_targets.add(strategy)
                            record("normalization_target_strategy", strategy, paper)
                if op == "embed":
                    embed_space = str(step.get("target_space") or "")
                    if embed_space:
                        if embed_space not in side_embed_target_spaces:
                            side_embed_target_spaces.add(embed_space)
                            record_rep_side("embed_target_space", embed_space, side_idx)
                        if embed_space not in seen_embed_target_spaces:
                            seen_embed_target_spaces.add(embed_space)
                            record("embed_target_space", embed_space, paper)
                    embed_method = str(step.get("method") or "")
                    if embed_method:
                        if embed_method not in side_embed_methods:
                            side_embed_methods.add(embed_method)
                            record_rep_side("embed_method", embed_method, side_idx)
                        if embed_method not in seen_embed_methods:
                            seen_embed_methods.add(embed_method)
                            record("embed_method", embed_method, paper)
                    fit_scope = str(step.get("fit_scope") or "")
                    if fit_scope:
                        if fit_scope not in side_embed_fit_scopes:
                            side_embed_fit_scopes.add(fit_scope)
                            record_rep_side("embed_fit_scope", fit_scope, side_idx)
                        if fit_scope not in seen_embed_fit_scopes:
                            seen_embed_fit_scopes.add(fit_scope)
                            record("embed_fit_scope", fit_scope, paper)

        de_def = _parse_json_cell(row.get("de_definition", ""))
        if isinstance(de_def, dict):
            record("de_evaluated_object", str(de_def.get("evaluated_object") or ""), paper)
            record("de_target_class", str(de_def.get("target_class") or ""), paper)
            record("de_method", str(de_def.get("method") or ""), paper)
            record("de_multiple_testing", str(de_def.get("multiple_testing") or ""), paper)
            record("de_evidence_basis", str(de_def.get("evidence_basis") or ""), paper)
            de_tie = str(de_def.get("tie_handling") or "").strip()
            if de_tie and de_tie not in seen_proto_ties:
                seen_proto_ties.add(de_tie)
                record("tie_handling", de_tie, paper)
        feat_de_def = _parse_json_cell(row.get("feature_de_definition", ""))
        if isinstance(feat_de_def, dict):
            feat_de_tie = str(feat_de_def.get("tie_handling") or "").strip()
            if feat_de_tie and feat_de_tie not in seen_proto_ties:
                seen_proto_ties.add(feat_de_tie)
                record("tie_handling", feat_de_tie, paper)

    for ctx in contexts:
        paper = ctx.get("paper", "")
        record("target_context_data", ctx.get("target_context_data", ""), paper)
        record("subset_scope", ctx.get("subset_scope", ""), paper)
        record("evaluation_sampling", ctx.get("evaluation_sampling", ""), paper)
        if ctx.get("dose_generalization"):
            record("ordered_axis_generalization", ctx["dose_generalization"], paper)
        if ctx.get("time_generalization"):
            record("ordered_axis_generalization", ctx["time_generalization"], paper)
        comps = _parse_json_cell(ctx.get("intervention_compositions", ""))
        if isinstance(comps, list):
            seen_kinds: set[str] = set()
            for comp in comps:
                if isinstance(comp, dict):
                    for kind in comp:
                        if kind not in seen_kinds:
                            seen_kinds.add(kind)
                            record("intervention_component_kind", str(kind), paper)
        for mech in (ctx.get("intervention_mechanisms") or "").split(";"):
            mech_val = mech.strip()
            if mech_val and paper:
                paper_sets["intervention_mechanism"][mech_val].add(paper)

    for ds in datasets:
        for mech in ds.get("intervention_mechanisms") or []:
            if mech:
                item_counts["intervention_mechanism"][str(mech)] += 1

    for pipe in reporting_pipelines:
        paper = pipe.get("paper", "")
        record("reporting_status", pipe.get("status", ""), paper)
        steps = _parse_json_cell(pipe.get("steps", ""))
        if isinstance(steps, list):
            seen_ops: set[str] = set()
            seen_units: set[str] = set()
            seen_agg_weights: set[str] = set()
            seen_formulas: set[str] = set()
            seen_neg_refs: set[str] = set()
            seen_pipe_ties: set[str] = set()
            for step in steps:
                if not isinstance(step, dict):
                    continue
                op = str(step.get("operation") or "")
                if op and op not in seen_ops:
                    seen_ops.add(op)
                    record("post_metric_operation", op, paper)
                unit = str(step.get("unit") or "")
                if unit and unit not in seen_units:
                    seen_units.add(unit)
                    record("aggregation_unit", unit, paper)
                agg_weight = str(step.get("weight_source") or "")
                if agg_weight and agg_weight not in seen_agg_weights:
                    seen_agg_weights.add(agg_weight)
                    record("aggregation_weight_source", agg_weight, paper)
                formula = str(step.get("formula") or "")
                if formula and formula not in seen_formulas:
                    seen_formulas.add(formula)
                    record("normalization_formula", formula, paper)
                neg_ref = str(step.get("negative_reference") or "")
                if neg_ref and neg_ref not in seen_neg_refs:
                    seen_neg_refs.add(neg_ref)
                    record("negative_reference", neg_ref, paper)
                pipe_tie = str(step.get("tie_handling") or "").strip()
                if pipe_tie and pipe_tie not in seen_pipe_ties:
                    seen_pipe_ties.add(pipe_tie)
                    record("tie_handling", pipe_tie, paper)

    for ev in evidence:
        paper = ev.get("paper", "")
        record("evidence_source_type", ev.get("source_type", ""), paper)

    result: dict[str, dict[str, tuple[int, int]]] = {}
    for vocab_id, counter in item_counts.items():
        result[vocab_id] = {
            term: (count, len(paper_sets[vocab_id][term]))
            for term, count in counter.items()
        }
    side_out: dict[str, dict[str, tuple[int, int]]] = {
        vocab_id: {term: (pair[0], pair[1]) for term, pair in terms.items()}
        for vocab_id, terms in rep_side_counts.items()
    }
    return result, side_out


def _canonical_enum_map() -> dict[str, list[str]]:
    """Map vocabulary IDs to their authoritative sets in database.build."""
    return {
        "record_type": ["paper", "challenge", "model_release"],
        "role": ["model_paper", "independent_benchmark", "model_release"],
        "population": [
            "pseudobulk",
            "single_cell",
            "differential_expression",
            "cell_composition",
            "gene_var",
            "gene_other_stat",
        ],
        "space": [
            "gene_expression",
            "pca",
            "nonlinear_latent",
            "foundation_model",
            "biological_program",
            "other",
            "not_applicable",
        ],
        "expression_scale": [
            "counts",
            "linear_normalized_expression",
            "log_expression",
            "standardized_expression",
            "not_applicable",
            "other",
            "unknown",
        ],
        "input_reference_population": [
            "none",
            "control",
            "training_perturbations",
            "additive_single_perturbations",
            "other",
            "unknown",
        ],
        "representation_operation": [
            "normalize_counts",
            "log_transform",
            "z_score_features",
            "sum_counts_across_cells",
            "mean_expression_across_cells",
            "subtract_reference",
            "embed",
            "compute_differential_expression",
            "compute_gene_variance",
            "compute_gene_other_stat",
            "compute_cell_state_composition",
            "other",
        ],
        "gene_other_stat": [
            "skewness",
            "excess_kurtosis",
            "zero_count",
        ],
        "normalization_target_strategy": [
            "fixed",
            "median_input_total",
            "not_applicable",
            "unknown",
            "other",
        ],
        "embed_target_space": [
            "pca",
            "nonlinear_latent",
            "foundation_model",
            "biological_program",
            "other",
        ],
        "embed_method": [
            "pca",
            "foundation_model",
            "nonlinear_latent",
            "gsea",
            "scanpy_score_genes",
            "waggr",
            "ora",
            "aucell",
            "ulm",
            "other",
            "unknown",
        ],
        "embed_fit_scope": [
            "training_split",
            "controls_only",
            "observed_data",
            "pooled_observed_and_predicted",
            "pretrained",
            "not_applicable",
            "other",
            "unknown",
        ],
        "reference_population": [
            "none",
            "control",
            "training_perturbations",
            "additive_single_perturbations",
            "other",
        ],
        "reference_matching_policy": [
            "matched",
            "no_matching",
            "unspecified",
        ],
        "reference_matching_factors": [
            "batch",
            "plate",
            "replicate",
            "cell_line",
            "cell_type",
            "donor",
            "timepoint",
            "cell_level",
            "other",
        ],
        "reference_pairing": [
            "shared_observed",
            "split_observed",
            "separate_predicted",
            "observed_only",
            "unspecified",
        ],
        "reference_sampling": [
            "fixed_count",
            "sampled_unspecified",
        ],
        "feature_set": ["all", "hvg", "heg", "deg", "curated", "other"],
        "target_gene_policy": [
            "ordinary",
            "exclude_own_target",
            "exclude_all_panel_targets",
            "force_include_target",
            "not_applicable",
            "unspecified",
        ],
        "target_policy_exclusion_stage": [
            "before_feature_selection",
            "after_feature_selection",
            "not_applicable",
            "unknown",
        ],
        "target_policy_backfill": [
            "yes",
            "no",
            "not_applicable",
            "unknown",
        ],
        "cell_sample_size_policy": [
            "matched_equal",
            "independent_cap",
            "fixed_predicted",
            "no_subsampling",
            "other",
            "not_applicable",
            "unspecified",
        ],
        "weighting": ["unweighted", "weighted"],
        "weight_source": [
            "de_statistic",
            "effect_magnitude",
            "variance_ratio",
            "other",
        ],
        "metric_family": [
            "centroid",
            "marginal_distribution",
            "joint_distribution",
            "differential_expression",
            "composition",
        ],
        "de_evaluated_object": [
            "continuous_evidence",
            "ranked_genes",
            "binary_calls",
            "top_k_set",
            "signed_classes",
        ],
        "de_target_class": [
            "up",
            "down",
            "unchanged",
        ],
        "de_method": [
            "wilcoxon_mann_whitney",
            "t_test",
            "t_test_overestim_var",
            "deseq2",
            "edger",
            "limma",
            "effect_size_only",
            "other",
            "unknown",
        ],
        "de_multiple_testing": [
            "benjamini_hochberg",
            "bonferroni",
            "none",
            "not_applicable",
            "other",
            "unknown",
        ],
        "de_evidence_basis": sorted(db_build.V3_DE_EVIDENCE_BASES),
        "comparison_axis": [
            "across_features_per_condition",
            "across_cells_and_features_per_condition",
            "across_features_per_cell",
            "unresolved",
            "across_conditions",
            "across_conditions_per_feature",
            "across_conditions_and_features",
            "other",
        ],
        "cross_perturbation_group": [
            "perturbation_discrimination",
            "relational_structure",
            "effect_size",
            "hit_retrieval",
        ],
        "cross_perturbation_method": [
            "observed_query_rank",
            "predicted_query_rank",
            "unspecified_query_rank",
            "neighborhood_agreement",
            "reference_cluster_assignment_agreement",
            "independent_partition_agreement",
            "similarity_matrix_agreement",
            "cross_perturbation_effect_size_agreement",
            "perturbation_hit_retrieval",
        ],
        "discrimination_distance_metric": [
            "l1_distance",
            "mae",
            "l2_distance",
            "squared_euclidean_distance",
            "mse",
            "rmse",
            "cosine_distance",
            "cosine_similarity",
            "pearson",
            "energy_distance",
            "topk_overlap",
            "unspecified",
        ],
        "discrimination_candidate_pool": [
            "held_out_only",
            "held_out_plus_training",
            "held_out_plus_controls",
            "cross_context_pooled",
            "subsampled",
            "other",
            "unspecified",
        ],
        "tie_handling": [
            "best_rank",
            "worst_rank",
            "average_rank",
            "ordinal",
            "random",
            "other",
            "unspecified",
        ],
        "discrimination_rank_denominator": [
            "n",
            "n_minus_1",
            "not_applicable",
            "unspecified",
        ],
        "intervention_component_kind": ["genetic", "chemical", "biological"],
        "intervention_mechanism": [
            "crispri",
            "crispra",
            "crispr_ko",
            "rna_knockdown",
            "orf_overexpression",
            "engineered_or_coding_variant",
            "small_molecule",
            "cytokine_or_ligand",
            "antibody",
            "infection_or_microbial_stimulus",
            "differentiation_or_disease_state",
            "unperturbed_reference",
            "unspecified",
        ],
        "target_context_data": [
            "no_target_context_data",
            "controls_only",
            "perturbation_responses_available",
        ],
        "subset_scope": ["complete", "selected", "unknown"],
        "evaluation_sampling": ["all_pairs", "non_de_downsampled", "other"],
        "ordered_axis_generalization": [
            "interpolation",
            "extrapolation",
            "position_unspecified",
        ],
        "reporting_status": ["encoded", "unresolved", "not_publicly_documented"],
        "post_metric_operation": ["baseline_normalization", "aggregation"],
        "aggregation_unit": sorted(db_build.AGGREGATION_UNITS),
        "aggregation_weight_source": [
            "cell_count",
            "observed_perturbation_strength",
            "reliability",
            "prespecified",
            "other",
            "unknown",
        ],
        "normalization_formula": [
            "difference_from_baseline",
            "ratio_to_baseline",
            "fraction_of_reference_gap",
            "z_score",
            "other",
        ],
        "negative_reference": [
            "no_change",
            "training_perturbation_mean",
            "additive_single_perturbations",
            "random",
            "other",
        ],
        "code_review_outcome": sorted(db_build.V3_CODE_REVIEW_OUTCOMES),
        "code_review_discrepancy_kinds": [
            "formula_bug",
            "feature_selection_mismatch",
            "preprocessing_mismatch",
            "aggregation_axis_mismatch",
            "target_policy_mismatch",
            "reference_mismatch",
            "de_method_mismatch",
            "other",
        ],
        "code_review_discrepancy_ranking_impact": [
            "changes_rankings",
            "rank_preserving",
            "unknown",
        ],
        "confidence": ["code_backed", "explicit", "inferred", "uncertain"],
        "evidence_source_type": [
            "paper",
            "supplement",
            "code",
            "project_documentation",
            "dataset",
        ],
    }


def _authoritative_sets() -> dict[str, set[str]]:
    return {
        "record_type": set(db_build.V3_RECORD_TYPES),
        "role": set(db_build.V3_ROLES),
        "population": set(db_build.POPULATIONS),
        "space": set(db_build.SPACES),
        "expression_scale": set(db_build.V3_EXPRESSION_SCALES),
        "input_reference_population": set(db_build.V3_INPUT_REFERENCE_POPULATIONS),
        "representation_operation": set(db_build.V3_REPRESENTATION_OPERATIONS),
        "gene_other_stat": set(db_build.V3_GENE_OTHER_STATS),
        "normalization_target_strategy": set(db_build.V3_NORMALIZE_COUNTS_TARGET_STRATEGIES),
        "embed_target_space": set(db_build.V3_EMBED_TARGET_SPACES),
        "embed_method": set(db_build.V3_EMBED_METHODS),
        "embed_fit_scope": set(db_build.V3_EMBED_FIT_SCOPES),
        "reference_population": set(db_build.REFERENCE_BASES),
        "reference_matching_policy": set(db_build.V3_REFERENCE_MATCHING_POLICIES),
        "reference_matching_factors": set(db_build.V3_REFERENCE_MATCHING_FACTORS),
        "reference_pairing": set(db_build.V3_REFERENCE_PAIRINGS),
        "reference_sampling": set(db_build.V3_REFERENCE_SAMPLINGS),
        "feature_set": set(db_build.V3_FEATURE_SETS),
        "target_gene_policy": set(db_build.V3_TARGET_GENE_POLICIES),
        "target_policy_exclusion_stage": set(db_build.V3_TARGET_EXCLUSION_STAGES),
        "target_policy_backfill": set(db_build.V3_TARGET_POLICY_BACKFILL),
        "cell_sample_size_policy": set(db_build.V3_CELL_SAMPLE_SIZE_POLICIES),
        "weighting": set(db_build.V3_WEIGHTING_SCHEMES),
        "weight_source": set(db_build.V3_WEIGHT_SOURCES),
        "metric_family": set(db_build.METRIC_FAMILIES),
        "de_evaluated_object": set(db_build.V3_DE_OBJECTS),
        "de_target_class": set(db_build.V3_DE_TARGET_CLASSES),
        "de_method": set(db_build.V3_DE_METHODS),
        "de_multiple_testing": set(db_build.V3_DE_MULTIPLE_TESTING),
        "de_evidence_basis": set(db_build.V3_DE_EVIDENCE_BASES),
        "comparison_axis": set(db_build.V3_COMPARISON_AXES),
        "cross_perturbation_group": set(db_build.CROSS_PERTURBATION_GROUPS),
        "cross_perturbation_method": set(db_build.V3_CROSS_METHODS),
        "discrimination_distance_metric": set(db_build.V3_DISCRIMINATION_DISTANCE_METRICS),
        "discrimination_candidate_pool": set(db_build.V3_DISCRIMINATION_CANDIDATE_POOLS),
        "tie_handling": set(db_build.V3_TIE_HANDLINGS),
        "discrimination_rank_denominator": set(db_build.V3_DISCRIMINATION_RANK_DENOMINATORS),
        "intervention_component_kind": set(db_build.INTERVENTION_COMPONENT_KINDS),
        "intervention_mechanism": set(db_build.INTERVENTION_MECHANISMS),
        "target_context_data": set(db_build.TARGET_CONTEXT_DATA_VALUES),
        "subset_scope": set(db_build.SUBSET_SCOPES),
        "evaluation_sampling": set(db_build.EVALUATION_SAMPLING),
        "ordered_axis_generalization": set(db_build.ORDERED_AXIS_GENERALIZATION),
        "reporting_status": set(db_build.V3_REPORTING_STATUSES),
        "post_metric_operation": set(db_build.POST_METRIC_OPERATIONS),
        "aggregation_unit": set(db_build.AGGREGATION_UNITS),
        "aggregation_weight_source": set(db_build.AGGREGATION_WEIGHT_SOURCES),
        "normalization_formula": set(db_build.NORMALIZATION_FORMULAS),
        "negative_reference": set(db_build.NEGATIVE_REFERENCES),
        "code_review_outcome": set(db_build.V3_CODE_REVIEW_OUTCOMES),
        "code_review_discrepancy_kinds": set(db_build.V3_DISCREPANCY_KINDS),
        "code_review_discrepancy_ranking_impact": set(db_build.V3_DISCREPANCY_RANKING_IMPACTS),
        "confidence": set(db_build.CONFIDENCE),
        "evidence_source_type": set(db_build.EVIDENCE_SOURCE_TYPES),
    }


def _ordered_values(vocab_id: str, preferred: list[str], authoritative: set[str]) -> list[str]:
    ordered = [value for value in preferred if value in authoritative]
    extras = sorted(authoritative - set(ordered))
    return ordered + extras


def _build_metric_hierarchy(
    protocols: list[dict[str, str]],
    framework_links: dict[str, str],
) -> dict[str, Any]:
    metric_registry = yaml.safe_load(
        (DATABASE / "metric_registry.yaml").read_text(encoding="utf-8")
    )["metrics"]

    canonical_protocols: Counter[str] = Counter()
    canonical_papers: dict[str, set[str]] = defaultdict(set)
    canonical_per_protocols: Counter[str] = Counter()
    canonical_per_papers: dict[str, set[str]] = defaultdict(set)
    canonical_cross_protocols: Counter[str] = Counter()
    canonical_cross_papers: dict[str, set[str]] = defaultdict(set)
    canonical_cross_modes: dict[str, Counter[str]] = defaultdict(Counter)
    canonical_reported: dict[str, Counter[str]] = defaultdict(Counter)
    canonical_wides_observed: dict[str, Counter[str]] = defaultdict(Counter)

    wide_protocols: Counter[str] = Counter()
    wide_papers: dict[str, set[str]] = defaultdict(set)
    wide_per_protocols: Counter[str] = Counter()
    wide_per_papers: dict[str, set[str]] = defaultdict(set)
    wide_cross_protocols: Counter[str] = Counter()
    wide_cross_papers: dict[str, set[str]] = defaultdict(set)
    wide_cross_modes: dict[str, Counter[str]] = defaultdict(Counter)

    for row in protocols:
        paper = row.get("paper", "")
        mc = row.get("metric_canonical", "")
        wf = row.get("wide_display_family") or mc
        reported = (row.get("metric_reported") or "").strip()
        cross_group = (row.get("cross_perturbation_group") or "").strip()
        axis = (row.get("comparison_axis") or "").strip()
        is_cross = bool(cross_group) or (axis in db_build.V3_CROSS_CONDITION_AXES)
        cross_mode = cross_group if cross_group else axis

        if mc:
            canonical_protocols[mc] += 1
            if paper:
                canonical_papers[mc].add(paper)
            if is_cross:
                canonical_cross_protocols[mc] += 1
                if paper:
                    canonical_cross_papers[mc].add(paper)
                if cross_mode:
                    canonical_cross_modes[mc][cross_mode] += 1
            else:
                canonical_per_protocols[mc] += 1
                if paper:
                    canonical_per_papers[mc].add(paper)
            if reported:
                canonical_reported[mc][reported] += 1
            if wf:
                canonical_wides_observed[mc][wf] += 1
        if wf:
            wide_protocols[wf] += 1
            if paper:
                wide_papers[wf].add(paper)
            if is_cross:
                wide_cross_protocols[wf] += 1
                if paper:
                    wide_cross_papers[wf].add(paper)
                if cross_mode:
                    wide_cross_modes[wf][cross_mode] += 1
            else:
                wide_per_protocols[wf] += 1
                if paper:
                    wide_per_papers[wf].add(paper)

    wide_to_canonicals: dict[str, list[str]] = defaultdict(list)
    canonical_scope_by_id: dict[str, str] = {}
    canonical_derivation_by_id: dict[str, str] = {}
    wide_labels: dict[str, str] = {
        "mae": "Mean absolute error (MAE)",
        "mse": "Mean squared error (MSE)",
    }

    canonical_items: list[dict[str, Any]] = []
    for entry in metric_registry:
        mid = entry["id"]
        scope_kind = entry.get("scope_kind") or "within_or_general"
        derivation = entry.get("wide_display_derivation") or "registry"
        canonical_scope_by_id[mid] = scope_kind
        canonical_derivation_by_id[mid] = derivation
        if derivation == "perturbation_discrimination":
            wide_fams = [
                wf
                for wf, _ in sorted(
                    canonical_wides_observed[mid].items(),
                    key=lambda kv: (-kv[1], kv[0]),
                )
            ]
        else:
            wide_fams = [entry["wide_display_family"]]

        for wide_id in wide_fams:
            if mid not in wide_to_canonicals[wide_id]:
                wide_to_canonicals[wide_id].append(mid)
            if derivation != "perturbation_discrimination":
                lbl = entry.get("label") or _humanize_token(wide_id)
                if mid.lower().replace("_", "-") == wide_id.lower().replace("_", "-"):
                    wide_labels[wide_id] = lbl
                else:
                    wide_labels.setdefault(wide_id, lbl)

        framework_page = None
        for candidate in [mid, *wide_fams]:
            if candidate in framework_links:
                framework_page = framework_links[candidate]
                break

        per_cnt = canonical_per_protocols[mid]
        cross_cnt = canonical_cross_protocols[mid]
        canonical_items.append({
            "id": mid,
            "label": entry.get("label") or _humanize_token(mid),
            "definition": entry.get("definition") or "",
            "default_orientation": entry.get("default_orientation") or "",
            "scope_kind": scope_kind,
            "wide_display_derivation": derivation,
            "wide_display_families": wide_fams,
            "protocol_count": canonical_protocols[mid],
            "paper_count": len(canonical_papers[mid]),
            "per_condition_protocol_count": per_cnt,
            "per_condition_paper_count": len(canonical_per_papers[mid]),
            "cross_condition_protocol_count": cross_cnt,
            "cross_condition_paper_count": len(canonical_cross_papers[mid]),
            "cross_condition_modes": [
                mode
                for mode, _ in sorted(
                    canonical_cross_modes[mid].items(),
                    key=lambda kv: (-kv[1], kv[0]),
                )
            ],
            "cross_perturbation_only": per_cnt == 0 and cross_cnt > 0,
            "reported_names": [name for name, _ in canonical_reported[mid].most_common(8)],
            "framework_page": framework_page,
        })

    wide_items: list[dict[str, Any]] = []
    all_wide_ids = sorted(set(wide_to_canonicals.keys()) | set(wide_protocols.keys()))
    for wide_id in all_wide_ids:
        member_canonicals = sorted(set(wide_to_canonicals.get(wide_id, [])))
        is_derived_retrieval = wide_id.startswith((
            "retrieval-",
            "transposed-retrieval-",
            "unspecified-retrieval-",
        )) or any(
            canonical_derivation_by_id.get(cid) == "perturbation_discrimination"
            for cid in member_canonicals
        )
        wide_scope_kind = (
            "cross_perturbation"
            if is_derived_retrieval
            or (
                member_canonicals
                and all(
                    canonical_scope_by_id.get(cid) == "cross_perturbation"
                    for cid in member_canonicals
                )
            )
            else "within_or_general"
        )
        per_cnt = wide_per_protocols[wide_id]
        cross_cnt = wide_cross_protocols[wide_id]
        label = wide_labels.get(wide_id, _humanize_token(wide_id))
        wide_items.append({
            "id": wide_id,
            "label": label,
            "scope_kind": wide_scope_kind,
            "framework_page": framework_links.get(wide_id),
            "canonical_metrics": member_canonicals,
            "protocol_count": wide_protocols[wide_id],
            "paper_count": len(wide_papers[wide_id]),
            "per_condition_protocol_count": per_cnt,
            "per_condition_paper_count": len(wide_per_papers[wide_id]),
            "cross_condition_protocol_count": cross_cnt,
            "cross_condition_paper_count": len(wide_cross_papers[wide_id]),
            "cross_condition_modes": [
                mode
                for mode, _ in sorted(
                    wide_cross_modes[wide_id].items(),
                    key=lambda kv: (-kv[1], kv[0]),
                )
            ],
            "cross_perturbation_only": per_cnt == 0 and cross_cnt > 0,
        })

    wide_items.sort(key=lambda item: (-item["protocol_count"], item["id"]))
    canonical_items.sort(key=lambda item: (-item["protocol_count"], item["id"]))

    return {
        "wide_display_families": wide_items,
        "canonical_metrics": canonical_items,
    }


def _extract_protocol_yaml_snippet(paper: str, protocol_id: str) -> str:
    record_path = DATABASE / "records" / f"{paper}.yaml"
    if not record_path.exists():
        return ""
    record = yaml.safe_load(record_path.read_text(encoding="utf-8"))
    local_id = protocol_id.split("__", 1)[1] if "__" in protocol_id else protocol_id
    for proto in record.get("protocols") or []:
        if proto.get("id") == local_id:
            compact = {
                key: value
                for key, value in proto.items()
                if key not in ("details",) or len(str(value)) < 320
            }
            return yaml.safe_dump(compact, sort_keys=False, allow_unicode=True, width=88).strip()
    return ""


def _build_examples(
    example_specs: list[dict[str, Any]],
    protocols: list[dict[str, str]],
    papers: list[dict[str, Any]],
    reporting_pipelines: list[dict[str, str]],
) -> list[dict[str, Any]]:
    protocols_by_id = {row["protocol_id"]: row for row in protocols}
    papers_by_id = {paper["paper"]: paper for paper in papers}
    examples: list[dict[str, Any]] = []
    for spec in example_specs:
        pid = spec["protocol_id"]
        row = protocols_by_id.get(pid)
        if not row:
            continue
        paper = papers_by_id.get(spec["paper"], {})
        bands = _wide_bands_for_protocol(row)
        linked_pipelines = [
            {
                "id": pipe["reporting_pipeline_id"],
                "label": pipe["label"],
                "status": pipe["status"],
                "step_summary": pipe["step_summary"],
            }
            for pipe in reporting_pipelines
            if pid in (pipe.get("input_protocol_ids") or "").split(";")
        ]
        is_cross = bands["crossPerturbation"] != "Per condition"
        scope_part = "&evaluationScope=cross-condition" if is_cross else ""
        atlas_link = (
            f"#/atlas?intervention=all&population={bands['population']}"
            f"&metric={bands['metric']}{scope_part}"
        )
        examples.append({
            "id": spec["id"],
            "title": spec["title"],
            "subtitle": spec["subtitle"],
            "why_notable": spec["why_notable"],
            "paper": spec["paper"],
            "paper_title": paper.get("title") or spec["paper"],
            "paper_year": paper.get("year"),
            "protocol_id": pid,
            "metric_reported": row.get("metric_reported", ""),
            "metric_canonical": row.get("metric_canonical", ""),
            "wide_display_family": row.get("wide_display_family", ""),
            "yaml_snippet": _extract_protocol_yaml_snippet(spec["paper"], pid),
            "matrix_bands": bands,
            "reporting_pipelines": linked_pipelines,
            "atlas_link": atlas_link,
        })
    return examples


def _build_matrix_bands(
    curated_bands: list[dict[str, Any]],
    display_vocabs: dict[str, Any],
    canonical_vocabs: dict[str, Any],
    protocols: list[dict[str, str]],
) -> list[dict[str, Any]]:
    band_counts: dict[str, Counter[str]] = defaultdict(Counter)
    band_papers: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    space_raw: Counter[str] = Counter()
    tp_raw: Counter[str] = Counter()
    de_raw: Counter[str] = Counter()

    for row in protocols:
        paper = row.get("paper", "")
        bands = _wide_bands_for_protocol(row)
        for key, val in bands.items():
            if not val:
                continue
            band_counts[key][val] += 1
            if paper:
                band_papers[key][val].add(paper)

        space_raw[row.get("space", "")] += 1
        tp_val = row.get("target_gene_policy") or "unspecified"
        tp_raw[tp_val] += 1
        if (
            row.get("metric_family") == "differential_expression"
            or row.get("population") == "differential_expression"
        ):
            parsed_de = _parse_json_cell(row.get("de_definition", ""))
            if isinstance(parsed_de, dict) and parsed_de.get("evaluated_object"):
                de_raw[str(parsed_de["evaluated_object"])] += 1

    def make_val(
        band_key: str,
        value: str,
        compact: str,
        expanded: str,
        source_rule: str,
        definition: str,
        *,
        is_collapsed: bool = False,
    ) -> dict[str, Any]:
        return {
            "value": value,
            "compact_label": compact,
            "expanded_label": expanded,
            "source_rule": source_rule,
            "definition": definition,
            "is_collapsed": is_collapsed,
            "protocol_count": band_counts[band_key][value],
            "paper_count": len(band_papers[band_key][value]),
            "atlas_filter_value": value,
        }

    pop_terms = canonical_vocabs["population"]["terms"]
    space_terms = canonical_vocabs["space"]["terms"]
    ref_terms = canonical_vocabs["reference_population"]["terms"]
    fset_terms = canonical_vocabs["feature_set"]["terms"]
    size_terms = display_vocabs["feature_k_bin"]["terms"]
    tp_terms = canonical_vocabs["target_gene_policy"]["terms"]
    weight_terms = canonical_vocabs["weighting"]["terms"]

    size_rules = {
        "1-50": 'feature_set != "all" and 1 ≤ k ≤ 50',
        "51-250": 'feature_set != "all" and 51 ≤ k ≤ 250',
        "251-1000": 'feature_set != "all" and 251 ≤ k ≤ 1,000',
        ">1000": 'feature_set != "all" and k > 1,000',
        "truth-set-sized": 'feature_set != "all" and dynamic truth-set k',
        "variable": 'feature_set != "all" and variable k',
    }

    values_by_band: dict[str, list[dict[str, Any]]] = {
        "population": [
            make_val(
                "population",
                val,
                pop_terms[val]["compact"],
                pop_terms[val]["expanded"],
                f'population == "{val}"',
                pop_terms[val]["definition"],
            )
            for val in [
                "pseudobulk",
                "single_cell",
                "differential_expression",
                "cell_composition",
                "gene_var",
                "gene_other_stat",
            ]
        ],
        "metric": [],
        "space": [
            *(
                make_val(
                    "space",
                    "nonlinear_latent",
                    "NLE",
                    "Nonlinear or foundation-model embedding (NLE / FM)",
                    f'space in {{"nonlinear_latent", "foundation_model"}} ({space_raw["nonlinear_latent"]:,} nonlinear_latent + {space_raw["foundation_model"]:,} foundation_model)',
                    "Learned nonlinear latent coordinates (nonlinear_latent) and pretrained foundation-model embeddings (foundation_model), grouped into one matrix band while staying distinct in canonical records.",
                    is_collapsed=True,
                )
                if val == "nonlinear_latent"
                else make_val(
                    "space",
                    val,
                    space_terms[val]["compact"],
                    space_terms[val]["expanded"],
                    f'space == "{val}"',
                    space_terms[val]["definition"],
                )
                for val in [
                    "gene_expression",
                    "pca",
                    "nonlinear_latent",
                    "biological_program",
                    "other",
                    "not_applicable",
                ]
            )
        ],
        "referencePopulation": [
            make_val(
                "referencePopulation",
                ref_terms[canon]["atlas_filter_value"],
                ref_terms[canon]["compact"],
                ref_terms[canon]["expanded"],
                f'reference_population == "{canon}"',
                ref_terms[canon]["definition"],
            )
            for canon in [
                "none",
                "control",
                "training_perturbations",
                "additive_single_perturbations",
                "other",
            ]
        ],
        "featureSet": [
            make_val(
                "featureSet",
                val,
                fset_terms[val]["compact"],
                fset_terms[val]["expanded"],
                f'feature_set == "{val}"',
                fset_terms[val]["definition"],
            )
            for val in ["all", "hvg", "heg", "deg", "curated", "other"]
        ],
        "size": [
            *[
                make_val(
                    "size",
                    val,
                    size_terms[val]["compact"],
                    size_terms[val]["expanded"],
                    size_rules[val],
                    size_terms[val]["definition"],
                )
                for val in ["1-50", "51-250", "251-1000", ">1000", "truth-set-sized", "variable"]
            ],
            make_val(
                "size",
                "N/A",
                "N/A",
                "Not applicable",
                'feature_set == "all" or k unreported',
                "Shown when all features are evaluated (feature_set: all) or when an exact panel size k is not defined.",
            ),
        ],
        "targetPolicy": [
            make_val(
                "targetPolicy",
                "ordinary",
                "Ordinary",
                "Ordinary or unspecified target handling",
                f'policy in {{"ordinary", "unspecified"}} ({tp_raw["ordinary"]:,} ordinary + {tp_raw["unspecified"]:,} unspecified)',
                "Perturbed target genes enter as ordinary features, or target handling is unresolved in primary sources (exact policy and unresolved_reason stay visible in the drawer).",
                is_collapsed=True,
            ),
            *[
                make_val(
                    "targetPolicy",
                    val,
                    tp_terms[val]["compact"],
                    tp_terms[val]["expanded"],
                    f'policy == "{val}"',
                    tp_terms[val]["definition"],
                )
                for val in [
                    "exclude_own_target",
                    "exclude_all_panel_targets",
                    "force_include_target",
                    "not_applicable",
                ]
            ],
        ],
        "weighting": [
            make_val(
                "weighting",
                "unweighted",
                weight_terms["unweighted"]["compact"],
                weight_terms["unweighted"]["expanded"],
                'scheme == "unweighted"',
                weight_terms["unweighted"]["definition"],
            ),
            make_val(
                "weighting",
                "weighted",
                weight_terms["weighted"]["compact"],
                weight_terms["weighted"]["expanded"],
                'scheme == "weighted"',
                weight_terms["weighted"]["definition"],
            ),
        ],
        "deObject": [
            make_val(
                "deObject",
                "DE score",
                "DE score",
                "Differential-expression score",
                'evaluated_object == "continuous_evidence"',
                "Numeric per-gene DE quantities such as log-fold changes, test statistics, or signed log p-values.",
            ),
            make_val(
                "deObject",
                "DE ranking",
                "DE ranking",
                "Differential-expression ranking",
                'evaluated_object == "ranked_genes"',
                "Ordered gene rankings evaluated by curve or rank metrics (e.g. AUROC, AUPRC, Spearman, RBO).",
            ),
            make_val(
                "deObject",
                "DEG set",
                "DEG set",
                "Differentially expressed gene set",
                f'evaluated_object in {{"binary_calls", "top_k_set"}} ({de_raw["binary_calls"]:,} binary_calls + {de_raw["top_k_set"]:,} top_k_set)',
                "Thresholded significant gene sets (binary_calls) and fixed/dynamic top-K gene sets (top_k_set), grouped into one matrix band while kept distinct in DEConstruction.",
                is_collapsed=True,
            ),
            make_val(
                "deObject",
                "DEG direction",
                "DEG direction",
                "Differential-expression direction",
                'evaluated_object == "signed_classes"',
                "Signed up- versus down-regulation classes.",
            ),
            make_val(
                "deObject",
                "N/A",
                "N/A",
                "Not applicable (non-DE protocol)",
                'metric_family != "differential_expression" and population != "differential_expression"',
                "Shown for centroid (including gene variance and other gene statistics), marginal-distribution, joint-distribution, and cell-composition protocols.",
            ),
        ],
    }

    return [
        {
            **band,
            "values": values_by_band.get(band["key"], []),
        }
        for band in curated_bands
    ]


def build_ontology_reference(
    papers: list[dict[str, Any]],
    datasets: list[dict[str, Any]],
    protocols: list[dict[str, str]],
    contexts: list[dict[str, str]],
    evidence: list[dict[str, str]],
    reporting_pipelines: list[dict[str, str]],
    generated_at: str,
) -> dict[str, Any]:
    """Assemble the complete public ontology reference artifact."""
    curated = json.loads((CONTENT / "ontology_reference.json").read_text(encoding="utf-8"))
    counts_by_vocab, rep_side_counts = _collect_vocabulary_counts(
        papers, datasets, protocols, contexts, evidence, reporting_pipelines
    )
    enum_order = _canonical_enum_map()
    authoritative = _authoritative_sets()

    entity_counts = {
        "scholarly_record": len(papers),
        "evaluation_context": len(contexts),
        "canonical_dataset": len(datasets),
        "atomic_protocol": len(protocols),
        "de_construction": sum(1 for row in protocols if (row.get("de_definition") or "").strip()),
        "reporting_pipeline": len(reporting_pipelines),
        "evidence": len(evidence),
    }

    entities = [
        {**entity, "record_count": entity_counts.get(entity["id"], 0)}
        for entity in curated["entities"]
    ]

    vocabularies: list[dict[str, Any]] = []
    total_terms = 0
    for vocab_id, meta in curated["vocabularies"].items():
        preferred = enum_order.get(vocab_id, [])
        auth_set = authoritative.get(vocab_id, set(meta["terms"].keys()))
        ordered_terms = _ordered_values(vocab_id, preferred, auth_set)
        term_counts = counts_by_vocab.get(vocab_id, {})
        side_map = rep_side_counts.get(vocab_id)

        values_out: list[dict[str, Any]] = []
        for value in ordered_terms:
            term_meta = meta["terms"].get(value, {})
            item_count, paper_count = term_counts.get(value, (0, 0))
            obs_cnt, pred_cnt = side_map.get(value, (0, 0)) if side_map is not None else (None, None)
            values_out.append({
                "value": value,
                "compact_label": term_meta.get("compact") or _humanize_token(value),
                "expanded_label": term_meta.get("expanded") or term_meta.get("compact") or _humanize_token(value),
                "definition": term_meta.get("definition") or f"Controlled database value '{value}'.",
                "item_count": item_count,
                "paper_count": paper_count,
                "observed_count": obs_cnt,
                "predicted_count": pred_cnt,
                "atlas_filter_value": term_meta.get("atlas_filter_value"),
                "framework_page": term_meta.get("framework_page") or meta.get("framework_page"),
            })
        total_terms += len(values_out)
        vocabularies.append({
            "id": vocab_id,
            "title": meta["title"],
            "entity_id": meta["entity_id"],
            "field_path": meta["field_path"],
            "matrix_band_key": meta.get("matrix_band_key"),
            "atlas_filter_key": meta.get("atlas_filter_key"),
            "palette_key": meta.get("palette_key"),
            "framework_page": meta.get("framework_page"),
            "description": meta["description"],
            "count_unit": (
                meta.get("count_unit")
                or (
                    "sources"
                    if meta["entity_id"] == "scholarly_record"
                    else "datasets"
                    if meta["entity_id"] == "canonical_dataset"
                    else "contexts"
                    if meta["entity_id"] == "evaluation_context"
                    else "pipelines"
                    if meta["entity_id"] == "reporting_pipeline"
                    else "evidence records"
                    if meta["entity_id"] == "evidence"
                    else "protocols"
                )
            ),
            "values": values_out,
        })

    matrix_bands = _build_matrix_bands(
        curated["matrix_bands"],
        curated.get("display_vocabularies") or {},
        curated["vocabularies"],
        protocols,
    )
    metric_hierarchy = _build_metric_hierarchy(
        protocols, curated.get("framework_metric_links") or {}
    )
    examples = _build_examples(
        curated.get("examples") or [],
        protocols,
        papers,
        reporting_pipelines,
    )

    return {
        "schema_version": curated["schema_version"],
        "generated_at": generated_at,
        "summary": {
            "entities": len(entities),
            "vocabulary_groups": len(vocabularies),
            "vocabulary_terms": total_terms,
            "matrix_bands": len(matrix_bands),
            "reported_metric_names": len({
                (row.get("metric_reported") or "").strip()
                for row in protocols
                if (row.get("metric_reported") or "").strip()
            }),
            "canonical_metrics": len(metric_hierarchy["canonical_metrics"]),
            "wide_display_families": len(metric_hierarchy["wide_display_families"]),
        },
        "entities": entities,
        "matrix_bands": matrix_bands,
        "vocabularies": vocabularies,
        "metric_hierarchy": metric_hierarchy,
        "examples": examples,
    }
