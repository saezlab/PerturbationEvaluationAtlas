#!/usr/bin/env python3
"""Validate the calibration pilot and generate linked public CSV tables."""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from functools import cache
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml

try:
    from database.literature_registry import load_public_catalog
except ModuleNotFoundError:  # Direct execution: python database/build.py
    from literature_registry import load_public_catalog


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "records"
OUTPUT_DIR = ROOT.parent / "data"
DATASET_DIR = ROOT / "datasets"
REPORTING_TIERS_PATH = ROOT / "reporting_tiers.yaml"
PROVISIONAL_DATASETS_PATH = ROOT / "provisional_datasets.yaml"
WORK_REGISTRY_PATH = ROOT / "work_registry.json"

POPULATIONS = {
    "pseudobulk",
    "single_cell",
    "differential_expression",
    "cell_composition",
    "gene_var",
    "gene_other_stat",
}
LEGACY_POPULATIONS = {"SC", "PBULK", "VAR", "DE", "COMP"}
METRIC_FAMILIES = {
    "centroid",
    "marginal_distribution",
    "joint_distribution",
    "differential_expression",
    "composition",
}
CENTERING = {
    "uncentered",
    "control-centered",
    "pert-centered",
    "control-logfc",
    "control-ratio",
    "other",
}
REFERENCE_BASES = {
    "none",
    "control",
    "training_perturbations",
    "additive_single_perturbations",
    "other",
}
FEATURE_SETS = {
    "All",
    "HVG",
    "HEG",
    "DEG-significance",
    "DEG-effect",
    "Curated",
    "Other",
}
FEATURE_K_BINS = {
    "1-50",
    "51-250",
    "251-1000",
    ">1000",
    "variable",
    "truth-set-sized",
}
REPORTING_TIERS = {"main", "supplementary"}
SPACES = {
    "gene_expression",
    "pca",
    "nonlinear_latent",
    "foundation_model",
    "biological_program",
    "other",
    "not_applicable",
}
LEGACY_SPACES = {"GEX", "PCA", "NLE", "FM", "BIO", "OTHER", "NR"}
CONFIDENCE = {"explicit", "code_backed", "inferred", "uncertain"}
EVIDENCE_SOURCE_TYPES = {
    "paper",
    "supplement",
    "code",
    "project_documentation",
    "dataset",
}
RESPONSE_TRANSFORMS = {"none", "absolute"}
EVALUATION_SAMPLING = {"all_pairs", "non_de_downsampled", "other"}
SUBSET_SCOPES = {"complete", "selected", "unknown"}
FEATURE_WEIGHTINGS = {"uniform", "continuous_DE", "continuous_effect"}
DE_OBJECTS = {"continuous", "rank", "set", "class"}
DE_EVIDENCE = {"LFC", "statistic", "significance", "signed_score", "mixed"}
DE_CALLING = {"none", "threshold", "top_k", "threshold_then_top_k"}
POST_METRIC_OPERATIONS = {"baseline_normalization", "aggregation"}
POST_METRIC_STATUSES = {
    "encoded",
    "not_applicable",
    "unresolved",
    "not_publicly_documented",
}
INTERVENTION_MECHANISM_PARENT: dict[str, str | None] = {
    "crispri": "genetic",
    "crispra": "genetic",
    "crispr_ko": "genetic",
    "rna_knockdown": "genetic",
    "orf_overexpression": "genetic",
    "engineered_or_coding_variant": "genetic",
    "small_molecule": "chemical",
    "cytokine_or_ligand": "biological",
    "antibody": "biological",
    "infection_or_microbial_stimulus": "biological",
    "differentiation_or_disease_state": None,
    "unperturbed_reference": None,
    "unspecified": None,
}
INTERVENTION_MECHANISMS = set(INTERVENTION_MECHANISM_PARENT)
DEPRECATED_DATASET_FIELDS = {
    "perturbation_modalities",
    "named_subsets",
    "used_by_papers",
    "collection_id",
    "related_datasets",
}
CROSS_PERTURBATION_GROUPS = {
    "perturbation_discrimination",
    "relational_structure",
    "effect_size",
    "hit_retrieval",
}
CROSS_PERTURBATION_METHODS = {
    "observed_query_rank",
    "predicted_query_rank",
    "neighborhood_agreement",
    "cluster_agreement",
    "ranking_agreement",
    "similarity_matrix_agreement",
    "cross_perturbation_effect_size_agreement",
    "hit_ranking",
    "pooled_vector_agreement",
}
HIT_TARGETS = {
    "gene_set_upregulation",
    "gene_set_downregulation",
    "other",
}
HIT_TRUTH_SOURCES = {
    "observed_test_data",
    "external_measurement",
    "curated_labels",
    "other",
}
HIT_TRUTH_SCORE_METHODS = {
    "aucell",
    "direct_measurement",
    "gsea",
    "ora",
    "scanpy_score_genes",
    "ulm",
    "waggr",
    "other",
}
HIT_TRUTH_RULES = {
    "top_k",
    "top_fraction",
    "bottom_k",
    "bottom_fraction",
    "p_value",
    "adjusted_p_value",
    "effect_threshold",
    "median_mad",
    "combined",
    "other",
}
HIT_TRUTH_MULTIPLE_TESTING = {
    "not_applicable",
    "none",
    "benjamini_hochberg",
    "bonferroni",
    "other",
    "unknown",
}
GENERALIZATION_TARGETS = {
    "unseen_perturbation",
    "unseen_combination",
    "unseen_context",
    "unseen_dose",
    "unseen_time",
    "mixed",
}
INTERVENTION_COMPONENT_KINDS = {"genetic", "chemical", "biological"}
TARGET_CONTEXT_DATA_VALUES = {
    "no_target_context_data",
    "controls_only",
    "perturbation_responses_available",
}
ORDERED_AXIS_GENERALIZATION = {
    "interpolation",
    "extrapolation",
    "position_unspecified",
}
PLACEHOLDER_DATASETS = {
    "perturbench_benchmark_suite",
    "scperturbench_12_context_generalization_datasets",
    "scperturbench_17_perturbation_generalization_datasets",
}
REFERENCE_SCOPES = {
    "perturbation",
    "dataset",
    "metric",
    "global",
    "other",
}
NEGATIVE_REFERENCES = {
    "no_change",
    "training_perturbation_mean",
    "additive_single_perturbations",
    "random",
    "other",
}
POSITIVE_REFERENCES = {
    "theoretical_optimum",
    "technical_duplicate",
    "interpolated_technical_duplicate",
    "bootstrap_replicate",
    "other",
}
NORMALIZATION_FORMULAS = {
    "difference_from_baseline",
    "ratio_to_baseline",
    "fraction_of_reference_gap",
    "z_score",
    "other",
}
SCORE_ORIENTATIONS = {"higher_is_better", "lower_is_better"}
CLIPPING_RULES = {"none", "lower", "upper", "both", "other"}
INVALID_CASE_HANDLING = {
    "not_applicable",
    "exclude",
    "set_missing",
    "fallback_to_raw",
    "other",
}
AGGREGATION_UNITS = {
    "gene",
    "perturbation",
    "context",
    "dataset",
    "metric",
    "fold",
    "seed",
    "resample",
    "replicate",
    "other",
}
AGGREGATION_FUNCTIONS = {
    "mean",
    "median",
    "weighted_mean",
    "sum",
    "mean_rank",
    "median_rank",
    "composite",
    "other",
}
UNWEIGHTED_AGGREGATION_FUNCTIONS = {
    "mean",
    "median",
    "sum",
    "mean_rank",
    "median_rank",
}
AGGREGATION_WEIGHT_SOURCES = {
    "cell_count",
    "observed_perturbation_strength",
    "reliability",
    "prespecified",
    "other",
    "unknown",
}

PROTOCOL_FIELDS = [
    "protocol_id",
    "work_id",
    "paper",
    "role",
    "coverage",
    "reporting_tiers",
    "contexts",
    "datasets",
    "datasets_reported",
    "dataset_identity_relations",
    "intervention_compositions",
    "intervention_mechanisms",
    "target_context_data",
    "target_context_combination_component_support",
    "dose_generalization",
    "time_generalization",
    "composition_reporting",
    "split_provenance",
    "external_training_provenance",
    "context_details",
    "evaluation_sampling",
    "normalization",
    "population",
    "metric_family",
    "centering",
    "response_transform",
    "reference_basis",
    "reference_details",
    "feature_set",
    "feature_ranking",
    "feature_k",
    "feature_k_bin",
    "space",
    "space_method",
    "weighting",
    "weight_source",
    "weight_reference",
    "weight_data",
    "weight_transform",
    "metric_reported",
    "metric_canonical",
    "ranking_equivalence_family",
    "cross_perturbation_group",
    "cross_perturbation_method",
    "hit_target",
    "hit_truth_source",
    "hit_truth_score_method",
    "hit_truth_resource",
    "hit_truth_rule",
    "hit_truth_threshold",
    "hit_truth_multiple_testing",
    "de_object",
    "de_evidence",
    "de_calling",
    "post_metric_steps",
    "post_metric_status",
    "post_metric_summary",
    "matrix_column",
    "confidence",
    "evidence_ids",
    "details",
]

SUMMARY_FIELDS = [
    "summary_id",
    "work_id",
    "paper",
    "role",
    "label",
    "input_protocol_ids",
    "post_metric_steps",
    "post_metric_summary",
    "confidence",
    "evidence_ids",
    "details",
]

EVIDENCE_FIELDS = [
    "evidence_id",
    "work_id",
    "source_work_id",
    "paper",
    "source_type",
    "source_url",
    "external_only_reason",
    "document_sha256",
    "line_start",
    "line_end",
    "locator",
    "excerpt",
    "interpretation",
    "repo_url",
    "commit",
    "file_path",
    "permalink",
    "protocol_ids",
    "context_ids",
    "summary_ids",
]

PROTOCOL_CONTEXT_FIELDS = [
    "protocol_context_id",
    "protocol_id",
    "work_id",
    "paper",
    "role",
    "context_id",
    "dataset",
    "dataset_reported",
    "dataset_identity_relation",
    "dataset_identity_details",
    "subset_scope",
    "subset_details",
    "intervention_compositions",
    "intervention_mechanisms",
    "intervention_mechanism_compositions",
    "target_context_data",
    "target_context_combination_component_support",
    "dose_generalization",
    "time_generalization",
    "composition_reporting",
    "split_provenance",
    "external_training_provenance",
    "evaluation_sampling",
    "reporting_tier",
    "reporting_tier_evidence_ids",
    "reporting_tier_details",
    "evidence_ids",
    "details",
]


def fail(message: str) -> None:
    raise ValueError(message)


