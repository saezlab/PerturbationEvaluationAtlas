#!/usr/bin/env python3
"""Build the corpus-wide target-gene-policy audit and replication report."""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from database.build import v3_load_registries, v3_matrix_column


RECORDS = ROOT / "records"
OUTPUT = ROOT / "audit_outputs" / "target_gene_policy_review.csv"
SPLITS_OUTPUT = ROOT / "audit_outputs" / "target_gene_policy_family_splits.csv"
REPORT = ROOT / "TARGET_GENE_POLICY_AUDIT.md"
THRESHOLDS = (1, 2, 3, 5)

FIELDS = [
    "protocol_id", "work_id", "paper", "perturbation_modalities", "tasks",
    "previous_feature_construction", "target_gene_policy",
    "target_policy_exclusion_stage", "target_policy_backfill",
    "target_policy_details", "target_policy_evidence_ids",
    "target_policy_evidence_summary", "target_policy_confidence",
    "unresolved_reason", "matrix_family_before_policy",
    "matrix_family_after_policy",
]


def joined(values: list[str] | set[str]) -> str:
    return ";".join(sorted(values))


def evidence_summary(citekey: str, item: dict[str, Any]) -> str:
    locator = item.get("file_path") or item.get("locator") or item.get("source_url", "")
    revision = item.get("commit") or item.get("document_sha256", "")
    lines = ""
    if item.get("line_start"):
        lines = f"#L{item['line_start']}-L{item.get('line_end', item['line_start'])}"
    return f"{citekey}__{item['id']}|{item['source_type']}|{revision}|{locator}{lines}"


def context_modalities(context: dict[str, Any]) -> set[str]:
    """Return intervention modalities from either task-taxonomy schema."""
    if "intervention_compositions" in context:
        return {
            modality
            for composition in context["intervention_compositions"]
            for modality in composition
        }
    return {context["perturbation_modality"]}


def context_tasks(context: dict[str, Any]) -> set[str]:
    """Return stable task labels from either task-taxonomy schema."""
    if "intervention_compositions" not in context:
        return {
            f"{context['perturbation_modality']}::{context['generalization_target']}"
        }

    target_data = context["target_context_data"]
    return {
        "+".join(
            f"{modality}:{count}"
            for modality, count in sorted(composition.items())
        ) + f"::{target_data}"
        for composition in context["intervention_compositions"]
    }


