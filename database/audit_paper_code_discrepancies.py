#!/usr/bin/env python3
"""Build the corpus-wide paper–code discrepancy audit and Markdown report."""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent
if str(ROOT.parent) not in sys.path:
    sys.path.insert(0, str(ROOT.parent))

from database.build import V3_DISCREPANCY_KINDS, V3_DISCREPANCY_RANKING_IMPACTS


RECORDS = ROOT / "records"
OUTPUT = ROOT / "audit_outputs" / "paper_code_discrepancies.csv"
REPORT = ROOT / "PAPER_CODE_DISCREPANCY_AUDIT.md"

FIELDS = [
    "protocol_id",
    "work_id",
    "paper",
    "metric_reported",
    "metric_canonical",
    "discrepancy_kinds",
    "ranking_impact",
    "discrepancy_evidence_ids",
    "discrepancy_evidence_summary",
    "discrepancy_summary",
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


def escape_md_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ").strip()


def main() -> None:
    total_protocols = 0
    code_linked_protocols = 0
    total_works: set[str] = set()
    code_linked_works: set[str] = set()

    rows: list[dict[str, str]] = []
    kind_counts: Counter[str] = Counter()
    kind_works: dict[str, set[str]] = defaultdict(set)
    impact_counts: Counter[str] = Counter()
    impact_works: dict[str, set[str]] = defaultdict(set)
    paper_protocols: dict[str, list[dict[str, str]]] = defaultdict(list)
    paper_kinds: dict[str, set[str]] = defaultdict(set)
    paper_impacts: dict[str, set[str]] = defaultdict(set)
    discrepancy_works: set[str] = set()

    for path in sorted(RECORDS.glob("*.yaml")):
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        citekey = document["paper"]["citekey"]
        work_id = document["paper"]["work_id"]
        total_works.add(work_id)
        evidence = {item["id"]: item for item in document["evidence"]}
        for protocol in document["protocols"]:
            total_protocols += 1
            review = protocol["code_review"]
            if review["outcome"] == "code_evidence_linked":
                code_linked_protocols += 1
                code_linked_works.add(work_id)
            discrepancy = review.get("discrepancy")
            if not discrepancy:
                continue
            kinds = sorted(discrepancy["kinds"])
            impact = discrepancy["ranking_impact"]
            ev_ids = discrepancy["evidence"]
            summary = discrepancy["summary"].strip()
            row = {
                "protocol_id": f"{citekey}__{protocol['id']}",
                "work_id": work_id,
                "paper": citekey,
                "metric_reported": protocol["metric_reported"],
                "metric_canonical": protocol["metric_canonical"],
                "discrepancy_kinds": ";".join(kinds),
                "ranking_impact": impact,
                "discrepancy_evidence_ids": ";".join(f"{citekey}__{eid}" for eid in ev_ids),
                "discrepancy_evidence_summary": ";".join(
                    evidence_summary(citekey, evidence[eid]) for eid in ev_ids
                ),
                "discrepancy_summary": summary,
            }
            rows.append(row)
            discrepancy_works.add(work_id)
            paper_protocols[citekey].append(row)
            paper_impacts[citekey].add(impact)
            impact_counts[impact] += 1
            impact_works[impact].add(work_id)
            for kind in kinds:
                kind_counts[kind] += 1
                kind_works[kind].add(work_id)
                paper_kinds[citekey].add(kind)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    pct_code_linked = (
        100.0 * len(rows) / code_linked_protocols if code_linked_protocols else 0.0
    )
    pct_works = (
        100.0 * len(discrepancy_works) / len(code_linked_works)
        if code_linked_works
        else 0.0
    )

    report = [
        "# Paper–code discrepancy audit",
        "",
        "This audit summarizes verified divergences between published evaluation",
        "descriptions (papers, supplements, or official challenge specifications)",
        "and inspected commit-pinned executable code across the Atlas. Ordinary",
        "underspecification resolved by code is excluded.",
        "",
        "## Overview",
        "",
        f"- Total AtomicProtocols audited: **{total_protocols}** across **{len(total_works)}** distinct works",
        f"- Code-evidence-linked AtomicProtocols: **{code_linked_protocols}** across **{len(code_linked_works)}** distinct works",
        f"- AtomicProtocols with documented paper–code discrepancies: **{len(rows)}** ({pct_code_linked:.1f}% of code-linked protocols)",
        f"- Distinct works with at least one documented discrepancy: **{len(discrepancy_works)}** ({pct_works:.1f}% of code-linked works)",
        "",
        "## Counts by discrepancy kind",
        "",
        "A protocol may carry multiple kinds when two distinct mismatches co-occur.",
        "",
        "| Discrepancy kind | Protocols | Distinct works |",
        "| --- | ---: | ---: |",
    ]
    for kind in sorted(V3_DISCREPANCY_KINDS):
        report.append(f"| `{kind}` | {kind_counts[kind]} | {len(kind_works[kind])} |")

    report.extend([
        "",
        "## Counts by ranking impact",
        "",
        "| Ranking impact | Protocols | Distinct works |",
        "| --- | ---: | ---: |",
    ])
    for impact in sorted(V3_DISCREPANCY_RANKING_IMPACTS):
        report.append(
            f"| `{impact}` | {impact_counts[impact]} | {len(impact_works[impact])} |"
        )

    report.extend([
        "",
        "## Counts by paper",
        "",
        "| Paper | Discrepant protocols | Kinds | Ranking impacts |",
        "| --- | ---: | --- | --- |",
    ])
    for paper in sorted(paper_protocols):
        kinds_str = ", ".join(f"`{k}`" for k in sorted(paper_kinds[paper]))
        impacts_str = ", ".join(f"`{i}`" for i in sorted(paper_impacts[paper]))
        report.append(
            f"| `{paper}` | {len(paper_protocols[paper])} | {kinds_str} | {impacts_str} |"
        )

    report.extend([
        "",
        "## Protocol-level discrepancy inventory",
        "",
        "The full machine-readable table is written to `audit_outputs/paper_code_discrepancies.csv`.",
        "",
        "| Protocol | Kinds | Ranking impact | Summary |",
        "| --- | --- | --- | --- |",
    ])
    for row in rows:
        kinds_str = ", ".join(f"`{k}`" for k in row["discrepancy_kinds"].split(";") if k)
        report.append(
            f"| `{row['protocol_id']}` | {kinds_str} | `{row['ranking_impact']}` | "
            f"{escape_md_cell(row['discrepancy_summary'])} |"
        )

    REPORT.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(
        f"Audited paper-code discrepancies: {len(rows)} protocols across "
        f"{len(discrepancy_works)} works (out of {code_linked_protocols} code-linked protocols)"
    )


if __name__ == "__main__":
    main()
