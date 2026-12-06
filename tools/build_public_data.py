#!/usr/bin/env python3
"""Build public JSON assets from the Atlas's canonical v3 database outputs."""

from __future__ import annotations

import calendar
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
from typing import Any, Iterable

import yaml

try:
    from tools.build_ontology_reference import build_ontology_reference
except ModuleNotFoundError:  # Direct execution: python tools/build_public_data.py
    from build_ontology_reference import build_ontology_reference


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PUBLIC = ROOT / "public" / "data"
DATABASE = ROOT / "database"
TABLES = {
    "protocols.csv": "protocols.json",
    "protocol_contexts.csv": "contexts.json",
    "evidence.csv": "evidence.json",
    "reporting_pipelines.csv": "reporting_pipelines.json",
}
PUBLIC_TABLE_FIELDS: dict[str, tuple[str, ...]] = {
    "protocols.csv": (
        "protocol_id",
        "paper",
        "coverage",
        "observed_representation",
        "predicted_representation",
        "population",
        "centering",
        "reference_population",
        "reference_matching_policy",
        "reference_matching_factors",
        "reference_pairing",
        "reference_sampling",
        "reference_sample_size",
        "reference_details",
        "reference_construction_confidence",
        "reference_construction_evidence_ids",
        "reference_construction_unresolved_reason",
        "feature_set",
        "feature_ranking_basis",
        "feature_details",
        "feature_k",
        "feature_k_bin",
        "feature_universe_set",
        "feature_universe_k",
        "feature_universe_ranking",
        "feature_de_definition",
        "target_gene_policy",
        "target_policy_exclusion_stage",
        "target_policy_backfill",
        "target_policy_details",
        "target_policy_evidence_ids",
        "target_policy_confidence",
        "target_policy_unresolved_reason",
        "space",
        "weighting",
        "weight_source",
        "weight_reference",
        "weight_data",
        "weight_transform",
        "cell_sample_size_policy",
        "cell_sample_size_n",
        "cell_sample_size_equal_guaranteed",
        "cell_sample_size_details",
        "cell_sample_size_evidence_ids",
        "cell_sample_size_confidence",
        "cell_sample_size_unresolved_reason",
        "metric_family",
        "metric_reported",
        "metric_canonical",
        "wide_display_family",
        "matrix_column",
        "confidence",
        "evidence_ids",
        "comparison_axis",
        "cross_perturbation_group",
        "cross_perturbation_method",
        "discrimination_distance_metric",
        "discrimination_top_k",
        "discrimination_candidate_pool",
        "discrimination_tie_handling",
        "discrimination_rank_denominator",
        "discrimination_details",
        "de_definition",
        "code_review_outcome",
        "code_review_details",
        "code_review_has_discrepancy",
        "code_review_discrepancy_kinds",
        "code_review_discrepancy_ranking_impact",
        "code_review_discrepancy_evidence_ids",
        "code_review_discrepancy_summary",
        "details",
    ),
    "protocol_contexts.csv": (
        "protocol_context_id",
        "protocol_id",
        "paper",
        "context_id",
        "dataset",
        "dataset_reported",
        "subset_scope",
        "subset_details",
        "intervention_compositions",
        "intervention_mechanisms",
        "intervention_mechanism_compositions",
        "target_context_data",
        "target_context_combination_component_support",
        "reporting_tier",
        "evidence_ids",
        "details",
    ),
    "evidence.csv": (
        "evidence_id",
        "source_type",
        "source_url",
        "locator",
        "excerpt",
        "interpretation",
        "commit",
        "file_path",
        "permalink",
    ),
    "reporting_pipelines.csv": (
        "reporting_pipeline_id",
        "paper",
        "label",
        "input_protocol_ids",
        "status",
        "steps",
        "step_summary",
        "confidence",
        "evidence_ids",
        "details",
    ),
}
PRIVATE_MARKERS = ("/Users/", "/home/", "file://", "../LiteratureDB", "\\\\Users\\")
POSIX_PRIVATE_PATH = re.compile(
    r"(?<![A-Za-z0-9:/])/(?:Users|home)/[^\s\"']+"
)
WINDOWS_PRIVATE_PATH = re.compile(
    r"(?i)(?<![A-Za-z0-9])(?:[A-Z]:)?\\Users\\[^\s\"']+"
)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


