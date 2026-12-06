"""Focused tests for the v3 DE evidence-basis ontology migration."""

from pathlib import Path
import unittest

import yaml

from database.build import (
    V3_DE_EVIDENCE_BASES,
    V3_DE_JOINT_MULTICLASS_METRICS,
    V3_DE_METHODS,
    V3_DE_MULTIPLE_TESTING,
    V3_DE_OBJECTS,
    V3_DE_OBJECT_MATRIX_SLUGS,
    V3_DE_POLARITY_REQUIRED_METRICS,
    V3_DE_STATISTICAL_TEST_METHODS,
    V3_DE_TARGET_CLASSES,
    v3_load_registries,
    v3_matrix_column,
    v3_validate_de,
    v3_validate_feature_de_ranking_consistency,
    v3_validate_protocol,
)
from database.migrate_v3 import de_definition


ROOT = Path(__file__).resolve().parents[1]


class EvidenceBasisOntologyTests(unittest.TestCase):
    def test_compatible_coarse_and_detailed_ranking_bases(self) -> None:
        compatible_pairs = (
            ("significance", "test_statistic"),
            ("significance", "adjusted_p_value"),
            ("significance", "signed_score"),
            ("effect", "effect_size"),
            ("other", "unknown"),
        )
        for feature_basis, de_basis in compatible_pairs:
            with self.subTest(feature_basis=feature_basis, de_basis=de_basis):
                v3_validate_feature_de_ranking_consistency(
                    {
                        "feature_ranking_basis": feature_basis,
                        "de_definition": {"ranking_basis": de_basis},
                    },
                    path=Path("example.yaml"),
                    owner="example",
                )

    def test_conflicting_duplicated_ranking_bases_are_rejected(self) -> None:
        with self.assertRaisesRegex(
            ValueError, "conflicting duplicated ranking bases"
        ):
            v3_validate_feature_de_ranking_consistency(
                {
                    "feature_ranking_basis": "significance",
                    "de_definition": {"ranking_basis": "effect_size"},
                },
                path=Path("example.yaml"),
                owner="example",
            )

    def test_mixed_and_unknown_are_controlled_evidence_bases(self) -> None:
        self.assertLessEqual({"mixed", "unknown"}, V3_DE_EVIDENCE_BASES)
        for basis in ("mixed", "unknown"):
            v3_validate_de(
                {
                    "method": "unknown",
                    "reference_population": "control",
                    "multiple_testing": "unknown",
                    "evidence_basis": basis,
                    "evaluated_object": "binary_calls",
                    "thresholds": [],
                    "applies_to": "both",
                },
                path=Path("example.yaml"),
                owner="example",
            )

    def test_legacy_mixed_evidence_remains_mixed_in_v3_migration(self) -> None:
        migrated = de_definition(
            {
                "population": "DE",
                "de_evidence": "mixed",
                "de_object": "set",
                "feature_k": None,
                "feature_ranking": None,
                "details": None,
            },
            "control",
        )
        self.assertIsNotNone(migrated)
        self.assertEqual(migrated["evidence_basis"], "mixed")

    def test_no_evidence_basis_other_remains(self) -> None:
        found = set()
        for path in sorted((ROOT / "records").glob("*.yaml")):
            data = yaml.safe_load(path.read_text()) or {}
            for protocol in data.get("protocols", []):
                top = protocol.get("de_definition")
                if isinstance(top, dict) and top.get("evidence_basis") == "other":
                    found.add((path.name, protocol["id"], "protocol"))
                nested = (protocol.get("comparison_features") or {}).get("de_definition")
                if isinstance(nested, dict) and nested.get("evidence_basis") == "other":
                    found.add((path.name, protocol["id"], "comparison_features"))
        self.assertEqual(found, set())

    def test_top_level_de_definition_matches_de_protocol_identity(self) -> None:
        metrics = v3_load_registries()
        de_def = {
            "method": "unknown",
            "reference_population": "control",
            "multiple_testing": "unknown",
            "evidence_basis": "effect_size",
            "evaluated_object": "continuous_evidence",
            "thresholds": [],
            "applies_to": "observed",
            "ranking_basis": "effect_size",
            "top_k": 20,
            "top_k_rule": "fixed",
        }
        base_rep = {
            "input_state": {
                "population": "pseudobulk",
                "space": "gene_expression",
                "expression_scale": "unknown",
            },
            "steps": [],
            "output": {"population": "pseudobulk", "space": "gene_expression"},
            "pipeline_completeness": "partial",
            "evidence": ["ev1"],
        }
        non_de_protocol = {
            "id": "pearson_top20_de",
            "contexts": ["ctx1"],
            "observed_representation": base_rep,
            "predicted_representation": base_rep,
            "comparison_features": {
                "feature_set": "deg",
                "feature_ranking_basis": "effect",
                "k": 20,
                "de_definition": de_def,
                "target_gene_policy": {
                    "policy": "unspecified",
                    "confidence": "uncertain",
                    "evidence": ["ev1"],
                    "details": "Unspecified.",
                    "unresolved_reason": "Not documented.",
                },
            },
            "feature_weighting": {"scheme": "unweighted"},
            "metric_family": "centroid",
            "metric_reported": "Pearson top 20 DEG",
            "metric_canonical": "pearson",
            "comparison_axis": "across_features_per_condition",
            "reference_population": "control",
            "reference_construction": {
                "matching_policy": "matched",
                "matching_factors": ["cell_line"],
                "pairing": "shared_observed",
                "confidence": "explicit",
                "evidence": ["ev1"],
                "details": "Matched control cells.",
            },
            "code_review": {"outcome": "no_verifiable_code", "details": "No public code."},
            "evidence": ["ev1"],
            "confidence": "explicit",
        }
        v3_validate_protocol(
            non_de_protocol,
            path=Path("example.yaml"),
            context_ids={"ctx1"},
            evidence_ids={"ev1"},
            metrics=metrics,
        )
        with self.assertRaisesRegex(ValueError, "cannot set top-level de_definition"):
            v3_validate_protocol(
                {**non_de_protocol, "de_definition": de_def},
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )
        de_rep = {
            **base_rep,
            "output": {"population": "differential_expression", "space": "gene_expression"},
        }
        de_protocol = {
            **non_de_protocol,
            "observed_representation": de_rep,
            "predicted_representation": de_rep,
            "metric_family": "differential_expression",
        }
        with self.assertRaisesRegex(ValueError, "requires top-level de_definition"):
            v3_validate_protocol(
                de_protocol,
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )

    def test_target_gene_policy_rejects_legacy_flat_keys_and_resolved_unresolved_reason(self) -> None:
        metrics = v3_load_registries()
        base_rep = {
            "input_state": {
                "population": "pseudobulk",
                "space": "gene_expression",
                "expression_scale": "log_expression",
            },
            "steps": [],
            "output": {"population": "pseudobulk", "space": "gene_expression"},
            "pipeline_completeness": "partial",
            "evidence": ["ev1"],
        }
        base_protocol = {
            "id": "pearson_all",
            "contexts": ["ctx1"],
            "observed_representation": base_rep,
            "predicted_representation": base_rep,
            "comparison_features": {
                "feature_set": "all",
                "target_gene_policy": {
                    "policy": "ordinary",
                    "confidence": "explicit",
                    "evidence": ["ev1"],
                    "details": "All assayed genes scored without target filtering.",
                },
            },
            "feature_weighting": {"scheme": "unweighted"},
            "metric_family": "centroid",
            "metric_reported": "Pearson",
            "metric_canonical": "pearson",
            "comparison_axis": "across_features_per_condition",
            "reference_population": "control",
            "reference_construction": {
                "matching_policy": "matched",
                "matching_factors": ["cell_line"],
                "pairing": "shared_observed",
                "confidence": "explicit",
                "evidence": ["ev1"],
                "details": "Matched control cells.",
            },
            "code_review": {"outcome": "no_verifiable_code", "details": "No public code."},
            "evidence": ["ev1"],
            "confidence": "explicit",
        }
        v3_validate_protocol(
            base_protocol,
            path=Path("example.yaml"),
            context_ids={"ctx1"},
            evidence_ids={"ev1"},
            metrics=metrics,
        )

        legacy_protocol = {
            **base_protocol,
            "comparison_features": {
                "feature_set": "all",
                "target_gene_policy": "ordinary",
                "target_policy_details": "All genes.",
                "target_policy_evidence": ["ev1"],
                "target_policy_confidence": "explicit",
            },
        }
        with self.assertRaisesRegex(ValueError, "legacy flat target policy keys"):
            v3_validate_protocol(
                legacy_protocol,
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )

        for bad_unresolved in (None, "", "Should not be present"):
            resolved_with_reason = {
                **base_protocol,
                "comparison_features": {
                    "feature_set": "all",
                    "target_gene_policy": {
                        "policy": "ordinary",
                        "confidence": "explicit",
                        "evidence": ["ev1"],
                        "details": "All genes.",
                        "unresolved_reason": bad_unresolved,
                    },
                },
            }
            with self.assertRaisesRegex(ValueError, "resolved target policy cannot have an unresolved reason"):
                v3_validate_protocol(
                    resolved_with_reason,
                    path=Path("example.yaml"),
                    context_ids={"ctx1"},
                    evidence_ids={"ev1"},
                    metrics=metrics,
                )

    def test_target_gene_policy_exclusion_stage_and_backfill_validation(self) -> None:
        metrics = v3_load_registries()
        base_rep = {
            "input_state": {
                "population": "pseudobulk",
                "space": "gene_expression",
                "expression_scale": "log_expression",
            },
            "steps": [],
            "output": {"population": "pseudobulk", "space": "gene_expression"},
            "pipeline_completeness": "partial",
            "evidence": ["ev1"],
        }

        def make_protocol(features: dict) -> dict:
            return {
                "id": "pearson_test",
                "contexts": ["ctx1"],
                "observed_representation": base_rep,
                "predicted_representation": base_rep,
                "comparison_features": features,
                "feature_weighting": {"scheme": "unweighted"},
                "metric_family": "centroid",
                "metric_reported": "Pearson",
                "metric_canonical": "pearson",
                "comparison_axis": "across_features_per_condition",
                "reference_population": "control",
                "reference_construction": {
                    "matching_policy": "matched",
                    "matching_factors": ["cell_line"],
                    "pairing": "shared_observed",
                    "confidence": "explicit",
                    "evidence": ["ev1"],
                    "details": "Matched control cells.",
                },
                "code_review": {"outcome": "no_verifiable_code", "details": "No public code."},
                "evidence": ["ev1"],
                "confidence": "explicit",
            }

        # Valid exclusion records
        for policy in ("exclude_own_target", "exclude_all_panel_targets"):
            v3_validate_protocol(
                make_protocol({
                    "feature_set": "hvg",
                    "k": 2000,
                    "target_gene_policy": {
                        "policy": policy,
                        "exclusion_stage": "after_feature_selection",
                        "backfill": "no",
                        "confidence": "code_backed",
                        "evidence": ["ev1"],
                        "details": "Targets removed after selecting 2,000 HVGs.",
                    },
                }),
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )

        # Valid feature_set=all without k uses not_applicable
        v3_validate_protocol(
            make_protocol({
                "feature_set": "all",
                "target_gene_policy": {
                    "policy": "exclude_own_target",
                    "exclusion_stage": "not_applicable",
                    "backfill": "not_applicable",
                    "confidence": "code_backed",
                    "evidence": ["ev1"],
                    "details": "All genes scored except the query target.",
                },
            }),
            path=Path("example.yaml"),
            context_ids={"ctx1"},
            evidence_ids={"ev1"},
            metrics=metrics,
        )

        # Missing exclusion_stage or backfill on exclusion policy
        with self.assertRaisesRegex(ValueError, "requires exclusion_stage"):
            v3_validate_protocol(
                make_protocol({
                    "feature_set": "hvg",
                    "k": 2000,
                    "target_gene_policy": {
                        "policy": "exclude_own_target",
                        "backfill": "no",
                        "confidence": "code_backed",
                        "evidence": ["ev1"],
                        "details": "Missing stage.",
                    },
                }),
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )
        with self.assertRaisesRegex(ValueError, "requires backfill"):
            v3_validate_protocol(
                make_protocol({
                    "feature_set": "hvg",
                    "k": 2000,
                    "target_gene_policy": {
                        "policy": "exclude_all_panel_targets",
                        "exclusion_stage": "before_feature_selection",
                        "confidence": "code_backed",
                        "evidence": ["ev1"],
                        "details": "Missing backfill.",
                    },
                }),
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )

        # Forbidden on non-exclusion policies
        for non_excl in ("ordinary", "force_include_target", "not_applicable", "unspecified"):
            tp = {
                "policy": non_excl,
                "exclusion_stage": "not_applicable",
                "backfill": "not_applicable",
                "confidence": "explicit",
                "evidence": [] if non_excl == "not_applicable" else ["ev1"],
                "details": "Test non-exclusion.",
            }
            if non_excl == "unspecified":
                tp["unresolved_reason"] = "Not documented."
            with self.assertRaisesRegex(ValueError, "cannot set exclusion_stage or backfill"):
                v3_validate_protocol(
                    make_protocol({"feature_set": "all", "target_gene_policy": tp}),
                    path=Path("example.yaml"),
                    context_ids={"ctx1"},
                    evidence_ids={"ev1"},
                    metrics=metrics,
                )

        # Invalid enum values (including raw booleans for backfill)
        with self.assertRaisesRegex(ValueError, "invalid target_gene_policy exclusion_stage"):
            v3_validate_protocol(
                make_protocol({
                    "feature_set": "hvg",
                    "k": 2000,
                    "target_gene_policy": {
                        "policy": "exclude_own_target",
                        "exclusion_stage": "during_selection",
                        "backfill": "no",
                        "confidence": "code_backed",
                        "evidence": ["ev1"],
                        "details": "Invalid stage.",
                    },
                }),
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )
        for bad_backfill in (True, False, "maybe"):
            with self.subTest(bad_backfill=bad_backfill):
                with self.assertRaisesRegex(ValueError, "invalid target_gene_policy backfill"):
                    v3_validate_protocol(
                        make_protocol({
                            "feature_set": "hvg",
                            "k": 2000,
                            "target_gene_policy": {
                                "policy": "exclude_own_target",
                                "exclusion_stage": "after_feature_selection",
                                "backfill": bad_backfill,
                                "confidence": "code_backed",
                                "evidence": ["ev1"],
                                "details": "Invalid backfill.",
                            },
                        }),
                        path=Path("example.yaml"),
                        context_ids={"ctx1"},
                        evidence_ids={"ev1"},
                        metrics=metrics,
                    )

        # Consistency check: feature_set=all without k rejects selection stages and yes/no backfill
        with self.assertRaisesRegex(ValueError, "feature_set=all without k cannot have exclusion_stage"):
            v3_validate_protocol(
                make_protocol({
                    "feature_set": "all",
                    "target_gene_policy": {
                        "policy": "exclude_own_target",
                        "exclusion_stage": "after_feature_selection",
                        "backfill": "not_applicable",
                        "confidence": "code_backed",
                        "evidence": ["ev1"],
                        "details": "Inconsistent stage for all.",
                    },
                }),
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )
        with self.assertRaisesRegex(ValueError, "feature_set=all without k cannot have backfill"):
            v3_validate_protocol(
                make_protocol({
                    "feature_set": "all",
                    "target_gene_policy": {
                        "policy": "exclude_own_target",
                        "exclusion_stage": "not_applicable",
                        "backfill": "no",
                        "confidence": "code_backed",
                        "evidence": ["ev1"],
                        "details": "Inconsistent backfill for all.",
                    },
                }),
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )

    def test_target_gene_policy_exclusion_stage_and_backfill_export_roundtrip(self) -> None:
        import csv
        import json

        # CSV and public JSON export round-trip check
        root = Path(__file__).resolve().parents[2]
        with (root / "data" / "protocols.csv").open(newline="", encoding="utf-8") as handle:
            csv_rows = {row["protocol_id"]: row for row in csv.DictReader(handle)}
        public_rows = {
            row["protocol_id"]: row
            for row in json.loads((root / "public" / "data" / "protocols.json").read_text(encoding="utf-8"))
        }
        expected_roundtrip = {
            "csendesBenchmarkingFoundationCell2025__pearson_control_top20_ttest_de_without_target": (
                "before_feature_selection", "yes"
            ),
            "scouter__normalized_mse_top20_de": ("after_feature_selection", "no"),
            "perturbQA__direction_macro_auroc": ("unknown", "unknown"),
            "VirtualCellChallenge__pds_cosine": ("not_applicable", "not_applicable"),
            "csendesBenchmarkingFoundationCell2025__pearson_control_top20_ttest_de": ("", ""),
        }
        for pid, (exp_stage, exp_backfill) in expected_roundtrip.items():
            self.assertEqual(csv_rows[pid]["target_policy_exclusion_stage"], exp_stage, pid)
            self.assertEqual(csv_rows[pid]["target_policy_backfill"], exp_backfill, pid)
            self.assertEqual(public_rows[pid]["target_policy_exclusion_stage"], exp_stage, pid)
            self.assertEqual(public_rows[pid]["target_policy_backfill"], exp_backfill, pid)

    def test_de_method_and_multiple_testing_ontology_rules(self) -> None:
        self.assertIn("effect_size_only", V3_DE_METHODS)
        self.assertIn("wilcoxon_mann_whitney", V3_DE_METHODS)
        self.assertIn("t_test_overestim_var", V3_DE_METHODS)
        self.assertNotIn("wilcoxon_rank_sum", V3_DE_METHODS)
        self.assertNotIn("mann_whitney_u", V3_DE_METHODS)
        self.assertIn("not_applicable", V3_DE_MULTIPLE_TESTING)

        valid_effect_only = {
            "method": "effect_size_only",
            "reference_population": "control",
            "multiple_testing": "not_applicable",
            "evidence_basis": "effect_size",
            "evaluated_object": "top_k_set",
            "thresholds": [{"quantity": "absolute_effect_size", "operator": "gte", "value": 0.25}],
            "ranking_basis": "effect_size",
            "applies_to": "both",
        }
        v3_validate_de(valid_effect_only, path=Path("example.yaml"), owner="example")

        for bad_mt in ("none", "benjamini_hochberg", "unknown"):
            with self.assertRaisesRegex(ValueError, "effect_size_only requires multiple_testing='not_applicable'"):
                v3_validate_de(
                    {**valid_effect_only, "multiple_testing": bad_mt},
                    path=Path("example.yaml"),
                    owner="example",
                )

        for bad_basis in ("adjusted_p_value", "p_value", "test_statistic", "signed_score", "mixed"):
            with self.assertRaisesRegex(ValueError, "effect_size_only requires evidence_basis='effect_size'"):
                v3_validate_de(
                    {**valid_effect_only, "evidence_basis": bad_basis},
                    path=Path("example.yaml"),
                    owner="example",
                )

        for bad_rank in ("significance", "test_statistic", "p_value", "adjusted_p_value"):
            with self.assertRaisesRegex(ValueError, "effect_size_only cannot use statistical ranking_basis"):
                v3_validate_de(
                    {**valid_effect_only, "ranking_basis": bad_rank},
                    path=Path("example.yaml"),
                    owner="example",
                )

        for bad_qty in ("p_value", "adjusted_p_value", "test_statistic"):
            with self.assertRaisesRegex(ValueError, "cannot use statistical quantity"):
                v3_validate_de(
                    {**valid_effect_only, "thresholds": [{"quantity": bad_qty, "operator": "lt", "value": 0.05}]},
                    path=Path("example.yaml"),
                    owner="example",
                )

        for stat_method in sorted(V3_DE_STATISTICAL_TEST_METHODS):
            v3_validate_de(
                {
                    "method": stat_method,
                    "reference_population": "control",
                    "multiple_testing": "none",
                    "evidence_basis": "test_statistic",
                    "evaluated_object": "top_k_set",
                    "thresholds": [],
                    "applies_to": "observed",
                },
                path=Path("example.yaml"),
                owner="example",
            )
            with self.assertRaisesRegex(ValueError, "cannot use multiple_testing='not_applicable'"):
                v3_validate_de(
                    {
                        "method": stat_method,
                        "reference_population": "control",
                        "multiple_testing": "not_applicable",
                        "evidence_basis": "test_statistic",
                        "evaluated_object": "top_k_set",
                        "thresholds": [],
                        "applies_to": "observed",
                    },
                    path=Path("example.yaml"),
                    owner="example",
                )

        for legacy_method in ("wilcoxon_rank_sum", "mann_whitney_u"):
            with self.assertRaisesRegex(ValueError, "invalid method"):
                v3_validate_de(
                    {
                        "method": legacy_method,
                        "reference_population": "control",
                        "multiple_testing": "benjamini_hochberg",
                        "evidence_basis": "adjusted_p_value",
                        "evaluated_object": "binary_calls",
                        "thresholds": [],
                        "applies_to": "both",
                    },
                    path=Path("example.yaml"),
                    owner="example",
                )

    def test_no_legacy_wilcoxon_or_mwu_methods_remain(self) -> None:
        found = set()
        for path in sorted((ROOT / "records").glob("*.yaml")):
            data = yaml.safe_load(path.read_text()) or {}
            for protocol in data.get("protocols", []):
                top = protocol.get("de_definition")
                if isinstance(top, dict) and top.get("method") in {"wilcoxon_rank_sum", "mann_whitney_u"}:
                    found.add((path.name, protocol["id"], "protocol", top.get("method")))
                nested = (protocol.get("comparison_features") or {}).get("de_definition")
                if isinstance(nested, dict) and nested.get("method") in {"wilcoxon_rank_sum", "mann_whitney_u"}:
                    found.add((path.name, protocol["id"], "comparison_features", nested.get("method")))
        self.assertEqual(found, set())

    def test_de_target_class_validation_rules(self) -> None:
        metrics = v3_load_registries()
        self.assertEqual(V3_DE_TARGET_CLASSES, {"up", "down", "unchanged"})
        self.assertEqual(V3_DE_POLARITY_REQUIRED_METRICS, {"f1", "precision", "recall"})
        self.assertLessEqual(
            {"macro_f1", "accuracy", "balanced_accuracy", "direction_accuracy"},
            V3_DE_JOINT_MULTICLASS_METRICS,
        )

        de_rep = {
            "input_state": {
                "population": "differential_expression",
                "space": "gene_expression",
                "expression_scale": "not_applicable",
            },
            "steps": [],
            "output": {"population": "differential_expression", "space": "gene_expression"},
            "pipeline_completeness": "complete",
            "evidence": ["ev1"],
        }

        def make_de_protocol(metric_canonical: str, de_def_overrides: dict) -> dict:
            de_def = {
                "method": "wilcoxon_mann_whitney",
                "reference_population": "control",
                "multiple_testing": "benjamini_hochberg",
                "evidence_basis": "class_label",
                "evaluated_object": "signed_classes",
                "thresholds": [{"quantity": "adjusted_p_value", "operator": "lt", "value": 0.05}],
                "applies_to": "both",
                **de_def_overrides,
            }
            return {
                "id": "de_proto",
                "contexts": ["ctx1"],
                "observed_representation": de_rep,
                "predicted_representation": de_rep,
                "comparison_features": {
                    "feature_set": "all",
                    "target_gene_policy": {
                        "policy": "ordinary",
                        "confidence": "explicit",
                        "evidence": ["ev1"],
                        "details": "All genes scored.",
                    },
                },
                "feature_weighting": {"scheme": "unweighted"},
                "metric_family": "differential_expression",
                "metric_reported": metric_canonical,
                "metric_canonical": metric_canonical,
                "comparison_axis": "across_features_per_condition",
                "reference_population": "control",
                "reference_construction": {
                    "matching_policy": "matched",
                    "matching_factors": ["cell_line"],
                    "pairing": "shared_observed",
                    "confidence": "explicit",
                    "evidence": ["ev1"],
                    "details": "Matched control cells.",
                },
                "de_definition": de_def,
                "code_review": {"outcome": "no_verifiable_code", "details": "No public code."},
                "evidence": ["ev1"],
                "confidence": "explicit",
            }

        # Forbidden on feature-selection comparison_features.de_definition
        with self.assertRaisesRegex(ValueError, "cannot set target_class"):
            v3_validate_de(
                {
                    "method": "wilcoxon_mann_whitney",
                    "reference_population": "control",
                    "multiple_testing": "benjamini_hochberg",
                    "evidence_basis": "class_label",
                    "evaluated_object": "signed_classes",
                    "target_class": "up",
                    "thresholds": [],
                    "applies_to": "observed",
                },
                path=Path("example.yaml"),
                owner="feature DE definition",
                allow_target_class=False,
            )

        pbulk_rep = {
            **de_rep,
            "input_state": {
                "population": "pseudobulk",
                "space": "gene_expression",
                "expression_scale": "log_expression",
            },
            "output": {"population": "pseudobulk", "space": "gene_expression"},
        }
        proto_with_feature_target_class = {
            **make_de_protocol("pearson", {}),
            "observed_representation": pbulk_rep,
            "predicted_representation": pbulk_rep,
            "metric_family": "centroid",
            "comparison_features": {
                "feature_set": "deg",
                "k": 20,
                "de_definition": {
                    "method": "wilcoxon_mann_whitney",
                    "reference_population": "control",
                    "multiple_testing": "benjamini_hochberg",
                    "evidence_basis": "class_label",
                    "evaluated_object": "signed_classes",
                    "target_class": "up",
                    "thresholds": [],
                    "applies_to": "observed",
                },
                "target_gene_policy": {
                    "policy": "ordinary",
                    "confidence": "explicit",
                    "evidence": ["ev1"],
                    "details": "All selected DEGs scored.",
                },
            },
        }
        del proto_with_feature_target_class["de_definition"]
        with self.assertRaisesRegex(ValueError, "cannot set target_class"):
            v3_validate_protocol(
                proto_with_feature_target_class,
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )

        # Forbidden when evaluated_object != "signed_classes"
        for non_signed in sorted(V3_DE_OBJECTS - {"signed_classes"}):
            with self.subTest(evaluated_object=non_signed):
                with self.assertRaisesRegex(
                    ValueError, "requires evaluated_object='signed_classes'"
                ):
                    v3_validate_protocol(
                        make_de_protocol(
                            "auroc",
                            {"evaluated_object": non_signed, "target_class": "up"},
                        ),
                        path=Path("example.yaml"),
                        context_ids={"ctx1"},
                        evidence_ids={"ev1"},
                        metrics=metrics,
                    )

        # Invalid target_class values rejected
        for bad_tc in ("both", "", None, True, 1):
            with self.subTest(bad_tc=bad_tc):
                with self.assertRaisesRegex(ValueError, "invalid target_class"):
                    v3_validate_protocol(
                        make_de_protocol("f1", {"target_class": bad_tc}),
                        path=Path("example.yaml"),
                        context_ids={"ctx1"},
                        evidence_ids={"ev1"},
                        metrics=metrics,
                    )

        # Polarity-required metrics (f1, precision, recall) on signed_classes
        for polarity_metric in sorted(V3_DE_POLARITY_REQUIRED_METRICS):
            for tc in sorted(V3_DE_TARGET_CLASSES):
                v3_validate_protocol(
                    make_de_protocol(polarity_metric, {"target_class": tc}),
                    path=Path("example.yaml"),
                    context_ids={"ctx1"},
                    evidence_ids={"ev1"},
                    metrics=metrics,
                )
            with self.assertRaisesRegex(ValueError, "requires de_definition.target_class"):
                v3_validate_protocol(
                    make_de_protocol(polarity_metric, {}),
                    path=Path("example.yaml"),
                    context_ids={"ctx1"},
                    evidence_ids={"ev1"},
                    metrics=metrics,
                )
            # Without signed_classes (e.g. binary_calls), f1/precision/recall pass without target_class
            v3_validate_protocol(
                make_de_protocol(polarity_metric, {"evaluated_object": "binary_calls"}),
                path=Path("example.yaml"),
                context_ids={"ctx1"},
                evidence_ids={"ev1"},
                metrics=metrics,
            )

        # Joint multi-class metrics forbid target_class and pass without it
        for joint_metric in sorted(V3_DE_JOINT_MULTICLASS_METRICS & set(metrics)):
            with self.subTest(joint_metric=joint_metric):
                v3_validate_protocol(
                    make_de_protocol(joint_metric, {}),
                    path=Path("example.yaml"),
                    context_ids={"ctx1"},
                    evidence_ids={"ev1"},
                    metrics=metrics,
                )
                with self.assertRaisesRegex(
                    ValueError, "joint multi-class metric .* cannot set de_definition.target_class"
                ):
                    v3_validate_protocol(
                        make_de_protocol(joint_metric, {"target_class": "up"}),
                        path=Path("example.yaml"),
                        context_ids={"ctx1"},
                        evidence_ids={"ev1"},
                        metrics=metrics,
                    )

        # Optional on other metrics (e.g. auroc on signed_classes)
        v3_validate_protocol(
            make_de_protocol("auroc", {}),
            path=Path("example.yaml"),
            context_ids={"ctx1"},
            evidence_ids={"ev1"},
            metrics=metrics,
        )
        v3_validate_protocol(
            make_de_protocol("auroc", {"target_class": "down"}),
            path=Path("example.yaml"),
            context_ids={"ctx1"},
            evidence_ids={"ev1"},
            metrics=metrics,
        )

        # Retired per_class_* metrics are rejected as unregistered
        for retired in ("per_class_f1", "per_class_precision", "per_class_recall"):
            with self.assertRaisesRegex(ValueError, "unregistered metric"):
                v3_validate_protocol(
                    make_de_protocol(retired, {"target_class": "up"}),
                    path=Path("example.yaml"),
                    context_ids={"ctx1"},
                    evidence_ids={"ev1"},
                    metrics=metrics,
                )

    def test_v3_matrix_column_inserts_de_object_slot_and_separates_deg_set_from_deg_direction(self) -> None:
        metrics = v3_load_registries()
        self.assertEqual(
            V3_DE_OBJECT_MATRIX_SLUGS,
            {
                "continuous_evidence": "de-score",
                "ranked_genes": "de-ranking",
                "top_k_set": "deg-set",
                "binary_calls": "deg-set",
                "signed_classes": "deg-direction",
            },
        )

        def make_de_proto(evaluated_object: str, metric_canonical: str, target_class: str | None = None) -> dict:
            de_def: dict = {
                "method": "wilcoxon_mann_whitney",
                "reference_population": "control",
                "multiple_testing": "benjamini_hochberg",
                "evidence_basis": "adjusted_p_value",
                "evaluated_object": evaluated_object,
                "thresholds": [],
                "applies_to": "both",
            }
            if target_class is not None:
                de_def["target_class"] = target_class
            return {
                "observed_representation": {
                    "output": {
                        "population": "differential_expression",
                        "space": "gene_expression",
                    },
                    "steps": [],
                },
                "comparison_features": {
                    "feature_set": "all",
                    "target_gene_policy": {"policy": "ordinary"},
                },
                "feature_weighting": {"scheme": "unweighted"},
                "reference_population": "control",
                "metric_canonical": metric_canonical,
                "comparison_axis": "across_features_per_condition",
                "de_definition": de_def,
            }

        col_score = v3_matrix_column(
            make_de_proto("continuous_evidence", "pearson"), metrics["pearson"]
        )
        col_rank = v3_matrix_column(
            make_de_proto("ranked_genes", "auroc"), metrics["auroc"]
        )
        col_topk_f1 = v3_matrix_column(
            make_de_proto("top_k_set", "f1"), metrics["f1"]
        )
        col_binary_f1 = v3_matrix_column(
            make_de_proto("binary_calls", "f1"), metrics["f1"]
        )
        col_signed_up_f1 = v3_matrix_column(
            make_de_proto("signed_classes", "f1", target_class="up"), metrics["f1"]
        )
        col_signed_down_f1 = v3_matrix_column(
            make_de_proto("signed_classes", "f1", target_class="down"), metrics["f1"]
        )

        self.assertEqual(
            col_score,
            "differential_expression__de-score__gene_expression__control-centered__all__target-ordinary__unweighted__pearson",
        )
        self.assertEqual(
            col_rank,
            "differential_expression__de-ranking__gene_expression__control-centered__all__target-ordinary__unweighted__auroc",
        )
        self.assertEqual(
            col_binary_f1,
            "differential_expression__deg-set__gene_expression__control-centered__all__target-ordinary__unweighted__f1",
        )
        self.assertEqual(col_topk_f1, col_binary_f1)
        self.assertEqual(
            col_signed_up_f1,
            "differential_expression__deg-direction__gene_expression__control-centered__all__target-ordinary__unweighted__f1",
        )
        self.assertNotEqual(col_binary_f1, col_signed_up_f1)
        self.assertEqual(col_signed_up_f1, col_signed_down_f1)

        pbulk_with_deg_features = {
            "observed_representation": {
                "output": {"population": "pseudobulk", "space": "gene_expression"},
                "steps": [],
            },
            "comparison_features": {
                "feature_set": "deg",
                "k": 20,
                "de_definition": {"evaluated_object": "top_k_set"},
                "target_gene_policy": {"policy": "ordinary"},
            },
            "feature_weighting": {"scheme": "unweighted"},
            "reference_population": "control",
            "metric_canonical": "pearson",
            "comparison_axis": "across_features_per_condition",
        }
        self.assertEqual(
            v3_matrix_column(pbulk_with_deg_features, metrics["pearson"]),
            "pseudobulk__gene_expression__control-centered__deg-1-50__target-ordinary__unweighted__pearson",
        )


if __name__ == "__main__":
    unittest.main()
