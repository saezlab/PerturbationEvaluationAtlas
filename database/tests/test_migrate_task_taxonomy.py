"""Focused tests for source-backed task-taxonomy review resolutions."""

from __future__ import annotations

import unittest

from database.migrate_task_taxonomy import migrate_record
from database.resolve_task_taxonomy_reviews import resolution_keys


def legacy_record() -> dict:
    return {
        "contexts": [
            {
                "id": "reported_response_panel",
                "datasets": ["example_screen"],
                "perturbation_modality": "single_gene",
                "generalization_target": "unseen_perturbation",
                "evidence": ["split_evidence"],
                "details": "Exact per-dataset split details not stated in the cited metric anchor remain uncertain.",
            }
        ],
        "evidence": [{"id": "split_evidence"}],
        "protocols": [
            {
                "id": "pearson",
                "contexts": ["reported_response_panel"],
                "evidence": ["split_evidence"],
            }
        ],
        "reporting_pipelines": [],
    }


class TaskTaxonomyResolutionTests(unittest.TestCase):
    def migrate(self, plan: dict):
        return migrate_record(
            "example",
            legacy_record(),
            dataset_modalities={"example_screen": ["single_gene"]},
            pilot={},
            plan=plan,
            externally_referenced_evidence=set(),
        )

    def test_explicit_admission_supersedes_legacy_uncertainty_text(self):
        migrated, ledger = self.migrate(
            {
                "admit_contexts": {
                    "example/reported_response_panel": {
                        "rationale": "The primary source establishes a condition-disjoint split."
                    }
                }
            }
        )

        self.assertEqual(len(migrated["contexts"]), 1)
        self.assertEqual(migrated["protocols"][0]["contexts"], ["reported_response_panel"])
        self.assertEqual(ledger[0]["action"], "retain")
        self.assertEqual(
            ledger[0]["rationale"],
            "The primary source establishes a condition-disjoint split.",
        )

    def test_explicit_replacement_supersedes_legacy_uncertainty_text(self):
        migrated, ledger = self.migrate(
            {
                "replace_contexts": {
                    "example/reported_response_panel": {
                        "rationale": "The primary source reports two separately scored strata.",
                        "contexts": [
                            {"id": "stratum_a"},
                            {"id": "stratum_b"},
                        ],
                    }
                }
            }
        )

        self.assertEqual(
            [context["id"] for context in migrated["contexts"]],
            ["stratum_a", "stratum_b"],
        )
        self.assertEqual(migrated["protocols"][0]["contexts"], ["stratum_a", "stratum_b"])
        self.assertEqual(ledger[0]["action"], "split")

    def test_conflicting_admission_and_exclusion_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "both excluded and explicitly admitted"):
            self.migrate(
                {
                    "admit_contexts": {
                        "example/reported_response_panel": {
                            "rationale": "Admit according to the primary source."
                        }
                    },
                    "exclude_contexts": {
                        "example/reported_response_panel": {
                            "disposition": "exclude",
                            "reason": "Exclude according to another rule.",
                        }
                    },
                }
            )

    def test_source_correct_protocol_exclusion_removes_orphaned_protocol(self):
        migrated, _ = self.migrate(
            {
                "admit_contexts": {
                    "example/reported_response_panel": {
                        "rationale": "The primary source establishes a condition-disjoint split."
                    }
                },
                "exclude_protocols": {
                    "example/pearson": {
                        "reason": "The reported metric evaluates a different response object."
                    }
                },
            }
        )

        self.assertEqual(migrated["protocols"], [])

    def test_resolver_detects_all_explicit_review_dispositions(self):
        plan = {
            "admit_contexts": {"paper/admit": {}},
            "exclude_contexts": {"paper/exclude": {}},
            "replace_contexts": {"paper/replace": {}},
        }

        self.assertEqual(
            resolution_keys(plan),
            {"paper/admit", "paper/exclude", "paper/replace"},
        )

    def test_protocol_override_preserves_unaffected_nested_fields(self):
        source = legacy_record()
        source["protocols"][0]["comparison_features"] = {
            "feature_set": "all",
            "target_gene_policy": {
                "policy": "unspecified",
                "confidence": "uncertain",
                "evidence": ["ev1"],
                "details": "Unspecified.",
                "unresolved_reason": "Not documented.",
            },
        }
        migrated, _ = migrate_record(
            "example",
            source,
            dataset_modalities={"example_screen": ["single_gene"]},
            pilot={},
            plan={
                "admit_contexts": {
                    "example/reported_response_panel": {
                        "rationale": "The primary source establishes a condition-disjoint split."
                    }
                },
                "protocol_overrides": {
                    "example/pearson": {
                        "comparison_features": {"feature_set": "deg"}
                    }
                },
            },
            externally_referenced_evidence=set(),
        )

        self.assertEqual(
            migrated["protocols"][0]["comparison_features"],
            {
                "feature_set": "deg",
                "target_gene_policy": {
                    "policy": "unspecified",
                    "confidence": "uncertain",
                    "evidence": ["ev1"],
                    "details": "Unspecified.",
                    "unresolved_reason": "Not documented.",
                },
            },
        )


if __name__ == "__main__":
    unittest.main()
