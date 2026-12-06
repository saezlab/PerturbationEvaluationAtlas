"""Unit and live-corpus tests for structured code_review.discrepancy tracking."""

from __future__ import annotations

import copy
import csv
from pathlib import Path
import re
import unittest

import yaml

from database.build import (
    V3_DISCREPANCY_KINDS,
    V3_DISCREPANCY_RANKING_IMPACTS,
    v3_load_registries,
    v3_matrix_column,
    v3_validate_protocol,
)
from tools.build_public_data import scan_private


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
DATABASE = ROOT / "database"


def _sample_protocol(*, outcome: str = "code_evidence_linked") -> dict:
    base_rep = {
        "input_state": {
            "population": "pseudobulk",
            "space": "gene_expression",
            "expression_scale": "log_expression",
        },
        "steps": [],
        "output": {"population": "pseudobulk", "space": "gene_expression"},
        "pipeline_completeness": "partial",
        "evidence": ["paper_ev"],
    }
    review: dict = {"outcome": outcome}
    if outcome == "code_evidence_linked":
        review["evidence"] = ["code_ev"]
        review["details"] = "Pinned code inspected."
    else:
        review["details"] = "No public repository exists."
    return {
        "id": "sample_pearson",
        "contexts": ["ctx1"],
        "observed_representation": copy.deepcopy(base_rep),
        "predicted_representation": copy.deepcopy(base_rep),
        "comparison_features": {
            "feature_set": "all",
            "target_gene_policy": {
                "policy": "ordinary",
                "confidence": "code_backed",
                "evidence": ["code_ev"],
                "details": "All genes scored uniformly.",
            },
        },
        "feature_weighting": {"scheme": "unweighted"},
        "metric_family": "centroid",
        "metric_reported": "Pearson",
        "metric_canonical": "pearson",
        "comparison_axis": "across_features_per_condition",
        "reference_population": "none",
        "code_review": review,
        "evidence": ["paper_ev", "code_ev"],
        "confidence": "code_backed",
    }


def _sample_evidence_by_id() -> dict[str, dict]:
    return {
        "paper_ev": {"id": "paper_ev", "source_type": "paper"},
        "supp_ev": {"id": "supp_ev", "source_type": "supplement"},
        "code_ev": {"id": "code_ev", "source_type": "code"},
    }


class PaperCodeDiscrepancyValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.metrics = v3_load_registries()

    def _validate(self, protocol: dict) -> None:
        ev_map = _sample_evidence_by_id()
        v3_validate_protocol(
            protocol,
            path=Path("example.yaml"),
            context_ids={"ctx1"},
            evidence_ids=set(ev_map),
            metrics=self.metrics,
            evidence_by_id=ev_map,
        )

    def test_valid_discrepancy_passes_and_preserves_matrix_column(self) -> None:
        proto = _sample_protocol()
        before_column = v3_matrix_column(proto, self.metrics["pearson"], "")
        proto["code_review"]["discrepancy"] = {
            "kinds": ["formula_bug", "aggregation_axis_mismatch"],
            "ranking_impact": "changes_rankings",
            "evidence": ["paper_ev", "code_ev"],
            "summary": (
                "Paper defines per-condition Pearson, whereas pinned code pools "
                "all conditions globally, which can change model rankings."
            ),
        }
        self._validate(proto)
        after_column = v3_matrix_column(proto, self.metrics["pearson"], "")
        self.assertEqual(before_column, after_column)

    def test_discrepancy_rejected_on_no_verifiable_code(self) -> None:
        proto = _sample_protocol(outcome="no_verifiable_code")
        proto["code_review"]["discrepancy"] = {
            "kinds": ["formula_bug"],
            "ranking_impact": "changes_rankings",
            "evidence": ["paper_ev", "code_ev"],
            "summary": "Claimed discrepancy without code inspection.",
        }
        with self.assertRaisesRegex(ValueError, "only allowed when code_review.outcome"):
            self._validate(proto)

    def test_discrepancy_rejects_non_mapping_and_missing_or_extra_keys(self) -> None:
        proto = _sample_protocol()
        proto["code_review"]["discrepancy"] = "invalid"
        with self.assertRaisesRegex(ValueError, "must be a mapping"):
            self._validate(proto)

        proto = _sample_protocol()
        proto["code_review"]["discrepancy"] = {
            "kinds": ["formula_bug"],
            "ranking_impact": "changes_rankings",
            "evidence": ["code_ev"],
        }
        with self.assertRaisesRegex(ValueError, "missing"):
            self._validate(proto)

        proto = _sample_protocol()
        proto["code_review"]["discrepancy"] = {
            "kinds": ["formula_bug"],
            "ranking_impact": "changes_rankings",
            "evidence": ["code_ev"],
            "summary": "Valid summary.",
            "unexpected": True,
        }
        with self.assertRaisesRegex(ValueError, "unknown keys"):
            self._validate(proto)

    def test_discrepancy_rejects_empty_invalid_or_duplicate_kinds(self) -> None:
        for bad_kinds, pattern in [
            ([], "non-empty list"),
            (["not_a_real_kind"], "invalid value"),
            (["formula_bug", "formula_bug"], "duplicate"),
        ]:
            with self.subTest(bad_kinds=bad_kinds):
                proto = _sample_protocol()
                proto["code_review"]["discrepancy"] = {
                    "kinds": bad_kinds,
                    "ranking_impact": "changes_rankings",
                    "evidence": ["paper_ev", "code_ev"],
                    "summary": "Summary.",
                }
                with self.assertRaisesRegex(ValueError, pattern):
                    self._validate(proto)

    def test_discrepancy_rejects_invalid_ranking_impact(self) -> None:
        proto = _sample_protocol()
        proto["code_review"]["discrepancy"] = {
            "kinds": ["formula_bug"],
            "ranking_impact": "severe",
            "evidence": ["paper_ev", "code_ev"],
            "summary": "Summary.",
        }
        with self.assertRaisesRegex(ValueError, "ranking_impact invalid"):
            self._validate(proto)

    def test_discrepancy_rejects_invalid_or_non_code_evidence(self) -> None:
        for bad_evidence, pattern in [
            ([], "non-empty list"),
            (["missing_id"], "unknown evidence"),
            (["code_ev", "code_ev"], "duplicate IDs"),
            (["paper_ev", "supp_ev"], "at least one code evidence"),
        ]:
            with self.subTest(bad_evidence=bad_evidence):
                proto = _sample_protocol()
                proto["code_review"]["discrepancy"] = {
                    "kinds": ["formula_bug"],
                    "ranking_impact": "rank_preserving",
                    "evidence": bad_evidence,
                    "summary": "Summary.",
                }
                with self.assertRaisesRegex(ValueError, pattern):
                    self._validate(proto)

    def test_discrepancy_rejects_blank_summary(self) -> None:
        proto = _sample_protocol()
        proto["code_review"]["discrepancy"] = {
            "kinds": ["formula_bug"],
            "ranking_impact": "unknown",
            "evidence": ["paper_ev", "code_ev"],
            "summary": "   ",
        }
        with self.assertRaisesRegex(ValueError, "summary must be a non-empty string"):
            self._validate(proto)