def main() -> None:
    metrics = v3_load_registries()
    rows: list[dict[str, str]] = []
    before_works: dict[str, set[str]] = defaultdict(set)
    after_works: dict[str, set[str]] = defaultdict(set)
    before_policies: dict[str, set[str]] = defaultdict(set)
    before_after: dict[str, set[str]] = defaultdict(set)

    for path in sorted(RECORDS.glob("*.yaml")):
        document = yaml.safe_load(path.read_text())
        citekey = document["paper"]["citekey"]
        work_id = document["paper"]["work_id"]
        contexts = {item["id"]: item for item in document["contexts"]}
        evidence = {item["id"]: item for item in document["evidence"]}
        for protocol in document["protocols"]:
            selected_contexts = [contexts[item] for item in protocol["contexts"]]
            modalities = set().union(*map(context_modalities, selected_contexts))
            tasks = set().union(*map(context_tasks, selected_contexts))
            features = protocol["comparison_features"]
            metric = metrics[protocol["metric_canonical"]]
            sampling = {
                item["evaluation_sampling"] for item in selected_contexts
                if item.get("evaluation_sampling")
            }
            after = v3_matrix_column(protocol, metric, next(iter(sampling), ""))
            before = "__".join(
                item for item in after.split("__") if not item.startswith("target-")
            )
            tp = features["target_gene_policy"]
            policy = tp["policy"]
            previous = {
                key: value for key, value in features.items()
                if not key.startswith("target_")
            }
            policy_evidence = tp["evidence"]
            global_evidence = [f"{citekey}__{item}" for item in policy_evidence]
            rows.append({
                "protocol_id": f"{citekey}__{protocol['id']}",
                "work_id": work_id,
                "paper": citekey,
                "perturbation_modalities": joined(modalities),
                "tasks": joined(tasks),
                "previous_feature_construction": json.dumps(previous, ensure_ascii=False, sort_keys=True),
                "target_gene_policy": policy,
                "target_policy_exclusion_stage": tp.get("exclusion_stage", ""),
                "target_policy_backfill": tp.get("backfill", ""),
                "target_policy_details": tp["details"],
                "target_policy_evidence_ids": joined(global_evidence),
                "target_policy_evidence_summary": joined([
                    evidence_summary(citekey, evidence[item]) for item in policy_evidence
                ]),
                "target_policy_confidence": tp["confidence"],
                "unresolved_reason": tp.get("unresolved_reason", ""),
                "matrix_family_before_policy": before,
                "matrix_family_after_policy": after,
            })
            before_works[before].add(work_id)
            after_works[after].add(work_id)
            before_policies[before].add(policy)
            before_after[before].add(after)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    split_rows = []
    for family in sorted(before_policies):
        if len(before_policies[family]) < 2:
            continue
        split_rows.append({
            "matrix_family_before_policy": family,
            "target_gene_policies": joined(before_policies[family]),
            "families_after_policy": len(before_after[family]),
            "works_before_policy": len(before_works[family]),
        })
    with SPLITS_OUTPUT.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(split_rows[0]) if split_rows else [
            "matrix_family_before_policy", "target_gene_policies", "families_after_policy",
            "works_before_policy",
        ], lineterminator="\n")
        writer.writeheader()
        writer.writerows(split_rows)

    policies = Counter(row["target_gene_policy"] for row in rows)
    policy_works: dict[str, set[str]] = defaultdict(set)
    exclusion_stage_counts = Counter()
    exclusion_stage_works: dict[str, set[str]] = defaultdict(set)
    backfill_counts = Counter()
    backfill_works: dict[str, set[str]] = defaultdict(set)
    exclusion_combo_counts = Counter()
    exclusion_combo_works: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    unresolved_works = Counter()
    for row in rows:
        policy_works[row["target_gene_policy"]].add(row["work_id"])
        if row["target_gene_policy"] in {"exclude_own_target", "exclude_all_panel_targets"}:
            stage = row["target_policy_exclusion_stage"]
            backfill = row["target_policy_backfill"]
            exclusion_stage_counts[stage] += 1
            exclusion_stage_works[stage].add(row["work_id"])
            backfill_counts[backfill] += 1
            backfill_works[backfill].add(row["work_id"])
            combo = (row["target_gene_policy"], stage, backfill)
            exclusion_combo_counts[combo] += 1
            exclusion_combo_works[combo].add(row["work_id"])
        if row["target_gene_policy"] == "unspecified":
            unresolved_works[row["paper"]] += 1

    report = [
        "# Target-gene-policy audit",
        "",
        "This audit reviews target handling in the final comparison-feature panel.",
        "A model-input gene vocabulary is not treated as evidence for evaluation-feature",
        "handling unless the source establishes that the same matrix is scored.",
        "",
        "## Policy counts",
        "",
        "| Policy | Protocols | Distinct works |",
        "| --- | ---: | ---: |",
    ]
    for policy in sorted(policies):
        report.append(f"| `{policy}` | {policies[policy]} | {len(policy_works[policy])} |")
    report.extend([
        "",
        "## Exclusion timing and backfill",
        "",
        "For exclusion policies (`exclude_own_target` and `exclude_all_panel_targets`),",
        "`exclusion_stage` records whether target removal occurs before or after",
        "feature-subset selection, and `backfill` records whether fixed-size panels",
        "replace excluded targets to preserve panel size `k`.",
        "",
        "### By exclusion stage",
        "",
        "| Exclusion stage | Protocols | Distinct works |",
        "| --- | ---: | ---: |",
    ])
    for stage in sorted(exclusion_stage_counts):
        report.append(
            f"| `{stage}` | {exclusion_stage_counts[stage]} | {len(exclusion_stage_works[stage])} |"
        )
    report.extend([
        "",
        "### By backfill",
        "",
        "| Backfill | Protocols | Distinct works |",
        "| --- | ---: | ---: |",
    ])
    for backfill in sorted(backfill_counts):
        report.append(
            f"| `{backfill}` | {backfill_counts[backfill]} | {len(backfill_works[backfill])} |"
        )
    report.extend([
        "",
        "### Combined exclusion breakdown",
        "",
        "| Policy | Exclusion stage | Backfill | Protocols | Distinct works |",
        "| --- | --- | --- | ---: | ---: |",
    ])
    for combo in sorted(exclusion_combo_counts):
        pol, stage, backfill = combo
        report.append(
            f"| `{pol}` | `{stage}` | `{backfill}` | {exclusion_combo_counts[combo]} | {len(exclusion_combo_works[combo])} |"
        )
    report.extend([
        "",
        "## Global family replication",
        "",
        "A family is globally replicated at threshold *n* when at least *n* distinct",
        "works use that semantic matrix identity. The ‘before’ identity omits only",
        "target policy; the ‘after’ identity includes it.",
        "",
        "| Distinct-work threshold | Families before | Families after | Change |",
        "| ---: | ---: | ---: | ---: |",
    ])
    for threshold in THRESHOLDS:
        before_count = sum(len(works) >= threshold for works in before_works.values())
        after_count = sum(len(works) >= threshold for works in after_works.values())
        report.append(
            f"| {threshold} | {before_count} | {after_count} | {after_count - before_count:+d} |"
        )
    report.extend([
        "",
        "For the current global-eligibility threshold of two independent works,",
        f"the eligible-family count changes from **{sum(len(x) >= 2 for x in before_works.values())}**",
        f"to **{sum(len(x) >= 2 for x in after_works.values())}**.",
        "",
        "## Families split by target policy",
        "",
        f"**{len(split_rows)}** pre-policy families split into multiple target-policy families.",
        "The complete mapping is in `audit_outputs/target_gene_policy_family_splits.csv`.",
        "",
        "## Unresolved cases",
        "",
        f"**{policies['unspecified']} protocols across {len(policy_works['unspecified'])} works** remain unresolved.",
        "They are retained as `unspecified`, never silently treated as ordinary.",
        "The machine-readable audit contains the evidence reviewed and the reason for",
        "each unresolved row. Work-level counts are:",
        "",
    ])
    report.extend(
        f"- `{paper}`: {count}" for paper, count in sorted(unresolved_works.items())
    )
    REPORT.write_text("\n".join(report) + "\n")
    print(
        f"Audited {len(rows)} target-gene policies; "
        f"{policies['unspecified']} unresolved; {len(split_rows)} families split"
    )


if __name__ == "__main__":
    main()
