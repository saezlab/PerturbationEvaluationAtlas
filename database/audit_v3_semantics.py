#!/usr/bin/env python3
"""Audit the semantic coherence and evidence coverage of every v3 protocol.

This is deliberately separate from ``audit_v3_migration.py``.  The migration
audit proves lossless conversion from v2.2; this audit checks whether each
resulting v3 AtomicProtocol is scientifically coherent, evidence-linked, and
has a completed code-review outcome.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parent
if str(ROOT.parent) not in sys.path:
    sys.path.insert(0, str(ROOT.parent))

from database.build import (
    V3_CELL_SAMPLE_SIZE_N_ALLOWED,
    V3_CELL_SAMPLE_SIZE_N_REQUIRED,
    V3_CELL_SAMPLE_SIZE_POLICIES,
    V3_CELL_SAMPLE_SIZE_SUBSTANTIVE_POLICIES,
    V3_COMPARISON_AXES,
    V3_DE_JOINT_MULTICLASS_METRICS,
    V3_DE_POLARITY_REQUIRED_METRICS,
    V3_DE_TARGET_CLASSES,
    V3_DISCREPANCY_KINDS,
    V3_DISCREPANCY_RANKING_IMPACTS,
    V3_DISCRIMINATION_CANDIDATE_POOLS,
    V3_DISCRIMINATION_DISTANCE_METRICS,
    V3_DISCRIMINATION_METRICS,
    V3_DISCRIMINATION_RANK_DENOMINATORS,
    V3_DISCRIMINATION_TIE_HANDLINGS,
    V3_REFERENCE_MATCHING_FACTORS,
    V3_REFERENCE_MATCHING_POLICIES,
    V3_REFERENCE_PAIRINGS,
    V3_REFERENCE_SAMPLINGS,
)

DATA_DIR = ROOT / "records"
OUTPUT = ROOT / "audit_outputs" / "protocol_semantic_review.csv"
REPORT = ROOT / "V3_SEMANTIC_REVIEW.md"
CODE_AUDIT = ROOT / "code_evidence_verification.csv"

FIELDS = [
    "protocol_id",
    "paper",
    "semantic_review_status",
    "evidence_review",
    "representation_review",
    "feature_review",
    "target_policy_review",
    "cell_sample_size_review",
    "reference_construction_review",
    "metric_review",
    "cross_perturbation_review",
    "code_review",
    "reporting_review",
    "notes",
]

FAMILY_POPULATIONS = {
    "centroid": {"pseudobulk", "gene_var", "gene_other_stat"},
    "marginal_distribution": {"single_cell"},
    "joint_distribution": {"single_cell"},
    "differential_expression": {"differential_expression"},
    "composition": {"cell_composition"},
}

CROSS_METHODS = {
    "perturbation_discrimination": {
        "observed_query_rank",
        "predicted_query_rank",
        "unspecified_query_rank",
    },
    "relational_structure": {
        "neighborhood_agreement",
        "reference_cluster_assignment_agreement",
        "independent_partition_agreement",
        "similarity_matrix_agreement",
    },
    "effect_size": {"cross_perturbation_effect_size_agreement"},
    "hit_retrieval": {"perturbation_hit_retrieval"},
}

# These five protocols were inspected manually because a conservative token
# check cannot recover their metric name verbatim from the cited excerpt.  The
# cited source still establishes the construction, as summarized here.
MANUALLY_REVIEWED_EVIDENCE = {
    "state__de_lfc_spearman": "DE evidence lists the LFC-rank metric and its Wilcoxon/BH construction.",
    "mejjadScDisentangleSequentialDisentanglement2026__r2_topk_de": "The shared top-K panel explicitly lists R2.",
    "mejjadScDisentangleSequentialDisentanglement2026__norman_r2_topk_de": "The Norman panel explicitly lists R2.",
    "millerDeepLearningPerturbation2026__r2_control_all": "The metric panel lists R2 and the linked reference evidence defines control centering.",
    "cradleVAE__ate_r2_all": "The evaluation evidence explicitly lists R-square for average treatment effects.",
}


def has_explicit_de_transition(block: dict[str, Any]) -> bool:
    """Recognize ordered source-backed transitions into a DE/effect representation."""
    if block["input_state"]["population"] == "differential_expression":
        return True
    for step in block["steps"]:
        if step["operation"] == "compute_differential_expression":
            return True
        if (
            step["operation"] in {"subtract_reference", "other"}
            and str(step.get("details", "")).strip()
            and step.get("evidence")
        ):
            return True
    return False

TOKEN_STOP = {
    "absolute", "accuracy", "area", "average", "cell", "cells", "coefficient",
    "correlation", "distance", "error", "gene", "genes", "mean", "metric",
    "normalized", "over", "per", "rank", "ranking", "root", "score",
    "similarity", "squared", "test", "under", "weighted",
}


def semantic_tokens(protocol: dict[str, Any]) -> set[str]:
    disc = protocol.get("perturbation_discrimination") or {}
    de_def = protocol.get("de_definition") or {}
    text = " ".join([
        str(protocol.get("metric_reported", "")),
        str(protocol.get("metric_canonical", "")),
        str(disc.get("distance_metric", "")) if isinstance(disc, dict) else "",
        str(de_def.get("target_class", "")) if isinstance(de_def, dict) else "",
    ]).lower()
    return {
        token
        for token in re.findall(r"[a-z0-9]+", text)
        if len(token) > 2 and token not in TOKEN_STOP
    }


def review_protocol(
    *,
    citekey: str,
    protocol: dict[str, Any],
    evidence: dict[str, dict[str, Any]],
    pipelines: list[dict[str, Any]],
    metrics: dict[str, dict[str, Any]],
    supported_code: set[str],
) -> dict[str, str]:
    protocol_id = f"{citekey}__{protocol['id']}"
    issues: list[str] = []
    notes: list[str] = []

    # Evidence must be directly linked and contain enough source material to
    # audit the interpretation without relying on an unreferenced paper-level
    # assertion.
    linked = [evidence.get(item) for item in protocol.get("evidence", [])]
    evidence_ok = bool(linked) and all(item is not None for item in linked)
    if evidence_ok:
        evidence_ok = all(
            str(item.get("excerpt", "")).strip()
            and str(item.get("interpretation", "")).strip()
            for item in linked
            if item is not None
        )
    if not evidence_ok:
        issues.append("evidence:missing_or_sparse")
    else:
        evidence_text = " ".join(
            str(item.get(field, ""))
            for item in linked
            if item is not None
            for field in ("excerpt", "interpretation", "locator")
        ).lower() + " " + str(protocol.get("details", "")).lower()
        tokens = semantic_tokens(protocol)
        if tokens and not any(token in evidence_text for token in tokens):
            if protocol_id in MANUALLY_REVIEWED_EVIDENCE:
                notes.append(MANUALLY_REVIEWED_EVIDENCE[protocol_id])
            else:
                issues.append("evidence:no_metric_semantic_anchor")

    observed = protocol["observed_representation"]
    predicted = protocol["predicted_representation"]
    observed_output = observed["output"]
    predicted_output = predicted["output"]
    cross_arm_fm_scalar = (
        predicted_output == {"population": "pseudobulk", "space": "foundation_model"}
        and protocol.get("metric_canonical") in {"spearman", "pearson", "kendall"}
        and (
            protocol.get("cross_perturbation_group") == "effect_size"
            or protocol.get("comparison_axis") == "other"
        )
    )
    representation_ok = True
    if observed_output != predicted_output and not cross_arm_fm_scalar:
        representation_ok = False
        issues.append("representation:incomparable_outputs")
    population = observed_output["population"]
    space = observed_output["space"]
    for side_name, block in (("observed", observed), ("predicted", predicted)):
        side_output = block["output"]
        side_population = side_output["population"]
        side_space = side_output["space"]
        operations = [step["operation"] for step in block["steps"]]
        if side_population == "gene_var" and "compute_gene_variance" not in operations:
            representation_ok = False
            issues.append(f"representation:{side_name}_missing_variance_step")
        if (
            side_population == "gene_other_stat"
            and block["input_state"]["population"] != "gene_other_stat"
            and "compute_gene_other_stat" not in operations
        ):
            representation_ok = False
            issues.append(f"representation:{side_name}_missing_other_stat_step")
        if (
            side_population == "cell_composition"
            and block["input_state"]["population"] != "cell_composition"
            and "compute_cell_state_composition" not in operations
        ):
            representation_ok = False
            issues.append(f"representation:{side_name}_missing_composition_step")
        if (
            side_population == "differential_expression"
            and not has_explicit_de_transition(block)
        ):
            representation_ok = False
            issues.append(f"representation:{side_name}_missing_de_step")
        if (
            side_space not in {"gene_expression", "not_applicable", block["input_state"]["space"]}
            and "embed" not in operations
            and not (side_population == "cell_composition" and "compute_cell_state_composition" in operations)
        ):
            representation_ok = False
            issues.append(f"representation:{side_name}_missing_embedding_step")
        if block["pipeline_completeness"] == "partial" and not (
            block.get("details") or block.get("evidence")
        ):
            representation_ok = False
            issues.append(f"representation:{side_name}_unexplained_partial")

    obs_sub_refs = {
        step.get("reference_population")
        for step in observed["steps"]
        if step.get("operation") == "subtract_reference"
    }
    pred_sub_refs = {
        step.get("reference_population")
        for step in predicted["steps"]
        if step.get("operation") == "subtract_reference"
    }
    pred_ops = [step["operation"] for step in predicted["steps"]]
    pred_input_ref = predicted["input_state"].get("reference_population")
    if (
        not cross_arm_fm_scalar
        and "control" in obs_sub_refs
        and not pred_sub_refs
        and (not pred_input_ref or pred_input_ref == "none")
        and predicted["input_state"].get("expression_scale") != "not_applicable"
        and "compute_differential_expression" not in pred_ops
    ):
        representation_ok = False
        issues.append("representation:predicted_missing_control_reference_asymmetry")

    features = protocol["comparison_features"]
    weighting = protocol["feature_weighting"]
    feature_ok = True
    if features["feature_set"] == "deg" and not features.get("de_definition"):
        feature_ok = False
        issues.append("features:deg_without_definition")
    # ``all`` may still have an exact panel size (for example all 976 assayed
    # genes).  The v3 rule is only that the derived wide table must not turn
    # that count into a top-K bin.
    if features["feature_set"] != "deg" and features.get("feature_ranking_basis"):
        feature_ok = False
        issues.append("features:ranking_basis_without_deg")
    if weighting.get("scheme") == "unweighted" and weighting.get("weight_source"):
        feature_ok = False
        issues.append("weighting:unweighted_with_source")
    if weighting.get("scheme") == "weighted" and not weighting.get("weight_source"):
        feature_ok = False
        issues.append("weighting:weighted_without_source")
    tp_raw = features.get("target_gene_policy")
    tp = tp_raw if isinstance(tp_raw, dict) else {}
    target_policy = tp.get("policy")
    target_ok = target_policy in {
        "ordinary", "exclude_own_target", "exclude_all_panel_targets",
        "force_include_target", "not_applicable", "unspecified",
    }
    if not target_ok:
        issues.append("target_policy:missing_or_invalid")
    elif target_policy == "unspecified" and not tp.get("unresolved_reason"):
        target_ok = False
        issues.append("target_policy:unexplained_unspecified")
    elif target_policy != "unspecified" and "unresolved_reason" in tp:
        target_ok = False
        issues.append("target_policy:unexpected_unresolved_reason")
    if target_policy not in {"not_applicable", "unspecified"} and not tp.get("evidence"):
        target_ok = False
        issues.append("target_policy:missing_evidence")
    if tp.get("confidence") == "code_backed":
        target_code = [
            evidence.get(item) for item in tp.get("evidence", [])
        ]
        if not any(
            item and item.get("source_type") == "code"
            and item.get("commit") and item.get("file_path")
            for item in target_code
        ):
            target_ok = False
            issues.append("target_policy:code_backed_without_pinned_code")

    css_raw = protocol.get("cell_sample_size")
    css_ok = True
    if population == "single_cell" and not isinstance(css_raw, dict):
        css_ok = False
        issues.append("cell_sample_size:missing_on_sc")
    elif isinstance(css_raw, dict):
        css_policy = css_raw.get("policy")
        if css_policy not in V3_CELL_SAMPLE_SIZE_POLICIES:
            css_ok = False
            issues.append("cell_sample_size:invalid_policy")
        else:
            if css_policy == "unspecified" and not str(css_raw.get("unresolved_reason") or "").strip():
                css_ok = False
                issues.append("cell_sample_size:unexplained_unspecified")
            elif css_policy != "unspecified" and "unresolved_reason" in css_raw:
                css_ok = False
                issues.append("cell_sample_size:unexpected_unresolved_reason")
            if css_policy in V3_CELL_SAMPLE_SIZE_SUBSTANTIVE_POLICIES and not css_raw.get("evidence"):
                css_ok = False
                issues.append("cell_sample_size:missing_evidence")
            if "n_cells" in css_raw:
                n_val = css_raw["n_cells"]
                if (
                    css_policy not in V3_CELL_SAMPLE_SIZE_N_ALLOWED
                    or not isinstance(n_val, int)
                    or isinstance(n_val, bool)
                    or n_val <= 0
                ):
                    css_ok = False
                    issues.append("cell_sample_size:invalid_n_cells")
            elif css_policy in V3_CELL_SAMPLE_SIZE_N_REQUIRED:
                css_ok = False
                issues.append("cell_sample_size:missing_n_cells")
            if css_raw.get("confidence") == "code_backed":
                css_code = [evidence.get(item) for item in css_raw.get("evidence", [])]
                if not any(
                    item and item.get("source_type") == "code"
                    and item.get("commit") and item.get("file_path")
                    for item in css_code
                ):
                    css_ok = False
                    issues.append("cell_sample_size:code_backed_without_pinned_code")

    rc_raw = protocol.get("reference_construction")
    rc_ok = True
    ref_pop = protocol.get("reference_population")
    if "reference_details" in protocol:
        rc_ok = False
        issues.append("reference_construction:legacy_reference_details")
    if ref_pop == "none":
        if "reference_construction" in protocol:
            rc_ok = False
            issues.append("reference_construction:unexpected_on_none")
    elif not isinstance(rc_raw, dict):
        rc_ok = False
        issues.append("reference_construction:missing")
    else:
        mp = rc_raw.get("matching_policy")
        pr_pair = rc_raw.get("pairing")
        if mp not in V3_REFERENCE_MATCHING_POLICIES:
            rc_ok = False
            issues.append("reference_construction:invalid_matching_policy")
        if pr_pair not in V3_REFERENCE_PAIRINGS:
            rc_ok = False
            issues.append("reference_construction:invalid_pairing")
        if mp == "matched":
            factors = rc_raw.get("matching_factors")
            if (
                not isinstance(factors, list)
                or not factors
                or any(f not in V3_REFERENCE_MATCHING_FACTORS for f in factors)
                or len(set(factors)) != len(factors)
            ):
                rc_ok = False
                issues.append("reference_construction:invalid_matching_factors")
        elif "matching_factors" in rc_raw:
            rc_ok = False
            issues.append("reference_construction:unexpected_matching_factors")
        if "sampling" in rc_raw:
            samp = rc_raw["sampling"]
            if samp not in V3_REFERENCE_SAMPLINGS:
                rc_ok = False
                issues.append("reference_construction:invalid_sampling")
            elif samp == "fixed_count":
                sz = rc_raw.get("sample_size")
                if not isinstance(sz, int) or isinstance(sz, bool) or sz <= 0:
                    rc_ok = False
                    issues.append("reference_construction:invalid_sample_size")
            elif "sample_size" in rc_raw:
                rc_ok = False
                issues.append("reference_construction:unexpected_sample_size")
        elif "sample_size" in rc_raw:
            rc_ok = False
            issues.append("reference_construction:sample_size_without_sampling")
        any_unspec = mp == "unspecified" or pr_pair == "unspecified"
        if any_unspec and not str(rc_raw.get("unresolved_reason") or "").strip():
            rc_ok = False
            issues.append("reference_construction:unexplained_unspecified")
        elif not any_unspec and "unresolved_reason" in rc_raw:
            rc_ok = False
            issues.append("reference_construction:unexpected_unresolved_reason")
        if not rc_raw.get("evidence"):
            rc_ok = False
            issues.append("reference_construction:missing_evidence")
        if rc_raw.get("confidence") == "code_backed":
            rc_code = [evidence.get(item) for item in rc_raw.get("evidence", [])]
            if not any(
                item and item.get("source_type") == "code"
                and item.get("commit") and item.get("file_path")
                for item in rc_code
            ):
                rc_ok = False
                issues.append("reference_construction:code_backed_without_pinned_code")

    metric_ok = True
    metric_id = protocol["metric_canonical"]
    if "ranking_equivalence_family" in protocol:
        metric_ok = False
        issues.append("metric:retired_ranking_equivalence_family")
    if metric_id not in metrics:
        metric_ok = False
        issues.append("metric:unregistered")
    if population not in FAMILY_POPULATIONS.get(protocol["metric_family"], set()):
        metric_ok = False
        issues.append("metric:family_population_mismatch")
    de_raw = protocol.get("de_definition")
    if isinstance(de_raw, dict):
        tc = de_raw.get("target_class")
        if tc is not None:
            if tc not in V3_DE_TARGET_CLASSES or de_raw.get("evaluated_object") != "signed_classes":
                metric_ok = False
                issues.append("de:invalid_target_class")
            elif metric_id in V3_DE_JOINT_MULTICLASS_METRICS:
                metric_ok = False
                issues.append("de:target_class_on_joint_metric")
        elif (
            de_raw.get("evaluated_object") == "signed_classes"
            and metric_id in V3_DE_POLARITY_REQUIRED_METRICS
        ):
            metric_ok = False
            issues.append("de:missing_target_class")

    axis = protocol.get("comparison_axis")
    group = protocol.get("cross_perturbation_group")
    method = protocol.get("cross_perturbation_method")
    cross_ok = True
    if axis not in V3_COMPARISON_AXES:
        cross_ok = False
        issues.append("cross:invalid_comparison_axis")
    elif axis == "other" and not str(protocol.get("details") or "").strip():
        cross_ok = False
        issues.append("cross:other_axis_missing_details")
    if group is None and method is not None:
        cross_ok = False
        issues.append("cross:method_without_group")
    elif group is not None and method not in CROSS_METHODS.get(group, set()):
        cross_ok = False
        issues.append("cross:group_method_mismatch")
    if group == "hit_retrieval":
        if axis not in {"across_conditions", "across_conditions_per_feature"}:
            cross_ok = False
            issues.append("cross:hit_retrieval_axis_mismatch")
    elif group is not None:
        if axis != "across_conditions":
            cross_ok = False
            issues.append("cross:group_axis_mismatch")
    elif axis == "across_conditions":
        cross_ok = False
        issues.append("cross:across_conditions_without_group")
    if group == "perturbation_discrimination":
        pd_block = protocol.get("perturbation_discrimination")
        top_k_ok = (
            isinstance(pd_block, dict)
            and (
                (
                    protocol.get("metric_canonical") == "topk_retrieval_accuracy"
                    and isinstance(pd_block.get("top_k"), int)
                    and not isinstance(pd_block.get("top_k"), bool)
                    and pd_block["top_k"] > 0
                )
                or (
                    protocol.get("metric_canonical") != "topk_retrieval_accuracy"
                    and "top_k" not in pd_block
                )
            )
        )
        if (
            not isinstance(pd_block, dict)
            or pd_block.get("distance_metric") not in V3_DISCRIMINATION_DISTANCE_METRICS
            or pd_block.get("candidate_pool") not in V3_DISCRIMINATION_CANDIDATE_POOLS
            or pd_block.get("tie_handling") not in V3_DISCRIMINATION_TIE_HANDLINGS
            or pd_block.get("rank_denominator") not in V3_DISCRIMINATION_RANK_DENOMINATORS
            or protocol.get("metric_canonical") not in V3_DISCRIMINATION_METRICS
            or not top_k_ok
        ):
            cross_ok = False
            issues.append("cross:invalid_perturbation_discrimination")
    elif protocol.get("perturbation_discrimination") is not None:
        cross_ok = False
        issues.append("cross:unexpected_perturbation_discrimination")
    if group == "hit_retrieval":
        required_hit = {
            "hit_target", "hit_truth_source", "hit_truth_score_method",
            "hit_truth_resource", "hit_truth_rule", "hit_truth_threshold",
            "hit_truth_multiple_testing",
        }
        if not required_hit <= protocol.keys():
            cross_ok = False
            issues.append("cross:incomplete_hit_definition")

    review = protocol["code_review"]
    code_ok = True
    if review["outcome"] == "code_evidence_linked":
        code_ids = review.get("evidence", [])
        for evidence_id in code_ids:
            item = evidence.get(evidence_id)
            global_id = f"{citekey}__{evidence_id}"
            if not item or item.get("source_type") != "code" or global_id not in supported_code:
                code_ok = False
                issues.append("code:unverified_link")
                break
    else:
        if review.get("evidence") or not str(review.get("details", "")).strip():
            code_ok = False
            issues.append("code:unexplained_no_verifiable_code")
        paper_has_code = any(item.get("source_type") == "code" for item in evidence.values())
        details = str(review.get("details", "")).lower()
        if paper_has_code and "inspected" not in details:
            code_ok = False
            issues.append("code:paper_code_not_acknowledged")
    if "discrepancy" in review:
        if review["outcome"] != "code_evidence_linked":
            code_ok = False
            issues.append("code:discrepancy_without_code_review")
        else:
            disc = review["discrepancy"]
            if (
                not isinstance(disc, dict)
                or not disc.get("kinds")
                or any(k not in V3_DISCREPANCY_KINDS for k in disc.get("kinds", []))
                or disc.get("ranking_impact") not in V3_DISCREPANCY_RANKING_IMPACTS
                or not str(disc.get("summary", "")).strip()
            ):
                code_ok = False
                issues.append("code:invalid_discrepancy_metadata")
            else:
                disc_ids = disc.get("evidence", [])
                has_verified_code = any(
                    (evidence.get(eid) or {}).get("source_type") == "code"
                    and f"{citekey}__{eid}" in supported_code
                    for eid in disc_ids
                )
                if not disc_ids or not has_verified_code:
                    code_ok = False
                    issues.append("code:discrepancy_unverified_code")

    reporting = [item for item in pipelines if protocol["id"] in item["inputs"]]
    reporting_ok = all(item["status"] in {"encoded", "unresolved", "not_publicly_documented"} for item in reporting)
    if not reporting_ok:
        issues.append("reporting:invalid_status")

    return {
        "protocol_id": protocol_id,
        "paper": citekey,
        "semantic_review_status": "pass" if not issues else "review",
        "evidence_review": "pass" if evidence_ok and not any(x.startswith("evidence:") for x in issues) else "review",
        "representation_review": "pass" if representation_ok else "review",
        "feature_review": "pass" if feature_ok else "review",
        "target_policy_review": "pass" if target_ok else "review",
        "cell_sample_size_review": "pass" if css_ok else "review",
        "reference_construction_review": "pass" if rc_ok else "review",
        "metric_review": "pass" if metric_ok else "review",
        "cross_perturbation_review": "pass" if cross_ok else "review",
        "code_review": "pass" if code_ok else "review",
        "reporting_review": "pass" if reporting_ok else "review",
        "notes": "; ".join([*issues, *notes]),
    }


def main() -> None:
    metric_doc = yaml.safe_load((ROOT / "metric_registry.yaml").read_text())
    metrics = {item["id"]: item for item in metric_doc["metrics"]}
    with CODE_AUDIT.open(newline="") as handle:
        supported_code = {
            row["evidence_id"]
            for row in csv.DictReader(handle)
            if row["status"] == "supported_by_pinned_range"
        }

    rows: list[dict[str, str]] = []
    for path in sorted(DATA_DIR.glob("*.yaml")):
        document = yaml.safe_load(path.read_text())
        citekey = document["paper"]["citekey"]
        evidence = {item["id"]: item for item in document["evidence"]}
        pipelines = document.get("reporting_pipelines", [])
        for protocol in document["protocols"]:
            rows.append(
                review_protocol(
                    citekey=citekey,
                    protocol=protocol,
                    evidence=evidence,
                    pipelines=pipelines,
                    metrics=metrics,
                    supported_code=supported_code,
                )
            )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    status = Counter(row["semantic_review_status"] for row in rows)
    axes = Counter()
    cross = Counter()
    code = Counter()
    discrepancy_protocols = 0
    discrepancy_works: set[str] = set()
    discrepancy_kinds: Counter[str] = Counter()
    discrepancy_impacts: Counter[str] = Counter()
    manual = 0
    for path in sorted(DATA_DIR.glob("*.yaml")):
        document = yaml.safe_load(path.read_text())
        work_id = document["paper"]["work_id"]
        for protocol in document["protocols"]:
            axes[protocol.get("comparison_axis") or "missing"] += 1
            cross[protocol.get("cross_perturbation_group", "ordinary_per_case") or "unresolved"] += 1
            review = protocol["code_review"]
            code[review["outcome"]] += 1
            if review.get("discrepancy"):
                disc = review["discrepancy"]
                discrepancy_protocols += 1
                discrepancy_works.add(work_id)
                for kind in disc.get("kinds", []):
                    discrepancy_kinds[kind] += 1
                discrepancy_impacts[disc.get("ranking_impact", "")] += 1
            if f"{document['paper']['citekey']}__{protocol['id']}" in MANUALLY_REVIEWED_EVIDENCE:
                manual += 1

    review_rows = [row for row in rows if row["semantic_review_status"] != "pass"]
    report = [
        "# Ontology v3 semantic review",
        "",
        "This audit complements the mechanical migration audit. It reviews every",
        "AtomicProtocol for evidence coverage, observed/predicted representation",
        "coherence, feature, target-gene-policy and DE semantics, metric registry compatibility,",
        "cross-perturbation construction, mandatory code-review disposition, and",
        "ReportingPipeline linkage.",
        "",
        f"- AtomicProtocols reviewed: **{len(rows)}**",
        f"- Semantic review: **{status['pass']} pass**, **{status['review']} require review**",
        f"- Code-review outcomes: `{dict(code)}`",
        f"- Documented paper–code discrepancies: **{discrepancy_protocols} protocols across {len(discrepancy_works)} distinct works**",
        f"- Discrepancy kinds: `{dict(sorted(discrepancy_kinds.items()))}`",
        f"- Discrepancy ranking impact: `{dict(sorted(discrepancy_impacts.items()))}`",
        f"- Comparison axis distribution: `{dict(sorted(axes.items()))}`",
        f"- Cross-perturbation classification: `{dict(cross)}`",
        f"- Conservative evidence-token exceptions manually adjudicated: **{manual}**",
        "",
        "The audit validates the ontology-level scientific construction against the",
        "curated evidence and pinned code records. It does not claim that partial",
        "representation pipelines are complete: those remain explicitly `partial`",
        "until a source establishes every preprocessing step for that protocol.",
        "",
        "## Rows requiring review",
        "",
    ]
    if review_rows:
        report.extend(
            f"- `{row['protocol_id']}`: {row['notes']}" for row in review_rows
        )
    else:
        report.append("None.")
    REPORT.write_text("\n".join(report) + "\n")
    print(
        f"Semantically reviewed {len(rows)} protocols: "
        f"{status['pass']} pass, {status['review']} require review"
    )


if __name__ == "__main__":
    main()