class PaperCodeDiscrepancyCorpusTests(unittest.TestCase):
    def test_protocols_and_evidence_csv_round_trip(self) -> None:
        with (DATA / "protocols.csv").open(newline="", encoding="utf-8") as handle:
            protocols = list(csv.DictReader(handle))
        with (DATA / "evidence.csv").open(newline="", encoding="utf-8") as handle:
            evidence_by_id = {row["evidence_id"]: row for row in csv.DictReader(handle)}

        discrepant = [r for r in protocols if r["code_review_has_discrepancy"] == "true"]
        self.assertGreater(len(discrepant), 0)

        for row in protocols:
            has_disc = row["code_review_has_discrepancy"]
            self.assertIn(has_disc, {"true", "false"})
            if has_disc == "false":
                self.assertEqual(row["code_review_discrepancy_kinds"], "")
                self.assertEqual(row["code_review_discrepancy_ranking_impact"], "")
                self.assertEqual(row["code_review_discrepancy_evidence_ids"], "")
                self.assertEqual(row["code_review_discrepancy_summary"], "")
                continue

            self.assertEqual(row["code_review_outcome"], "code_evidence_linked")
            kinds = [k for k in row["code_review_discrepancy_kinds"].split(";") if k]
            self.assertGreater(len(kinds), 0)
            self.assertTrue(set(kinds) <= V3_DISCREPANCY_KINDS)
            self.assertEqual(kinds, sorted(set(kinds)))
            self.assertIn(
                row["code_review_discrepancy_ranking_impact"],
                V3_DISCREPANCY_RANKING_IMPACTS,
            )
            summary = row["code_review_discrepancy_summary"]
            self.assertTrue(summary.strip())
            self.assertIsNone(re.search(r"\bpilot\b", summary, re.IGNORECASE))

            ev_ids = [e for e in row["code_review_discrepancy_evidence_ids"].split(";") if e]
            self.assertGreater(len(ev_ids), 0)
            self.assertTrue(
                any(evidence_by_id[eid]["source_type"] == "code" for eid in ev_ids),
                f"{row['protocol_id']} lacks code evidence in discrepancy",
            )
            proto_all_ev = set(row["evidence_ids"].split(";"))
            for eid in ev_ids:
                self.assertIn(eid, proto_all_ev)
                self.assertIn(row["protocol_id"], evidence_by_id[eid]["protocol_ids"].split(";"))

    def test_audit_outputs_have_no_private_paths_or_pilot_wording(self) -> None:
        audit_md = (DATABASE / "PAPER_CODE_DISCREPANCY_AUDIT.md").read_text(encoding="utf-8")
        audit_csv_path = DATABASE / "audit_outputs" / "paper_code_discrepancies.csv"
        with audit_csv_path.open(newline="", encoding="utf-8") as handle:
            audit_rows = list(csv.DictReader(handle))

        self.assertGreater(len(audit_rows), 0)
        self.assertEqual(scan_private(audit_md), [])
        self.assertEqual(scan_private(audit_rows), [])
        self.assertIsNone(re.search(r"\bpilot\b", audit_md, re.IGNORECASE))

    def test_yaml_records_discrepancy_count_matches_protocols_csv(self) -> None:
        yaml_count = 0
        for path in sorted((DATABASE / "records").glob("*.yaml")):
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            for proto in doc["protocols"]:
                if proto["code_review"].get("discrepancy"):
                    yaml_count += 1
        with (DATA / "protocols.csv").open(newline="", encoding="utf-8") as handle:
            csv_count = sum(
                1 for row in csv.DictReader(handle) if row["code_review_has_discrepancy"] == "true"
            )
        self.assertEqual(yaml_count, csv_count)


if __name__ == "__main__":
    unittest.main()