def authors(creators: Iterable[dict[str, Any]]) -> list[str]:
    values: list[str] = []
    for creator in creators:
        if creator.get("creator_type") != "author":
            continue
        if creator.get("name"):
            values.append(str(creator["name"]))
            continue
        name = " ".join(
            value for value in (
                str(creator.get("first_name") or "").strip(),
                str(creator.get("last_name") or "").strip(),
            ) if value
        )
        if name:
            values.append(name)
    return values


def normalized_date(value: str | None) -> tuple[str, str, str, int | None]:
    source = (value or "").strip()
    if not source:
        return "", "missing", "9999-12-31", None
    day = re.fullmatch(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", source)
    month = re.fullmatch(r"(\d{4})[-/](\d{1,2})", source)
    month_first = re.fullmatch(r"(\d{1,2})/(\d{4})", source)
    year_only = re.fullmatch(r"(\d{4})", source)
    if day:
        year, month_value, day_value = map(int, day.groups())
        iso = f"{year:04d}-{month_value:02d}-{day_value:02d}"
        return iso, "day", iso, year
    if month:
        year, month_value = map(int, month.groups())
        last_day = calendar.monthrange(year, month_value)[1]
        return f"{year:04d}-{month_value:02d}", "month", f"{year:04d}-{month_value:02d}-{last_day:02d}", year
    if month_first:
        month_value, year = map(int, month_first.groups())
        last_day = calendar.monthrange(year, month_value)[1]
        return f"{year:04d}-{month_value:02d}", "month", f"{year:04d}-{month_value:02d}-{last_day:02d}", year
    if year_only:
        year = int(year_only.group(1))
        return source, "year", f"{year:04d}-12-31", year
    match = re.search(r"((?:19|20)\d{2})", source)
    year = int(match.group(1)) if match else None
    return source, "other", f"{year or 9999:04d}-12-31", year


def publication_role(record: dict[str, Any]) -> str:
    if record["paper"]["record_type"] == "challenge":
        return "competition"
    if record["paper"]["record_type"] == "model_release":
        return "model_release"
    if record["paper"]["role"] == "independent_benchmark":
        return "benchmark_paper"
    return "model_paper"


def scan_private(value: Any, location: str = "root") -> list[str]:
    findings: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            findings.extend(scan_private(item, f"{location}.{key}"))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            findings.extend(scan_private(item, f"{location}[{index}]"))
    elif isinstance(value, str):
        if POSIX_PRIVATE_PATH.search(value) or WINDOWS_PRIVATE_PATH.search(value):
            findings.append(f"{location}: contains a local user path")
        for marker in ("file://", "../LiteratureDB"):
            if marker in value:
                findings.append(f"{location}: contains private marker {marker!r}")
    return findings


def sanitize_public(value: Any) -> Any:
    """Redact local filesystem paths while preserving source evidence privately."""

    if isinstance(value, dict):
        return {key: sanitize_public(item) for key, item in value.items()}
    if isinstance(value, list):
        return [sanitize_public(item) for item in value]
    if isinstance(value, str):
        value = POSIX_PRIVATE_PATH.sub("<redacted-local-path>", value)
        return WINDOWS_PRIVATE_PATH.sub("<redacted-local-path>", value)
    return value


GITHUB_REPO_RE = re.compile(r"^(https?://github\.com/[^/\s]+/[^/\s#?]+)")


def fallback_repository_url(record: dict[str, Any]) -> str:
    for item in record.get("evidence") or []:
        if not isinstance(item, dict) or item.get("source_type") != "code":
            continue
        repo_url = str(item.get("repo_url") or "").strip()
        if repo_url.startswith(("http://", "https://")):
            return repo_url.rstrip("/")
        permalink = str(item.get("permalink") or "").strip()
        match = GITHUB_REPO_RE.match(permalink)
        if match:
            return match.group(1)
    return ""


def main() -> int:
    records = [
        yaml.safe_load(path.read_text(encoding="utf-8"))
        for path in sorted((DATABASE / "records").glob("*.yaml"))
    ]
    record_by_work = {record["paper"]["work_id"]: record for record in records}
    registry = json.loads((DATABASE / "work_registry.json").read_text(encoding="utf-8"))
    works = {work["work_id"]: work for work in registry["works"]}

    papers: list[dict[str, Any]] = []
    for work_id, record in sorted(record_by_work.items()):
        work = works[work_id]
        release = record.get("model_release") or {}
        names = authors(work.get("creators") or [])
        date, precision, sort_date, year = normalized_date(work.get("date"))
        if year is None:
            # A missing bibliographic date must not be inferred from dataset names
            # elsewhere in the record (for example ``adamson2016``).  Citekeys and
            # top-level coverage labels may encode the publication/challenge year;
            # otherwise the public registry remains explicitly undated.
            fallback = re.search(
                r"(?<!\d)((?:19|20)\d{2})(?!\d)",
                f"{record['paper']['citekey']} {record.get('coverage', '')}",
            )
            if fallback:
                year = int(fallback.group(1))
                date = str(year)
                precision = "inferred_year"
                sort_date = f"{year:04d}-12-31"
        papers.append({
            "work_id": work_id,
            "paper": record["paper"]["citekey"],
            "citekey": work.get("citekey") or record["paper"]["citekey"],
            "display_name": record["paper"].get("display_name") or "",
            "title": work.get("title") or record["paper"]["citekey"],
            "authors": names,
            "authors_display": "; ".join(names),
            "date": date,
            "date_precision": precision,
            "sort_date": sort_date,
            "year": year,
            "publication_role": publication_role(record),
            "item_type": work.get("item_type") or "",
            "venue": work.get("publication_title") or work.get("conference_name") or work.get("publisher") or "",
            "doi": work.get("doi") or "",
            "url": work.get("url") or "",
            "notes": [],
            "citation_count": None,
            "citation_source": "",
            "citation_retrieved_at": "",
            "repository_url": release.get("repository_url") or record["paper"].get("repository_url") or fallback_repository_url(record),
            "software_version": release.get("version") or "",
            "source_commit": release.get("source_commit") or "",
            "software_license": release.get("license") or "",
            "curation_status": release.get("curation_status") or "",
            "reviewed_at": str(release.get("reviewed_at") or ""),
            "review_trigger": release.get("review_trigger") or "",
            "availability_note": release.get("availability_note") or "",
        })

    datasets: list[dict[str, Any]] = []
    for path in sorted((DATABASE / "datasets").glob("*.yaml")):
        item = yaml.safe_load(path.read_text(encoding="utf-8"))
        datasets.append({
            "id": item["slug"],
            "record_kind": item.get("record_kind") or "dataset",
            "short_name": item.get("short_name") or item.get("name") or item["slug"],
            "name": item.get("name") or item["slug"],
            "status": item["status"],
            "source_year": item.get("source_year"),
            "organism_taxonomy_ids": item.get("organism_taxonomy_ids") or [],
            "intervention_mechanisms": item.get("intervention_mechanisms") or [],
            "cell_system": item.get("cell_system") or "",
            "constituent_dataset_ids": item.get("constituent_dataset_ids") or [],
            "constituent_scope": item.get("constituent_scope") or "",
            "collection_details": item.get("collection_details") or "",
            "source_urls": item.get("source_urls") or [],
        })
    provisional_dataset_display = {
        "otf": (
            "OTF (AlphaCell)",
            "OTF transcription-factor overexpression screen (provisional)",
        ),
        "grnpfn_combination_screens": (
            "GRN-PFN combination screens",
            "GRN-PFN gene-combination screens (provisional)",
        ),
        "wfr_mfm_synthetic_perturbations": (
            "WFR-MFM synthetic perturbations",
            "WFR-MFM synthetic perturbation benchmark (provisional)",
        ),
    }
    contexts = read_csv(DATA / "protocol_contexts.csv")
    datasets_by_id = {item["id"]: item for item in datasets}
    for dataset_id in sorted({row["dataset"] for row in contexts}):
        short_name, full_name = provisional_dataset_display.get(
            dataset_id,
            (dataset_id.replace("_", " ").title(), dataset_id.replace("_", " ").title()),
        )
        datasets_by_id.setdefault(dataset_id, {
            "id": dataset_id,
            "record_kind": "dataset",
            "short_name": short_name,
            "name": full_name,
            "status": "provisional",
            "source_year": None,
            "organism_taxonomy_ids": [],
            "intervention_mechanisms": [],
            "cell_system": "",
            "constituent_dataset_ids": [],
            "constituent_scope": "",
            "collection_details": "",
            "source_urls": [],
        })
    datasets = [datasets_by_id[key] for key in sorted(datasets_by_id)]

    tables = {name: read_csv(DATA / name) for name in TABLES}
    reporting_pipelines = tables["reporting_pipelines.csv"]
    projected_tables = {
        name: [
            {field: row.get(field, "") for field in PUBLIC_TABLE_FIELDS[name]}
            for row in rows
        ]
        for name, rows in tables.items()
    }
    public_tables = sanitize_public(projected_tables)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for obsolete_name in ("summaries.json",):
        obsolete = PUBLIC / obsolete_name
        if obsolete.exists():
            obsolete.unlink()
    paper_fields = [
        "work_id", "paper", "citekey", "display_name", "title", "authors", "date",
        "date_precision", "sort_date", "year", "publication_role", "item_type",
        "venue", "doi", "url", "notes", "citation_count", "citation_source",
        "citation_retrieved_at",
    ]
    write_csv(DATA / "papers.csv", [
        {**paper, "authors": "; ".join(paper["authors"]), "notes": " | ".join(paper["notes"])}
        for paper in papers
    ], paper_fields)
    write_json(PUBLIC / "papers.json", papers)
    write_json(PUBLIC / "datasets.json", datasets)
    for csv_name, json_name in TABLES.items():
        write_json(PUBLIC / json_name, public_tables[csv_name])

    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
        capture_output=True, text=True,
    ).stdout.strip()
    dirty = bool(subprocess.run(
        ["git", "status", "--porcelain"], cwd=ROOT, check=True,
        capture_output=True, text=True,
    ).stdout.strip())
    release = json.loads((ROOT / "content" / "release.json").read_text(encoding="utf-8"))
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    ontology_reference = sanitize_public(build_ontology_reference(
        papers=papers,
        datasets=datasets,
        protocols=tables["protocols.csv"],
        contexts=contexts,
        evidence=tables["evidence.csv"],
        reporting_pipelines=reporting_pipelines,
        generated_at=generated_at,
    ))
    write_json(PUBLIC / "ontology_reference.json", ontology_reference)

    manifest = {
        "schema_version": 4,
        "atlas_version": release["version"],
        "release_status": release["status"],
        "generated_at": generated_at,
        "source_repository": "PerturbationEvaluationAtlas",
        "source_commit": commit,
        "source_dirty": dirty,
        "counts": {
            "papers": len(papers),
            "datasets": len(datasets),
            "protocols": len(tables["protocols.csv"]),
            "contexts": len(contexts),
            "evidence": len(tables["evidence.csv"]),
            "reporting_pipelines": len(reporting_pipelines),
            "model_papers": sum(paper["publication_role"] == "model_paper" for paper in papers),
            "model_releases": sum(paper["publication_role"] == "model_release" for paper in papers),
            "benchmark_papers": sum(paper["publication_role"] == "benchmark_paper" for paper in papers),
            "competitions": sum(paper["publication_role"] == "competition" for paper in papers),
        },
    }
    write_json(PUBLIC / "manifest.json", manifest)
    write_json(DATA / "manifest.json", manifest)

    findings = scan_private({
        "papers": papers,
        "datasets": datasets,
        "tables": public_tables,
        "ontology_reference": ontology_reference,
    })
    if findings:
        raise SystemExit("Private paths detected:\n" + "\n".join(findings[:20]))
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