def joined(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return ";".join(str(item) for item in value)
    return str(value)


def compact_json(value: Any) -> str:
    """Serialize structured context fields deterministically for CSV/JSON export."""
    if value is None:
        return ""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def combined_intervention_compositions(contexts: list[dict[str, Any]]) -> list[dict[str, int]]:
    result: list[dict[str, int]] = []
    seen: set[str] = set()
    for context in contexts:
        for composition in context["intervention_compositions"]:
            signature = compact_json(composition)
            if signature not in seen:
                result.append(composition)
                seen.add(signature)
    return result


def combined_structured_context_values(
    contexts: list[dict[str, Any]], field: str
) -> str:
    values = sorted({
        compact_json(context[field]) for context in contexts if context.get(field) is not None
    })
    return joined(values)


def validate_evidence(item: dict[str, Any], *, path: Path) -> None:
    """Require enough provenance for a public evidence record to be auditable."""
    required = {"id", "source_type", "excerpt", "interpretation"}
    missing = sorted(key for key in required if not item.get(key))
    if missing:
        fail(f"{path}: evidence {item.get('id', '<missing>')} missing {missing}")

    evidence_id = item["id"]
    source_type = item["source_type"]
    if source_type not in EVIDENCE_SOURCE_TYPES:
        fail(f"{path}: evidence {evidence_id} invalid source_type {source_type!r}")

    if source_type == "code":
        code_fields = ("repo_url", "commit", "file_path", "permalink")
        missing_code = [key for key in code_fields if not item.get(key)]
        if missing_code:
            fail(f"{path}: code evidence {evidence_id} missing {missing_code}")
        commit = str(item["commit"])
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            fail(f"{path}: code evidence {evidence_id} requires a full commit SHA")
        if commit not in str(item["permalink"]):
            fail(
                f"{path}: code evidence {evidence_id} permalink is not pinned "
                "to its declared commit"
            )
        return

    if not item.get("source_url"):
        fail(f"{path}: evidence {evidence_id} requires source_url")
    if not item.get("locator"):
        fail(f"{path}: evidence {evidence_id} requires locator")

    if source_type in {"project_documentation", "dataset"}:
        return

    anchored = all(
        item.get(key) not in {None, ""}
        for key in ("document_sha256", "line_start", "line_end")
    )
    external_only = bool(item.get("external_only_reason"))
    if not anchored and not external_only:
        fail(
            f"{path}: evidence {evidence_id} requires a canonical document hash "
            "and line range, or an explicit external_only_reason"
        )
    if anchored:
        if not re.fullmatch(r"[0-9a-f]{64}", str(item["document_sha256"])):
            fail(f"{path}: evidence {evidence_id} has invalid document_sha256")
        if not isinstance(item["line_start"], int) or not isinstance(
            item["line_end"], int
        ):
            fail(f"{path}: evidence {evidence_id} line anchors must be integers")
        if item["line_start"] < 1 or item["line_end"] < item["line_start"]:
            fail(f"{path}: evidence {evidence_id} has invalid line range")


def _publication_identifiers(value: str | None) -> set[str]:
    """Extract stable DOI/arXiv identities from a publication URL or DOI."""
    normalized = unquote(value or "").casefold()
    identifiers: set[str] = set()
    for match in re.findall(r"10\.\d{4,9}/[^\s?#<>\"']+", normalized):
        doi = match.rstrip("/.,);]")
        for suffix in (".full.pdf", ".pdf"):
            if doi.endswith(suffix):
                doi = doi[: -len(suffix)]
        if doi.startswith(("10.1101/", "10.64898/")):
            doi = re.sub(r"v\d+$", "", doi)
        if doi.startswith("10.48550/arxiv."):
            arxiv_id = re.sub(r"v\d+$", "", doi.split("arxiv.", 1)[1])
            identifiers.add(f"arxiv:{arxiv_id}")
        else:
            identifiers.add(f"doi:{doi}")
    for arxiv_id in re.findall(
        r"arxiv(?:\.org/(?:abs|pdf)/|:|\.)(\d{4}\.\d{4,5})(?:v\d+)?",
        normalized,
    ):
        identifiers.add(f"arxiv:{arxiv_id}")
    return identifiers


def validate_evidence_source_identity(
    item: dict[str, Any],
    *,
    paper_work_id: str,
    literature: Any,
    path: Path,
) -> None:
    """Ensure an anchored evidence URL identifies its immutable document's work."""
    document_sha256 = item.get("document_sha256")
    if not document_sha256:
        return
    evidence_id = item.get("id", "<missing>")
    source_work_id = item.get("source_work_id", paper_work_id)
    try:
        work = literature.work(source_work_id)
    except Exception as error:
        fail(
            f"{path}: evidence {evidence_id} has unknown source_work_id "
            f"{source_work_id!r}: {error}"
        )
    document = next(
        (
            candidate
            for candidate in work.documents
            if candidate.get("sha256") == document_sha256
        ),
        None,
    )
    if document is None:
        fail(
            f"{path}: evidence {evidence_id} document {document_sha256} does not "
            f"belong to source_work_id {source_work_id}"
        )

    evidence_identifiers = _publication_identifiers(item.get("source_url"))
    canonical_identifiers: set[str] = set()
    for value in (work.doi, work.url, document.get("source_url")):
        canonical_identifiers.update(_publication_identifiers(value))
    if (
        evidence_identifiers
        and canonical_identifiers
        and evidence_identifiers.isdisjoint(canonical_identifiers)
    ):
        fail(
            f"{path}: evidence {evidence_id} source_url identifies "
            f"{sorted(evidence_identifiers)}, but source_work_id {source_work_id} "
            f"and document {document_sha256} identify "
            f"{sorted(canonical_identifiers)}"
        )


def metric_family(protocol: dict[str, Any]) -> str:
    """Resolve the manuscript-level object compared by an atomic protocol."""
    explicit = protocol.get("metric_family")
    if explicit:
        return explicit
    return {
        "PBULK": "centroid",
        "VAR": "centroid",
        "DE": "differential_expression",
        "COMP": "composition",
        "pseudobulk": "centroid",
        "gene_var": "centroid",
        "gene_other_stat": "centroid",
        "differential_expression": "differential_expression",
        "cell_composition": "composition",
    }[protocol["population"]]


def reference_basis(protocol: dict[str, Any]) -> str:
    """Resolve the controlled reference category while preserving exact details."""
    explicit = protocol.get("reference_basis")
    if explicit:
        return explicit
    if protocol["centering"] in {
        "control-centered",
        "control-logfc",
        "control-ratio",
    }:
        return "control"
    if protocol["centering"] == "pert-centered":
        return "training_perturbations"
    if protocol.get("reference_details"):
        return "control"
    return "none"


def validate_dataset_record(record: dict[str, Any], *, path: Path) -> None:
    """Validate the strict dataset-catalog v3 schema used by canonical records."""
    record_kind = record.get("record_kind", "dataset")
    if record_kind not in {"dataset", "collection"}:
        fail(f"{path}: record_kind must be 'dataset' or 'collection'")
    for identifier in record.get("identifiers", []):
        required_identifier = {"identifier", "relation", "details", "evidence_urls"}
        missing_identifier = sorted(required_identifier - identifier.keys())
        if missing_identifier:
            fail(
                f"{path}: dataset alias {identifier.get('identifier', '<missing>')} "
                f"missing {missing_identifier}"
            )
        if identifier["relation"] != "alias_of":
            fail(f"{path}: dataset aliases must use relation 'alias_of'")
        if not identifier["details"]:
            fail(f"{path}: dataset alias requires explanatory details")
        evidence_urls = identifier["evidence_urls"]
        if (
            not isinstance(evidence_urls, list)
            or not evidence_urls
            or not all(
                isinstance(item, str) and item.startswith(("https://", "http://"))
                for item in evidence_urls
            )
        ):
            fail(f"{path}: dataset alias requires public evidence_urls")
        source_work_ids = identifier.get("source_work_ids")
        if source_work_ids is not None and (
            not isinstance(source_work_ids, list)
            or not source_work_ids
            or not all(isinstance(item, str) and item for item in source_work_ids)
        ):
            fail(f"{path}: source_work_ids must be a non-empty list when provided")
    if record.get("schema_version", 1) == 1:
        return
    if record.get("schema_version") != 3:
        fail(f"{path}: unsupported dataset schema_version (expected 3)")

    deprecated = sorted(DEPRECATED_DATASET_FIELDS & record.keys())
    if deprecated:
        fail(f"{path}: dataset record retains deprecated fields {deprecated}")

    required = {
        "slug",
        "short_name",
        "name",
        "status",
        "source_year",
        "organism_taxonomy_ids",
        "intervention_mechanisms",
        "cell_system",
        "originating_papers",
        "source_urls",
    }
    missing = sorted(required - record.keys())
    if missing:
        fail(f"{path}: reconciled dataset record missing {missing}")
    if record["status"] != "canonical":
        fail(f"{path}: reconciled dataset status must be 'canonical'")
    if not all(
        isinstance(record[key], str) and record[key].strip()
        for key in ("slug", "short_name", "name", "cell_system")
    ):
        fail(f"{path}: dataset names and cell_system must be non-empty strings")

    year = record["source_year"]
    if year is not None and (
        not isinstance(year, int) or not 1900 <= year <= 2100
    ):
        fail(f"{path}: source_year must be a four-digit year or null")

    organisms = record["organism_taxonomy_ids"]
    if not isinstance(organisms, list) or not organisms or not all(
        isinstance(item, int) and item > 0 for item in organisms
    ):
        fail(f"{path}: organism_taxonomy_ids must be positive NCBI Taxonomy IDs")
    mechanisms = record["intervention_mechanisms"]
    if (
        not isinstance(mechanisms, list)
        or not mechanisms
        or not all(isinstance(item, str) for item in mechanisms)
    ):
        fail(f"{path}: intervention_mechanisms must be a non-empty list")
    if len(mechanisms) != len(set(mechanisms)):
        fail(f"{path}: intervention_mechanisms contains duplicate values")
    unknown_mechanisms = set(mechanisms) - INTERVENTION_MECHANISMS
    if unknown_mechanisms:
        fail(f"{path}: unknown intervention mechanisms {sorted(unknown_mechanisms)}")
    source_urls = record["source_urls"]
    if not isinstance(source_urls, list) or not source_urls or not all(
        isinstance(item, str) and item.startswith(("https://", "http://"))
        for item in source_urls
    ):
        fail(f"{path}: source_urls must contain public URLs")

    collection_fields = {
        "constituent_dataset_ids",
        "constituent_scope",
        "collection_details",
    }
    if record_kind == "dataset":
        unexpected_collection = sorted(collection_fields & record.keys())
        if unexpected_collection:
            fail(
                f"{path}: dataset record cannot declare collection fields "
                f"{unexpected_collection}"
            )
    else:
        required_collection = {
            "constituent_dataset_ids",
            "constituent_scope",
            "collection_details",
        }
        missing_collection = sorted(required_collection - record.keys())
        if missing_collection:
            fail(f"{path}: dataset collection missing {missing_collection}")
        constituents = record["constituent_dataset_ids"]
        if (
            not isinstance(constituents, list)
            or len(constituents) != len(set(constituents))
            or not all(isinstance(item, str) and item for item in constituents)
        ):
            fail(f"{path}: constituent_dataset_ids must be a unique list")
        if record["constituent_scope"] not in {"complete", "partial"}:
            fail(f"{path}: constituent_scope must be 'complete' or 'partial'")
        if record["constituent_scope"] == "complete" and not constituents:
            fail(f"{path}: a complete collection must list its constituents")
        if not isinstance(record["collection_details"], str) or not record[
            "collection_details"
        ].strip():
            fail(f"{path}: collection_details must be a non-empty string")


def load_dataset_identifier_map() -> dict[str, dict[str, Any]]:
    """Load canonical dataset identities and source-reported identifier relations."""
    result: dict[str, dict[str, Any]] = {}
    records = []
    for path in sorted(DATASET_DIR.glob("*.yaml")):
        record = yaml.safe_load(path.read_text())
        validate_dataset_record(record, path=path)
        records.append((path, record))

    records_by_slug: dict[str, dict[str, Any]] = {}
    for path, record in records:
        slug = record["slug"]
        if slug in records_by_slug:
            fail(f"{path}: duplicate canonical dataset slug {slug!r}")
        records_by_slug[slug] = record
    for path, record in records:
        if record.get("record_kind", "dataset") != "collection":
            continue
        constituent_mechanisms: set[str] = set()
        for constituent in record["constituent_dataset_ids"]:
            target = records_by_slug.get(constituent)
            if target is None:
                fail(f"{path}: unknown constituent dataset {constituent!r}")
            if target.get("record_kind", "dataset") != "dataset":
                fail(f"{path}: collection constituents must be datasets")
            constituent_mechanisms.update(target.get("intervention_mechanisms", []))
        if record.get("constituent_scope") == "complete":
            declared_mechanisms = set(record.get("intervention_mechanisms", []))
            if declared_mechanisms != constituent_mechanisms:
                fail(
                    f"{path}: complete collection intervention_mechanisms "
                    f"{sorted(declared_mechanisms)} must match constituent union "
                    f"{sorted(constituent_mechanisms)}"
                )

    for path, record in records:
        canonical = record["slug"]
        record_kind = record.get("record_kind", "dataset")
        mechanisms = list(record.get("intervention_mechanisms", []))
        result[canonical] = {
            "canonical": canonical,
            "relation": "canonical",
            "details": f"Canonical Atlas dataset identifier ({record['name']}).",
            "intervention_mechanisms": mechanisms,
            "record_kind": record_kind,
            "constituent_dataset_ids": record.get("constituent_dataset_ids", []),
        }
        for identifier in record.get("identifiers", []):
            reported = identifier["identifier"]
            if reported in result:
                fail(
                    f"{path}: dataset identifier {reported!r} is already registered "
                    f"to {result[reported]['canonical']!r}"
                )
            result[reported] = {
                "canonical": canonical,
                "relation": identifier["relation"],
                "details": identifier["details"],
                "source_work_ids": identifier.get("source_work_ids", []),
                "intervention_mechanisms": mechanisms,
                "record_kind": record_kind,
                "constituent_dataset_ids": record.get("constituent_dataset_ids", []),
            }
    return result


@cache
def load_provisional_dataset_ids() -> set[str]:
    """Load the reviewed categorical identifiers awaiting catalog reconciliation."""
    document = yaml.safe_load(PROVISIONAL_DATASETS_PATH.read_text())
    identifiers = document.get("identifiers", [])
    if not isinstance(identifiers, list) or not all(
        isinstance(item, str) and item for item in identifiers
    ):
        fail(f"{PROVISIONAL_DATASETS_PATH}: identifiers must be non-empty strings")
    if len(identifiers) != len(set(identifiers)):
        fail(f"{PROVISIONAL_DATASETS_PATH}: duplicate identifiers")
    return set(identifiers)


def resolve_dataset_identifier(
    reported: str,
    identifier_map: dict[str, dict[str, Any]],
    *,
    source_work_id: str | None = None,
) -> dict[str, Any]:
    item = identifier_map.get(reported)
    if item is not None:
        scopes = item.get("source_work_ids", [])
        if not scopes or source_work_id in scopes:
            return item
        return {
            "canonical": reported,
            "relation": "unregistered",
            "details": (
                "Identifier is registered only within a different source scope; "
                "it is not resolved globally."
            ),
        }
    if reported in load_provisional_dataset_ids():
        return {
            "canonical": reported,
            "relation": "provisional",
            "details": (
                "Identifier is explicitly retained as unresolved pending "
                "sufficient public evidence."
            ),
        }
    return {
        "canonical": reported,
        "relation": "unregistered",
        "details": "Identifier is not yet registered in the Atlas dataset registry.",
    }


def feature_k_bin(protocol: dict[str, Any]) -> str | None:
    """Derive the readable top-K range from the exact long-table value."""
    feature = protocol.get("comparison_features", protocol)
    if feature.get("feature_set") in {"all", "All"}:
        return None
    value = feature.get("k", feature.get("feature_k"))
    if value in {None, ""}:
        return None
    text = str(value).strip().lower()
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    if "observed significant" in text or "truth set" in text:
        return "truth-set-sized"
    values = [int(item) for item in re.findall(r"\d+", text)]
    if not values:
        return "variable"

    def bin_one(item: int) -> str:
        if item <= 50:
            return "1-50"
        if item <= 250:
            return "51-250"
        if item <= 1000:
            return "251-1000"
        return ">1000"

    bins = {bin_one(item) for item in values}
    return bins.pop() if len(bins) == 1 else "variable"


def load_reporting_tier_rules() -> dict[tuple[str, str, str], dict[str, Any]]:
    """Load the scoped, evidence-backed main/supplementary adjudications."""
    document = yaml.safe_load(REPORTING_TIERS_PATH.read_text())
    rules: dict[tuple[str, str, str], dict[str, Any]] = {}
    for rule in document["rules"]:
        key = (rule["paper"], rule["context"], rule["dataset"])
        if key in rules:
            fail(f"{REPORTING_TIERS_PATH}: duplicate reporting-tier rule {key}")
        if rule["default"] not in REPORTING_TIERS:
            fail(f"{REPORTING_TIERS_PATH}: invalid reporting tier in {key}")
        for protocol_id, tier in rule.get("overrides", {}).items():
            if tier not in REPORTING_TIERS:
                fail(
                    f"{REPORTING_TIERS_PATH}: invalid override {protocol_id} "
                    f"in {key}"
                )
        rules[key] = rule
    return rules


def matrix_column(protocol: dict[str, Any]) -> str:
    feature = protocol["feature_set"]
    visible_k_bin = feature_k_bin(protocol)
    if visible_k_bin:
        feature += f"-K{visible_k_bin}"

    centering = protocol["centering"]
    if centering in {"control-logfc", "control-ratio"}:
        centering = "control-centered"

    visible_metric_family = {
        "absolute-error": "MAE",
        "l2-distance": "MSE",
        "mean-per-perturbation-rmse": "MSE",
        "pooled-squared-error": "MSE",
        "squared-error": "MSE",
    }.get(
        protocol["ranking_equivalence_family"],
        protocol["ranking_equivalence_family"],
    )

    parts = [
        visible_metric_family,
        protocol["population"],
        centering,
        feature,
        protocol["space"],
    ]
    basis = reference_basis(protocol)
    implied_basis = {
        "uncentered": "none",
        "control-centered": "control",
        "control-logfc": "control",
        "control-ratio": "control",
        "pert-centered": "training_perturbations",
        "other": "other",
    }[protocol["centering"]]
    if basis != implied_basis:
        parts.append(f"reference:{basis}")
    evaluation_sampling = protocol.get("evaluation_sampling")
    if evaluation_sampling and evaluation_sampling != "all_pairs":
        parts.append(f"sampling:{evaluation_sampling}")
    if protocol.get("response_transform", "none") != "none":
        parts.append(f"transform:{protocol['response_transform']}")
    if protocol.get("weighting", "uniform") != "uniform":
        weight_label = protocol.get("weight_source", protocol["weighting"])
        weight_qualifiers = [
            protocol.get("weight_reference"),
            protocol.get("weight_data"),
        ]
        weight_qualifiers = [item for item in weight_qualifiers if item]
        if weight_qualifiers:
            weight_label += f"({','.join(weight_qualifiers)})"
        parts.append(f"weight:{weight_label}")
    if protocol.get("cross_perturbation_group"):
        parts.append(
            "cross:"
            f"{protocol['cross_perturbation_group']}:"
            f"{protocol['cross_perturbation_method']}"
        )
    if protocol.get("hit_target"):
        parts.append(f"target:{protocol['hit_target']}")
    if protocol["population"] == "DE":
        for key in ("de_object", "de_evidence", "de_calling"):
            if protocol.get(key):
                parts.append(f"{key.removeprefix('de_')}:{protocol[key]}")
    return " | ".join(parts)


def post_metric_summary(steps: list[dict[str, Any]]) -> str:
    """Return a readable execution-order post-metric path."""
    labels = []
    for step in steps:
        if step["operation"] == "aggregation":
            label = f"aggregate:{step['unit']}:{step['function']}"
            if step.get("weight_source"):
                label += f"[{step['weight_source']}]"
        else:
            reference_scope = "+".join(step["reference_scope"])
            label = f"normalize:{reference_scope}:{step['formula']}"
        labels.append(label)
    return " > ".join(labels)


def validate_post_metric_steps(
    steps: Any,
    *,
    path: Path,
    protocol_id: str,
    evidence_ids: set[str],
    allow_metric_aggregation: bool = True,
) -> None:
    if steps is None:
        return
    if not isinstance(steps, list) or not steps:
        fail(f"{path}: protocol {protocol_id} post_metric_steps must be a non-empty list")

    common_fields = {"operation", "evidence", "confidence", "details"}
    normalization_fields = {
        "reference_scope",
        "negative_reference",
        "positive_reference",
        "formula",
        "orientation",
        "clipping",
        "clip_lower",
        "clip_upper",
        "invalid_case_handling",
    }
    aggregation_fields = {"unit", "function", "weight_source", "tie_handling"}

    for index, step in enumerate(steps, start=1):
        prefix = f"{path}: protocol {protocol_id} post-metric step {index}"
        if not isinstance(step, dict):
            fail(f"{prefix} must be a mapping")
        operation = step.get("operation")
        if operation not in POST_METRIC_OPERATIONS:
            fail(f"{prefix} invalid operation {operation!r}")

        allowed_fields = common_fields | (
            normalization_fields if operation == "baseline_normalization" else aggregation_fields
        )
        unknown_fields = set(step) - allowed_fields
        if unknown_fields:
            fail(f"{prefix} has unknown fields {sorted(unknown_fields)}")

        missing_common = {"operation", "evidence", "confidence"} - set(step)
        if missing_common:
            fail(f"{prefix} missing {sorted(missing_common)}")
        if not isinstance(step["evidence"], list) or not step["evidence"]:
            fail(f"{prefix} evidence must be a non-empty list")
        unknown_evidence = set(step["evidence"]) - evidence_ids
        if unknown_evidence:
            fail(f"{prefix} has unknown evidence {sorted(unknown_evidence)}")
        if step["confidence"] not in CONFIDENCE:
            fail(f"{prefix} invalid confidence {step['confidence']!r}")

        if operation == "baseline_normalization":
            required = {
                "reference_scope",
                "negative_reference",
                "formula",
                "orientation",
                "clipping",
                "invalid_case_handling",
            }
            missing = required - set(step)
            if missing:
                fail(f"{prefix} missing {sorted(missing)}")
            if not isinstance(step["reference_scope"], list) or not step["reference_scope"]:
                fail(f"{prefix} reference_scope must be a non-empty list")
            if len(step["reference_scope"]) != len(set(step["reference_scope"])):
                fail(f"{prefix} reference_scope contains duplicates")
            invalid_scopes = set(step["reference_scope"]) - REFERENCE_SCOPES
            if invalid_scopes:
                fail(f"{prefix} invalid reference_scope {sorted(invalid_scopes)}")
            if step["negative_reference"] not in NEGATIVE_REFERENCES:
                fail(f"{prefix} invalid negative_reference")
            if step.get("positive_reference") not in POSITIVE_REFERENCES | {None}:
                fail(f"{prefix} invalid positive_reference")
            if step["formula"] not in NORMALIZATION_FORMULAS:
                fail(f"{prefix} invalid formula")
            if step["orientation"] not in SCORE_ORIENTATIONS:
                fail(f"{prefix} invalid orientation")
            if step["clipping"] not in CLIPPING_RULES:
                fail(f"{prefix} invalid clipping")
            if step["invalid_case_handling"] not in INVALID_CASE_HANDLING:
                fail(f"{prefix} invalid invalid_case_handling")
            if (
                step["formula"] == "fraction_of_reference_gap"
                and not step.get("positive_reference")
            ):
                fail(f"{prefix} fraction_of_reference_gap requires positive_reference")
            if (
                step["formula"] == "fraction_of_reference_gap"
                and step["orientation"] != "higher_is_better"
            ):
                fail(f"{prefix} fraction_of_reference_gap must be higher_is_better")
            if step["clipping"] in {"lower", "both"} and "clip_lower" not in step:
                fail(f"{prefix} lower clipping requires clip_lower")
            if step["clipping"] in {"upper", "both"} and "clip_upper" not in step:
                fail(f"{prefix} upper clipping requires clip_upper")
            if step["clipping"] == "none" and {"clip_lower", "clip_upper"} & set(step):
                fail(f"{prefix} clipping 'none' cannot set clip bounds")
            for bound in ("clip_lower", "clip_upper"):
                if bound in step and not isinstance(step[bound], (int, float)):
                    fail(f"{prefix} {bound} must be numeric")
            if (
                "clip_lower" in step
                and "clip_upper" in step
                and step["clip_lower"] > step["clip_upper"]
            ):
                fail(f"{prefix} clip_lower cannot exceed clip_upper")
            other_values = {
                step["negative_reference"],
                step.get("positive_reference"),
                step["formula"],
                step["clipping"],
                step["invalid_case_handling"],
            }
            if (
                "other" in other_values or "other" in step["reference_scope"]
            ) and not step.get("details"):
                fail(f"{prefix} controlled value 'other' requires details")
            continue

        missing = {"unit", "function"} - set(step)
        if missing:
            fail(f"{prefix} missing {sorted(missing)}")
        if step["unit"] not in AGGREGATION_UNITS:
            fail(f"{prefix} invalid unit {step['unit']!r}")
        if step["unit"] == "metric" and not allow_metric_aggregation:
            fail(f"{prefix} metric aggregation belongs in a summary record")
        if step["function"] not in AGGREGATION_FUNCTIONS:
            fail(f"{prefix} invalid function {step['function']!r}")

        has_weight_source = "weight_source" in step
        weight_source = step.get("weight_source")
        fn = step["function"]
        if fn in UNWEIGHTED_AGGREGATION_FUNCTIONS:
            if has_weight_source:
                fail(
                    f"{prefix} unweighted function {fn!r} cannot set weight_source "
                    f"(got {weight_source!r}); use 'weighted_mean' for weighted averages"
                )
        elif fn == "weighted_mean":
            if weight_source not in AGGREGATION_WEIGHT_SOURCES:
                fail(
                    f"{prefix} weighted_mean requires weight_source in "
                    f"{sorted(AGGREGATION_WEIGHT_SOURCES)}, got {weight_source!r}"
                )
        else:
            if has_weight_source and weight_source not in AGGREGATION_WEIGHT_SOURCES:
                fail(
                    f"{prefix} {fn!r} invalid weight_source {weight_source!r} "
                    f"(omit when unweighted, or choose from {sorted(AGGREGATION_WEIGHT_SOURCES)})"
                )
        if (
            weight_source == "other" or fn in {"composite", "other"}
        ) and not step.get("details"):
            fail(f"{prefix} weight_source 'other' or function {fn!r} requires details")
        if step["function"] in {"mean_rank", "median_rank"}:
            tie_handling = step.get("tie_handling")
            if not isinstance(tie_handling, str) or tie_handling not in V3_TIE_HANDLINGS:
                fail(
                    f"{prefix} rank function {step['function']!r} requires "
                    f"tie_handling in {sorted(V3_TIE_HANDLINGS)}, got {tie_handling!r}"
                )
            if tie_handling == "other" and not str(step.get("details") or "").strip():
                fail(f"{prefix} tie_handling 'other' requires details")
        elif "tie_handling" in step:
            fail(
                f"{prefix} tie_handling is only allowed on rank aggregation "
                f"functions ('mean_rank' or 'median_rank'), got {step['function']!r}"
            )


def post_metric_status(protocol: dict[str, Any], *, path: Path) -> str:
    """Resolve and validate whether a protocol's post-metric pipeline is complete."""
    steps = protocol.get("post_metric_steps")
    status = protocol.get("post_metric_status")
    protocol_id = protocol.get("id", "<missing>")

    if status not in POST_METRIC_STATUSES | {None}:
        fail(f"{path}: protocol {protocol_id} has invalid post_metric_status {status!r}")

    if steps:
        if status not in {None, "encoded"}:
            fail(
                f"{path}: protocol {protocol_id} has post_metric_steps but status "
                f"{status!r}"
            )
        return "encoded"

    if status not in {
        "not_applicable",
        "unresolved",
        "not_publicly_documented",
    }:
        fail(
            f"{path}: protocol {protocol_id} without post_metric_steps requires "
            "post_metric_status 'not_applicable', 'unresolved', or "
            "'not_publicly_documented'"
        )
    return status


def public_post_metric_steps(
    steps: list[dict[str, Any]],
    *,
    citekey: str,
) -> list[dict[str, Any]]:
    """Return steps with globally unique evidence identifiers."""
    public_steps = []
    for step in steps:
        public_step = dict(step)
        public_step["evidence"] = [f"{citekey}__{item}" for item in step["evidence"]]
        public_steps.append(public_step)
    return public_steps


def validate_protocol(
    protocol: dict[str, Any],
    *,
    path: Path,
    context_ids: set[str],
    evidence_ids: set[str],
) -> None:
    required = {
        "id",
        "contexts",
        "population",
        "centering",
        "feature_set",
        "space",
        "metric_reported",
        "metric_canonical",
        "ranking_equivalence_family",
        "evidence",
        "confidence",
    }
    missing = sorted(required - protocol.keys())
    if missing:
        fail(f"{path}: protocol {protocol.get('id', '<missing>')} missing {missing}")
    unknown_contexts = set(protocol["contexts"]) - context_ids
    if unknown_contexts:
        fail(f"{path}: protocol {protocol['id']} has unknown contexts {unknown_contexts}")
    if len(protocol["contexts"]) != len(set(protocol["contexts"])):
        fail(f"{path}: protocol {protocol['id']} has duplicate contexts")
    unknown_evidence = set(protocol["evidence"]) - evidence_ids
    if unknown_evidence:
        fail(f"{path}: protocol {protocol['id']} has unknown evidence {unknown_evidence}")
    if protocol["population"] not in LEGACY_POPULATIONS:
        fail(f"{path}: protocol {protocol['id']} invalid population")
    family = protocol.get("metric_family")
    if family not in METRIC_FAMILIES | {None}:
        fail(f"{path}: protocol {protocol['id']} invalid metric_family")
    if protocol["population"] == "SC" and family is None:
        fail(
            f"{path}: single-cell protocol {protocol['id']} requires metric_family "
            "to distinguish marginal from joint distribution evaluation"
        )
    expected_family = {
        "PBULK": "centroid",
        "VAR": "centroid",
        "DE": "differential_expression",
        "COMP": "composition",
    }.get(protocol["population"])
    if family is not None and expected_family is not None and family != expected_family:
        fail(
            f"{path}: protocol {protocol['id']} metric_family {family!r} conflicts "
            f"with population {protocol['population']!r}"
        )
    if protocol["centering"] not in CENTERING:
        fail(f"{path}: protocol {protocol['id']} invalid centering")
    basis = reference_basis(protocol)
    if basis not in REFERENCE_BASES:
        fail(f"{path}: protocol {protocol['id']} invalid reference_basis")
    if basis == "none" and protocol.get("reference_details"):
        fail(
            f"{path}: protocol {protocol['id']} reference_basis 'none' cannot "
            "have reference_details"
        )
    if basis != "none" and not protocol.get("reference_details"):
        fail(
            f"{path}: protocol {protocol['id']} reference_basis {basis!r} "
            "requires reference_details"
        )
    if basis == "other" and "reference_basis" not in protocol:
        fail(
            f"{path}: protocol {protocol['id']} reference_basis 'other' must be "
            "set explicitly"
        )
    if protocol.get("response_transform", "none") not in RESPONSE_TRANSFORMS:
        fail(f"{path}: protocol {protocol['id']} invalid response_transform")
    if protocol["feature_set"] not in FEATURE_SETS:
        fail(f"{path}: protocol {protocol['id']} invalid feature_set")
    if feature_k_bin(protocol) not in FEATURE_K_BINS | {None}:
        fail(f"{path}: protocol {protocol['id']} invalid derived feature_k_bin")
    if protocol["space"] not in LEGACY_SPACES:
        fail(f"{path}: protocol {protocol['id']} invalid space")
    weighting = protocol.get("weighting", "uniform")
    if weighting not in FEATURE_WEIGHTINGS:
        fail(f"{path}: protocol {protocol['id']} invalid feature weighting")
    weight_fields = {
        "weight_source",
        "weight_reference",
        "weight_data",
        "weight_transform",
    }
    populated_weight_fields = {
        key for key in weight_fields if protocol.get(key) not in {None, ""}
    }
    if weighting == "uniform" and populated_weight_fields:
        fail(
            f"{path}: uniformly weighted protocol {protocol['id']} cannot set "
            f"{sorted(populated_weight_fields)}"
        )
    if weighting != "uniform":
        missing_weight_fields = sorted(weight_fields - populated_weight_fields)
        if missing_weight_fields:
            fail(
                f"{path}: weighted protocol {protocol['id']} missing "
                f"{missing_weight_fields}"
            )
    if protocol["confidence"] not in CONFIDENCE:
        fail(f"{path}: protocol {protocol['id']} invalid confidence")
    cross_group = protocol.get("cross_perturbation_group")
    cross_method = protocol.get("cross_perturbation_method")
    hit_target = protocol.get("hit_target")
    hit_truth_fields = {
        "hit_truth_source": protocol.get("hit_truth_source"),
        "hit_truth_score_method": protocol.get("hit_truth_score_method"),
        "hit_truth_resource": protocol.get("hit_truth_resource"),
        "hit_truth_rule": protocol.get("hit_truth_rule"),
        "hit_truth_threshold": protocol.get("hit_truth_threshold"),
        "hit_truth_multiple_testing": protocol.get("hit_truth_multiple_testing"),
    }
    if (cross_group is None) != (cross_method is None):
        fail(
            f"{path}: protocol {protocol['id']} must set both "
            "cross_perturbation_group and cross_perturbation_method"
        )
    if cross_group not in CROSS_PERTURBATION_GROUPS | {None}:
        fail(f"{path}: protocol {protocol['id']} invalid cross_perturbation_group")
    if cross_method not in CROSS_PERTURBATION_METHODS | {None}:
        fail(f"{path}: protocol {protocol['id']} invalid cross_perturbation_method")
    if cross_group == "hit_retrieval":
        if hit_target not in HIT_TARGETS:
            fail(
                f"{path}: hit-retrieval protocol {protocol['id']} requires "
                "a controlled hit_target"
            )
        missing_hit_truth = [
            key for key, value in hit_truth_fields.items() if value in {None, ""}
        ]
        if missing_hit_truth:
            fail(
                f"{path}: hit-retrieval protocol {protocol['id']} missing "
                f"ground-truth fields {missing_hit_truth}"
            )
        if protocol["hit_truth_source"] not in HIT_TRUTH_SOURCES:
            fail(f"{path}: protocol {protocol['id']} invalid hit_truth_source")
        if protocol["hit_truth_score_method"] not in HIT_TRUTH_SCORE_METHODS:
            fail(f"{path}: protocol {protocol['id']} invalid hit_truth_score_method")
        if protocol["hit_truth_rule"] not in HIT_TRUTH_RULES:
            fail(f"{path}: protocol {protocol['id']} invalid hit_truth_rule")
        if (
            protocol["hit_truth_multiple_testing"]
            not in HIT_TRUTH_MULTIPLE_TESTING
        ):
            fail(
                f"{path}: protocol {protocol['id']} invalid "
                "hit_truth_multiple_testing"
            )
    elif hit_target is not None:
        fail(
            f"{path}: non-hit-retrieval protocol {protocol['id']} cannot set "
            "hit_target"
        )
    elif any(value is not None for value in hit_truth_fields.values()):
        fail(
            f"{path}: non-hit-retrieval protocol {protocol['id']} cannot set "
            "hit-truth fields"
        )
    validate_post_metric_steps(
        protocol.get("post_metric_steps"),
        path=path,
        protocol_id=protocol["id"],
        evidence_ids=evidence_ids,
        allow_metric_aggregation=False,
    )
    post_metric_status(protocol, path=path)
    if protocol["population"] == "DE":
        if protocol.get("de_object") not in DE_OBJECTS:
            fail(f"{path}: DE protocol {protocol['id']} requires de_object")
        if protocol.get("de_evidence") not in DE_EVIDENCE:
            fail(f"{path}: DE protocol {protocol['id']} requires de_evidence")
        if protocol.get("de_calling") not in DE_CALLING:
            fail(f"{path}: DE protocol {protocol['id']} requires de_calling")


def validate_context(
    context: dict[str, Any],
    *,
    path: Path,
    dataset_ids: set[str] | None = None,
) -> None:
    required = {
        "id",
        "datasets",
        "intervention_compositions",
        "target_context_data",
        "evidence",
    }
    missing = sorted(required - context.keys())
    if missing:
        fail(f"{path}: context {context.get('id', '<missing>')} missing {missing}")
    if not isinstance(context["datasets"], list) or not context["datasets"]:
        fail(f"{path}: context {context['id']} requires at least one dataset")
    if len(context["datasets"]) != len(set(context["datasets"])):
        fail(f"{path}: context {context['id']} contains duplicate datasets")
    dataset_subsets = context.get("dataset_subsets", {})
    if not isinstance(dataset_subsets, dict):
        fail(f"{path}: context {context['id']} dataset_subsets must be a mapping")
    unknown_subset_keys = set(dataset_subsets) - set(context["datasets"])
    if unknown_subset_keys:
        fail(
            f"{path}: context {context['id']} dataset_subsets contains identifiers "
            f"not listed in datasets {sorted(unknown_subset_keys)}"
        )
    if not all(
        isinstance(value, str) and value.strip()
        for value in dataset_subsets.values()
    ):
        fail(
            f"{path}: context {context['id']} dataset subset descriptions "
            "must be non-empty"
        )
    dataset_selections = context.get("dataset_selections", {})
    if not isinstance(dataset_selections, dict):
        fail(f"{path}: context {context['id']} dataset_selections must be a mapping")
    if dataset_subsets and dataset_selections:
        fail(
            f"{path}: context {context['id']} cannot mix legacy dataset_subsets "
            "with dataset_selections"
        )
    unknown_selection_keys = set(dataset_selections) - set(context["datasets"])
    if unknown_selection_keys:
        fail(
            f"{path}: context {context['id']} dataset_selections contains "
            f"identifiers not listed in datasets {sorted(unknown_selection_keys)}"
        )
    selection_fields = {
        "subset_scope",
        "subset_details",
        "reported_identifier",
        "intervention_mechanism_compositions",
    }
    for dataset, selection in dataset_selections.items():
        if not isinstance(selection, dict):
            fail(
                f"{path}: context {context['id']} selection for {dataset!r} "
                "must be a mapping"
            )
        unknown_fields = set(selection) - selection_fields
        if unknown_fields:
            fail(
                f"{path}: context {context['id']} selection for {dataset!r} "
                f"has unknown fields {sorted(unknown_fields)}"
            )
        scope = selection.get("subset_scope")
        if scope not in SUBSET_SCOPES:
            fail(
                f"{path}: context {context['id']} selection for {dataset!r} "
                f"has invalid subset_scope {scope!r}"
            )
        details = selection.get("subset_details")
        if details is not None and (
            not isinstance(details, str) or not details.strip()
        ):
            fail(
                f"{path}: context {context['id']} selection for {dataset!r} "
                "subset_details must be a non-empty string"
            )
        reported_identifier = selection.get("reported_identifier")
        if reported_identifier is not None and (
            not isinstance(reported_identifier, str) or not reported_identifier.strip()
        ):
            fail(
                f"{path}: context {context['id']} selection for {dataset!r} "
                "reported_identifier must be a non-empty string"
            )
        if reported_identifier is not None and scope != "selected":
            fail(
                f"{path}: context {context['id']} selection for {dataset!r} "
                "reported_identifier is only valid for a selected resource"
            )
        if scope == "selected" and not details:
            fail(
                f"{path}: context {context['id']} selected scope for {dataset!r} "
                "requires subset_details"
            )
        mech_compositions = selection.get("intervention_mechanism_compositions")
        if mech_compositions is not None:
            if not isinstance(mech_compositions, list) or not mech_compositions:
                fail(
                    f"{path}: context {context['id']} selection for {dataset!r} "
                    "intervention_mechanism_compositions must be a non-empty list"
                )
            mech_signatures: set[tuple[tuple[str, int], ...]] = set()
            for composition in mech_compositions:
                if not isinstance(composition, dict) or not composition:
                    fail(
                        f"{path}: context {context['id']} selection for {dataset!r} "
                        "intervention_mechanism_compositions entries must be non-empty mappings"
                    )
                unknown_mechs = set(composition) - INTERVENTION_MECHANISMS
                if unknown_mechs:
                    fail(
                        f"{path}: context {context['id']} selection for {dataset!r} "
                        f"unknown intervention mechanisms {sorted(unknown_mechs)}"
                    )
                if any(
                    not isinstance(count, int) or isinstance(count, bool) or count <= 0
                    for count in composition.values()
                ):
                    fail(
                        f"{path}: context {context['id']} selection for {dataset!r} "
                        "intervention mechanism counts must be positive integers"
                    )
                sig = tuple(sorted(composition.items()))
                if sig in mech_signatures:
                    fail(
                        f"{path}: context {context['id']} selection for {dataset!r} "
                        "duplicate intervention_mechanism_compositions entry"
                    )
                mech_signatures.add(sig)
    if dataset_ids is not None:
        unknown_datasets = set(context["datasets"]) - dataset_ids
        if unknown_datasets:
            fail(
                f"{path}: context {context['id']} contains dataset identifiers "
                f"outside the controlled vocabulary {sorted(unknown_datasets)}"
            )
    placeholders = set(context["datasets"]) & PLACEHOLDER_DATASETS
    if placeholders:
        fail(
            f"{path}: context {context['id']} contains grouped dataset placeholders "
            f"{sorted(placeholders)}"
        )
    legacy_task_fields = {"perturbation_modality", "generalization_target"} & context.keys()
    if legacy_task_fields:
        fail(
            f"{path}: context {context['id']} retains legacy task fields "
            f"{sorted(legacy_task_fields)}"
        )
    compositions = context["intervention_compositions"]
    if not isinstance(compositions, list) or not compositions:
        fail(
            f"{path}: context {context['id']} intervention_compositions must be "
            "a non-empty list"
        )
    signatures: set[tuple[tuple[str, int], ...]] = set()
    for composition in compositions:
        if not isinstance(composition, dict) or not composition:
            fail(
                f"{path}: context {context['id']} intervention compositions "
                "must be non-empty mappings"
            )
        unknown_kinds = set(composition) - INTERVENTION_COMPONENT_KINDS
        if unknown_kinds:
            fail(
                f"{path}: context {context['id']} unknown intervention component "
                f"kinds {sorted(unknown_kinds)}"
            )
        if any(
            not isinstance(count, int) or isinstance(count, bool) or count <= 0
            for count in composition.values()
        ):
            fail(
                f"{path}: context {context['id']} intervention component counts "
                "must be positive integers"
            )
        signature = tuple(sorted(composition.items()))
        if signature in signatures:
            fail(f"{path}: context {context['id']} duplicate intervention composition")
        signatures.add(signature)
    composition_reporting = context.get("composition_reporting")
    if len(compositions) > 1 and composition_reporting != "pooled":
        fail(
            f"{path}: context {context['id']} plural compositions require "
            "composition_reporting 'pooled'"
        )
    if len(compositions) == 1 and composition_reporting is not None:
        fail(
            f"{path}: context {context['id']} composition_reporting is only valid "
            "for plural compositions"
        )
    if context["target_context_data"] not in TARGET_CONTEXT_DATA_VALUES:
        fail(f"{path}: context {context['id']} invalid target_context_data")
    support = context.get("target_context_combination_component_support")
    if support is not None:
        if len(compositions) != 1 or sum(compositions[0].values()) <= 1:
            fail(
                f"{path}: context {context['id']} combination component support "
                "requires one combinatorial composition"
            )
        available = support.get("available") if isinstance(support, dict) else None
        if not isinstance(available, dict) or set(available) != set(compositions[0]):
            fail(
                f"{path}: context {context['id']} support must explicitly cover "
                "every target component kind"
            )
        for kind, count in available.items():
            if (
                not isinstance(count, int)
                or isinstance(count, bool)
                or count < 0
                or count > compositions[0][kind]
            ):
                fail(
                    f"{path}: context {context['id']} invalid available support "
                    f"count for {kind}"
                )
    for field in ("dose_generalization", "time_generalization"):
        value = context.get(field)
        if value is not None and value not in ORDERED_AXIS_GENERALIZATION:
            fail(f"{path}: context {context['id']} invalid {field}")
    for field in ("split_provenance", "external_training_provenance"):
        value = context.get(field)
        if value is not None and (
            not isinstance(value, str) or not value.strip()
        ):
            fail(f"{path}: context {context['id']} {field} must be non-empty text")
    evaluation_sampling = context.get("evaluation_sampling")
    if evaluation_sampling not in EVALUATION_SAMPLING | {None}:
        fail(f"{path}: context {context['id']} invalid evaluation_sampling")
    if evaluation_sampling == "other" and not context.get("details"):
        fail(
            f"{path}: context {context['id']} evaluation_sampling 'other' "
            "requires details"
        )


def _project_mechanism_composition_to_kinds(
    composition: dict[str, int],
) -> dict[str, int] | None:
    """Collapse a mechanism composition to coarse parent kinds, or None if non-typed."""
    projected: dict[str, int] = defaultdict(int)
    for mechanism, count in composition.items():
        parent = INTERVENTION_MECHANISM_PARENT.get(mechanism)
        if parent is None:
            return None
        projected[parent] += count
    return dict(sorted(projected.items()))


def resolve_context_dataset_mechanisms(
    context: dict[str, Any],
    identities: list[tuple[str, dict[str, Any]]],
    *,
    is_single_dataset_context: bool,
    path: Path,
) -> tuple[list[str], list[dict[str, int]]]:
    """Resolve (intervention_mechanisms, intervention_mechanism_compositions) for one canonical dataset row.

    When a context's dataset_selections entry provides an explicit
    ``intervention_mechanism_compositions`` override, validate that every
    mechanism belongs to the resolved dataset (for typed experimental screens)
    and that collapsing by parent kind matches ``context["intervention_compositions"]``.

    Otherwise, auto-project each composition in ``context["intervention_compositions"]``
    using the dataset's ``intervention_mechanisms``. If a dataset declares two or
    more mechanisms sharing the same coarse parent kind needed by the context,
    raise a collision error requiring an explicit context-level override.
    """
    canonical = identities[0][1]["canonical"]
    dataset_mechanisms = list(identities[0][1].get("intervention_mechanisms") or [])
    structured = context.get("dataset_selections", {})
    explicit_overrides = [
        structured[reported]["intervention_mechanism_compositions"]
        for reported, _ in identities
        if reported in structured
        and structured[reported].get("intervention_mechanism_compositions") is not None
    ]
    if explicit_overrides:
        override_signatures = {
            compact_json(override) for override in explicit_overrides
        }
        if len(override_signatures) != 1:
            fail(
                f"{path}: context {context['id']} aliases of canonical dataset "
                f"{canonical!r} have conflicting intervention_mechanism_compositions"
            )
        override = explicit_overrides[0]
        fallback_only = all(
            INTERVENTION_MECHANISM_PARENT.get(m) is None for m in dataset_mechanisms
        )
        if dataset_mechanisms and not fallback_only:
            allowed = set(dataset_mechanisms)
            invalid = sorted(
                {m for comp in override for m in comp if m not in allowed}
            )
            if invalid:
                fail(
                    f"{path}: context {context['id']} override for {canonical!r} "
                    f"uses mechanisms {invalid} outside dataset mechanisms "
                    f"{sorted(allowed)}"
                )
        context_kind_sigs = {
            compact_json(comp) for comp in context["intervention_compositions"]
        }
        projected_sigs: set[str] = set()
        for comp in override:
            projected = _project_mechanism_composition_to_kinds(comp)
            if projected is None:
                continue
            sig = compact_json(projected)
            if sig not in context_kind_sigs:
                fail(
                    f"{path}: context {context['id']} override for {canonical!r} "
                    f"projects {comp} to {projected}, which is absent from "
                    f"intervention_compositions {context['intervention_compositions']}"
                )
            projected_sigs.add(sig)
        if is_single_dataset_context and projected_sigs and projected_sigs != context_kind_sigs:
            fail(
                f"{path}: context {context['id']} override for {canonical!r} "
                "does not cover every composition in intervention_compositions"
            )
        resolved_mechs = sorted({m for comp in override for m in comp})
        return resolved_mechs, override

    if not dataset_mechanisms:
        return [], []

    by_kind: dict[str, list[str]] = defaultdict(list)
    for mechanism in dataset_mechanisms:
        parent = INTERVENTION_MECHANISM_PARENT.get(mechanism)
        if parent is not None:
            by_kind[parent].append(mechanism)

    projected_list: list[dict[str, int]] = []
    seen_sigs: set[str] = set()
    for comp in context["intervention_compositions"]:
        if not all(kind in by_kind for kind in comp):
            continue
        for kind in comp:
            if len(by_kind[kind]) > 1:
                fail(
                    f"{path}: context {context['id']} dataset {canonical!r} has "
                    f"multiple {kind!r} mechanisms {sorted(by_kind[kind])}; "
                    "declare dataset_selections.<ds>.intervention_mechanism_compositions "
                    "to disambiguate"
                )
        projected_comp = {by_kind[kind][0]: count for kind, count in comp.items()}
        sig = compact_json(projected_comp)
        if sig not in seen_sigs:
            projected_list.append(projected_comp)
            seen_sigs.add(sig)

    if projected_list:
        resolved_mechs = sorted({m for comp in projected_list for m in comp})
        return resolved_mechs, projected_list

    # Non-screen / fallback / proxy ground-truth dataset (e.g., unperturbed_reference,
    # differentiation_or_disease_state, unspecified, or clinical proxy whose mechanism
    # kind differs from the simulated intervention): expose the dataset's curated
    # mechanism(s) while leaving projected compositions empty.
    return sorted(set(dataset_mechanisms)), []


def combined_protocol_mechanisms(
    contexts: list[dict[str, Any]],
    *,
    identifier_map: dict[str, dict[str, Any]],
    source_work_id: str,
    path: Path,
) -> list[str]:
    """Return sorted union of resolved intervention mechanisms across a protocol's contexts."""
    mechanisms: set[str] = set()
    for context in contexts:
        grouped: dict[str, list[tuple[str, dict[str, Any]]]] = defaultdict(list)
        for reported in context["datasets"]:
            resolved = resolve_dataset_identifier(
                reported, identifier_map, source_work_id=source_work_id
            )
            grouped[resolved["canonical"]].append((reported, resolved))
        is_single = len(grouped) == 1
        for identities in grouped.values():
            resolved_mechs, _ = resolve_context_dataset_mechanisms(
                context,
                identities,
                is_single_dataset_context=is_single,
                path=path,
            )
            mechanisms.update(resolved_mechs)
    return sorted(mechanisms)


def validate_context_dataset_selections(
    context: dict[str, Any],
    *,
    identifier_map: dict[str, dict[str, Any]],
    source_work_id: str,
    path: Path,
) -> None:
    """Validate dataset selections and mechanism projections for a context."""
    grouped: dict[str, list[tuple[str, dict[str, Any]]]] = defaultdict(list)
    for reported in context["datasets"]:
        resolved = resolve_dataset_identifier(
            reported, identifier_map, source_work_id=source_work_id
        )
        grouped[resolved["canonical"]].append((reported, resolved))
    is_single_dataset_context = len(grouped) == 1
    for identities in grouped.values():
        context_dataset_selection(context, identities, path=path)
        resolve_context_dataset_mechanisms(
            context,
            identities,
            is_single_dataset_context=is_single_dataset_context,
            path=path,
        )


def context_dataset_selection(
    context: dict[str, Any],
    identities: list[tuple[str, dict[str, Any]]],
    *,
    path: Path,
) -> tuple[str, str]:
    """Return (subset_scope, subset_details) attached to one canonical output row."""
    structured = context.get("dataset_selections", {})
    explicit = [
        structured[reported]
        for reported, _ in identities
        if reported in structured
    ]
    if explicit:
        scopes = {item["subset_scope"] for item in explicit}
        if len(scopes) != 1:
            fail(
                f"{path}: context {context['id']} aliases of one canonical dataset "
                f"have conflicting subset_scope values {sorted(scopes)}"
            )
        scope = next(iter(scopes))
        details = sorted({
            item["subset_details"].strip()
            for item in explicit
            if item.get("subset_details")
        })
        return scope, " | ".join(details)

    legacy = context.get("dataset_subsets", {})
    legacy_details = sorted({
        legacy[reported].strip()
        for reported, _ in identities
        if reported in legacy
    })
    if legacy_details:
        return "selected", " | ".join(legacy_details)
    return "unknown", ""


def context_dataset_identity(
    context: dict[str, Any],
    identities: list[tuple[str, dict[str, Any]]],
) -> tuple[str, str, str]:
    """Return public source labels without equating a collection with a member.

    Most source labels resolve through the catalog alias map. A collection context
    may instead retain a paper-local label for one selected constituent through
    ``reported_identifier`` on its selection. That label is deliberately marked
    ``contextual_label`` rather than registered as an alias of the collection.
    """
    selections = context.get("dataset_selections", {})
    reported: set[str] = set()
    relations: set[str] = set()
    details: set[str] = set()
    for identifier, resolved in identities:
        contextual = selections.get(identifier, {}).get("reported_identifier")
        if contextual:
            reported.add(contextual)
            relations.add("contextual_label")
            details.add(
                "Source-reported label for the selected constituent or subset; "
                "it is not an alias of the enclosing collection."
            )
        else:
            reported.add(identifier)
            relations.add(resolved["relation"])
            if resolved.get("details"):
                details.add(resolved["details"])
    return joined(sorted(reported)), joined(sorted(relations)), joined(sorted(details))


def validate_summary(
    summary: dict[str, Any],
    *,
    path: Path,
    protocol_ids: set[str],
    evidence_ids: set[str],
) -> None:
    required = {
        "id",
        "label",
        "inputs",
        "post_metric_steps",
        "evidence",
        "confidence",
    }
    missing = sorted(required - summary.keys())
    if missing:
        fail(f"{path}: summary {summary.get('id', '<missing>')} missing {missing}")
    if not isinstance(summary["inputs"], list) or len(summary["inputs"]) < 2:
        fail(f"{path}: summary {summary['id']} requires at least two inputs")
    if len(summary["inputs"]) != len(set(summary["inputs"])):
        fail(f"{path}: summary {summary['id']} has duplicate inputs")
    unknown_inputs = set(summary["inputs"]) - protocol_ids
    if unknown_inputs:
        fail(f"{path}: summary {summary['id']} has unknown inputs {sorted(unknown_inputs)}")
    if not isinstance(summary["evidence"], list) or not summary["evidence"]:
        fail(f"{path}: summary {summary['id']} evidence must be a non-empty list")
    unknown_evidence = set(summary["evidence"]) - evidence_ids
    if unknown_evidence:
        fail(f"{path}: summary {summary['id']} has unknown evidence {sorted(unknown_evidence)}")
    if summary["confidence"] not in CONFIDENCE:
        fail(f"{path}: summary {summary['id']} invalid confidence")
    validate_post_metric_steps(
        summary["post_metric_steps"],
        path=path,
        protocol_id=f"summary {summary['id']}",
        evidence_ids=evidence_ids,
    )
    if not any(
        step["operation"] == "aggregation" and step["unit"] == "metric"
        for step in summary["post_metric_steps"]
    ):
        fail(f"{path}: summary {summary['id']} requires a metric aggregation step")


def legacy_main() -> None:
    protocol_rows: list[dict[str, str]] = []
    protocol_context_rows: list[dict[str, str]] = []
    summary_rows: list[dict[str, str]] = []
    evidence_rows: list[dict[str, str]] = []
    seen_protocol_ids: set[str] = set()
    seen_summary_ids: set[str] = set()
    seen_evidence_ids: set[str] = set()
    paper_columns: dict[str, set[str]] = defaultdict(set)
    evidence_to_protocols: dict[str, list[str]] = defaultdict(list)
    evidence_to_contexts: dict[str, list[str]] = defaultdict(list)
    evidence_to_summaries: dict[str, list[str]] = defaultdict(list)
    pending_evidence: list[tuple[dict[str, Any], dict[str, Any]]] = []
    dataset_identifier_map = load_dataset_identifier_map()
    provisional_dataset_ids = load_provisional_dataset_ids()
    overlapping_dataset_ids = provisional_dataset_ids & set(dataset_identifier_map)
    if overlapping_dataset_ids:
        fail(
            f"{PROVISIONAL_DATASETS_PATH}: registered identifiers must be removed "
            f"from the provisional vocabulary {sorted(overlapping_dataset_ids)}"
        )
    controlled_dataset_ids = set(dataset_identifier_map) | provisional_dataset_ids
    reporting_tier_rules = load_reporting_tier_rules()
    used_reporting_rules: set[tuple[str, str, str]] = set()
    used_reporting_overrides: set[tuple[str, str, str, str]] = set()

    for path in sorted(DATA_DIR.glob("*.yaml")):
        data = yaml.safe_load(path.read_text())
        paper = data["paper"]
        citekey = paper["citekey"]
        work_id = paper["work_id"]
        contexts = {context["id"]: context for context in data["contexts"]}
        if len(contexts) != len(data["contexts"]):
            fail(f"{path}: duplicate context id")
        for context in contexts.values():
            validate_context(
                context,
                path=path,
                dataset_ids=controlled_dataset_ids,
            )
            validate_context_dataset_selections(
                context,
                identifier_map=dataset_identifier_map,
                source_work_id=work_id,
                path=path,
            )
        evidence = {item["id"]: item for item in data["evidence"]}
        if len(evidence) != len(data["evidence"]):
            fail(f"{path}: duplicate local evidence id")
        for item in evidence.values():
            validate_evidence(item, path=path)
        for context in contexts.values():
            context_evidence = context.get("evidence", [])
            if not isinstance(context_evidence, list) or not context_evidence:
                fail(
                    f"{path}: context {context['id']} evidence must be a non-empty list"
                )
            unknown_context_evidence = set(context_evidence) - set(evidence)
            if unknown_context_evidence:
                fail(
                    f"{path}: context {context['id']} has unknown evidence "
                    f"{sorted(unknown_context_evidence)}"
                )
            for evidence_id in context_evidence:
                evidence_to_contexts[f"{citekey}__{evidence_id}"].append(
                    f"{citekey}__{context['id']}"
                )
        local_protocol_ids = {protocol["id"] for protocol in data["protocols"]}
        normalization_evidence = data.get("normalization_evidence", [])
        unknown_normalization_evidence = set(normalization_evidence) - set(evidence)
        if unknown_normalization_evidence:
            fail(
                f"{path}: normalization_evidence has unknown identifiers "
                f"{sorted(unknown_normalization_evidence)}"
            )

        for local_id in evidence:
            global_id = f"{citekey}__{local_id}"
            if global_id in seen_evidence_ids:
                fail(f"{path}: duplicate evidence id {global_id}")
            seen_evidence_ids.add(global_id)

        for protocol in data["protocols"]:
            validate_protocol(
                protocol,
                path=path,
                context_ids=set(contexts),
                evidence_ids=set(evidence),
            )
            protocol_id = f"{citekey}__{protocol['id']}"
            if protocol_id in seen_protocol_ids:
                fail(f"{path}: duplicate protocol id {protocol_id}")
            seen_protocol_ids.add(protocol_id)

            protocol_contexts = [contexts[item] for item in protocol["contexts"]]
            evaluation_sampling_values = {
                context["evaluation_sampling"]
                for context in protocol_contexts
                if context.get("evaluation_sampling")
            }
            if len(evaluation_sampling_values) > 1:
                fail(
                    f"{path}: protocol {protocol['id']} spans multiple evaluation "
                    "sampling schemes; split it into atomic protocol rows"
                )
            evaluation_sampling = (
                next(iter(evaluation_sampling_values))
                if evaluation_sampling_values
                else ""
            )
            reported_datasets = sorted(
                {dataset for context in protocol_contexts for dataset in context["datasets"]}
            )
            resolved_datasets = [
                resolve_dataset_identifier(
                    dataset, dataset_identifier_map, source_work_id=work_id
                )
                for dataset in reported_datasets
            ]
            protocol_reporting_tiers: set[str] = set()
            for context in protocol_contexts:
                for reported_dataset in context["datasets"]:
                    canonical = resolve_dataset_identifier(
                        reported_dataset,
                        dataset_identifier_map,
                        source_work_id=work_id,
                    )["canonical"]
                    rule_key = (citekey, context["id"], canonical)
                    if rule := reporting_tier_rules.get(rule_key):
                        protocol_reporting_tiers.add(
                            rule.get("overrides", {}).get(
                                protocol["id"], rule["default"]
                            )
                        )
            matrix_protocol = dict(protocol)
            matrix_protocol["evaluation_sampling"] = evaluation_sampling
            column = matrix_column(matrix_protocol)
            paper_columns[citekey].add(column)
            local_evidence_ids = list(normalization_evidence)
            for evidence_id in protocol["evidence"]:
                if evidence_id not in local_evidence_ids:
                    local_evidence_ids.append(evidence_id)
            for step in protocol.get("post_metric_steps", []):
                for evidence_id in step["evidence"]:
                    if evidence_id not in local_evidence_ids:
                        local_evidence_ids.append(evidence_id)
            global_evidence_ids = [f"{citekey}__{item}" for item in local_evidence_ids]
            for evidence_id in global_evidence_ids:
                evidence_to_protocols[evidence_id].append(protocol_id)

            row = {
                "protocol_id": protocol_id,
                "work_id": work_id,
                "paper": citekey,
                "role": paper["role"],
                "coverage": data["coverage"],
                "reporting_tiers": joined(sorted(protocol_reporting_tiers)),
                "contexts": joined(protocol["contexts"]),
                "datasets": joined(
                    sorted({item["canonical"] for item in resolved_datasets})
                ),
                "datasets_reported": joined(reported_datasets),
                "dataset_identity_relations": joined(
                    sorted(
                        {
                            f"{reported}:{resolved['relation']}"
                            for reported, resolved in zip(
                                reported_datasets, resolved_datasets, strict=True
                            )
                        }
                    )
                ),
                "intervention_compositions": compact_json(
                    combined_intervention_compositions(protocol_contexts)
                ),
                "intervention_mechanisms": joined(
                    combined_protocol_mechanisms(
                        protocol_contexts,
                        identifier_map=dataset_identifier_map,
                        source_work_id=work_id,
                        path=path,
                    )
                ),
                "target_context_data": joined(sorted({
                    context["target_context_data"] for context in protocol_contexts
                })),
                "target_context_combination_component_support": (
                    combined_structured_context_values(
                        protocol_contexts,
                        "target_context_combination_component_support",
                    )
                ),
                "dose_generalization": joined(sorted({
                    context["dose_generalization"]
                    for context in protocol_contexts if context.get("dose_generalization")
                })),
                "time_generalization": joined(sorted({
                    context["time_generalization"]
                    for context in protocol_contexts if context.get("time_generalization")
                })),
                "composition_reporting": joined(sorted({
                    context["composition_reporting"]
                    for context in protocol_contexts if context.get("composition_reporting")
                })),
                "split_provenance": joined(sorted({
                    context["split_provenance"]
                    for context in protocol_contexts if context.get("split_provenance")
                })),
                "external_training_provenance": joined(sorted({
                    context["external_training_provenance"]
                    for context in protocol_contexts
                    if context.get("external_training_provenance")
                })),
                "context_details": joined(
                    sorted({context["details"] for context in protocol_contexts if context.get("details")})
                ),
                "evaluation_sampling": evaluation_sampling,
                "normalization": joined(data.get("normalization")),
                "population": protocol["population"],
                "metric_family": metric_family(protocol),
                "centering": protocol["centering"],
                "response_transform": protocol.get("response_transform", "none"),
                "reference_basis": reference_basis(protocol),
                "reference_details": joined(protocol.get("reference_details")),
                "feature_set": protocol["feature_set"],
                "feature_ranking": joined(protocol.get("feature_ranking")),
                "feature_k": joined(protocol.get("feature_k")),
                "feature_k_bin": joined(feature_k_bin(protocol)),
                "space": protocol["space"],
                "space_method": joined(protocol.get("space_method")),
                "weighting": protocol.get("weighting", "uniform"),
                "weight_source": joined(protocol.get("weight_source")),
                "weight_reference": joined(protocol.get("weight_reference")),
                "weight_data": joined(protocol.get("weight_data")),
                "weight_transform": joined(protocol.get("weight_transform")),
                "metric_reported": protocol["metric_reported"],
                "metric_canonical": protocol["metric_canonical"],
                "ranking_equivalence_family": protocol["ranking_equivalence_family"],
                "cross_perturbation_group": joined(
                    protocol.get("cross_perturbation_group")
                ),
                "cross_perturbation_method": joined(
                    protocol.get("cross_perturbation_method")
                ),
                "hit_target": joined(protocol.get("hit_target")),
                "hit_truth_source": joined(protocol.get("hit_truth_source")),
                "hit_truth_score_method": joined(
                    protocol.get("hit_truth_score_method")
                ),
                "hit_truth_resource": joined(protocol.get("hit_truth_resource")),
                "hit_truth_rule": joined(protocol.get("hit_truth_rule")),
                "hit_truth_threshold": joined(
                    protocol.get("hit_truth_threshold")
                ),
                "hit_truth_multiple_testing": joined(
                    protocol.get("hit_truth_multiple_testing")
                ),
                "de_object": joined(protocol.get("de_object")),
                "de_evidence": joined(protocol.get("de_evidence")),
                "de_calling": joined(protocol.get("de_calling")),
                "post_metric_steps": json.dumps(
                    public_post_metric_steps(
                        protocol.get("post_metric_steps", []),
                        citekey=citekey,
                    ),
                    ensure_ascii=False,
                    separators=(",", ":"),
                ),
                "post_metric_status": post_metric_status(protocol, path=path),
                "post_metric_summary": post_metric_summary(
                    protocol.get("post_metric_steps", [])
                ),
                "matrix_column": column,
                "confidence": protocol["confidence"],
                "evidence_ids": joined(global_evidence_ids),
                "details": joined(protocol.get("details")),
            }
            protocol_rows.append(row)

            for context in protocol_contexts:
                grouped_datasets: dict[str, list[tuple[str, dict[str, str]]]] = defaultdict(list)
                for reported_dataset in context["datasets"]:
                    resolved = resolve_dataset_identifier(
                        reported_dataset,
                        dataset_identifier_map,
                        source_work_id=work_id,
                    )
                    grouped_datasets[resolved["canonical"]].append(
                        (reported_dataset, resolved)
                    )
                for dataset, identities in sorted(grouped_datasets.items()):
                    rule_key = (citekey, context["id"], dataset)
                    reporting_rule = reporting_tier_rules.get(rule_key)
                    reporting_tier = ""
                    reporting_tier_evidence_ids: list[str] = []
                    reporting_tier_details = ""
                    if reporting_rule:
                        used_reporting_rules.add(rule_key)
                        overrides = reporting_rule.get("overrides", {})
                        reporting_tier = overrides.get(
                            protocol["id"], reporting_rule["default"]
                        )
                        if protocol["id"] in overrides:
                            used_reporting_overrides.add((*rule_key, protocol["id"]))
                        unknown_tier_evidence = set(
                            reporting_rule.get("evidence", [])
                        ) - set(evidence)
                        if unknown_tier_evidence:
                            fail(
                                f"{REPORTING_TIERS_PATH}: {rule_key} has unknown "
                                f"evidence {sorted(unknown_tier_evidence)}"
                            )
                        reporting_tier_evidence_ids = [
                            f"{citekey}__{item}"
                            for item in reporting_rule.get("evidence", [])
                        ]
                        for evidence_id in reporting_tier_evidence_ids:
                            if protocol_id not in evidence_to_protocols[evidence_id]:
                                evidence_to_protocols[evidence_id].append(protocol_id)
                            context_id = f"{citekey}__{context['id']}"
                            if context_id not in evidence_to_contexts[evidence_id]:
                                evidence_to_contexts[evidence_id].append(context_id)
                        reporting_tier_details = reporting_rule.get("details", "")
                    subset_scope, subset_details = context_dataset_selection(
                        context, identities, path=path
                    )
                    resolved_mechanisms, resolved_mechanism_compositions = (
                        resolve_context_dataset_mechanisms(
                            context,
                            identities,
                            is_single_dataset_context=len(grouped_datasets) == 1,
                            path=path,
                        )
                    )
                    (
                        dataset_reported,
                        dataset_identity_relation,
                        dataset_identity_details,
                    ) = context_dataset_identity(context, identities)
                    protocol_context_rows.append(
                        {
                            "protocol_context_id": (
                                f"{protocol_id}__{context['id']}__{dataset}"
                            ),
                            "protocol_id": protocol_id,
                            "work_id": work_id,
                            "paper": citekey,
                            "role": paper["role"],
                            "context_id": f"{citekey}__{context['id']}",
                            "dataset": dataset,
                            "dataset_reported": dataset_reported,
                            "dataset_identity_relation": dataset_identity_relation,
                            "dataset_identity_details": dataset_identity_details,
                            "subset_scope": subset_scope,
                            "subset_details": subset_details,
                            "intervention_compositions": compact_json(
                                context["intervention_compositions"]
                            ),
                            "intervention_mechanisms": joined(resolved_mechanisms),
                            "intervention_mechanism_compositions": (
                                compact_json(resolved_mechanism_compositions)
                                if resolved_mechanism_compositions
                                else ""
                            ),
                            "target_context_data": context["target_context_data"],
                            "target_context_combination_component_support": compact_json(
                                context.get("target_context_combination_component_support")
                            ),
                            "dose_generalization": joined(
                                context.get("dose_generalization")
                            ),
                            "time_generalization": joined(
                                context.get("time_generalization")
                            ),
                            "composition_reporting": joined(
                                context.get("composition_reporting")
                            ),
                            "split_provenance": joined(
                                context.get("split_provenance")
                            ),
                            "external_training_provenance": joined(
                                context.get("external_training_provenance")
                            ),
                            "evaluation_sampling": joined(
                                context.get("evaluation_sampling")
                            ),
                            "reporting_tier": reporting_tier,
                            "reporting_tier_evidence_ids": joined(
                                reporting_tier_evidence_ids
                            ),
                            "reporting_tier_details": reporting_tier_details,
                            "evidence_ids": joined(
                                [
                                    f"{citekey}__{evidence_id}"
                                    for evidence_id in context.get("evidence", [])
                                ]
                            ),
                            "details": joined(context.get("details")),
                        }
                    )

        for summary in data.get("summaries", []):
            validate_summary(
                summary,
                path=path,
                protocol_ids=local_protocol_ids,
                evidence_ids=set(evidence),
            )
            summary_id = f"{citekey}__{summary['id']}"
            if summary_id in seen_summary_ids:
                fail(f"{path}: duplicate summary id {summary_id}")
            seen_summary_ids.add(summary_id)

            local_evidence_ids = list(summary["evidence"])
            for step in summary["post_metric_steps"]:
                for evidence_id in step["evidence"]:
                    if evidence_id not in local_evidence_ids:
                        local_evidence_ids.append(evidence_id)
            global_evidence_ids = [f"{citekey}__{item}" for item in local_evidence_ids]
            for evidence_id in global_evidence_ids:
                evidence_to_summaries[evidence_id].append(summary_id)

            summary_rows.append(
                {
                    "summary_id": summary_id,
                    "work_id": work_id,
                    "paper": citekey,
                    "role": paper["role"],
                    "label": summary["label"],
                    "input_protocol_ids": joined(
                        [f"{citekey}__{item}" for item in summary["inputs"]]
                    ),
                    "post_metric_steps": json.dumps(
                        public_post_metric_steps(
                            summary["post_metric_steps"],
                            citekey=citekey,
                        ),
                        ensure_ascii=False,
                        separators=(",", ":"),
                    ),
                    "post_metric_summary": post_metric_summary(
                        summary["post_metric_steps"]
                    ),
                    "confidence": summary["confidence"],
                    "evidence_ids": joined(global_evidence_ids),
                    "details": joined(summary.get("details")),
                }
            )

        pending_evidence.extend((paper, item) for item in evidence.values())

    unused_reporting_rules = set(reporting_tier_rules) - used_reporting_rules
    if unused_reporting_rules:
        fail(
            f"{REPORTING_TIERS_PATH}: unused reporting-tier rules "
            f"{sorted(unused_reporting_rules)}"
        )
    expected_reporting_overrides = {
        (*key, protocol_id)
        for key, rule in reporting_tier_rules.items()
        for protocol_id in rule.get("overrides", {})
    }
    unused_reporting_overrides = (
        expected_reporting_overrides - used_reporting_overrides
    )
    if unused_reporting_overrides:
        fail(
            f"{REPORTING_TIERS_PATH}: unused reporting-tier overrides "
            f"{sorted(unused_reporting_overrides)}"
        )

    orphan_evidence = sorted(
        evidence_id
        for evidence_id in seen_evidence_ids
        if not evidence_to_protocols[evidence_id]
        and not evidence_to_contexts[evidence_id]
        and not evidence_to_summaries[evidence_id]
    )
    if orphan_evidence:
        fail(
            "Evidence records must substantiate a protocol, context, summary, "
            f"normalization, or post-metric operation; orphan records: {orphan_evidence}"
        )

    for paper, item in pending_evidence:
        citekey = paper["citekey"]
        evidence_id = f"{citekey}__{item['id']}"
        evidence_rows.append(
            {
                "evidence_id": evidence_id,
                "work_id": paper["work_id"],
                "source_work_id": item.get("source_work_id", paper["work_id"]),
                "paper": citekey,
                "source_type": item["source_type"],
                "source_url": joined(item.get("source_url")),
                "external_only_reason": joined(item.get("external_only_reason")),
                "document_sha256": joined(item.get("document_sha256")),
                "line_start": joined(item.get("line_start")),
                "line_end": joined(item.get("line_end")),
                "locator": joined(item.get("locator")),
                "excerpt": item["excerpt"],
                "interpretation": item["interpretation"],
                "repo_url": joined(item.get("repo_url")),
                "commit": joined(item.get("commit")),
                "file_path": joined(item.get("file_path")),
                "permalink": joined(item.get("permalink")),
                "protocol_ids": joined(sorted(evidence_to_protocols[evidence_id])),
                "context_ids": joined(sorted(evidence_to_contexts[evidence_id])),
                "summary_ids": joined(sorted(evidence_to_summaries[evidence_id])),
            }
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with (OUTPUT_DIR / "protocols.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PROTOCOL_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(protocol_rows, key=lambda row: row["protocol_id"]))

    with (OUTPUT_DIR / "protocol_contexts.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=PROTOCOL_CONTEXT_FIELDS, lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(
            sorted(
                protocol_context_rows,
                key=lambda row: row["protocol_context_id"],
            )
        )

    with (OUTPUT_DIR / "summaries.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(summary_rows, key=lambda row: row["summary_id"]))

    with (OUTPUT_DIR / "evidence.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=EVIDENCE_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(evidence_rows, key=lambda row: row["evidence_id"]))

    columns = sorted({column for values in paper_columns.values() for column in values})
    with (OUTPUT_DIR / "paper_protocol_matrix.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["paper", *columns])
        for paper in sorted(paper_columns):
            writer.writerow([paper, *[int(column in paper_columns[paper]) for column in columns]])

    print(
        f"Wrote {len(protocol_rows)} protocols, {len(summary_rows)} summaries, "
        f"{len(evidence_rows)} evidence records, "
        f"{len(protocol_context_rows)} protocol-context records, "
        f"and a {len(paper_columns)} x {len(columns)} diagnostic matrix."
    )


V3_RECORD_TYPES = {"paper", "challenge", "model_release"}
V3_ROLES = {"model_paper", "model_release", "independent_benchmark"}
V3_EXPRESSION_SCALES = {
    "counts", "linear_normalized_expression", "log_expression",
    "standardized_expression", "not_applicable", "other", "unknown",
}
V3_INPUT_REFERENCE_POPULATIONS = REFERENCE_BASES | {"unknown"}
V3_PIPELINE_COMPLETENESS = {"complete", "partial", "unknown"}
V3_REPRESENTATION_OPERATIONS = {
    "sum_counts_across_cells", "mean_expression_across_cells", "normalize_counts",
    "log_transform", "z_score_features", "subtract_reference", "embed",
    "compute_differential_expression", "compute_gene_variance",
    "compute_gene_other_stat", "compute_cell_state_composition", "other",
}
V3_GENE_OTHER_STATS = {"skewness", "excess_kurtosis", "zero_count"}
V3_GENE_OTHER_STAT_ALLOWED_KEYS = {
    "operation",
    "statistic",
    "details",
    "evidence",
}
V3_NORMALIZE_COUNTS_METHODS = {
    "total_count", "transcripts_per_million",
    "deseq2_median_of_ratios", "other",
}
V3_NORMALIZE_COUNTS_TARGET_STRATEGIES = {
    "fixed", "median_input_total", "not_applicable", "unknown", "other",
}
V3_EMBED_TARGET_SPACES = {
    "pca", "nonlinear_latent", "foundation_model", "biological_program", "other",
}
V3_EMBED_ENRICHMENT_METHODS = HIT_TRUTH_SCORE_METHODS - {
    "direct_measurement", "other",
}
V3_EMBED_METHODS = {
    "pca", "foundation_model", "nonlinear_latent",
    *V3_EMBED_ENRICHMENT_METHODS,
    "other", "unknown",
}
V3_EMBED_FIT_SCOPES = {
    "training_split",
    "controls_only",
    "observed_data",
    "pooled_observed_and_predicted",
    "pretrained",
    "not_applicable",
    "other",
    "unknown",
}
V3_EMBED_ALLOWED_KEYS = {
    "operation",
    "target_space",
    "method",
    "resource",
    "dimensions",
    "fit_scope",
    "details",
    "evidence",
}
V3_SUBTRACT_REFERENCE_ALLOWED_KEYS = {
    "operation",
    "reference_population",
    "details",
    "evidence",
}
V3_REFERENCE_MATCHING_POLICIES = {
    "matched",
    "no_matching",
    "unspecified",
}
V3_REFERENCE_MATCHING_FACTORS = {
    "batch",
    "plate",
    "replicate",
    "cell_line",
    "cell_type",
    "donor",
    "timepoint",
    "cell_level",
    "other",
}
V3_REFERENCE_PAIRINGS = {
    "shared_observed",
    "split_observed",
    "separate_predicted",
    "observed_only",
    "unspecified",
}
V3_REFERENCE_SAMPLINGS = {
    "fixed_count",
    "sampled_unspecified",
}
V3_MATRIX_REFERENCE_LABELS = {
    "none": "uncentered",
    "control": "control-centered",
    "training_perturbations": "pert-centered",
    "additive_single_perturbations": "additive-single-centered",
    "other": "other-centered",
}
V3_FEATURE_SETS = {"all", "hvg", "heg", "deg", "curated", "other"}
V3_TARGET_GENE_POLICIES = {
    "ordinary", "exclude_own_target", "exclude_all_panel_targets",
    "force_include_target", "not_applicable", "unspecified",
}
V3_TARGET_EXCLUSION_POLICIES = {
    "exclude_own_target", "exclude_all_panel_targets",
}
V3_TARGET_EXCLUSION_STAGES = {
    "before_feature_selection", "after_feature_selection",
    "not_applicable", "unknown",
}
V3_TARGET_POLICY_BACKFILL = {
    "yes", "no", "not_applicable", "unknown",
}
V3_FEATURE_RANKING_BASES = {"significance", "effect", "expression", "other"}
V3_FEATURE_UNIVERSE_RANKINGS = {
    "control_variance", "expression_variance", "other", "unknown",
}
V3_DE_RANKING_BASES = {
    "significance", "test_statistic", "p_value", "adjusted_p_value",
    "signed_score", "effect", "effect_size", "other", "unknown",
}
V3_FEATURE_DE_RANKING_COMPATIBILITY = {
    "significance": {
        "significance", "test_statistic", "p_value", "adjusted_p_value",
        "signed_score",
    },
    "effect": {"effect", "effect_size"},
    "other": {"other", "unknown"},
}
V3_WEIGHTING_SCHEMES = {"unweighted", "weighted"}
V3_WEIGHT_SOURCES = {"de_statistic", "effect_magnitude", "variance_ratio", "other"}
V3_WEIGHTED_REQUIRED_KEYS = {
    "scheme",
    "weight_source",
    "reference_population",
    "data",
    "transform",
}
V3_WEIGHTED_ALLOWED_KEYS = V3_WEIGHTED_REQUIRED_KEYS | {"details"}
V3_METRIC_SCOPE_KINDS = {"within_or_general", "cross_perturbation"}
V3_CELL_SAMPLE_SIZE_POLICIES = {
    "matched_equal",
    "independent_cap",
    "fixed_predicted",
    "no_subsampling",
    "other",
    "not_applicable",
    "unspecified",
}
V3_CELL_SAMPLE_SIZE_SUBSTANTIVE_POLICIES = {
    "matched_equal",
    "independent_cap",
    "fixed_predicted",
    "no_subsampling",
    "other",
}
V3_CELL_SAMPLE_SIZE_N_ALLOWED = {
    "matched_equal",
    "independent_cap",
    "fixed_predicted",
    "other",
}
V3_CELL_SAMPLE_SIZE_N_REQUIRED = {
    "independent_cap",
    "fixed_predicted",
}
V3_CELL_SAMPLE_SIZE_EQUAL_GUARANTEED = {
    "matched_equal": "true",
    "independent_cap": "false",
    "fixed_predicted": "false",
    "no_subsampling": "false",
}
V3_CODE_REVIEW_OUTCOMES = {"code_evidence_linked", "no_verifiable_code"}
V3_DISCREPANCY_KINDS = {
    "formula_bug",
    "feature_selection_mismatch",
    "preprocessing_mismatch",
    "aggregation_axis_mismatch",
    "target_policy_mismatch",
    "reference_mismatch",
    "de_method_mismatch",
    "other",
}
V3_DISCREPANCY_RANKING_IMPACTS = {
    "changes_rankings",
    "rank_preserving",
    "unknown",
}
V3_DISCREPANCY_KEYS = {"kinds", "ranking_impact", "evidence", "summary"}
V3_CROSS_METHODS = {
    "observed_query_rank", "predicted_query_rank", "unspecified_query_rank",
    "neighborhood_agreement", "reference_cluster_assignment_agreement",
    "independent_partition_agreement", "similarity_matrix_agreement",
    "cross_perturbation_effect_size_agreement", "perturbation_hit_retrieval",
}
V3_COMPARISON_AXES = {
    "across_features_per_condition",
    "across_cells_and_features_per_condition",
    "across_features_per_cell",
    "across_conditions",
    "across_conditions_per_feature",
    "across_conditions_and_features",
    "other",
    "unresolved",
}
V3_CROSS_CONDITION_AXES = {
    "across_conditions",
    "across_conditions_per_feature",
    "across_conditions_and_features",
    "other",
}
V3_DISCRIMINATION_DISTANCE_METRICS = {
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
}
V3_DISCRIMINATION_CANDIDATE_POOLS = {
    "held_out_only",
    "held_out_plus_training",
    "held_out_plus_controls",
    "cross_context_pooled",
    "subsampled",
    "other",
    "unspecified",
}
V3_TIE_HANDLINGS = {
    "best_rank",
    "worst_rank",
    "average_rank",
    "ordinal",
    "random",
    "other",
    "unspecified",
}
V3_DISCRIMINATION_TIE_HANDLINGS = V3_TIE_HANDLINGS
V3_DISCRIMINATION_RANK_DENOMINATORS = {
    "n",
    "n_minus_1",
    "not_applicable",
    "unspecified",
}
V3_DISCRIMINATION_METRICS = {
    "perturbation_discrimination_score",
    "topk_retrieval_accuracy",
    "retrieval_median_rank",
    "retrieval_reciprocal_rank",
}
V3_DISCRIMINATION_DISTANCE_GROUPS = {
    "l1_distance": "mae",
    "mae": "mae",
    "l2_distance": "mse",
    "squared_euclidean_distance": "mse",
    "mse": "mse",
    "rmse": "mse",
    "cosine_distance": "cosine",
    "cosine_similarity": "cosine",
    "pearson": "pearson",
    "energy_distance": "energy",
    "topk_overlap": "topk-recall",
    "unspecified": "unspecified",
}
V3_REPORTING_STATUSES = {"encoded", "unresolved", "not_publicly_documented"}
V3_DE_STATISTICAL_TEST_METHODS = {
    "wilcoxon_mann_whitney", "t_test", "t_test_overestim_var",
    "deseq2", "edger", "limma",
}
V3_DE_METHODS = V3_DE_STATISTICAL_TEST_METHODS | {
    "effect_size_only", "unknown", "other",
}
V3_DE_MULTIPLE_TESTING = {
    "none", "not_applicable", "benjamini_hochberg", "bonferroni",
    "unknown", "other",
}
V3_DE_STATISTICAL_RANKING_BASES = {
    "significance", "test_statistic", "p_value", "adjusted_p_value",
}
V3_DE_STATISTICAL_THRESHOLD_QUANTITIES = {
    "significance", "test_statistic", "p_value", "adjusted_p_value",
    "fdr", "q_value",
}
V3_DE_EVIDENCE_BASES = {
    "effect_size", "test_statistic", "p_value", "adjusted_p_value",
    "signed_score", "class_label", "mixed", "unknown", "other",
}
V3_DE_OBJECTS = {
    "continuous_evidence", "ranked_genes", "binary_calls", "signed_classes",
    "top_k_set",
}
V3_DE_TARGET_CLASSES = {"up", "down", "unchanged"}
V3_DE_POLARITY_REQUIRED_METRICS = {"f1", "precision", "recall"}
V3_DE_JOINT_MULTICLASS_METRICS = {
    "macro_f1",
    "accuracy",
    "balanced_accuracy",
    "direction_accuracy",
    "direction_error",
    "opposite_direction_fraction",
    "direction_fidelity_yield",
    "direction_reach_at_fixed_purity",
    "pattern_consistency",
}
V3_DE_OBJECT_MATRIX_SLUGS = {
    "continuous_evidence": "de-score",
    "ranked_genes": "de-ranking",
    "top_k_set": "deg-set",
    "binary_calls": "deg-set",
    "signed_classes": "deg-direction",
}
V3_PROTOCOL_FIELDS = [
    "protocol_id", "work_id", "paper", "record_type", "role", "coverage",
    "reporting_tiers", "contexts", "datasets", "datasets_reported",
    "dataset_identity_relations", "intervention_compositions",
    "intervention_mechanisms", "target_context_data",
    "target_context_combination_component_support", "dose_generalization",
    "time_generalization", "composition_reporting", "split_provenance",
    "external_training_provenance", "context_details", "evaluation_sampling", "observed_representation",
    "predicted_representation", "population", "space", "centering",
    "reference_population", "reference_matching_policy", "reference_matching_factors",
    "reference_pairing", "reference_sampling", "reference_sample_size",
    "reference_details", "reference_construction_confidence",
    "reference_construction_evidence_ids", "reference_construction_unresolved_reason",
    "feature_set",
    "feature_ranking_basis", "feature_details", "feature_k", "feature_k_bin",
    "feature_universe_set", "feature_universe_k", "feature_universe_ranking",
    "feature_de_definition", "target_gene_policy",
    "target_policy_exclusion_stage", "target_policy_backfill",
    "target_policy_details", "target_policy_evidence_ids",
    "target_policy_confidence", "target_policy_unresolved_reason",
    "weighting", "weight_source", "weight_reference", "weight_data",
    "weight_transform", "cell_sample_size_policy", "cell_sample_size_n",
    "cell_sample_size_equal_guaranteed", "cell_sample_size_details",
    "cell_sample_size_evidence_ids", "cell_sample_size_confidence",
    "cell_sample_size_unresolved_reason", "metric_family", "metric_reported", "metric_canonical",
    "wide_display_family",
    "comparison_axis",
    "cross_perturbation_group", "cross_perturbation_method",
    "discrimination_distance_metric", "discrimination_top_k", "discrimination_candidate_pool",
    "discrimination_tie_handling", "discrimination_rank_denominator",
    "discrimination_details", "hit_target",
    "hit_truth_source", "hit_truth_score_method", "hit_truth_resource",
    "hit_truth_rule", "hit_truth_threshold", "hit_truth_multiple_testing",
    "de_definition", "code_review_outcome", "code_review_evidence_ids",
    "code_review_details", "code_review_has_discrepancy",
    "code_review_discrepancy_kinds", "code_review_discrepancy_ranking_impact",
    "code_review_discrepancy_evidence_ids", "code_review_discrepancy_summary",
    "matrix_column", "confidence", "evidence_ids", "details",
]
V3_PIPELINE_FIELDS = [
    "reporting_pipeline_id", "work_id", "paper", "record_type", "role", "label",
    "input_protocol_ids", "status", "steps", "step_summary", "confidence",
    "evidence_ids", "details",
]
V3_EVIDENCE_FIELDS = [
    "evidence_id", "work_id", "source_work_id", "paper", "source_type",
    "source_url", "external_only_reason", "document_sha256", "line_start",
    "line_end", "locator", "excerpt", "interpretation", "repo_url", "commit",
    "file_path", "permalink", "protocol_ids", "context_ids",
    "reporting_pipeline_ids",
]
V3_PROTOCOL_CONTEXT_FIELDS = [
    "protocol_context_id", "protocol_id", "work_id", "paper", "record_type",
    "role", "context_id", "dataset", "dataset_reported",
    "dataset_identity_relation", "dataset_identity_details",
    "subset_scope", "subset_details",
    "intervention_compositions", "intervention_mechanisms",
    "intervention_mechanism_compositions", "target_context_data",
    "target_context_combination_component_support", "dose_generalization",
    "time_generalization", "composition_reporting", "split_provenance",
    "external_training_provenance", "evaluation_sampling",
    "reporting_tier", "reporting_tier_evidence_ids", "reporting_tier_details",
    "evidence_ids", "details",
]


def v3_load_registries() -> dict[str, dict[str, Any]]:
    metric_path = ROOT / "metric_registry.yaml"
    metric_doc = yaml.safe_load(metric_path.read_text())
    if metric_doc.get("version") != "4.0":
        fail("metric_registry.yaml must declare version 4.0")
    metrics = {item["id"]: item for item in metric_doc["metrics"]}
    if len(metrics) != len(metric_doc["metrics"]):
        fail(f"{metric_path}: duplicate metric id")
    for metric_id, item in metrics.items():
        if not re.fullmatch(r"[a-z][a-z0-9_]*", str(metric_id)):
            fail(
                f"{metric_path}: metric id {metric_id!r} must be lowercase_snake_case"
            )
        label = item.get("label")
        if not isinstance(label, str) or not label.strip():
            fail(f"{metric_path}: metric {metric_id} requires non-empty label")
        definition = item.get("definition")
        if not isinstance(definition, str) or not definition.strip():
            fail(f"{metric_path}: metric {metric_id} requires non-empty definition")
        if definition.strip().startswith("Controlled canonical metric key"):
            fail(
                f"{metric_path}: metric {metric_id} uses placeholder definition; "
                "provide a concise mathematical definition"
            )
        if item.get("scope_kind") not in V3_METRIC_SCOPE_KINDS:
            fail(
                f"{metric_path}: metric {metric_id} must set scope_kind in "
                f"{sorted(V3_METRIC_SCOPE_KINDS)}, got {item.get('scope_kind')!r}"
            )
        if "allowed_ranking_equivalence_families" in item or "wide_display_families" in item:
            fail(
                f"{metric_path}: metric {metric_id} uses retired "
                "allowed_ranking_equivalence_families / wide_display_families keys"
            )
        if metric_id in V3_DISCRIMINATION_METRICS:
            if item.get("wide_display_derivation") != "perturbation_discrimination":
                fail(
                    f"{metric_path}: discrimination metric {metric_id} must set "
                    "wide_display_derivation='perturbation_discrimination'"
                )
            if "wide_display_family" in item:
                fail(
                    f"{metric_path}: discrimination metric {metric_id} cannot set "
                    "fixed wide_display_family"
                )
        else:
            wide = item.get("wide_display_family")
            if not isinstance(wide, str) or not wide.strip():
                fail(
                    f"{metric_path}: metric {metric_id} must provide a non-empty "
                    "wide_display_family string"
                )
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", wide):
                fail(
                    f"{metric_path}: metric {metric_id} wide_display_family "
                    f"{wide!r} must be lowercase-kebab-case"
                )
            if "wide_display_derivation" in item:
                fail(
                    f"{metric_path}: non-discrimination metric {metric_id} cannot "
                    "set wide_display_derivation"
                )
    unregistered_distances = (
        V3_DISCRIMINATION_DISTANCE_METRICS - {"unspecified"} - set(metrics)
    )
    if unregistered_distances:
        fail(
            f"{metric_path}: V3_DISCRIMINATION_DISTANCE_METRICS contains keys "
            f"absent from metric_registry.yaml: {sorted(unregistered_distances)}"
        )
    if set(V3_DISCRIMINATION_DISTANCE_GROUPS) != V3_DISCRIMINATION_DISTANCE_METRICS:
        fail("V3_DISCRIMINATION_DISTANCE_GROUPS must cover V3_DISCRIMINATION_DISTANCE_METRICS")
    return metrics


def v3_derive_wide_display_family(
    protocol: dict[str, Any], metric: dict[str, Any]
) -> str:
    metric_id = protocol["metric_canonical"]
    if metric_id not in V3_DISCRIMINATION_METRICS:
        return metric["wide_display_family"]
    method = protocol["cross_perturbation_method"]
    if method == "predicted_query_rank":
        prefix = "transposed-retrieval"
    elif method == "observed_query_rank":
        prefix = "retrieval"
    elif method == "unspecified_query_rank":
        prefix = "unspecified-retrieval"
    else:
        fail(f"Unsupported perturbation_discrimination method {method!r}")
    block = protocol["perturbation_discrimination"]
    if metric_id == "perturbation_discrimination_score":
        summary = "rank"
    elif metric_id == "retrieval_median_rank":
        summary = "median-rank"
    elif metric_id == "retrieval_reciprocal_rank":
        summary = "reciprocal-rank"
    elif metric_id == "topk_retrieval_accuracy":
        summary = f"top{block['top_k']}"
    else:
        fail(f"Unsupported discrimination metric {metric_id!r}")
    dist_group = V3_DISCRIMINATION_DISTANCE_GROUPS[block["distance_metric"]]
    return f"{prefix}-{summary}-{dist_group}"


def v3_validate_evidence_links(
    values: Any, *, evidence_ids: set[str], path: Path, owner: str,
    required: bool = True,
) -> None:
    if not isinstance(values, list) or (required and not values):
        fail(f"{path}: {owner} evidence must be {'a non-empty ' if required else 'a '}list")
    unknown = set(values) - evidence_ids
    if unknown:
        fail(f"{path}: {owner} has unknown evidence {sorted(unknown)}")


def v3_validate_representation(
    block: dict[str, Any], *, path: Path, owner: str, evidence_ids: set[str]
) -> None:
    if not isinstance(block, dict):
        fail(f"{path}: {owner} must be a mapping")
    input_state = block.get("input_state", {})
    output = block.get("output", {})
    if input_state.get("population") not in POPULATIONS or output.get("population") not in POPULATIONS:
        fail(f"{path}: {owner} has invalid population")
    if input_state.get("space") not in SPACES or output.get("space") not in SPACES:
        fail(f"{path}: {owner} has invalid space")
    if input_state.get("expression_scale") not in V3_EXPRESSION_SCALES:
        fail(f"{path}: {owner} has invalid expression_scale")
    input_ref = input_state.get("reference_population")
    if input_ref is not None and input_ref not in V3_INPUT_REFERENCE_POPULATIONS:
        fail(
            f"{path}: {owner} has invalid input_state.reference_population "
            f"{input_ref!r}"
        )
    if block.get("pipeline_completeness") not in V3_PIPELINE_COMPLETENESS:
        fail(f"{path}: {owner} has invalid pipeline_completeness")
    v3_validate_evidence_links(
        block.get("evidence", []), evidence_ids=evidence_ids, path=path,
        owner=owner, required=False,
    )
    if not isinstance(block.get("steps"), list):
        fail(f"{path}: {owner}.steps must be a list")
    for index, step in enumerate(block["steps"]):
        operation = step.get("operation")
        if operation not in V3_REPRESENTATION_OPERATIONS:
            fail(f"{path}: {owner} step {index} invalid operation {operation!r}")
        if step.get("evidence") is not None:
            v3_validate_evidence_links(
                step["evidence"], evidence_ids=evidence_ids, path=path,
                owner=f"{owner} step {index}",
            )
        if operation == "normalize_counts":
            if step.get("method") not in V3_NORMALIZE_COUNTS_METHODS:
                fail(f"{path}: {owner} step {index} invalid normalization method")
            target = step.get("target")
            if not isinstance(target, dict):
                fail(f"{path}: {owner} step {index} normalization target must be a mapping")
            strategy = target.get("strategy")
            if strategy not in V3_NORMALIZE_COUNTS_TARGET_STRATEGIES:
                fail(f"{path}: {owner} step {index} invalid normalization target")
            value = target.get("value")
            if strategy == "fixed":
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    fail(f"{path}: {owner} step {index} fixed target needs numeric value")
            elif value is not None:
                fail(
                    f"{path}: {owner} step {index} normalization target {strategy!r} "
                    f"must use value: null (got {value!r})"
                )
        if operation == "log_transform":
            if step.get("base") not in {"e", 2, 10, "other"} or not isinstance(
                step.get("pseudocount"), (int, float)
            ):
                fail(f"{path}: {owner} step {index} invalid log transform")
        if operation == "subtract_reference":
            extra = set(step.keys()) - V3_SUBTRACT_REFERENCE_ALLOWED_KEYS
            if extra:
                fail(
                    f"{path}: {owner} step {index} subtract_reference has unsupported keys "
                    f"{sorted(extra)}"
                )
            step_ref = step.get("reference_population")
            if step_ref not in (REFERENCE_BASES - {"none"}):
                fail(
                    f"{path}: {owner} step {index} subtract_reference invalid "
                    f"reference_population {step_ref!r}"
                )
            if (
                input_ref in {"control", "training_perturbations", "additive_single_perturbations"}
                and step_ref == input_ref
            ):
                fail(
                    f"{path}: {owner} step {index} redundantly subtracts "
                    f"reference_population={input_ref!r} already baked into input_state"
                )
        if operation == "embed":
            extra = set(step.keys()) - V3_EMBED_ALLOWED_KEYS
            if extra:
                fail(
                    f"{path}: {owner} step {index} embed has unsupported keys "
                    f"{sorted(extra)}"
                )
            target_space = step.get("target_space")
            if target_space not in V3_EMBED_TARGET_SPACES:
                fail(
                    f"{path}: {owner} step {index} embed invalid target_space "
                    f"{target_space!r}"
                )
            embed_method = step.get("method")
            if embed_method not in V3_EMBED_METHODS:
                fail(
                    f"{path}: {owner} step {index} embed invalid method "
                    f"{embed_method!r}"
                )
            fit_scope = step.get("fit_scope")
            if fit_scope not in V3_EMBED_FIT_SCOPES:
                fail(
                    f"{path}: {owner} step {index} embed invalid fit_scope "
                    f"{fit_scope!r}"
                )
            if "dimensions" in step:
                dims = step["dimensions"]
                if not isinstance(dims, int) or isinstance(dims, bool) or dims <= 0:
                    fail(
                        f"{path}: {owner} step {index} embed dimensions must be a "
                        f"positive integer, got {dims!r}"
                    )
            if "resource" in step:
                resource = step["resource"]
                if not isinstance(resource, str) or not resource.strip():
                    fail(
                        f"{path}: {owner} step {index} embed resource must be a "
                        "non-empty string"
                    )
            if "details" in step:
                details_val = step["details"]
                if not isinstance(details_val, str) or not details_val.strip():
                    fail(
                        f"{path}: {owner} step {index} embed details must be a "
                        "non-empty string"
                    )
            if (
                embed_method in {"other", "unknown"}
                or fit_scope in {"other", "unknown"}
            ) and not str(step.get("details") or "").strip():
                fail(
                    f"{path}: {owner} step {index} embed with method={embed_method!r} "
                    f"and fit_scope={fit_scope!r} requires non-empty details"
                )
        if operation == "compute_gene_other_stat":
            extra = set(step.keys()) - V3_GENE_OTHER_STAT_ALLOWED_KEYS
            if extra:
                fail(
                    f"{path}: {owner} step {index} compute_gene_other_stat has "
                    f"unsupported keys {sorted(extra)}"
                )
            stat = step.get("statistic")
            if stat not in V3_GENE_OTHER_STATS:
                fail(
                    f"{path}: {owner} step {index} compute_gene_other_stat invalid "
                    f"statistic {stat!r}"
                )
            if "details" in step and (
                not isinstance(step["details"], str) or not step["details"].strip()
            ):
                fail(
                    f"{path}: {owner} step {index} compute_gene_other_stat details "
                    "must be a non-empty string"
                )
    if (
        output.get("population") == "gene_other_stat"
        and input_state.get("population") != "gene_other_stat"
        and not any(
            step.get("operation") == "compute_gene_other_stat"
            for step in block["steps"]
        )
    ):
        fail(
            f"{path}: {owner} output population 'gene_other_stat' requires "
            "a compute_gene_other_stat step"
        )


def v3_validate_de(
    definition: dict[str, Any],
    *,
    path: Path,
    owner: str,
    allow_target_class: bool = False,
) -> None:
    checks = (
        ("method", V3_DE_METHODS),
        ("reference_population", REFERENCE_BASES),
        ("multiple_testing", V3_DE_MULTIPLE_TESTING),
        ("evidence_basis", V3_DE_EVIDENCE_BASES),
        ("evaluated_object", V3_DE_OBJECTS),
        ("applies_to", {"observed", "predicted", "both"}),
    )
    for field, vocabulary in checks:
        if definition.get(field) not in vocabulary:
            fail(f"{path}: {owner} invalid {field}")
    if "target_class" in definition:
        if not allow_target_class:
            fail(
                f"{path}: {owner} cannot set target_class "
                "(only allowed on protocol-level de_definition)"
            )
        target_class = definition["target_class"]
        if not isinstance(target_class, str) or target_class not in V3_DE_TARGET_CLASSES:
            fail(f"{path}: {owner} invalid target_class {target_class!r}")
        if definition.get("evaluated_object") != "signed_classes":
            fail(
                f"{path}: {owner} target_class={target_class!r} requires "
                "evaluated_object='signed_classes'"
            )
    thresholds = definition.get("thresholds")
    if not isinstance(thresholds, list):
        fail(f"{path}: {owner} thresholds must be a list")
    ranking_basis = definition.get("ranking_basis")
    if ranking_basis is not None and ranking_basis not in V3_DE_RANKING_BASES:
        fail(f"{path}: {owner} invalid ranking_basis")
    tie_handling = definition.get("tie_handling")
    if tie_handling is not None:
        if not isinstance(tie_handling, str) or tie_handling not in V3_TIE_HANDLINGS:
            fail(f"{path}: {owner} invalid tie_handling {tie_handling!r}")
        if (
            definition.get("top_k") is None
            and definition.get("evaluated_object") not in {"ranked_genes", "top_k_set"}
        ):
            fail(
                f"{path}: {owner} tie_handling requires top_k or "
                "evaluated_object in {'ranked_genes', 'top_k_set'}"
            )
        if tie_handling == "other" and not str(
            definition.get("ranking_details") or definition.get("details") or ""
        ).strip():
            fail(f"{path}: {owner} tie_handling='other' requires details")
    method = definition["method"]
    multiple_testing = definition["multiple_testing"]
    if method == "effect_size_only":
        if multiple_testing != "not_applicable":
            fail(
                f"{path}: {owner} effect_size_only requires "
                "multiple_testing='not_applicable'"
            )
        if definition["evidence_basis"] != "effect_size":
            fail(
                f"{path}: {owner} effect_size_only requires "
                "evidence_basis='effect_size'"
            )
        if ranking_basis in V3_DE_STATISTICAL_RANKING_BASES:
            fail(
                f"{path}: {owner} effect_size_only cannot use statistical "
                f"ranking_basis={ranking_basis!r}"
            )
        for index, threshold in enumerate(thresholds):
            if (
                isinstance(threshold, dict)
                and threshold.get("quantity") in V3_DE_STATISTICAL_THRESHOLD_QUANTITIES
            ):
                fail(
                    f"{path}: {owner} effect_size_only threshold {index} cannot "
                    f"use statistical quantity={threshold.get('quantity')!r}"
                )
    elif method in V3_DE_STATISTICAL_TEST_METHODS and multiple_testing == "not_applicable":
        fail(
            f"{path}: {owner} statistical test method={method!r} cannot use "
            "multiple_testing='not_applicable' (use 'none' or 'unknown')"
        )


def v3_validate_feature_de_ranking_consistency(
    features: dict[str, Any], *, path: Path, owner: str
) -> None:
    """Reject contradictory coarse and detailed DE ranking annotations."""
    definition = features.get("de_definition")
    if not isinstance(definition, dict):
        return
    feature_basis = features.get("feature_ranking_basis")
    de_basis = definition.get("ranking_basis")
    if feature_basis is None or de_basis is None:
        return
    compatible = V3_FEATURE_DE_RANKING_COMPATIBILITY.get(feature_basis)
    if compatible is not None and de_basis not in compatible:
        fail(
            f"{path}: {owner} conflicting duplicated ranking bases: "
            f"feature_ranking_basis={feature_basis!r}, "
            f"de_definition.ranking_basis={de_basis!r}"
        )


def v3_validate_feature_universe(
    features: dict[str, Any], *, path: Path, owner: str
) -> None:
    """Validate an outer feature universe that precedes inner selection."""
    fields = {
        "feature_universe_set",
        "feature_universe_k",
        "feature_universe_ranking",
    }
    present = fields & features.keys()
    if not present:
        return
    if present != fields:
        fail(
            f"{path}: {owner} feature universe requires "
            f"{sorted(fields)} together"
        )
    if features["feature_universe_set"] not in V3_FEATURE_SETS:
        fail(f"{path}: {owner} invalid feature_universe_set")
    universe_k = features["feature_universe_k"]
    if not isinstance(universe_k, int) or isinstance(universe_k, bool) or universe_k <= 0:
        fail(f"{path}: {owner} feature_universe_k must be a positive integer")
    if features["feature_universe_ranking"] not in V3_FEATURE_UNIVERSE_RANKINGS:
        fail(f"{path}: {owner} invalid feature_universe_ranking")
    inner_k = features.get("k")
    if isinstance(inner_k, int) and inner_k > universe_k:
        fail(f"{path}: {owner} inner feature k exceeds feature_universe_k")


def v3_cell_sample_size_equal_guaranteed(block: dict[str, Any] | None) -> str:
    if not isinstance(block, dict):
        return ""
    return V3_CELL_SAMPLE_SIZE_EQUAL_GUARANTEED.get(str(block.get("policy") or ""), "")


def v3_validate_reference_construction(
    protocol: dict[str, Any],
    *,
    path: Path,
    evidence_ids: set[str],
    evidence_by_id: dict[str, dict[str, Any]] | None = None,
) -> None:
    protocol_id = protocol["id"]
    if "reference_details" in protocol:
        fail(
            f"{path}: protocol {protocol_id} has legacy top-level reference_details; "
            "nest under reference_construction.details (or omit for reference_population='none')"
        )
    rp = protocol["reference_population"]
    has_key = "reference_construction" in protocol
    block = protocol.get("reference_construction")
    if rp == "none":
        if has_key:
            fail(
                f"{path}: protocol {protocol_id} with reference_population='none' "
                "cannot set reference_construction"
            )
        return
    if not has_key or block is None:
        fail(
            f"{path}: protocol {protocol_id} with reference_population={rp!r} "
            "requires top-level reference_construction"
        )
    if not isinstance(block, dict):
        fail(f"{path}: protocol {protocol_id} reference_construction must be a mapping")
    required = {"matching_policy", "pairing", "confidence", "evidence", "details"}
    allowed = required | {"matching_factors", "sampling", "sample_size", "unresolved_reason"}
    missing = required - block.keys()
    if missing:
        fail(
            f"{path}: protocol {protocol_id} reference_construction missing "
            f"{sorted(missing)}"
        )
    extra = set(block.keys()) - allowed
    if extra:
        fail(
            f"{path}: protocol {protocol_id} reference_construction has unsupported keys "
            f"{sorted(extra)}"
        )
    matching_policy = block["matching_policy"]
    if not isinstance(matching_policy, str) or matching_policy not in V3_REFERENCE_MATCHING_POLICIES:
        fail(
            f"{path}: protocol {protocol_id} invalid reference_construction matching_policy "
            f"{matching_policy!r}"
        )
    has_factors = "matching_factors" in block
    if matching_policy == "matched":
        if not has_factors:
            fail(
                f"{path}: protocol {protocol_id} reference_construction matching_policy='matched' "
                "requires matching_factors"
            )
        factors = block["matching_factors"]
        if not isinstance(factors, list) or not factors:
            fail(
                f"{path}: protocol {protocol_id} reference_construction.matching_factors "
                "must be a non-empty list"
            )
        if any(not isinstance(item, str) or item not in V3_REFERENCE_MATCHING_FACTORS for item in factors):
            fail(
                f"{path}: protocol {protocol_id} reference_construction.matching_factors "
                f"contains invalid value(s): {factors!r}"
            )
        if len(set(factors)) != len(factors):
            fail(
                f"{path}: protocol {protocol_id} reference_construction.matching_factors "
                f"contains duplicate value(s): {factors!r}"
            )
    elif has_factors:
        fail(
            f"{path}: protocol {protocol_id} reference_construction matching_policy={matching_policy!r} "
            "cannot set matching_factors"
        )
    pairing = block["pairing"]
    if not isinstance(pairing, str) or pairing not in V3_REFERENCE_PAIRINGS:
        fail(
            f"{path}: protocol {protocol_id} invalid reference_construction pairing {pairing!r}"
        )
    has_sampling = "sampling" in block
    has_sample_size = "sample_size" in block
    if has_sampling:
        sampling = block["sampling"]
        if not isinstance(sampling, str) or sampling not in V3_REFERENCE_SAMPLINGS:
            fail(
                f"{path}: protocol {protocol_id} invalid reference_construction sampling "
                f"{sampling!r}"
            )
        if sampling == "fixed_count":
            if not has_sample_size:
                fail(
                    f"{path}: protocol {protocol_id} reference_construction sampling='fixed_count' "
                    "requires positive integer sample_size"
                )
            sample_size = block["sample_size"]
            if not isinstance(sample_size, int) or isinstance(sample_size, bool) or sample_size <= 0:
                fail(
                    f"{path}: protocol {protocol_id} reference_construction.sample_size "
                    f"must be a positive integer, got {sample_size!r}"
                )
        elif has_sample_size:
            fail(
                f"{path}: protocol {protocol_id} reference_construction sampling={sampling!r} "
                "cannot set sample_size"
            )
    elif has_sample_size:
        fail(
            f"{path}: protocol {protocol_id} reference_construction cannot set sample_size "
            "without sampling='fixed_count'"
        )
    if not str(block["details"]).strip():
        fail(f"{path}: protocol {protocol_id} reference_construction needs details")
    confidence = block["confidence"]
    if confidence not in CONFIDENCE:
        fail(
            f"{path}: protocol {protocol_id} invalid reference_construction confidence "
            f"{confidence!r}"
        )
    rc_evidence = block["evidence"]
    v3_validate_evidence_links(
        rc_evidence,
        evidence_ids=evidence_ids,
        path=path,
        owner=f"protocol {protocol_id} reference_construction",
        required=True,
    )
    if len(set(rc_evidence)) != len(rc_evidence):
        fail(
            f"{path}: protocol {protocol_id} reference_construction.evidence "
            f"contains duplicate IDs: {rc_evidence!r}"
        )
    if confidence == "code_backed" and evidence_by_id is not None:
        has_code = any(
            evidence_by_id.get(eid, {}).get("source_type") == "code"
            for eid in rc_evidence
        )
        if not has_code:
            fail(
                f"{path}: protocol {protocol_id} reference_construction with "
                "confidence='code_backed' requires at least one code evidence record"
            )
    any_unspecified = matching_policy == "unspecified" or pairing == "unspecified"
    has_unresolved = "unresolved_reason" in block
    unresolved_value = block.get("unresolved_reason")
    unresolved = "" if unresolved_value is None else str(unresolved_value).strip()
    if any_unspecified and not unresolved:
        fail(
            f"{path}: protocol {protocol_id} unresolved reference_construction requires "
            "a non-empty unresolved_reason"
        )
    if not any_unspecified and has_unresolved:
        fail(
            f"{path}: protocol {protocol_id} resolved reference_construction cannot set "
            "unresolved_reason"
        )


def v3_validate_cell_sample_size(
    protocol: dict[str, Any],
    *,
    path: Path,
    evidence_ids: set[str],
    evidence_by_id: dict[str, dict[str, Any]] | None = None,
) -> None:
    protocol_id = protocol["id"]
    is_sc = protocol["observed_representation"]["output"]["population"] == "single_cell"
    has_block = "cell_sample_size" in protocol and protocol["cell_sample_size"] is not None
    if is_sc and not has_block:
        fail(
            f"{path}: SC protocol {protocol_id} requires top-level cell_sample_size"
        )
    if not has_block:
        return
    block = protocol["cell_sample_size"]
    if not isinstance(block, dict):
        fail(f"{path}: protocol {protocol_id} cell_sample_size must be a mapping")
    required = {"policy", "confidence", "evidence", "details"}
    allowed = required | {"n_cells", "unresolved_reason"}
    missing = required - block.keys()
    if missing:
        fail(
            f"{path}: protocol {protocol_id} cell_sample_size missing "
            f"{sorted(missing)}"
        )
    extra = set(block.keys()) - allowed
    if extra:
        fail(
            f"{path}: protocol {protocol_id} cell_sample_size has unsupported keys "
            f"{sorted(extra)}"
        )
    policy = block["policy"]
    if not isinstance(policy, str) or policy not in V3_CELL_SAMPLE_SIZE_POLICIES:
        fail(
            f"{path}: protocol {protocol_id} invalid cell_sample_size policy {policy!r}"
        )
    if not str(block["details"]).strip():
        fail(f"{path}: protocol {protocol_id} cell_sample_size needs details")
    confidence = block["confidence"]
    if confidence not in CONFIDENCE:
        fail(
            f"{path}: protocol {protocol_id} invalid cell_sample_size confidence "
            f"{confidence!r}"
        )
    v3_validate_evidence_links(
        block["evidence"],
        evidence_ids=evidence_ids,
        path=path,
        owner=f"protocol {protocol_id} cell_sample_size",
        required=policy in V3_CELL_SAMPLE_SIZE_SUBSTANTIVE_POLICIES,
    )
    if confidence == "code_backed" and evidence_by_id is not None:
        has_code = any(
            evidence_by_id.get(eid, {}).get("source_type") == "code"
            for eid in block["evidence"]
        )
        if not has_code:
            fail(
                f"{path}: protocol {protocol_id} cell_sample_size with confidence='code_backed' "
                "requires at least one code evidence record"
            )
    has_unresolved = "unresolved_reason" in block
    unresolved_value = block.get("unresolved_reason")
    unresolved = "" if unresolved_value is None else str(unresolved_value).strip()
    if policy == "unspecified" and not unresolved:
        fail(
            f"{path}: protocol {protocol_id} unspecified cell_sample_size requires "
            "a non-empty unresolved_reason"
        )
    if policy != "unspecified" and has_unresolved:
        fail(
            f"{path}: protocol {protocol_id} resolved cell_sample_size cannot set "
            "unresolved_reason"
        )
    has_n_cells = "n_cells" in block
    if has_n_cells:
        if policy not in V3_CELL_SAMPLE_SIZE_N_ALLOWED:
            fail(
                f"{path}: protocol {protocol_id} cell_sample_size policy {policy!r} "
                "cannot set n_cells"
            )
        n_cells = block["n_cells"]
        if not isinstance(n_cells, int) or isinstance(n_cells, bool) or n_cells <= 0:
            fail(
                f"{path}: protocol {protocol_id} cell_sample_size.n_cells must be a "
                f"positive integer, got {n_cells!r}"
            )
    elif policy in V3_CELL_SAMPLE_SIZE_N_REQUIRED:
        fail(
            f"{path}: protocol {protocol_id} cell_sample_size policy {policy!r} "
            "requires positive integer n_cells"
        )


def v3_validate_perturbation_discrimination(
    protocol: dict[str, Any],
    *,
    path: Path,
) -> None:
    protocol_id = protocol["id"]
    group = protocol.get("cross_perturbation_group")
    is_disc = group == "perturbation_discrimination"
    has_block = (
        "perturbation_discrimination" in protocol
        and protocol["perturbation_discrimination"] is not None
    )
    if is_disc and not has_block:
        fail(
            f"{path}: perturbation_discrimination protocol {protocol_id} "
            "requires top-level perturbation_discrimination block"
        )
    if not is_disc and has_block:
        fail(
            f"{path}: non-perturbation_discrimination protocol {protocol_id} "
            "cannot set perturbation_discrimination"
        )
    if not has_block:
        return
    block = protocol["perturbation_discrimination"]
    if not isinstance(block, dict):
        fail(
            f"{path}: protocol {protocol_id} perturbation_discrimination "
            "must be a mapping"
        )
    required = {
        "distance_metric",
        "candidate_pool",
        "tie_handling",
        "rank_denominator",
    }
    allowed = required | {"details", "top_k"}
    missing = required - block.keys()
    if missing:
        fail(
            f"{path}: protocol {protocol_id} perturbation_discrimination "
            f"missing {sorted(missing)}"
        )
    extra = set(block.keys()) - allowed
    if extra:
        fail(
            f"{path}: protocol {protocol_id} perturbation_discrimination "
            f"has unsupported keys {sorted(extra)}"
        )
    distance_metric = block["distance_metric"]
    candidate_pool = block["candidate_pool"]
    tie_handling = block["tie_handling"]
    rank_denominator = block["rank_denominator"]
    if (
        not isinstance(distance_metric, str)
        or distance_metric not in V3_DISCRIMINATION_DISTANCE_METRICS
    ):
        fail(
            f"{path}: protocol {protocol_id} invalid perturbation_discrimination."
            f"distance_metric {distance_metric!r}"
        )
    if (
        not isinstance(candidate_pool, str)
        or candidate_pool not in V3_DISCRIMINATION_CANDIDATE_POOLS
    ):
        fail(
            f"{path}: protocol {protocol_id} invalid perturbation_discrimination."
            f"candidate_pool {candidate_pool!r}"
        )
    if (
        not isinstance(tie_handling, str)
        or tie_handling not in V3_DISCRIMINATION_TIE_HANDLINGS
    ):
        fail(
            f"{path}: protocol {protocol_id} invalid perturbation_discrimination."
            f"tie_handling {tie_handling!r}"
        )
    if (
        not isinstance(rank_denominator, str)
        or rank_denominator not in V3_DISCRIMINATION_RANK_DENOMINATORS
    ):
        fail(
            f"{path}: protocol {protocol_id} invalid perturbation_discrimination."
            f"rank_denominator {rank_denominator!r}"
        )
    if "details" in block:
        details = block["details"]
        if not isinstance(details, str) or not details.strip():
            fail(
                f"{path}: protocol {protocol_id} perturbation_discrimination.details "
                "must be a non-empty string when present"
            )
    if "other" in {candidate_pool, tie_handling} and not str(
        block.get("details") or ""
    ).strip():
        fail(
            f"{path}: protocol {protocol_id} perturbation_discrimination controlled "
            "value 'other' requires details"
        )
    method = protocol.get("cross_perturbation_method")
    if method not in {"predicted_query_rank", "observed_query_rank", "unspecified_query_rank"}:
        fail(
            f"{path}: protocol {protocol_id} perturbation_discrimination requires "
            "cross_perturbation_method in {'predicted_query_rank', 'observed_query_rank', 'unspecified_query_rank'}"
        )
    metric_id = protocol["metric_canonical"]
    if metric_id not in V3_DISCRIMINATION_METRICS:
        fail(
            f"{path}: protocol {protocol_id} perturbation_discrimination requires "
            f"metric_canonical in {sorted(V3_DISCRIMINATION_METRICS)}, got {metric_id!r}"
        )
    if metric_id == "perturbation_discrimination_score":
        if rank_denominator == "not_applicable":
            fail(
                f"{path}: protocol {protocol_id} perturbation_discrimination_score "
                "cannot set rank_denominator='not_applicable'"
            )
    elif rank_denominator != "not_applicable":
        fail(
            f"{path}: protocol {protocol_id} {metric_id} requires "
            f"rank_denominator='not_applicable', got {rank_denominator!r}"
        )
    if metric_id == "topk_retrieval_accuracy":
        if "top_k" not in block:
            fail(
                f"{path}: protocol {protocol_id} topk_retrieval_accuracy requires "
                "perturbation_discrimination.top_k"
            )
        top_k = block["top_k"]
        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
            fail(
                f"{path}: protocol {protocol_id} invalid perturbation_discrimination."
                f"top_k {top_k!r} (expected positive integer)"
            )
    elif "top_k" in block:
        fail(
            f"{path}: protocol {protocol_id} {metric_id} cannot set "
            "perturbation_discrimination.top_k"
        )


def v3_validate_code_review_discrepancy(
    review: dict[str, Any],
    *,
    path: Path,
    protocol_id: str,
    evidence_ids: set[str],
    evidence_by_id: dict[str, dict[str, Any]] | None = None,
) -> None:
    if "discrepancy" not in review:
        return
    if review.get("outcome") != "code_evidence_linked":
        fail(
            f"{path}: protocol {protocol_id} code_review.discrepancy is only allowed "
            "when code_review.outcome is 'code_evidence_linked'"
        )
    discrepancy = review["discrepancy"]
    if not isinstance(discrepancy, dict):
        fail(f"{path}: protocol {protocol_id} code_review.discrepancy must be a mapping")
    missing = V3_DISCREPANCY_KEYS - discrepancy.keys()
    extra = set(discrepancy.keys()) - V3_DISCREPANCY_KEYS
    if missing:
        fail(
            f"{path}: protocol {protocol_id} code_review.discrepancy missing "
            f"{sorted(missing)}"
        )
    if extra:
        fail(
            f"{path}: protocol {protocol_id} code_review.discrepancy has unknown "
            f"keys {sorted(extra)}"
        )
    kinds = discrepancy["kinds"]
    if not isinstance(kinds, list) or not kinds:
        fail(
            f"{path}: protocol {protocol_id} code_review.discrepancy.kinds must be "
            "a non-empty list"
        )
    if any(not isinstance(item, str) or item not in V3_DISCREPANCY_KINDS for item in kinds):
        fail(
            f"{path}: protocol {protocol_id} code_review.discrepancy.kinds contains "
            f"invalid value(s): {kinds!r}"
        )
    if len(set(kinds)) != len(kinds):
        fail(
            f"{path}: protocol {protocol_id} code_review.discrepancy.kinds contains "
            f"duplicate value(s): {kinds!r}"
        )
    ranking_impact = discrepancy["ranking_impact"]
    if not isinstance(ranking_impact, str) or ranking_impact not in V3_DISCREPANCY_RANKING_IMPACTS:
        fail(
            f"{path}: protocol {protocol_id} code_review.discrepancy.ranking_impact "
            f"invalid: {ranking_impact!r}"
        )
    disc_evidence = discrepancy["evidence"]
    v3_validate_evidence_links(
        disc_evidence,
        evidence_ids=evidence_ids,
        path=path,
        owner=f"protocol {protocol_id} code_review.discrepancy",
    )
    if len(set(disc_evidence)) != len(disc_evidence):
        fail(
            f"{path}: protocol {protocol_id} code_review.discrepancy.evidence "
            f"contains duplicate IDs: {disc_evidence!r}"
        )
    if evidence_by_id is not None:
        has_code = any(
            evidence_by_id.get(eid, {}).get("source_type") == "code"
            for eid in disc_evidence
        )
        if not has_code:
            fail(
                f"{path}: protocol {protocol_id} code_review.discrepancy.evidence "
                "must reference at least one code evidence record"
            )
    summary = discrepancy["summary"]
    if not isinstance(summary, str) or not summary.strip():
        fail(
            f"{path}: protocol {protocol_id} code_review.discrepancy.summary must be "
            "a non-empty string"
        )


def v3_validate_protocol(
    protocol: dict[str, Any], *, path: Path, context_ids: set[str],
    evidence_ids: set[str], metrics: dict[str, dict[str, Any]],
    evidence_by_id: dict[str, dict[str, Any]] | None = None,
) -> None:
    required = {
        "id", "contexts", "observed_representation", "predicted_representation",
        "comparison_features", "feature_weighting", "metric_family",
        "metric_reported", "metric_canonical",
        "reference_population", "comparison_axis", "code_review", "evidence",
        "confidence",
    }
    if "ranking_equivalence_family" in protocol:
        fail(
            f"{path}: protocol {protocol.get('id')} sets retired field "
            "ranking_equivalence_family"
        )
    missing = required - protocol.keys()
    if missing:
        fail(f"{path}: protocol {protocol.get('id')} missing {sorted(missing)}")
    if not protocol["contexts"] or set(protocol["contexts"]) - context_ids:
        fail(f"{path}: protocol {protocol['id']} has invalid contexts")
    v3_validate_representation(
        protocol["observed_representation"], path=path,
        owner=f"protocol {protocol['id']} observed", evidence_ids=evidence_ids,
    )
    v3_validate_representation(
        protocol["predicted_representation"], path=path,
        owner=f"protocol {protocol['id']} predicted", evidence_ids=evidence_ids,
    )
    if protocol["metric_family"] not in METRIC_FAMILIES:
        fail(f"{path}: protocol {protocol['id']} invalid metric_family")
    features = protocol["comparison_features"]
    if features.get("feature_set") not in V3_FEATURE_SETS:
        fail(f"{path}: protocol {protocol['id']} invalid feature_set")
    if features.get("feature_ranking_basis") not in V3_FEATURE_RANKING_BASES | {None}:
        fail(f"{path}: protocol {protocol['id']} invalid feature_ranking_basis")
    legacy_target_keys = sorted(
        key for key in (
            "target_policy_details", "target_policy_evidence",
            "target_policy_confidence", "target_policy_unresolved_reason",
        )
        if key in features
    )
    if legacy_target_keys:
        fail(
            f"{path}: protocol {protocol['id']} has legacy flat target policy keys "
            f"{legacy_target_keys}; nest under comparison_features.target_gene_policy"
        )
    target_block = features.get("target_gene_policy")
    if not isinstance(target_block, dict):
        fail(
            f"{path}: protocol {protocol['id']} comparison_features.target_gene_policy "
            "must be a mapping"
        )
    target_required = {"policy", "confidence", "evidence", "details"}
    target_allowed = target_required | {"unresolved_reason", "exclusion_stage", "backfill"}
    target_missing = target_required - target_block.keys()
    if target_missing:
        fail(
            f"{path}: protocol {protocol['id']} target_gene_policy missing "
            f"{sorted(target_missing)}"
        )
    target_extra = set(target_block.keys()) - target_allowed
    if target_extra:
        fail(
            f"{path}: protocol {protocol['id']} target_gene_policy has unsupported keys "
            f"{sorted(target_extra)}"
        )
    target_policy = target_block["policy"]
    if target_policy not in V3_TARGET_GENE_POLICIES:
        fail(f"{path}: protocol {protocol['id']} invalid target_gene_policy")
    if not str(target_block["details"]).strip():
        fail(f"{path}: protocol {protocol['id']} target policy needs details")
    if target_block["confidence"] not in CONFIDENCE:
        fail(f"{path}: protocol {protocol['id']} invalid target policy confidence")
    v3_validate_evidence_links(
        target_block["evidence"], evidence_ids=evidence_ids, path=path,
        owner=f"protocol {protocol['id']} target policy",
        required=target_policy != "not_applicable",
    )
    if target_policy in {
        "ordinary", "exclude_own_target", "exclude_all_panel_targets",
        "force_include_target",
    } and not target_block["evidence"]:
        fail(f"{path}: protocol {protocol['id']} substantive target policy needs evidence")
    has_unresolved_key = "unresolved_reason" in target_block
    unresolved_value = target_block.get("unresolved_reason")
    unresolved = "" if unresolved_value is None else str(unresolved_value).strip()
    if target_policy == "unspecified" and not unresolved:
        fail(f"{path}: protocol {protocol['id']} unspecified target policy needs a reason")
    if target_policy != "unspecified" and has_unresolved_key:
        fail(f"{path}: protocol {protocol['id']} resolved target policy cannot have an unresolved reason")
    has_exclusion_stage = "exclusion_stage" in target_block
    has_backfill = "backfill" in target_block
    if target_policy in V3_TARGET_EXCLUSION_POLICIES:
        if not has_exclusion_stage:
            fail(
                f"{path}: protocol {protocol['id']} exclusion target policy requires exclusion_stage"
            )
        if not has_backfill:
            fail(
                f"{path}: protocol {protocol['id']} exclusion target policy requires backfill"
            )
        exclusion_stage = target_block["exclusion_stage"]
        backfill = target_block["backfill"]
        if not isinstance(exclusion_stage, str) or exclusion_stage not in V3_TARGET_EXCLUSION_STAGES:
            fail(
                f"{path}: protocol {protocol['id']} invalid target_gene_policy exclusion_stage "
                f"{exclusion_stage!r}"
            )
        if not isinstance(backfill, str) or backfill not in V3_TARGET_POLICY_BACKFILL:
            fail(
                f"{path}: protocol {protocol['id']} invalid target_gene_policy backfill "
                f"{backfill!r} (expected string in {sorted(V3_TARGET_POLICY_BACKFILL)})"
            )
        if features.get("feature_set") == "all" and features.get("k") is None:
            if exclusion_stage in {"before_feature_selection", "after_feature_selection"}:
                fail(
                    f"{path}: protocol {protocol['id']} feature_set=all without k cannot have "
                    f"exclusion_stage={exclusion_stage!r} (expected 'not_applicable')"
                )
            if backfill in {"yes", "no"}:
                fail(
                    f"{path}: protocol {protocol['id']} feature_set=all without k cannot have "
                    f"backfill={backfill!r} (expected 'not_applicable')"
                )
    else:
        if has_exclusion_stage or has_backfill:
            fail(
                f"{path}: protocol {protocol['id']} non-exclusion target policy {target_policy!r} "
                "cannot set exclusion_stage or backfill"
            )
    v3_validate_feature_universe(
        features, path=path, owner=f"protocol {protocol['id']}"
    )
    if features.get("feature_set") == "deg" and not features.get("de_definition"):
        fail(f"{path}: protocol {protocol['id']} deg features require de_definition")
    if features.get("de_definition"):
        v3_validate_de(
            features["de_definition"], path=path,
            owner=f"protocol {protocol['id']} feature DE definition",
        )
        v3_validate_feature_de_ranking_consistency(
            features, path=path, owner=f"protocol {protocol['id']}"
        )
    v3_validate_feature_weighting(
        protocol.get("feature_weighting"),
        path=path,
        protocol_id=protocol["id"],
    )
    v3_validate_cell_sample_size(
        protocol,
        path=path,
        evidence_ids=evidence_ids,
        evidence_by_id=evidence_by_id,
    )
    metric_id = protocol["metric_canonical"]
    if metric_id not in metrics:
        fail(f"{path}: protocol {protocol['id']} uses unregistered metric {metric_id!r}")
    if protocol["reference_population"] not in REFERENCE_BASES:
        fail(f"{path}: protocol {protocol['id']} invalid reference_population")
    v3_validate_reference_construction(
        protocol,
        path=path,
        evidence_ids=evidence_ids,
        evidence_by_id=evidence_by_id,
    )
    review = protocol["code_review"]
    if review.get("outcome") not in V3_CODE_REVIEW_OUTCOMES:
        fail(f"{path}: protocol {protocol['id']} invalid code_review outcome")
    if review["outcome"] == "code_evidence_linked":
        v3_validate_evidence_links(
            review.get("evidence"), evidence_ids=evidence_ids, path=path,
            owner=f"protocol {protocol['id']} code review",
        )
    elif not str(review.get("details", "")).strip():
        fail(f"{path}: protocol {protocol['id']} no_verifiable_code needs details")
    v3_validate_code_review_discrepancy(
        review,
        path=path,
        protocol_id=protocol["id"],
        evidence_ids=evidence_ids,
        evidence_by_id=evidence_by_id,
    )
    is_de_protocol = (
        protocol["metric_family"] == "differential_expression"
        or protocol["observed_representation"]["output"]["population"] == "differential_expression"
    )
    obs_pop = protocol["observed_representation"]["output"]["population"]
    pred_pop = protocol["predicted_representation"]["output"]["population"]
    if obs_pop == "gene_other_stat" and pred_pop == "gene_other_stat":
        obs_stats = [
            s.get("statistic")
            for s in protocol["observed_representation"]["steps"]
            if s.get("operation") == "compute_gene_other_stat"
        ]
        pred_stats = [
            s.get("statistic")
            for s in protocol["predicted_representation"]["steps"]
            if s.get("operation") == "compute_gene_other_stat"
        ]
        if obs_stats and pred_stats and obs_stats[-1] != pred_stats[-1]:
            fail(
                f"{path}: protocol {protocol['id']} observed and predicted "
                f"compute_gene_other_stat statistics differ ({obs_stats[-1]!r} vs {pred_stats[-1]!r})"
            )
    if protocol.get("de_definition") and not is_de_protocol:
        fail(
            f"{path}: non-DE protocol {protocol['id']} cannot set top-level "
            "de_definition (use comparison_features.de_definition for DEG "
            "feature selection)"
        )
    if is_de_protocol and not protocol.get("de_definition"):
        fail(
            f"{path}: DE protocol {protocol['id']} requires top-level "
            "de_definition"
        )
    if protocol.get("de_definition"):
        de_def = protocol["de_definition"]
        v3_validate_de(
            de_def, path=path,
            owner=f"protocol {protocol['id']} DE definition",
            allow_target_class=True,
        )
        if (
            de_def["evaluated_object"] == "signed_classes"
            and metric_id in V3_DE_POLARITY_REQUIRED_METRICS
            and not de_def.get("target_class")
        ):
            fail(
                f"{path}: protocol {protocol['id']} signed_classes with "
                f"metric_canonical={metric_id!r} requires de_definition.target_class"
            )
        if (
            de_def.get("target_class") is not None
            and metric_id in V3_DE_JOINT_MULTICLASS_METRICS
        ):
            fail(
                f"{path}: protocol {protocol['id']} joint multi-class metric "
                f"{metric_id!r} cannot set de_definition.target_class"
            )
    axis = protocol["comparison_axis"]
    if axis not in V3_COMPARISON_AXES:
        fail(f"{path}: protocol {protocol['id']} invalid comparison_axis {axis!r}")
    if axis == "other" and not str(protocol.get("details", "")).strip():
        fail(f"{path}: protocol {protocol['id']} comparison_axis='other' requires non-empty details")
    group = protocol.get("cross_perturbation_group")
    method = protocol.get("cross_perturbation_method")
    if group not in CROSS_PERTURBATION_GROUPS | {None}:
        fail(f"{path}: protocol {protocol['id']} invalid cross group")
    if method not in V3_CROSS_METHODS | {None}:
        fail(f"{path}: protocol {protocol['id']} invalid cross method")
    if method and not group:
        fail(f"{path}: protocol {protocol['id']} cross method requires group")
    if group and not method:
        fail(f"{path}: protocol {protocol['id']} cross group {group!r} requires cross_perturbation_method")
    if group == "hit_retrieval":
        if axis not in {"across_conditions", "across_conditions_per_feature"}:
            fail(
                f"{path}: protocol {protocol['id']} hit_retrieval requires comparison_axis in "
                "{'across_conditions', 'across_conditions_per_feature'}, got "
                f"{axis!r}"
            )
    elif group is not None:
        if axis != "across_conditions":
            fail(
                f"{path}: protocol {protocol['id']} cross group {group!r} requires "
                f"comparison_axis='across_conditions', got {axis!r}"
            )
    elif axis == "across_conditions":
        fail(
            f"{path}: protocol {protocol['id']} comparison_axis='across_conditions' "
            "requires a cross_perturbation_group"
        )
    v3_validate_perturbation_discrimination(protocol, path=path)
    if protocol["confidence"] not in CONFIDENCE:
        fail(f"{path}: protocol {protocol['id']} invalid confidence")
    v3_validate_evidence_links(
        protocol["evidence"], evidence_ids=evidence_ids, path=path,
        owner=f"protocol {protocol['id']}",
    )


def v3_validate_reporting_pipeline(
    pipeline: dict[str, Any], *, path: Path, protocol_ids: set[str],
    evidence_ids: set[str],
) -> None:
    required = {"id", "label", "inputs", "status", "evidence", "confidence"}
    missing = required - pipeline.keys()
    if missing:
        fail(f"{path}: reporting pipeline missing {sorted(missing)}")
    if not pipeline["inputs"] or set(pipeline["inputs"]) - protocol_ids:
        fail(f"{path}: reporting pipeline {pipeline['id']} has invalid inputs")
    if pipeline["status"] not in V3_REPORTING_STATUSES:
        fail(f"{path}: reporting pipeline {pipeline['id']} invalid status")
    if pipeline["confidence"] not in CONFIDENCE:
        fail(f"{path}: reporting pipeline {pipeline['id']} invalid confidence")
    v3_validate_evidence_links(
        pipeline["evidence"], evidence_ids=evidence_ids, path=path,
        owner=f"reporting pipeline {pipeline['id']}",
    )
    steps = pipeline.get("steps", [])
    if pipeline["status"] == "encoded":
        validate_post_metric_steps(
            steps, path=path, protocol_id=f"reporting pipeline {pipeline['id']}",
            evidence_ids=evidence_ids, allow_metric_aggregation=True,
        )
    elif steps:
        fail(f"{path}: unresolved reporting pipeline {pipeline['id']} cannot have steps")
    elif not str(pipeline.get("details", "")).strip():
        fail(f"{path}: unresolved reporting pipeline {pipeline['id']} needs details")


def v3_centering(protocol: dict[str, Any]) -> str:
    obs = protocol["observed_representation"]
    references: list[str] = []
    input_ref = (obs.get("input_state") or {}).get("reference_population")
    if input_ref and input_ref != "none":
        references.append(input_ref)
    references.extend(
        step.get("reference_population")
        for step in obs["steps"]
        if step.get("operation") == "subtract_reference"
    )
    if not references:
        return "uncentered"
    if set(references) == {"control"}:
        return "control-centered"
    if set(references) == {"training_perturbations"}:
        return "pert-centered"
    return "other"


def v3_validate_feature_weighting(
    weighting: Any, *, path: Path, protocol_id: str
) -> None:
    if not isinstance(weighting, dict):
        fail(f"{path}: protocol {protocol_id} feature_weighting must be a mapping")
    if "weighting" in weighting:
        fail(
            f"{path}: protocol {protocol_id} uses retired key "
            "feature_weighting.weighting; use feature_weighting.scheme "
            "('unweighted' or 'weighted')"
        )
    scheme = weighting.get("scheme")
    if scheme not in V3_WEIGHTING_SCHEMES:
        fail(
            f"{path}: protocol {protocol_id} invalid feature_weighting.scheme "
            f"{scheme!r} (expected one of {sorted(V3_WEIGHTING_SCHEMES)})"
        )
    if scheme == "unweighted":
        extra = set(weighting.keys()) - {"scheme"}
        if extra:
            fail(
                f"{path}: unweighted protocol {protocol_id} cannot set "
                f"feature_weighting keys {sorted(extra)}"
            )
        return
    missing = V3_WEIGHTED_REQUIRED_KEYS - set(weighting.keys())
    if missing:
        fail(
            f"{path}: weighted protocol {protocol_id} feature_weighting missing "
            f"{sorted(missing)}"
        )
    extra = set(weighting.keys()) - V3_WEIGHTED_ALLOWED_KEYS
    if extra:
        fail(
            f"{path}: weighted protocol {protocol_id} feature_weighting has "
            f"unsupported keys {sorted(extra)}"
        )
    if weighting["weight_source"] not in V3_WEIGHT_SOURCES:
        fail(
            f"{path}: weighted protocol {protocol_id} invalid weight_source "
            f"{weighting['weight_source']!r}"
        )
    for text_key in ("reference_population", "data", "transform"):
        if not isinstance(weighting[text_key], str) or not weighting[text_key].strip():
            fail(
                f"{path}: weighted protocol {protocol_id} feature_weighting.{text_key} "
                "must be a non-empty string"
            )


def _gene_other_stat_slug(protocol: dict[str, Any]) -> str | None:
    for step in reversed(protocol["observed_representation"].get("steps") or []):
        if step.get("operation") == "compute_gene_other_stat" and step.get("statistic"):
            return str(step["statistic"])
    return None


def v3_matrix_column(
    protocol: dict[str, Any], metric: dict[str, Any], evaluation_sampling: str = ""
) -> str:
    output = protocol["observed_representation"]["output"]
    features = protocol["comparison_features"]
    feature = features["feature_set"]
    if features.get("feature_ranking_basis"):
        feature += f"-{features['feature_ranking_basis']}"
    if feature_k_bin(protocol):
        feature += f"-{feature_k_bin(protocol)}"
    weighting = protocol["feature_weighting"]
    weight = weighting["scheme"]
    if weighting.get("weight_source"):
        weight += f"-{weighting['weight_source']}"
    wide_family = v3_derive_wide_display_family(protocol, metric)
    parts = [output["population"]]
    if output["population"] == "differential_expression" or protocol.get("de_definition"):
        de_def = protocol.get("de_definition") or {}
        eval_obj = de_def.get("evaluated_object")
        if eval_obj in V3_DE_OBJECT_MATRIX_SLUGS:
            parts.append(V3_DE_OBJECT_MATRIX_SLUGS[eval_obj])
    elif output["population"] == "single_cell":
        fam = protocol.get("metric_family")
        if fam == "marginal_distribution":
            parts.append("marginal")
        elif fam == "joint_distribution":
            parts.append("joint")
    elif output["population"] == "gene_other_stat":
        stat_slug = _gene_other_stat_slug(protocol)
        if stat_slug:
            parts.append(stat_slug)
    parts.extend([
        output["space"],
        V3_MATRIX_REFERENCE_LABELS[protocol["reference_population"]],
        feature,
        f"target-{features['target_gene_policy']['policy']}",
        weight,
        wide_family,
    ])
    axis = protocol.get("comparison_axis")
    if protocol.get("cross_perturbation_group"):
        parts.append(protocol["cross_perturbation_group"])
        if axis and axis != "across_conditions":
            parts.append(f"axis-{axis}")
    elif axis:
        default_axis = (
            "across_cells_and_features_per_condition"
            if output["population"] == "single_cell"
            else "across_features_per_condition"
        )
        if axis != default_axis:
            parts.append(f"axis-{axis}")
    if evaluation_sampling:
        parts.append(evaluation_sampling)
    return "__".join(parts)


def main() -> None:
    metrics = v3_load_registries()
    literature = load_public_catalog(WORK_REGISTRY_PATH)
    dataset_map = load_dataset_identifier_map()
    provisional = load_provisional_dataset_ids()
    if provisional & set(dataset_map):
        fail(f"{PROVISIONAL_DATASETS_PATH}: registered datasets remain provisional")
    dataset_ids = set(dataset_map) | provisional
    reporting_rules = load_reporting_tier_rules()
    used_rules: set[tuple[str, str, str]] = set()
    used_overrides: set[tuple[str, str, str, str]] = set()
    protocol_rows: list[dict[str, str]] = []
    context_rows: list[dict[str, str]] = []
    pipeline_rows: list[dict[str, str]] = []
    pending_evidence: list[tuple[dict[str, Any], dict[str, Any]]] = []
    evidence_to_protocols: dict[str, list[str]] = defaultdict(list)
    evidence_to_contexts: dict[str, list[str]] = defaultdict(list)
    evidence_to_pipelines: dict[str, list[str]] = defaultdict(list)
    seen_evidence: set[str] = set()
    seen_protocols: set[str] = set()
    seen_pipelines: set[str] = set()
    paper_columns: dict[str, set[str]] = defaultdict(set)

    for path in sorted(DATA_DIR.glob("*.yaml")):
        data = yaml.safe_load(path.read_text())
        paper = data["paper"]
        citekey = paper["citekey"]
        if paper.get("record_type") not in V3_RECORD_TYPES or paper.get("role") not in V3_ROLES:
            fail(f"{path}: invalid record_type or role")
        is_model_release = paper.get("record_type") == "model_release"
        if is_model_release != (paper.get("role") == "model_release"):
            fail(f"{path}: model_release record_type and role must be used together")
        if is_model_release and any(
            data.get(field) for field in ("contexts", "protocols", "reporting_pipelines")
        ):
            fail(
                f"{path}: model_release records are catalogue-only until promoted "
                "to an evidence-backed model_paper"
            )
        release = data.get("model_release")
        if is_model_release:
            required_release_fields = {
                "repository_url", "version", "source_commit", "license",
                "curation_status", "reviewed_at", "review_trigger",
                "availability_note",
            }
            missing_release_fields = sorted(
                field for field in required_release_fields
                if not release or not release.get(field)
            )
            if missing_release_fields:
                fail(f"{path}: model_release missing {missing_release_fields}")
            if release["curation_status"] != "awaiting_evaluation_evidence":
                fail(f"{path}: unsupported model_release curation_status")
            if not re.fullmatch(r"[0-9a-f]{40}", str(release["source_commit"])):
                fail(f"{path}: model_release source_commit must be a full SHA")
        elif release is not None:
            fail(f"{path}: model_release metadata requires model_release record_type")
        contexts = {item["id"]: item for item in data["contexts"]}
        if len(contexts) != len(data["contexts"]):
            fail(f"{path}: duplicate context id")
        evidence = {item["id"]: item for item in data["evidence"]}
        if len(evidence) != len(data["evidence"]):
            fail(f"{path}: duplicate evidence id")
        for item in evidence.values():
            validate_evidence(item, path=path)
            validate_evidence_source_identity(
                item,
                paper_work_id=paper["work_id"],
                literature=literature,
                path=path,
            )
            global_id = f"{citekey}__{item['id']}"
            if global_id in seen_evidence:
                fail(f"{path}: duplicate global evidence id {global_id}")
            seen_evidence.add(global_id)
        for context in contexts.values():
            validate_context(context, path=path, dataset_ids=dataset_ids)
            validate_context_dataset_selections(
                context,
                identifier_map=dataset_map,
                source_work_id=paper["work_id"],
                path=path,
            )
            v3_validate_evidence_links(
                context["evidence"], evidence_ids=set(evidence), path=path,
                owner=f"context {context['id']}",
            )
            for evidence_id in context["evidence"]:
                evidence_to_contexts[f"{citekey}__{evidence_id}"].append(
                    f"{citekey}__{context['id']}"
                )
        local_protocol_ids = {item["id"] for item in data["protocols"]}
        for protocol in data["protocols"]:
            v3_validate_protocol(
                protocol, path=path, context_ids=set(contexts),
                evidence_ids=set(evidence), metrics=metrics,
                evidence_by_id=evidence,
            )
            protocol_id = f"{citekey}__{protocol['id']}"
            if protocol_id in seen_protocols:
                fail(f"{path}: duplicate protocol {protocol_id}")
            seen_protocols.add(protocol_id)
            protocol_contexts = [contexts[item] for item in protocol["contexts"]]
            sampling = {
                item["evaluation_sampling"] for item in protocol_contexts
                if item.get("evaluation_sampling")
            }
            if len(sampling) > 1:
                fail(f"{path}: protocol {protocol['id']} spans sampling schemes")
            evaluation_sampling = next(iter(sampling), "")
            reported_datasets = sorted({
                dataset for item in protocol_contexts for dataset in item["datasets"]
            })
            resolved = [
                resolve_dataset_identifier(
                    item, dataset_map, source_work_id=paper["work_id"]
                )
                for item in reported_datasets
            ]
            tiers: set[str] = set()
            for context in protocol_contexts:
                for reported in context["datasets"]:
                    canonical = resolve_dataset_identifier(
                        reported,
                        dataset_map,
                        source_work_id=paper["work_id"],
                    )["canonical"]
                    if rule := reporting_rules.get((citekey, context["id"], canonical)):
                        tiers.add(rule.get("overrides", {}).get(protocol["id"], rule["default"]))
            metric = metrics[protocol["metric_canonical"]]
            column = v3_matrix_column(protocol, metric, evaluation_sampling)
            paper_columns[citekey].add(column)

            local_evidence = list(protocol["evidence"])
            for block_name in ("observed_representation", "predicted_representation"):
                block = protocol[block_name]
                for evidence_id in block.get("evidence", []):
                    if evidence_id not in local_evidence:
                        local_evidence.append(evidence_id)
                for step in block["steps"]:
                    for evidence_id in step.get("evidence", []):
                        if evidence_id not in local_evidence:
                            local_evidence.append(evidence_id)
            for evidence_id in protocol["code_review"].get("evidence", []):
                if evidence_id not in local_evidence:
                    local_evidence.append(evidence_id)
            discrepancy = protocol["code_review"].get("discrepancy")
            if discrepancy:
                for evidence_id in discrepancy.get("evidence", []):
                    if evidence_id not in local_evidence:
                        local_evidence.append(evidence_id)
            for evidence_id in protocol["comparison_features"]["target_gene_policy"].get("evidence", []):
                if evidence_id not in local_evidence:
                    local_evidence.append(evidence_id)
            cell_sample_size = protocol.get("cell_sample_size")
            if isinstance(cell_sample_size, dict):
                for evidence_id in cell_sample_size.get("evidence", []):
                    if evidence_id not in local_evidence:
                        local_evidence.append(evidence_id)
            ref_construction = protocol.get("reference_construction")
            if isinstance(ref_construction, dict):
                for evidence_id in ref_construction.get("evidence", []):
                    if evidence_id not in local_evidence:
                        local_evidence.append(evidence_id)
            global_evidence = [f"{citekey}__{item}" for item in local_evidence]
            for evidence_id in global_evidence:
                evidence_to_protocols[evidence_id].append(protocol_id)
            observed = protocol["observed_representation"]
            features = protocol["comparison_features"]
            weighting = protocol["feature_weighting"]
            review = protocol["code_review"]
            wide = v3_derive_wide_display_family(protocol, metric)
            protocol_rows.append({
                "protocol_id": protocol_id,
                "work_id": paper["work_id"],
                "paper": citekey,
                "record_type": paper["record_type"],
                "role": paper["role"],
                "coverage": data["coverage"],
                "reporting_tiers": joined(sorted(tiers)),
                "contexts": joined(protocol["contexts"]),
                "datasets": joined(sorted({item["canonical"] for item in resolved})),
                "datasets_reported": joined(reported_datasets),
                "dataset_identity_relations": joined(sorted({
                    f"{reported}:{item['relation']}"
                    for reported, item in zip(reported_datasets, resolved, strict=True)
                })),
                "intervention_compositions": compact_json(
                    combined_intervention_compositions(protocol_contexts)
                ),
                "intervention_mechanisms": joined(
                    combined_protocol_mechanisms(
                        protocol_contexts,
                        identifier_map=dataset_map,
                        source_work_id=paper["work_id"],
                        path=path,
                    )
                ),
                "target_context_data": joined(sorted({
                    item["target_context_data"] for item in protocol_contexts
                })),
                "target_context_combination_component_support": (
                    combined_structured_context_values(
                        protocol_contexts,
                        "target_context_combination_component_support",
                    )
                ),
                "dose_generalization": joined(sorted({
                    item["dose_generalization"]
                    for item in protocol_contexts if item.get("dose_generalization")
                })),
                "time_generalization": joined(sorted({
                    item["time_generalization"]
                    for item in protocol_contexts if item.get("time_generalization")
                })),
                "composition_reporting": joined(sorted({
                    item["composition_reporting"]
                    for item in protocol_contexts if item.get("composition_reporting")
                })),
                "split_provenance": joined(sorted({
                    item["split_provenance"]
                    for item in protocol_contexts if item.get("split_provenance")
                })),
                "external_training_provenance": joined(sorted({
                    item["external_training_provenance"]
                    for item in protocol_contexts
                    if item.get("external_training_provenance")
                })),
                "context_details": joined(sorted({
                    item["details"] for item in protocol_contexts if item.get("details")
                })),
                "evaluation_sampling": evaluation_sampling,
                "observed_representation": json.dumps(observed, ensure_ascii=False, separators=(",", ":")),
                "predicted_representation": json.dumps(protocol["predicted_representation"], ensure_ascii=False, separators=(",", ":")),
                "population": observed["output"]["population"],
                "space": observed["output"]["space"],
                "centering": v3_centering(protocol),
                "reference_population": protocol["reference_population"],
                "reference_matching_policy": (
                    ref_construction["matching_policy"]
                    if isinstance(ref_construction, dict)
                    else ""
                ),
                "reference_matching_factors": (
                    joined(ref_construction.get("matching_factors"))
                    if isinstance(ref_construction, dict)
                    else ""
                ),
                "reference_pairing": (
                    ref_construction["pairing"]
                    if isinstance(ref_construction, dict)
                    else ""
                ),
                "reference_sampling": (
                    joined(ref_construction.get("sampling"))
                    if isinstance(ref_construction, dict)
                    else ""
                ),
                "reference_sample_size": (
                    joined(ref_construction.get("sample_size"))
                    if isinstance(ref_construction, dict)
                    else ""
                ),
                "reference_details": (
                    ref_construction["details"]
                    if isinstance(ref_construction, dict)
                    else ""
                ),
                "reference_construction_confidence": (
                    ref_construction["confidence"]
                    if isinstance(ref_construction, dict)
                    else ""
                ),
                "reference_construction_evidence_ids": (
                    joined([
                        f"{citekey}__{item}"
                        for item in ref_construction.get("evidence", [])
                    ])
                    if isinstance(ref_construction, dict)
                    else ""
                ),
                "reference_construction_unresolved_reason": (
                    joined(ref_construction.get("unresolved_reason"))
                    if isinstance(ref_construction, dict)
                    else ""
                ),
                "feature_set": features["feature_set"],
                "feature_ranking_basis": joined(features.get("feature_ranking_basis")),
                "feature_details": joined(features.get("details")),
                "feature_k": joined(features.get("k")),
                "feature_k_bin": joined(feature_k_bin(protocol)),
                "feature_universe_set": joined(features.get("feature_universe_set")),
                "feature_universe_k": joined(features.get("feature_universe_k")),
                "feature_universe_ranking": joined(features.get("feature_universe_ranking")),
                "feature_de_definition": json.dumps(
                    features.get("de_definition"), ensure_ascii=False,
                    separators=(",", ":")
                ) if features.get("de_definition") else "",
                "target_gene_policy": features["target_gene_policy"]["policy"],
                "target_policy_exclusion_stage": joined(
                    features["target_gene_policy"].get("exclusion_stage")
                ),
                "target_policy_backfill": joined(
                    features["target_gene_policy"].get("backfill")
                ),
                "target_policy_details": features["target_gene_policy"]["details"],
                "target_policy_evidence_ids": joined([
                    f"{citekey}__{item}"
                    for item in features["target_gene_policy"]["evidence"]
                ]),
                "target_policy_confidence": features["target_gene_policy"]["confidence"],
                "target_policy_unresolved_reason": joined(
                    features["target_gene_policy"].get("unresolved_reason")
                ),
                "weighting": weighting["scheme"],
                "weight_source": joined(weighting.get("weight_source")),
                "weight_reference": joined(weighting.get("reference_population")),
                "weight_data": joined(weighting.get("data")),
                "weight_transform": joined(weighting.get("transform")),
                "cell_sample_size_policy": (
                    cell_sample_size["policy"] if isinstance(cell_sample_size, dict) else ""
                ),
                "cell_sample_size_n": (
                    joined(cell_sample_size.get("n_cells"))
                    if isinstance(cell_sample_size, dict)
                    else ""
                ),
                "cell_sample_size_equal_guaranteed": v3_cell_sample_size_equal_guaranteed(
                    cell_sample_size
                ),
                "cell_sample_size_details": (
                    cell_sample_size["details"] if isinstance(cell_sample_size, dict) else ""
                ),
                "cell_sample_size_evidence_ids": (
                    joined([
                        f"{citekey}__{item}"
                        for item in cell_sample_size.get("evidence", [])
                    ])
                    if isinstance(cell_sample_size, dict)
                    else ""
                ),
                "cell_sample_size_confidence": (
                    cell_sample_size["confidence"]
                    if isinstance(cell_sample_size, dict)
                    else ""
                ),
                "cell_sample_size_unresolved_reason": (
                    joined(cell_sample_size.get("unresolved_reason"))
                    if isinstance(cell_sample_size, dict)
                    else ""
                ),
                "metric_family": protocol["metric_family"],
                "metric_reported": protocol["metric_reported"],
                "metric_canonical": protocol["metric_canonical"],
                "wide_display_family": wide,
                "comparison_axis": protocol["comparison_axis"],
                "cross_perturbation_group": joined(protocol.get("cross_perturbation_group")),
                "cross_perturbation_method": joined(protocol.get("cross_perturbation_method")),
                "discrimination_distance_metric": (
                    protocol["perturbation_discrimination"]["distance_metric"]
                    if isinstance(protocol.get("perturbation_discrimination"), dict)
                    else ""
                ),
                "discrimination_top_k": (
                    joined(protocol["perturbation_discrimination"].get("top_k"))
                    if isinstance(protocol.get("perturbation_discrimination"), dict)
                    else ""
                ),
                "discrimination_candidate_pool": (
                    protocol["perturbation_discrimination"]["candidate_pool"]
                    if isinstance(protocol.get("perturbation_discrimination"), dict)
                    else ""
                ),
                "discrimination_tie_handling": (
                    protocol["perturbation_discrimination"]["tie_handling"]
                    if isinstance(protocol.get("perturbation_discrimination"), dict)
                    else ""
                ),
                "discrimination_rank_denominator": (
                    protocol["perturbation_discrimination"]["rank_denominator"]
                    if isinstance(protocol.get("perturbation_discrimination"), dict)
                    else ""
                ),
                "discrimination_details": (
                    joined(protocol["perturbation_discrimination"].get("details"))
                    if isinstance(protocol.get("perturbation_discrimination"), dict)
                    else ""
                ),
                "hit_target": joined(protocol.get("hit_target")),
                "hit_truth_source": joined(protocol.get("hit_truth_source")),
                "hit_truth_score_method": joined(protocol.get("hit_truth_score_method")),
                "hit_truth_resource": joined(protocol.get("hit_truth_resource")),
                "hit_truth_rule": joined(protocol.get("hit_truth_rule")),
                "hit_truth_threshold": joined(protocol.get("hit_truth_threshold")),
                "hit_truth_multiple_testing": joined(protocol.get("hit_truth_multiple_testing")),
                "de_definition": json.dumps(protocol.get("de_definition"), ensure_ascii=False, separators=(",", ":")) if protocol.get("de_definition") else "",
                "code_review_outcome": review["outcome"],
                "code_review_evidence_ids": joined([
                    f"{citekey}__{item}" for item in review.get("evidence", [])
                ]),
                "code_review_details": joined(review.get("details")),
                "code_review_has_discrepancy": "true" if discrepancy else "false",
                "code_review_discrepancy_kinds": (
                    joined(sorted(discrepancy["kinds"])) if discrepancy else ""
                ),
                "code_review_discrepancy_ranking_impact": (
                    discrepancy["ranking_impact"] if discrepancy else ""
                ),
                "code_review_discrepancy_evidence_ids": (
                    joined([f"{citekey}__{item}" for item in discrepancy["evidence"]])
                    if discrepancy
                    else ""
                ),
                "code_review_discrepancy_summary": (
                    discrepancy["summary"].strip() if discrepancy else ""
                ),
                "matrix_column": column,
                "confidence": protocol["confidence"],
                "evidence_ids": joined(global_evidence),
                "details": joined(protocol.get("details")),
            })
            for context in protocol_contexts:
                grouped: dict[str, list[tuple[str, dict[str, str]]]] = defaultdict(list)
                for reported in context["datasets"]:
                    item = resolve_dataset_identifier(
                        reported,
                        dataset_map,
                        source_work_id=paper["work_id"],
                    )
                    grouped[item["canonical"]].append((reported, item))
                for dataset, identities in sorted(grouped.items()):
                    rule_key = (citekey, context["id"], dataset)
                    rule = reporting_rules.get(rule_key)
                    tier = ""
                    tier_evidence: list[str] = []
                    tier_details = ""
                    if rule:
                        used_rules.add(rule_key)
                        tier = rule.get("overrides", {}).get(protocol["id"], rule["default"])
                        if protocol["id"] in rule.get("overrides", {}):
                            used_overrides.add((*rule_key, protocol["id"]))
                        unknown = set(rule.get("evidence", [])) - set(evidence)
                        if unknown:
                            fail(f"{REPORTING_TIERS_PATH}: {rule_key} unknown evidence")
                        tier_evidence = [f"{citekey}__{item}" for item in rule.get("evidence", [])]
                        tier_details = rule.get("details", "")
                        for evidence_id in tier_evidence:
                            evidence_to_protocols[evidence_id].append(protocol_id)
                            evidence_to_contexts[evidence_id].append(
                                f"{citekey}__{context['id']}"
                            )
                    subset_scope, subset_details = context_dataset_selection(
                        context, identities, path=path
                    )
                    resolved_mechanisms, resolved_mechanism_compositions = (
                        resolve_context_dataset_mechanisms(
                            context,
                            identities,
                            is_single_dataset_context=len(grouped) == 1,
                            path=path,
                        )
                    )
                    (
                        dataset_reported,
                        dataset_identity_relation,
                        dataset_identity_details,
                    ) = context_dataset_identity(context, identities)
                    context_rows.append({
                        "protocol_context_id": f"{protocol_id}__{context['id']}__{dataset}",
                        "protocol_id": protocol_id,
                        "work_id": paper["work_id"],
                        "paper": citekey,
                        "record_type": paper["record_type"],
                        "role": paper["role"],
                        "context_id": f"{citekey}__{context['id']}",
                        "dataset": dataset,
                        "dataset_reported": dataset_reported,
                        "dataset_identity_relation": dataset_identity_relation,
                        "dataset_identity_details": dataset_identity_details,
                        "subset_scope": subset_scope,
                        "subset_details": subset_details,
                        "intervention_compositions": compact_json(
                            context["intervention_compositions"]
                        ),
                        "intervention_mechanisms": joined(resolved_mechanisms),
                        "intervention_mechanism_compositions": (
                            compact_json(resolved_mechanism_compositions)
                            if resolved_mechanism_compositions
                            else ""
                        ),
                        "target_context_data": context["target_context_data"],
                        "target_context_combination_component_support": compact_json(
                            context.get("target_context_combination_component_support")
                        ),
                        "dose_generalization": joined(context.get("dose_generalization")),
                        "time_generalization": joined(context.get("time_generalization")),
                        "composition_reporting": joined(context.get("composition_reporting")),
                        "split_provenance": joined(context.get("split_provenance")),
                        "external_training_provenance": joined(
                            context.get("external_training_provenance")
                        ),
                        "evaluation_sampling": joined(context.get("evaluation_sampling")),
                        "reporting_tier": tier,
                        "reporting_tier_evidence_ids": joined(tier_evidence),
                        "reporting_tier_details": tier_details,
                        "evidence_ids": joined([
                            f"{citekey}__{item}" for item in context["evidence"]
                        ]),
                        "details": joined(context.get("details")),
                    })
        for pipeline in data.get("reporting_pipelines", []):
            v3_validate_reporting_pipeline(
                pipeline, path=path, protocol_ids=local_protocol_ids,
                evidence_ids=set(evidence),
            )
            pipeline_id = f"{citekey}__{pipeline['id']}"
            if pipeline_id in seen_pipelines:
                fail(f"{path}: duplicate reporting pipeline {pipeline_id}")
            seen_pipelines.add(pipeline_id)
            local_evidence = list(pipeline["evidence"])
            for step in pipeline.get("steps", []):
                for evidence_id in step.get("evidence", []):
                    if evidence_id not in local_evidence:
                        local_evidence.append(evidence_id)
            global_evidence = [f"{citekey}__{item}" for item in local_evidence]
            for evidence_id in global_evidence:
                evidence_to_pipelines[evidence_id].append(pipeline_id)
            public_steps = public_post_metric_steps(
                pipeline.get("steps", []), citekey=citekey
            )
            pipeline_rows.append({
                "reporting_pipeline_id": pipeline_id,
                "work_id": paper["work_id"],
                "paper": citekey,
                "record_type": paper["record_type"],
                "role": paper["role"],
                "label": pipeline["label"],
                "input_protocol_ids": joined([
                    f"{citekey}__{item}" for item in pipeline["inputs"]
                ]),
                "status": pipeline["status"],
                "steps": json.dumps(public_steps, ensure_ascii=False, separators=(",", ":")),
                "step_summary": post_metric_summary(pipeline.get("steps", [])),
                "confidence": pipeline["confidence"],
                "evidence_ids": joined(global_evidence),
                "details": joined(pipeline.get("details")),
            })
        pending_evidence.extend((paper, item) for item in evidence.values())

    unused_rules = set(reporting_rules) - used_rules
    if unused_rules:
        fail(f"{REPORTING_TIERS_PATH}: unused rules {sorted(unused_rules)}")
    expected_overrides = {
        (*key, protocol_id)
        for key, rule in reporting_rules.items()
        for protocol_id in rule.get("overrides", {})
    }
    if expected_overrides - used_overrides:
        fail(f"{REPORTING_TIERS_PATH}: unused overrides {sorted(expected_overrides - used_overrides)}")
    orphan = sorted(
        evidence_id for evidence_id in seen_evidence
        if not evidence_to_protocols[evidence_id]
        and not evidence_to_contexts[evidence_id]
        and not evidence_to_pipelines[evidence_id]
    )
    if orphan:
        fail(f"Evidence records must support a protocol, context, or reporting pipeline; orphans: {orphan}")

    evidence_rows: list[dict[str, str]] = []
    for paper, item in pending_evidence:
        citekey = paper["citekey"]
        evidence_id = f"{citekey}__{item['id']}"
        evidence_rows.append({
            "evidence_id": evidence_id,
            "work_id": paper["work_id"],
            "source_work_id": item.get("source_work_id", paper["work_id"]),
            "paper": citekey,
            "source_type": item["source_type"],
            "source_url": joined(item.get("source_url")),
            "external_only_reason": joined(item.get("external_only_reason")),
            "document_sha256": joined(item.get("document_sha256")),
            "line_start": joined(item.get("line_start")),
            "line_end": joined(item.get("line_end")),
            "locator": joined(item.get("locator")),
            "excerpt": item["excerpt"],
            "interpretation": item["interpretation"],
            "repo_url": joined(item.get("repo_url")),
            "commit": joined(item.get("commit")),
            "file_path": joined(item.get("file_path")),
            "permalink": joined(item.get("permalink")),
            "protocol_ids": joined(sorted(set(evidence_to_protocols[evidence_id]))),
            "context_ids": joined(sorted(set(evidence_to_contexts[evidence_id]))),
            "reporting_pipeline_ids": joined(sorted(set(evidence_to_pipelines[evidence_id]))),
        })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, fields, rows, key in (
        ("protocols.csv", V3_PROTOCOL_FIELDS, protocol_rows, "protocol_id"),
        ("protocol_contexts.csv", V3_PROTOCOL_CONTEXT_FIELDS, context_rows, "protocol_context_id"),
        ("reporting_pipelines.csv", V3_PIPELINE_FIELDS, pipeline_rows, "reporting_pipeline_id"),
        ("evidence.csv", V3_EVIDENCE_FIELDS, evidence_rows, "evidence_id"),
    ):
        with (OUTPUT_DIR / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(sorted(rows, key=lambda row: row[key]))
    legacy_summary = OUTPUT_DIR / "summaries.csv"
    if legacy_summary.exists():
        legacy_summary.unlink()
    columns = sorted({column for values in paper_columns.values() for column in values})
    with (OUTPUT_DIR / "paper_protocol_matrix.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["paper", *columns])
        for paper in sorted(paper_columns):
            writer.writerow([
                paper, *[int(column in paper_columns[paper]) for column in columns]
            ])
    print(
        f"Wrote {len(protocol_rows)} protocols, {len(pipeline_rows)} reporting "
        f"pipelines, {len(evidence_rows)} evidence records, {len(context_rows)} "
        f"protocol-context records, and a {len(paper_columns)} x {len(columns)} "
        "diagnostic matrix."
    )


if __name__ == "__main__":
    main()
