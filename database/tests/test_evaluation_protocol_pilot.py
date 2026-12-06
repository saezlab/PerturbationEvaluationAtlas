"""Tests for the evaluation-protocol calibration schema."""

from collections import defaultdict
import csv
from pathlib import Path
import re
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import yaml

from database.build import (
    AGGREGATION_WEIGHT_SOURCES,
    UNWEIGHTED_AGGREGATION_FUNCTIONS,
    V3_DISCRIMINATION_METRICS,
    V3_GENE_OTHER_STATS,
    V3_METRIC_SCOPE_KINDS,
    V3_WEIGHTING_SCHEMES,
    V3_WEIGHT_SOURCES,
    context_dataset_identity,
    context_dataset_selection,
    feature_k_bin,
    load_dataset_identifier_map,
    load_provisional_dataset_ids,
    matrix_column,
    metric_family,
    post_metric_status,
    post_metric_summary,
    public_post_metric_steps,
    reference_basis,
    resolve_context_dataset_mechanisms,
    resolve_dataset_identifier,
    validate_context,
    validate_context_dataset_selections,
    validate_dataset_record,
    validate_evidence,
    validate_evidence_source_identity,
    validate_post_metric_steps,
    validate_protocol,
    validate_summary,
    v3_derive_wide_display_family,
    v3_load_registries,
    v3_matrix_column,
    v3_validate_feature_universe,
    v3_validate_feature_weighting,
    v3_validate_protocol,
    v3_validate_representation,
)
from database.audit_v3_semantics import (
    has_explicit_de_transition,
    review_protocol as review_v3_protocol,
)
from database.audit_v3_migration import (
    APPROVED_PROTOCOL_REMOVALS,
    audit_protocol_identifiers,
)
from tools.build_ontology_reference import _wide_bands_for_protocol


EVIDENCE_IDS = {"metric", "calibration", "summary"}


class EvaluationProtocolPilotTests(unittest.TestCase):
    def test_target_gene_policy_is_complete_and_evidence_linked(self) -> None:
        database_dir = Path(__file__).resolve().parents[1]
        controlled = {
            "ordinary", "exclude_own_target", "exclude_all_panel_targets",
            "force_include_target", "not_applicable", "unspecified",
        }
        exclusion_policies = {"exclude_own_target", "exclude_all_panel_targets"}
        exclusion_stages = {
            "before_feature_selection", "after_feature_selection",
            "not_applicable", "unknown",
        }
        backfill_values = {"yes", "no", "not_applicable", "unknown"}
        legacy_keys = {
            "target_policy_details", "target_policy_evidence",
            "target_policy_confidence", "target_policy_unresolved_reason",
        }
        for path in (database_dir / "records").glob("*.yaml"):
            data = yaml.safe_load(path.read_text())
            evidence = {item["id"] for item in data["evidence"]}
            for protocol in data["protocols"]:
                features = protocol["comparison_features"]
                self.assertFalse(legacy_keys & set(features), f"{path.name}:{protocol['id']}")
                tp = features["target_gene_policy"]
                self.assertIsInstance(tp, dict, f"{path.name}:{protocol['id']}")
                policy = tp["policy"]
                self.assertIn(policy, controlled, f"{path.name}:{protocol['id']}")
                self.assertTrue(tp["details"])
                self.assertFalse(set(tp["evidence"]) - evidence)
                if policy == "unspecified":
                    self.assertTrue(tp["unresolved_reason"])
                else:
                    self.assertNotIn("unresolved_reason", tp, f"{path.name}:{protocol['id']}")
                if policy in exclusion_policies:
                    self.assertIsInstance(tp.get("exclusion_stage"), str, f"{path.name}:{protocol['id']}")
                    self.assertIn(tp["exclusion_stage"], exclusion_stages, f"{path.name}:{protocol['id']}")
                    self.assertIsInstance(tp.get("backfill"), str, f"{path.name}:{protocol['id']}")
                    self.assertIn(tp["backfill"], backfill_values, f"{path.name}:{protocol['id']}")
                else:
                    self.assertNotIn("exclusion_stage", tp, f"{path.name}:{protocol['id']}")
                    self.assertNotIn("backfill", tp, f"{path.name}:{protocol['id']}")
                if policy not in {"not_applicable", "unspecified"}:
                    self.assertTrue(tp["evidence"])

    def test_target_gene_policy_changes_v3_semantic_identity(self) -> None:
        base = {
            "observed_representation": {
                "output": {"population": "pseudobulk", "space": "gene_expression"},
                "steps": [],
            },
            "comparison_features": {
                "feature_set": "all",
                "target_gene_policy": {"policy": "ordinary"},
            },
            "feature_weighting": {"scheme": "unweighted"},
            "reference_population": "none",
            "metric_canonical": "pearson",
        }
        metric = {
            "wide_display_family": "pearson",
        }
        ordinary = v3_matrix_column(base, metric)
        excluded = v3_matrix_column({
            **base,
            "comparison_features": {
                "feature_set": "all",
                "target_gene_policy": {"policy": "exclude_own_target"},
            },
        }, metric)
        self.assertNotEqual(ordinary, excluded)

    def test_seed_target_policy_assignments(self) -> None:
        database_dir = Path(__file__).resolve().parents[1] / "records"
        cases = {
            ("csendesBenchmarkingFoundationCell2025.yaml", "pearson_control_top20_ttest_de_without_target"): "exclude_own_target",
            ("csendesBenchmarkingFoundationCell2025.yaml", "pearson_control_top20_ttest_de"): "ordinary",
            ("wongSimpleControlsExceed2025.yaml", "pearson_control_top20_de"): "ordinary",
            ("VirtualCellChallenge.yaml", "pds_cosine"): "exclude_all_panel_targets",
            ("VirtualCellChallenge.yaml", "expression_mse_sampling_corrected_ratio"): "exclude_own_target",
            ("perturbench.yaml", "rmse"): "force_include_target",
            ("primeflow.yaml", "pb_rmse_mean"): "force_include_target",
        }
        cache = {}
        for (filename, protocol_id), expected in cases.items():
            data = cache.setdefault(filename, yaml.safe_load((database_dir / filename).read_text()))
            protocol = next(item for item in data["protocols"] if item["id"] == protocol_id)
            self.assertEqual(protocol["comparison_features"]["target_gene_policy"]["policy"], expected)

    def test_public_curator_prose_does_not_describe_the_atlas_as_a_pilot(self) -> None:
        database_dir = Path(__file__).resolve().parents[1]
        prose_keys = {
            "subset_details",
            "coverage",
            "details",
            "interpretation",
            "notes",
            "reporting_tier_details",
        }
        offenders = []

        def inspect(value: object, *, path: Path, key: str = "") -> None:
            if isinstance(value, dict):
                for child_key, child_value in value.items():
                    inspect(child_value, path=path, key=str(child_key))
            elif isinstance(value, list):
                for child in value:
                    inspect(child, path=path, key=key)
            elif key in prose_keys and re.search(r"\bpilot(?:'s)?\b", str(value), re.I):
                offenders.append(f"{path.name}:{key}: {value}")

        for directory in (database_dir / "records", database_dir / "datasets"):
            for path in sorted(directory.glob("*.yaml")):
                inspect(yaml.safe_load(path.read_text()), path=path)

        self.assertEqual(offenders, [])

    def test_fullmer_forward_error_is_named_and_scoped_explicitly(self) -> None:
        database_dir = Path(__file__).resolve().parents[1]
        record = yaml.safe_load(
            (database_dir / "records" / "fullmerAdditiveinputEncodingFails2026.yaml")
            .read_text()
        )
        protocols = {item["id"]: item for item in record["protocols"]}
        for protocol_id in ("normalized_frobenius_program", "normalized_frobenius_gene"):
            protocol = protocols[protocol_id]
            self.assertEqual(protocol["comparison_axis"], "across_conditions_and_features")
            self.assertNotIn("cross_perturbation_group", protocol)
            self.assertEqual(protocol["comparison_features"]["k"], 3142)
            self.assertIn("3,142", protocol["comparison_features"]["details"])
            self.assertEqual(feature_k_bin(protocol), ">1000")

        metrics = v3_load_registries()
        self.assertNotIn("normalized_frobenius_error", metrics)
        self.assertEqual(
            metrics["relative_l2_error"]["wide_display_family"],
            "mse",
        )

    def test_metric_registry_v4_schema_and_strict_coarsening(self) -> None:
        database_dir = Path(__file__).resolve().parents[1]
        self.assertFalse((database_dir / "ranking_equivalence_registry.yaml").exists())
        metrics = v3_load_registries()
        self.assertEqual(len(metrics), 105)
        for retired in (
            "mean_rowwise_rmse",
            "per_class_f1",
            "per_class_precision",
            "per_class_recall",
            "normalized_frobenius_error",
            "linear_regression_r2",
            "earth_movers_distance",
            "exact_wasserstein_2",
            "skewness_relative_mae",
            "excess_kurtosis_relative_mae",
            "variance_relative_mae",
            "direction_reach_at_90_percent_purity",
        ):
            self.assertNotIn(retired, metrics)

        non_disc_families: set[str] = set()
        disc_ids: set[str] = set()
        for metric_id, item in metrics.items():
            self.assertRegex(metric_id, r"^[a-z][a-z0-9_]*$")
            self.assertIsInstance(item.get("label"), str, metric_id)
            self.assertTrue(item["label"].strip(), metric_id)
            definition = item.get("definition")
            self.assertIsInstance(definition, str, metric_id)
            self.assertTrue(definition.strip(), metric_id)
            self.assertFalse(
                definition.strip().startswith("Controlled canonical metric key"),
                metric_id,
            )
            self.assertIn(item.get("scope_kind"), V3_METRIC_SCOPE_KINDS, metric_id)
            self.assertNotIn("allowed_ranking_equivalence_families", item, metric_id)
            self.assertNotIn("wide_display_families", item, metric_id)
            if metric_id in V3_DISCRIMINATION_METRICS:
                disc_ids.add(metric_id)
                self.assertEqual(
                    item.get("wide_display_derivation"),
                    "perturbation_discrimination",
                    metric_id,
                )
                self.assertNotIn("wide_display_family", item, metric_id)
            else:
                self.assertNotIn("wide_display_derivation", item, metric_id)
                wide = item.get("wide_display_family")
                self.assertIsInstance(wide, str, metric_id)
                self.assertTrue(wide.strip(), metric_id)
                self.assertRegex(wide, r"^[a-z0-9]+(-[a-z0-9]+)*$", metric_id)
                non_disc_families.add(wide)

        self.assertEqual(disc_ids, V3_DISCRIMINATION_METRICS)
        self.assertEqual(len(metrics) - len(disc_ids), 101)
        self.assertGreater(101, len(non_disc_families))
        self.assertGreater(len(metrics), len(non_disc_families))
        self.assertEqual(metrics["f1"]["wide_display_family"], "f1")
        self.assertEqual(metrics["precision"]["wide_display_family"], "precision")
        self.assertEqual(metrics["recall"]["wide_display_family"], "recall")
        self.assertEqual(metrics["rmse"]["wide_display_family"], "mse")
        self.assertEqual(metrics["mae"]["wide_display_family"], "mae")

    def test_v3_load_registries_rejects_schema_violations(self) -> None:
        database_dir = Path(__file__).resolve().parents[1]
        base_doc = yaml.safe_load((database_dir / "metric_registry.yaml").read_text())

        def run_with_doc(doc: dict) -> None:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp_path = Path(tmpdir)
                (tmp_path / "metric_registry.yaml").write_text(
                    yaml.safe_dump(doc, sort_keys=False), encoding="utf-8"
                )
                with patch("database.build.ROOT", tmp_path):
                    v3_load_registries()

        with self.assertRaisesRegex(ValueError, "must declare version 4.0"):
            run_with_doc({**base_doc, "version": "3.0"})

        dup_metrics = [dict(m) for m in base_doc["metrics"]] + [dict(base_doc["metrics"][0])]
        with self.assertRaisesRegex(ValueError, "duplicate metric id"):
            run_with_doc({**base_doc, "metrics": dup_metrics})

        for bad_id in ("MeanSquaredError", "mse-l2", "1nn_accuracy"):
            mutated = [dict(m) for m in base_doc["metrics"]]
            mutated.append({
                "id": bad_id,
                "label": "Bad ID",
                "definition": "Valid mathematical definition.",
                "default_orientation": "lower_is_better",
                "scope_kind": "within_or_general",
                "wide_display_family": "mse",
            })
            with self.assertRaisesRegex(ValueError, "lowercase_snake_case"):
                run_with_doc({**base_doc, "metrics": mutated})

        placeholder = [dict(m) for m in base_doc["metrics"]]
        placeholder[0] = {
            **placeholder[0],
            "definition": "Controlled canonical metric key for accuracy.",
        }
        with self.assertRaisesRegex(ValueError, "placeholder definition"):
            run_with_doc({**base_doc, "metrics": placeholder})

        empty_def = [dict(m) for m in base_doc["metrics"]]
        empty_def[0] = {**empty_def[0], "definition": "   "}
        with self.assertRaisesRegex(ValueError, "requires non-empty definition"):
            run_with_doc({**base_doc, "metrics": empty_def})

        bad_scope = [dict(m) for m in base_doc["metrics"]]
        bad_scope[0] = {**bad_scope[0], "scope_kind": "per_condition"}
        with self.assertRaisesRegex(ValueError, "must set scope_kind"):
            run_with_doc({**base_doc, "metrics": bad_scope})

        for bad_wide in ("MSE", "MAE", "mmd_rbf", "retrieval-rank-MSE"):
            bad_family = [dict(m) for m in base_doc["metrics"]]
            bad_family[0] = {**bad_family[0], "wide_display_family": bad_wide}
            with self.assertRaisesRegex(ValueError, "lowercase-kebab-case"):
                run_with_doc({**base_doc, "metrics": bad_family})

        retired_keys = [dict(m) for m in base_doc["metrics"]]
        retired_keys[0] = {**retired_keys[0], "wide_display_families": ["accuracy"]}
        with self.assertRaisesRegex(ValueError, "retired"):
            run_with_doc({**base_doc, "metrics": retired_keys})

        disc_fixed = [dict(m) for m in base_doc["metrics"]]
        for idx, item in enumerate(disc_fixed):
            if item["id"] == "perturbation_discrimination_score":
                disc_fixed[idx] = {**item, "wide_display_family": "retrieval-rank-mse"}
                break
        with self.assertRaisesRegex(ValueError, "cannot set fixed wide_display_family"):
            run_with_doc({**base_doc, "metrics": disc_fixed})

        non_disc_derived = [dict(m) for m in base_doc["metrics"]]
        non_disc_derived[0] = {
            **non_disc_derived[0],
            "wide_display_derivation": "perturbation_discrimination",
        }
        with self.assertRaisesRegex(ValueError, "cannot set wide_display_derivation"):
            run_with_doc({**base_doc, "metrics": non_disc_derived})

    def test_no_matrix_column_collides_across_de_object_buckets(self) -> None:
        protocols_csv = Path(__file__).resolve().parents[2] / "data" / "protocols.csv"
        with protocols_csv.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        valid_buckets = {"DE score", "DE ranking", "DEG set", "DEG direction", "N/A"}
        by_col: dict[str, set[str]] = defaultdict(set)
        for row in rows:
            bucket = _wide_bands_for_protocol(row)["deObject"]
            self.assertIn(bucket, valid_buckets, row["protocol_id"])
            by_col[row["matrix_column"]].add(bucket)
        collisions = {
            col: sorted(buckets)
            for col, buckets in by_col.items()
            if len(buckets) > 1
        }
        self.assertEqual(collisions, {})

    def test_nested_feature_universe_is_structured_and_validated(self) -> None:
        features = {
            "feature_set": "deg",
            "feature_ranking_basis": "effect",
            "k": 20,
            "feature_universe_set": "hvg",
            "feature_universe_k": 200,
            "feature_universe_ranking": "control_variance",
        }
        v3_validate_feature_universe(
            features, path=Path("example.yaml"), owner="protocol example"
        )
        with self.assertRaisesRegex(ValueError, "invalid feature_universe_set"):
            v3_validate_feature_universe(
                {**features, "feature_universe_set": "HVG"},
                path=Path("example.yaml"),
                owner="protocol example",
            )
        incomplete = dict(features)
        incomplete.pop("feature_universe_ranking")
        with self.assertRaisesRegex(ValueError, "requires"):
            v3_validate_feature_universe(
                incomplete,
                path=Path("example.yaml"),
                owner="protocol example",
            )
        with self.assertRaisesRegex(ValueError, "exceeds"):
            v3_validate_feature_universe(
                {**features, "feature_universe_k": 10},
                path=Path("example.yaml"),
                owner="protocol example",
            )

    def test_turbognn_jaccard_protocols_encode_outer_hvg_universe(self) -> None:
        pilot = (
            Path(__file__).resolve().parents[1]
        )
        data = yaml.safe_load(
            (pilot / "records" / "niBenchmarkingBiologicalKnowledgegraph2027.yaml")
            .read_text()
        )
        protocols = {item["id"]: item for item in data["protocols"]}
        for panel_size in (200, 500, 1000):
            features = protocols[
                f"top20_absolute_delta_jaccard_hvg{panel_size}"
            ]["comparison_features"]
            self.assertEqual(features["feature_universe_set"], "hvg")
            self.assertEqual(features["feature_universe_k"], panel_size)
            self.assertEqual(
                features["feature_universe_ranking"], "control_variance"
            )
        with (pilot.parent / "data" / "protocols.csv").open(newline="") as handle:
            rows = {
                row["protocol_id"]: row
                for row in csv.DictReader(handle)
                if row["paper"] == "niBenchmarkingBiologicalKnowledgegraph2027"
            }
        for panel_size in (200, 500, 1000):
            row = rows[
                "niBenchmarkingBiologicalKnowledgegraph2027__"
                f"top20_absolute_delta_jaccard_hvg{panel_size}"
            ]
            self.assertEqual(row["feature_universe_set"], "hvg")
            self.assertEqual(row["feature_universe_k"], str(panel_size))
            self.assertEqual(
                row["feature_universe_ranking"], "control_variance"
            )

    def test_evidence_source_identity_matches_immutable_document(self) -> None:
        document_hash = "a" * 64
        work = SimpleNamespace(
            doi="10.48550/arXiv.2603.17380",
            url="https://arxiv.org/abs/2603.17380v3",
            documents=(
                {
                    "sha256": document_hash,
                    "source_url": "https://arxiv.org/pdf/2603.17380v3",
                },
            ),
        )
        literature = SimpleNamespace(work=lambda work_id: work)
        validate_evidence_source_identity(
            {
                "id": "source",
                "source_url": "https://doi.org/10.48550/arXiv.2603.17380",
                "document_sha256": document_hash,
            },
            paper_work_id="lit_example",
            literature=literature,
            path=Path("example.yaml"),
        )

        with self.assertRaisesRegex(ValueError, "source_url identifies"):
            validate_evidence_source_identity(
                {
                    "id": "wrong_source",
                    "source_url": "https://doi.org/10.48550/arXiv.2506.08747",
                    "document_sha256": document_hash,
                },
                paper_work_id="lit_example",
                literature=literature,
                path=Path("example.yaml"),
            )

    def test_evidence_document_must_belong_to_declared_source_work(self) -> None:
        work = SimpleNamespace(
            doi="10.1000/example",
            url="https://doi.org/10.1000/example",
            documents=(),
        )
        with self.assertRaisesRegex(ValueError, "does not belong"):
            validate_evidence_source_identity(
                {
                    "id": "wrong_document",
                    "source_url": "https://doi.org/10.1000/example",
                    "document_sha256": "b" * 64,
                },
                paper_work_id="lit_example",
                literature=SimpleNamespace(work=lambda work_id: work),
                path=Path("example.yaml"),
            )

    def test_reviewed_atomic_removals_require_reporting_pipeline_replacements(self) -> None:
        removed = APPROVED_PROTOCOL_REMOVALS["perturbhd.yaml"]
        old_protocols = {protocol_id: {} for protocol_id in removed | {"mae_all"}}
        new_protocols = {"mae_all": {}}
        pipelines = {
            f"{protocol_id}__reported": {"inputs": ["mae_all"]}
            for protocol_id in removed
        }
        self.assertEqual(
            audit_protocol_identifiers(
                Path("perturbhd.yaml"),
                old_protocols,
                new_protocols,
                pipelines,
            ),
            removed,
        )
        del pipelines["normalized_mae_all__reported"]
        with self.assertRaisesRegex(ValueError, "not preserved"):
            audit_protocol_identifiers(
                Path("perturbhd.yaml"),
                old_protocols,
                new_protocols,
                pipelines,
            )

    def test_unreviewed_protocol_identifier_changes_still_fail(self) -> None:
        with self.assertRaisesRegex(ValueError, "protocol identifiers changed"):
            audit_protocol_identifiers(
                Path("example.yaml"),
                {"expected": {}},
                {},
                {},
            )

    def test_documented_effect_steps_are_explicit_de_transitions(self) -> None:
        base = {
            "input_state": {"population": "pseudobulk"},
            "steps": [],
        }
        self.assertFalse(has_explicit_de_transition(base))
        self.assertTrue(
            has_explicit_de_transition(
                {"input_state": {"population": "differential_expression"}, "steps": []}
            )
        )
        for operation in ("subtract_reference", "other"):
            block = {
                **base,
                "steps": [
                    {
                        "operation": operation,
                        "details": "source-backed effect construction",
                        "evidence": ["effect_code"],
                    }
                ],
            }
            self.assertTrue(has_explicit_de_transition(block))
        self.assertFalse(
            has_explicit_de_transition(
                {
                    **base,
                    "steps": [
                        {
                            "operation": "other",
                            "details": "",
                            "evidence": [],
                        }
                    ],
                }
            )
        )

    def test_every_v3_protocol_passes_semantic_review(self) -> None:
        pilot = (
            Path(__file__).resolve().parents[1]
        )
        metrics = v3_load_registries()
        with (pilot / "code_evidence_verification.csv").open(
            newline=""
        ) as handle:
            supported_code = {
                row["evidence_id"]
                for row in csv.DictReader(handle)
                if row["status"] == "supported_by_pinned_range"
            }
        reviewed = []
        for path in (pilot / "records").glob("*.yaml"):
            data = yaml.safe_load(path.read_text())
            citekey = data["paper"]["citekey"]
            evidence = {item["id"]: item for item in data["evidence"]}
            pipelines = data.get("reporting_pipelines", [])
            for protocol in data["protocols"]:
                reviewed.append(
                    review_v3_protocol(
                        citekey=citekey,
                        protocol=protocol,
                        evidence=evidence,
                        pipelines=pipelines,
                        metrics=metrics,
                        supported_code=supported_code,
                    )
                )
        self.assertEqual(len(reviewed), 2378)
        self.assertEqual(
            [row for row in reviewed if row["semantic_review_status"] != "pass"],
            [],
        )

    def test_every_source_record_uses_v3_entities(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )
        forbidden = {
            "population",
            "centering",
            "feature_set",
            "feature_k",
            "space",
            "weighting",
            "de_object",
            "de_evidence",
            "de_calling",
            "post_metric_steps",
            "post_metric_status",
            "ranking_equivalence_family",
        }
        for path in data_dir.glob("*.yaml"):
            data = yaml.safe_load(path.read_text())
            self.assertIn(
                data["paper"]["record_type"],
                {"paper", "challenge", "model_release"},
            )
            self.assertNotIn("normalization", data)
            self.assertNotIn("summaries", data)
            local_protocol_ids = {item["id"] for item in data["protocols"]}
            for protocol in data["protocols"]:
                self.assertFalse(forbidden & set(protocol), (path, protocol["id"]))
                self.assertIn("observed_representation", protocol)
                self.assertIn("predicted_representation", protocol)
                self.assertIn(
                    protocol["code_review"]["outcome"],
                    {"code_evidence_linked", "no_verifiable_code"},
                )
            for pipeline in data.get("reporting_pipelines", []):
                self.assertTrue(set(pipeline["inputs"]) <= local_protocol_ids)

    def test_every_differential_expression_protocol_defines_its_evidence(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )
        missing = []
        for path in data_dir.glob("*.yaml"):
            data = yaml.safe_load(path.read_text())
            for protocol in data["protocols"]:
                if (
                    protocol["metric_family"] == "differential_expression"
                    and "de_definition" not in protocol
                ):
                    missing.append((path.name, protocol["id"]))
        self.assertEqual(missing, [])

    def test_metric_registry_controls_every_protocol_pair(self) -> None:
        metrics = v3_load_registries()
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )
        for path in data_dir.glob("*.yaml"):
            data = yaml.safe_load(path.read_text())
            for protocol in data["protocols"]:
                self.assertNotIn(
                    "ranking_equivalence_family",
                    protocol,
                    (path, protocol["id"]),
                )
                self.assertIn(
                    protocol["metric_canonical"],
                    metrics,
                    (path, protocol["id"]),
                )
                metric = metrics[protocol["metric_canonical"]]
                wide = v3_derive_wide_display_family(protocol, metric)
                self.assertTrue(
                    isinstance(wide, str) and wide.strip(),
                    (path, protocol["id"]),
                )

    def test_wide_display_families_canonicalize_scientific_synonyms(self) -> None:
        metrics = v3_load_registries()

        def display(metric_id: str) -> str:
            return metrics[metric_id]["wide_display_family"]

        expected = {
            "mae": {"l1_distance", "mae"},
            "mse": {
                "deattenuated_mse",
                "l2_distance",
                "mmd_linear",
                "mse",
                "relative_l2_error",
                "rmse",
                "squared_euclidean_distance",
            },
            "auprc": {
                "auprc",
                "average_precision",
                "pr_auc_davis_goadrich",
                "pr_auc_trapezoidal",
            },
            "auroc": {"auroc"},
            "cosine": {
                "cosine_distance",
                "cosine_similarity",
                "deattenuated_cosine_similarity",
            },
            "direction-concordance": {
                "direction_accuracy",
                "direction_error",
                "opposite_direction_fraction",
            },
            "f1": {"f1"},
            "jaccard": {"jaccard"},
            "mmd-rbf": {
                "biased_multibandwidth_rbf_mmd_squared",
                "biased_singlebandwidth_rbf_mmd",
                "biased_singlebandwidth_rbf_mmd_squared",
                "mmd_rbf",
                "mmd_rbf_squared",
                "unbiased_multibandwidth_rbf_mmd_squared",
                "unbiased_singlebandwidth_rbf_mmd_squared",
            },
            "pearson": {"pearson", "pearson_distance"},
            "precision": {"precision"},
            "recall": {"recall"},
            "fraction-within-relative-error": {
                "fraction_within_relative_error",
            },
            "sinkhorn-distance": {
                "sinkhorn_distance",
            },
            "sinkhorn-divergence": {
                "sinkhorn_divergence",
            },
            "squared-pearson": {"squared_pearson"},
            "topk-overlap": {
                "topk_overlap",
            },
            "wasserstein": {
                "wasserstein",
            },
            "wasserstein-1": {
                "sum_wasserstein_1",
                "wasserstein_1",
            },
            "wasserstein-2": {
                "wasserstein_2",
            },
        }
        for family, metric_ids in expected.items():
            with self.subTest(family=family):
                self.assertEqual(
                    {metric_id: display(metric_id) for metric_id in metric_ids},
                    {metric_id: family for metric_id in metric_ids},
                )

        self.assertEqual(metrics["pr_auc_trapezoidal"]["label"], "PR-AUC (trapezoidal)")
        self.assertEqual(
            metrics["pr_auc_trapezoidal"]["default_orientation"],
            "higher_is_better",
        )
        self.assertNotIn("set_overlap_at_n", metrics)
        self.assertEqual(
            metrics["topk_retrieval_accuracy"]["wide_display_derivation"],
            "perturbation_discrimination",
        )
        self.assertEqual(
            v3_derive_wide_display_family(
                {
                    "metric_canonical": "topk_retrieval_accuracy",
                    "cross_perturbation_method": "predicted_query_rank",
                    "perturbation_discrimination": {
                        "distance_metric": "mse",
                        "top_k": 5,
                    },
                },
                metrics["topk_retrieval_accuracy"],
            ),
            "transposed-retrieval-top5-mse",
        )
        self.assertEqual(
            metrics["correlation_matrix_frobenius_distance"]["default_orientation"],
            "lower_is_better",
        )
        self.assertEqual(
            metrics["cosine_similarity_matrix_frobenius"]["default_orientation"],
            "lower_is_better",
        )
        self.assertEqual(metrics["auroc"]["default_orientation"], "higher_is_better")
        self.assertEqual(metrics["l2_distance"]["default_orientation"], "lower_is_better")
        self.assertEqual(
            metrics["squared_euclidean_distance"]["default_orientation"],
            "lower_is_better",
        )
        self.assertEqual(metrics["l1_distance"]["default_orientation"], "lower_is_better")
        for retired_metric in (
            "area_under_precision_recall_curve",
            "correlation_unspecified",
            "direction_agreement",
            "direction_reach_at_90_percent_purity",
            "earth_movers_distance",
            "exact_wasserstein_2",
            "excess_kurtosis_relative_mae",
            "gene_wise_emd_reported",
            "importance_weighted_negative_log_likelihood",
            "jaccard_index",
            "l1",
            "l2",
            "l2_norm",
            "linear_regression_r2",
            "mean_gene_wise_wasserstein_1",
            "mean_marginal_wasserstein",
            "mean_reciprocal_rank",
            "mean_rowwise_rmse",
            "mmd_gaussian",
            "normalized_frobenius_error",
            "observed_query_retrieval_rank",
            "pearson_correlation",
            "per_class_f1",
            "per_class_precision",
            "per_class_recall",
            "proportion_within_relative_error",
            "random_baseline_significant_cosine_shift_count",
            "roc_auc",
            "significant_cosine_shift_accuracy",
            "significant_positive_cosine_shift_count",
            "sinkhorn",
            "skewness_relative_mae",
            "squared_euclidean_between_means",
            "squared_ground_energy_statistic",
            "variance_relative_mae",
            "variance_weighted_explained_variance",
            "wasserstein_distance",
            "weighted_mae",
        ):
            self.assertNotIn(retired_metric, metrics)
        for lower_metric in (
            "mmd_rbf",
            "mmd_rbf_squared",
            "wasserstein_1",
            "wasserstein_2",
            "sliced_wasserstein_1",
            "symmetric_gaussian_kl",
            "sinkhorn_distance",
        ):
            self.assertEqual(metrics[lower_metric]["default_orientation"], "lower_is_better")
        for higher_metric in (
            "adjusted_rand_index",
            "explained_variance",
            "importance_weighted_elbo",
        ):
            self.assertEqual(metrics[higher_metric]["default_orientation"], "higher_is_better")

        self.assertNotEqual(
            display("sinkhorn_distance"),
            display("sinkhorn_divergence"),
        )
        self.assertNotEqual(display("r2"), display("r2_clipped_at_zero"))
        self.assertNotEqual(display("r2"), display("explained_variance"))
        self.assertEqual(metrics["r2"]["label"], "Coefficient of determination (R²)")
        self.assertEqual(metrics["r2_clipped_at_zero"]["label"], "R² (clipped at 0)")
        self.assertEqual(metrics["explained_variance"]["label"], "Explained variance score")
        self.assertEqual(metrics["topk_overlap"]["label"], "Top-K set overlap")
        self.assertEqual(metrics["topk_precision"]["label"], "Precision@K")
        self.assertEqual(metrics["recall_at_k"]["label"], "Recall@K")
        self.assertEqual(
            metrics["marginal_negative_log_likelihood"]["label"],
            "Per-gene marginal NLL",
        )
        self.assertNotIn("topk_recall", metrics)

    def test_equal_size_topk_precision_and_recall_use_overlap_family(self) -> None:
        metrics = v3_load_registries()
        data_dir = Path(__file__).resolve().parents[1] / "records"
        expected = {
            ("hyperMap", "recall_top20_cross_context"),
            ("maoBenchmarkingVirtualCell2026", "de_precision_50"),
            ("maoBenchmarkingVirtualCell2026", "de_recall_50"),
            ("pallaTabularFoundationModels2026", "phenocopy_recall_at_10"),
            ("perturbEnergy", "de_precision_top50_hvg"),
            ("perturbEnergy", "de_recall_top50_hvg"),
            ("perturbench", "deg_recall_top20"),
            ("presage", "phenocopy_recall_at_10"),
            ("primeflow", "pb_deg_recall_top50"),
        }
        observed = {}
        for path in data_dir.glob("*.yaml"):
            data = yaml.safe_load(path.read_text())
            for protocol in data["protocols"]:
                key = (data["paper"]["citekey"], protocol["id"])
                if key in expected:
                    observed[key] = (
                        protocol["metric_canonical"],
                        v3_derive_wide_display_family(
                            protocol, metrics[protocol["metric_canonical"]]
                        ),
                    )
        self.assertEqual(
            observed,
            {key: ("topk_overlap", "topk-overlap") for key in expected},
        )

    def test_hasanaj_final_paper_resolves_correlation_as_spearman(self) -> None:
        path = (
            Path(__file__).resolve().parents[1]
            / "records"
            / "hasanajMultimodalBenchmarkingFoundation2025.yaml"
        )
        data = yaml.safe_load(path.read_text())
        protocol = next(
            item
            for item in data["protocols"]
            if item["id"] == "correlation_all_genes_unspecified"
        )
        self.assertEqual(protocol["metric_reported"], "Spearman correlation")
        self.assertEqual(protocol["metric_canonical"], "spearman")
        self.assertNotIn("ranking_equivalence_family", protocol)
        self.assertIn("final_metric_panel", protocol["evidence"])
        evidence = {item["id"]: item for item in data["evidence"]}
        self.assertEqual(
            evidence["final_metric_panel"]["source_url"],
            "https://openreview.net/pdf?id=2ARDDBj08X",
        )
        self.assertIn("Spearman correlation", evidence["final_metric_panel"]["excerpt"])

    def test_evidence_backed_rbf_mmd_is_not_left_generic(self) -> None:
        metrics = v3_load_registries()
        data_dir = Path(__file__).resolve().parents[1] / "records"
        expected = {
            ("slim", "mmd_all"): ("biased_multibandwidth_rbf_mmd_squared", "mmd-rbf"),
            ("scCBGM", "relative_mmd"): ("unbiased_singlebandwidth_rbf_mmd_squared", "mmd-rbf"),
            ("condMongeMap", "mmd_top50"): ("biased_multibandwidth_rbf_mmd_squared", "mmd-rbf"),
            ("lyuScBalFlowStagedFlow2026", "mmd_all"): ("biased_multibandwidth_rbf_mmd_squared", "mmd-rbf"),
            ("lyuScBalFlowStagedFlow2026", "mmd_top50_de"): ("biased_multibandwidth_rbf_mmd_squared", "mmd-rbf"),
        }
        observed = {}
        for path in data_dir.glob("*.yaml"):
            data = yaml.safe_load(path.read_text())
            for protocol in data["protocols"]:
                key = (data["paper"]["citekey"], protocol["id"])
                if key in expected:
                    observed[key] = (
                        protocol["metric_canonical"],
                        v3_derive_wide_display_family(
                            protocol, metrics[protocol["metric_canonical"]]
                        ),
                    )
        self.assertEqual(observed, expected)

    def test_reference_basis_is_controlled_and_preserves_details(self) -> None:
        self.assertEqual(
            reference_basis({"centering": "uncentered"}),
            "none",
        )
        self.assertEqual(
            reference_basis(
                {
                    "centering": "control-centered",
                    "reference_details": "matched non-targeting controls",
                }
            ),
            "control",
        )
        self.assertEqual(
            reference_basis(
                {
                    "centering": "pert-centered",
                    "reference_details": "mean of training perturbations",
                }
            ),
            "training_perturbations",
        )
        self.assertEqual(
            reference_basis(
                {
                    "centering": "other",
                    "reference_basis": "additive_single_perturbations",
                    "reference_details": "additive A and B response",
                }
            ),
            "additive_single_perturbations",
        )

    def test_metric_family_tracks_evaluated_object(self) -> None:
        self.assertEqual(metric_family({"population": "PBULK"}), "centroid")
        self.assertEqual(
            metric_family({"population": "VAR"}), "centroid"
        )
        self.assertEqual(metric_family({"population": "pseudobulk"}), "centroid")
        self.assertEqual(metric_family({"population": "gene_var"}), "centroid")
        self.assertEqual(metric_family({"population": "gene_other_stat"}), "centroid")
        self.assertEqual(
            metric_family({"population": "differential_expression"}),
            "differential_expression",
        )
        self.assertEqual(
            metric_family({"population": "cell_composition"}),
            "composition",
        )
        self.assertEqual(
            metric_family(
                {"population": "single_cell", "metric_family": "marginal_distribution"}
            ),
            "marginal_distribution",
        )
        self.assertEqual(
            metric_family(
                {"population": "single_cell", "metric_family": "joint_distribution"}
            ),
            "joint_distribution",
        )

    def test_single_cell_protocol_requires_distribution_family(self) -> None:
        with self.assertRaisesRegex(ValueError, "requires metric_family"):
            validate_protocol(
                {
                    "id": "wasserstein",
                    "contexts": ["example"],
                    "population": "SC",
                    "centering": "uncentered",
                    "feature_set": "All",
                    "space": "GEX",
                    "metric_reported": "Wasserstein",
                    "metric_canonical": "wasserstein",
                    "ranking_equivalence_family": "wasserstein",
                    "post_metric_status": "not_applicable",
                    "evidence": ["metric"],
                    "confidence": "explicit",
                },
                path=Path("example.yaml"),
                context_ids={"example"},
                evidence_ids={"metric"},
            )

    def test_distribution_metrics_are_classified_by_construction(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )

        def protocol(file_name: str, protocol_id: str) -> dict[str, object]:
            data = yaml.safe_load((data_dir / file_name).read_text())
            return next(item for item in data["protocols"] if item["id"] == protocol_id)

        expected = {
            ("cpa.yaml", "gene_wise_wasserstein_all_cpa"): "marginal_distribution",
            ("weiBenchmarkingAlgorithmsGeneralizable2025.yaml", "kl_all"): "marginal_distribution",
            ("scLambda.yaml", "wasserstein_hvg5000"): "joint_distribution",
            ("condOT.yaml", "mmd_rbf_top50_markers"): "joint_distribution",
        }
        for (file_name, protocol_id), family in expected.items():
            with self.subTest(protocol_id=protocol_id):
                self.assertEqual(protocol(file_name, protocol_id)["metric_family"], family)

        metrics = v3_load_registries()
        cellflow_energy = protocol("cellflow.yaml", "reported_energy_pca30")
        self.assertEqual(cellflow_energy["metric_family"], "centroid")
        self.assertEqual(
            cellflow_energy["observed_representation"]["output"]["population"],
            "pseudobulk",
        )
        self.assertEqual(
            cellflow_energy["metric_canonical"], "squared_euclidean_distance"
        )
        self.assertEqual(
            v3_derive_wide_display_family(
                cellflow_energy, metrics[cellflow_energy["metric_canonical"]]
            ),
            "mse",
        )

        cellflow_sinkhorn = protocol("cellflow.yaml", "sinkhorn_pca30")
        self.assertEqual(
            cellflow_sinkhorn["metric_canonical"], "sinkhorn_divergence"
        )
        self.assertEqual(
            v3_derive_wide_display_family(
                cellflow_sinkhorn, metrics[cellflow_sinkhorn["metric_canonical"]]
            ),
            "sinkhorn-divergence",
        )

        pertdiff_energy = protocol(
            "songPertDiffBenchBenchmarkingDiffusion2026.yaml",
            "reported_energy_distance",
        )
        self.assertEqual(
            pertdiff_energy["metric_canonical"], "energy_distance"
        )
        self.assertEqual(
            v3_derive_wide_display_family(
                pertdiff_energy, metrics[pertdiff_energy["metric_canonical"]]
            ),
            "energy-distance",
        )
        self.assertEqual(pertdiff_energy["confidence"], "explicit")
        self.assertIn("implementation bug", pertdiff_energy["details"])

    def test_challenge_extensions_preserve_ranking_relevant_constructions(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )

        myllia = yaml.safe_load(
            (data_dir / "mylliaEchoesSilencedGenes2026.yaml").read_text()
        )
        protocols = {item["id"]: item for item in myllia["protocols"]}
        pooled_cosine = protocols["pooled_weighted_cosine"]
        self.assertEqual(
            pooled_cosine["feature_weighting"]["scheme"], "weighted"
        )
        self.assertEqual(
            pooled_cosine["feature_weighting"]["weight_source"], "other"
        )
        self.assertEqual(
            pooled_cosine["comparison_axis"], "across_conditions_and_features"
        )
        self.assertNotIn("cross_perturbation_group", pooled_cosine)
        self.assertNotIn("cross_perturbation_method", pooled_cosine)
        self.assertEqual(
            pooled_cosine["feature_weighting"]["data"], "observed+predicted"
        )

        immunotherapy = yaml.safe_load(
            (data_dir / "zhangCommunityMachineLearning2026.yaml").read_text()
        )
        immunotherapy_protocols = {
            item["id"]: item for item in immunotherapy["protocols"]
        }
        self.assertEqual(len(immunotherapy_protocols), 6)
        ranking_auc = immunotherapy_protocols["icb_ranking_auc_filtered"]
        self.assertEqual(
            ranking_auc["cross_perturbation_group"], "hit_retrieval"
        )
        self.assertEqual(
            ranking_auc["cross_perturbation_method"],
            "perturbation_hit_retrieval",
        )
        self.assertEqual(
            ranking_auc["metric_canonical"], "top_prefix_overlap_auc"
        )

        vcc2026 = yaml.safe_load((data_dir / "VirtualCellChallenge.yaml").read_text())
        self.assertEqual(len(vcc2026["protocols"]), 6)
        mse = next(
            item
            for item in vcc2026["protocols"]
            if item["id"] == "expression_mse_sampling_corrected_ratio"
        )
        self.assertEqual(
            mse["metric_canonical"], "sampling_corrected_panel_mse_ratio"
        )
        metrics = v3_load_registries()
        self.assertNotEqual(
            v3_derive_wide_display_family(mse, metrics[mse["metric_canonical"]]),
            "mse",
        )
        self.assertEqual(mse["comparison_axis"], "across_conditions_and_features")
        self.assertNotIn("cross_perturbation_group", mse)
        self.assertNotIn("cross_perturbation_method", mse)
        self.assertEqual(mse["reference_population"], "control")
        self.assertTrue(
            all(
                protocol["code_review"]["outcome"] == "code_evidence_linked"
                for protocol in vcc2026["protocols"]
            )
        )
        de_protocol = next(
            item
            for item in vcc2026["protocols"]
            if item["id"] == "de_significant_set_jaccard"
        )
        self.assertEqual(
            de_protocol["observed_representation"]["steps"][0]["target"]["value"],
            1_000_000,
        )
        self.assertEqual(de_protocol["de_definition"]["method"], "wilcoxon_mann_whitney")
        self.assertEqual(
            de_protocol["de_definition"]["multiple_testing"],
            "benjamini_hochberg",
        )

    def test_resolved_code_audits_are_encoded(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )

        artemis = yaml.safe_load((data_dir / "artemis.yaml").read_text())
        artemis_protocol = artemis["protocols"][0]
        self.assertEqual(artemis_protocol["metric_family"], "joint_distribution")
        self.assertEqual(
            artemis_protocol["code_review"]["outcome"], "code_evidence_linked"
        )
        self.assertEqual(
            artemis_protocol["observed_representation"]["input_state"]["expression_scale"],
            "log_expression",
        )
        self.assertEqual(artemis_protocol["predicted_representation"]["steps"], [])
        self.assertEqual(artemis["reporting_pipelines"][0]["status"], "encoded")

        sams_vae = yaml.safe_load((data_dir / "samsVAE.yaml").read_text())
        self.assertTrue(
            all(
                protocol["code_review"]["outcome"] == "code_evidence_linked"
                for protocol in sams_vae["protocols"]
            )
        )
        sams_axes = {p["id"]: p["comparison_axis"] for p in sams_vae["protocols"]}
        self.assertEqual(
            sams_axes,
            {
                "ate_pearson": "across_conditions_and_features",
                "relative_iwelbo_norman": "across_features_per_cell",
            },
        )
        self.assertTrue(
            all(
                "cross_perturbation_group" not in protocol
                for protocol in sams_vae["protocols"]
            )
        )
        self.assertTrue(
            all(pipeline["status"] == "encoded" for pipeline in sams_vae["reporting_pipelines"])
        )

        scgen = yaml.safe_load((data_dir / "scGen.yaml").read_text())
        self.assertTrue(
            all(
                protocol["observed_representation"]["input_state"]["population"] == "single_cell"
                and protocol["observed_representation"]["steps"][0]["operation"]
                == "mean_expression_across_cells"
                and protocol["observed_representation"]["output"]["population"]
                == "pseudobulk"
                and protocol["predicted_representation"]["input_state"]["population"]
                == "single_cell"
                and protocol["predicted_representation"]["output"]["population"]
                == "pseudobulk"
                and protocol["code_review"]["outcome"] == "code_evidence_linked"
                for protocol in scgen["protocols"]
            )
        )
        self.assertEqual(
            scgen["protocols"][1]["comparison_features"]["de_definition"]["method"],
            "wilcoxon_mann_whitney",
        )

        scdca = yaml.safe_load((data_dir / "scDCA.yaml").read_text())
        scdca_protocol = scdca["protocols"][0]
        self.assertEqual(scdca_protocol["metric_canonical"], "r2")
        self.assertEqual(scdca_protocol["reference_population"], "control")
        self.assertEqual(
            scdca_protocol["comparison_features"]["de_definition"]["reference_population"],
            "control",
        )
        self.assertEqual(scdca["reporting_pipelines"][0]["status"], "unresolved")
        self.assertEqual(scdca["reporting_pipelines"][0]["steps"], [])

        myllia = yaml.safe_load(
            (data_dir / "mylliaEchoesSilencedGenes2026.yaml").read_text()
        )
        self.assertTrue(
            all(
                protocol["observed_representation"]["input_state"]["population"]
                == "differential_expression"
                and protocol["observed_representation"]["steps"] == []
                and protocol["predicted_representation"]["steps"] == []
                and protocol["code_review"]["outcome"] == "no_verifiable_code"
                and "Kaggle" in protocol["code_review"]["details"]
                for protocol in myllia["protocols"]
            )
        )
        self.assertIn(
            "x/0.2",
            myllia["protocols"][1]["feature_weighting"]["transform"],
        )
        self.assertIn(
            "overview says 0.3",
            myllia["protocols"][1]["feature_weighting"]["transform"],
        )

        mvcbench = yaml.safe_load(
            (data_dir / "liMVCBenchMultimodalBenchmark2026.yaml").read_text()
        )
        mvc_protocols = {item["id"]: item for item in mvcbench["protocols"]}
        for protocol_id in ("deg_pcc", "deg_rmse"):
            protocol = mvc_protocols[protocol_id]
            self.assertEqual(
                [s["operation"] for s in protocol["observed_representation"]["steps"]],
                ["subtract_reference"],
            )
            self.assertEqual(protocol["reference_population"], "control")
            self.assertEqual(
                protocol["code_review"]["outcome"], "code_evidence_linked"
            )
            self.assertTrue(protocol["code_review"].get("discrepancy"))
        for protocol_id in ("deg_rmse", "systema_rmse"):
            self.assertEqual(
                mvc_protocols[protocol_id]["metric_canonical"],
                "rmse",
            )
            self.assertNotIn("ranking_equivalence_family", mvc_protocols[protocol_id])
        self.assertEqual(
            mvc_protocols["direction_acc"]["observed_representation"]["input_state"]["population"],
            "pseudobulk",
        )
        self.assertEqual(
            mvc_protocols["direction_acc"]["code_review"]["outcome"],
            "no_verifiable_code",
        )

        scdrp = yaml.safe_load(
            (data_dir / "sunSinglecellDisentangledRepresentations2026.yaml").read_text()
        )
        scdrp_protocol = scdrp["protocols"][0]
        self.assertEqual(scdrp_protocol["metric_canonical"], "pearson")
        self.assertNotIn("cross_perturbation_group", scdrp_protocol)
        self.assertEqual(
            scdrp_protocol["observed_representation"]["input_state"]["population"],
            "single_cell",
        )
        self.assertEqual(
            scdrp_protocol["predicted_representation"]["steps"][0]["operation"],
            "other",
        )
        self.assertEqual(
            scdrp_protocol["code_review"]["outcome"], "no_verifiable_code"
        )
        self.assertIn("no Figure 6", scdrp_protocol["code_review"]["details"])

        geosinkhorn = yaml.safe_load(
            (data_dir / "xuGeoSinkhornFlowGeometryAware2026.yaml").read_text()
        )
        self.assertEqual(geosinkhorn["protocols"], [])
        self.assertTrue(
            all(
                evidence["source_url"]
                == "https://www.biorxiv.org/content/10.64898/2026.10.16.759724v1"
                for evidence in geosinkhorn["evidence"]
            )
        )

        gpo = yaml.safe_load((data_dir / "baekGPOVAE2025.yaml").read_text())
        self.assertTrue(
            all(
                protocol["observed_representation"]["input_state"]["population"]
                == "single_cell"
                and protocol["observed_representation"]["steps"][0]["target"]["value"]
                == 10_000
                and protocol["code_review"]["outcome"] == "code_evidence_linked"
                for protocol in gpo["protocols"]
            )
        )
        self.assertEqual(gpo["protocols"][2]["de_definition"]["evaluated_object"], "top_k_set")

        cradle = yaml.safe_load((data_dir / "cradleVAE.yaml").read_text())
        self.assertTrue(
            all(
                protocol["metric_family"] == "differential_expression"
                and "de_definition" in protocol
                and protocol["confidence"] == "code_backed"
                for protocol in cradle["protocols"]
            )
        )
        cradle_pipelines = {item["id"]: item for item in cradle["reporting_pipelines"]}
        self.assertEqual(
            cradle_pipelines["jaccard_top50_de__reported"]["steps"][0]["unit"],
            "perturbation",
        )

        garm = yaml.safe_load((data_dir / "garm.yaml").read_text())
        self.assertTrue(
            all(
                protocol["predicted_representation"]["input_state"]["population"]
                == "pseudobulk"
                and protocol["predicted_representation"]["steps"] == []
                and protocol["confidence"] == "code_backed"
                for protocol in garm["protocols"]
            )
        )
        self.assertEqual(garm["reporting_pipelines"][0]["steps"][0]["unit"], "perturbation")

        perturbvae = yaml.safe_load((data_dir / "perturbVAE.yaml").read_text())
        perturbvae_protocols = {item["id"]: item for item in perturbvae["protocols"]}
        metrics = v3_load_registries()
        self.assertEqual(
            perturbvae_protocols["rmse_all"]["metric_canonical"],
            "rmse",
        )
        self.assertEqual(
            v3_derive_wide_display_family(
                perturbvae_protocols["rmse_all"], metrics["rmse"]
            ),
            "mse",
        )
        self.assertEqual(
            perturbvae_protocols["regression_r2_all"]["metric_canonical"],
            "squared_pearson",
        )
        self.assertEqual(
            v3_derive_wide_display_family(
                perturbvae_protocols["regression_r2_all"],
                metrics["squared_pearson"],
            ),
            "squared-pearson",
        )
        self.assertTrue(
            all(pipeline["status"] == "encoded" for pipeline in perturbvae["reporting_pipelines"])
        )

        presage = yaml.safe_load((data_dir / "presage.yaml").read_text())
        presage_protocols = {item["id"]: item for item in presage["protocols"]}
        self.assertTrue(
            all(
                protocol["code_review"]["outcome"] == "code_evidence_linked"
                for protocol in presage_protocols.values()
            )
        )
        self.assertEqual(
            presage_protocols["phenocopy_recall_at_10"]["predicted_representation"]["input_state"]["population"],
            "pseudobulk",
        )
        self.assertIn(
            "training-observed",
            presage_protocols["gene_set_upregulation_auroc"]["hit_truth_threshold"],
        )

        sherlock = yaml.safe_load((data_dir / "sherlock.yaml").read_text())
        sherlock_protocol = sherlock["protocols"][0]
        self.assertEqual(
            sherlock_protocol["observed_representation"]["steps"][0]["target"]["value"],
            10_000,
        )
        self.assertEqual(
            sherlock_protocol["predicted_representation"]["steps"][0]["operation"],
            "other",
        )
        self.assertEqual(
            sherlock_protocol["code_review"]["outcome"], "code_evidence_linked"
        )
        self.assertEqual(
            sherlock_protocol["comparison_axis"], "across_conditions_and_features"
        )
        self.assertNotIn("cross_perturbation_group", sherlock_protocol)
        self.assertNotIn("top_k", sherlock_protocol["de_definition"])

        perturbhd = yaml.safe_load((data_dir / "perturbhd.yaml").read_text())
        perturbhd_protocols = {
            item["id"]: item for item in perturbhd["protocols"]
        }
        self.assertEqual(len(perturbhd_protocols), 10)
        self.assertFalse(
            any(protocol_id.startswith("normalized_") for protocol_id in perturbhd_protocols)
        )
        for pipeline in perturbhd["reporting_pipelines"]:
            if pipeline["id"].startswith("normalized_"):
                self.assertFalse(pipeline["inputs"][0].startswith("normalized_"))
        raw = perturbhd_protocols["mae_all"]
        self.assertEqual(
            raw["predicted_representation"]["input_state"]["population"],
            "pseudobulk",
        )
        systema = perturbhd_protocols["systema_pearson_all"]
        self.assertEqual(
            [step["reference_population"] for step in systema["observed_representation"]["steps"] if step["operation"] == "subtract_reference"],
            ["control", "training_perturbations"],
        )
        discovery = perturbhd_protocols["hit_prioritization_recall_budget_5pct"]
        discovery_observed_steps = discovery["observed_representation"]["steps"]
        self.assertLess(
            next(i for i, step in enumerate(discovery_observed_steps) if step["operation"] == "embed"),
            next(i for i, step in enumerate(discovery_observed_steps) if step["operation"] == "mean_expression_across_cells"),
        )
        self.assertEqual(
            [step["target_space"] for step in discovery["predicted_representation"]["steps"]],
            ["pca", "biological_program"],
        )
        self.assertIn("max(1, floor(0.02 * n_test))", discovery["hit_truth_threshold"])

        scbig = yaml.safe_load((data_dir / "scBIG.yaml").read_text())
        scbig_protocols = {item["id"]: item for item in scbig["protocols"]}
        for protocol_id in ("mse", "mae"):
            protocol = scbig_protocols[protocol_id]
            self.assertEqual(
                protocol["observed_representation"]["output"]["population"],
                "pseudobulk",
            )
            self.assertEqual(protocol["confidence"], "code_backed")
            self.assertIn("mse_mae_implementation_code", protocol["evidence"])

        sccbgm = yaml.safe_load((data_dir / "scCBGM.yaml").read_text())
        sinkhorn = next(
            item
            for item in sccbgm["protocols"]
            if item["id"] == "relative_sinkhorn_divergence"
        )
        self.assertEqual(sinkhorn["confidence"], "code_backed")
        self.assertIn("epsilon at 0.1", sinkhorn["details"])

        pertmind = yaml.safe_load((data_dir / "pertMind.yaml").read_text())
        for pipeline in pertmind["reporting_pipelines"]:
            self.assertEqual(
                pipeline["status"], "not_publicly_documented"
            )

        cellpb = yaml.safe_load(
            (data_dir / "liBenchmarkingAIModels2025.yaml").read_text()
        )
        for pipeline in cellpb["reporting_pipelines"]:
            self.assertEqual(pipeline["steps"][0]["unit"], "perturbation")
            self.assertEqual(pipeline["steps"][0]["function"], "mean")

    def test_evidence_requires_immutable_or_explicit_external_provenance(self) -> None:
        validate_evidence(
            {
                "id": "code",
                "source_type": "code",
                "excerpt": "value = metric(x, y)",
                "interpretation": "The metric is executed.",
                "repo_url": "https://github.com/example/repo",
                "commit": "a" * 40,
                "file_path": "metric.py",
                "permalink": f"https://github.com/example/repo/blob/{'a' * 40}/metric.py#L1",
            },
            path=Path("example.yaml"),
        )
        validate_evidence(
            {
                "id": "external",
                "source_type": "supplement",
                "source_url": "https://example.org/source.xlsx",
                "locator": "sheet 1",
                "external_only_reason": "Not yet represented by a canonical document.",
                "excerpt": "Metric values",
                "interpretation": "The sheet reports metric values.",
            },
            path=Path("example.yaml"),
        )
        with self.assertRaisesRegex(ValueError, "canonical document hash"):
            validate_evidence(
                {
                    "id": "floating",
                    "source_type": "paper",
                    "source_url": "https://example.org/paper",
                    "locator": "Methods",
                    "excerpt": "Metric values",
                    "interpretation": "The paper reports metric values.",
                },
                path=Path("example.yaml"),
            )

    def test_primeflow_pca_rows_follow_released_code(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )
        data = yaml.safe_load((data_dir / "primeflow.yaml").read_text())
        protocols = {item["id"]: item for item in data["protocols"]}
        for protocol_id in ("pb_energy_pca", "pb_rank_energy_pca"):
            with self.subTest(protocol_id=protocol_id):
                protocol = protocols[protocol_id]
                self.assertEqual(protocol["confidence"], "code_backed")
                embed = next(
                    step
                    for step in protocol["observed_representation"]["steps"]
                    if step["operation"] == "embed"
                )
                self.assertEqual(embed["method"], "pca")
                self.assertEqual(embed["dimensions"], 100)
                self.assertEqual(embed["fit_scope"], "observed_data")
                self.assertIn("100 PCs", embed["details"])
                self.assertIn("manuscript reports 30 PCs", embed["details"])

    def test_primeflow_h1_rows_use_documented_dated_cell_eval_proxy(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )
        data = yaml.safe_load((data_dir / "primeflow.yaml").read_text())
        evidence = {item["id"]: item for item in data["evidence"]}
        self.assertEqual(
            evidence["cell_eval_v070_version"]["commit"],
            "2db6b9c65498c2e801cc1cf96f2e42e65e7b5016",
        )
        protocols = {item["id"]: item for item in data["protocols"]}
        for protocol_id in (
            "vcc_des",
            "vcc_pds_l1",
            "vcc_mae",
            "vcc_pearson_delta",
            "vcc_spearman_lfc",
            "vcc_auprc",
            "vcc_spearman_effect_size",
        ):
            with self.subTest(protocol_id=protocol_id):
                self.assertEqual(protocols[protocol_id]["confidence"], "inferred")
                self.assertIn(
                    "cell_eval_v070_version", protocols[protocol_id]["evidence"]
                )
        self.assertEqual(protocols["vcc_auprc"]["metric_canonical"], "average_precision")

    def test_scdisentangle_source_tables_resolve_metric_shape_not_closed_code(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )
        data = yaml.safe_load(
            (data_dir / "mejjadScDisentangleSequentialDisentanglement2026.yaml").read_text()
        )
        protocols = {item["id"]: item for item in data["protocols"]}
        wasserstein = protocols["wasserstein_topk_de"]
        self.assertEqual(wasserstein["metric_family"], "marginal_distribution")
        pipelines = {item["id"]: item for item in data["reporting_pipelines"]}
        self.assertEqual(
            pipelines["wasserstein_topk_de__reported"]["status"], "unresolved"
        )

        mae_accuracy = protocols["norman_mae_accuracy"]
        self.assertEqual(mae_accuracy["metric_canonical"], "topk_retrieval_accuracy")
        self.assertEqual(mae_accuracy["cross_perturbation_group"], "perturbation_discrimination")
        self.assertEqual(mae_accuracy["cross_perturbation_method"], "observed_query_rank")
        self.assertEqual(mae_accuracy["perturbation_discrimination"]["distance_metric"], "mae")
        self.assertEqual(mae_accuracy["perturbation_discrimination"]["top_k"], 1)
        self.assertEqual(mae_accuracy["perturbation_discrimination"]["rank_denominator"], "not_applicable")
        self.assertEqual(
            pipelines["norman_mae_accuracy__reported"]["steps"][0]["function"],
            "mean",
        )

    def test_scarchon_marks_current_pertpy_proxy_as_inferred(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )
        data = yaml.safe_load((data_dir / "scArchon.yaml").read_text())
        evidence = {item["id"]: item for item in data["evidence"]}
        self.assertEqual(
            evidence["pertpy_current_t_test"]["commit"],
            "f7438c140ff8c21708d66a0292a807ea8441308a",
        )
        protocols = {item["id"]: item for item in data["protocols"]}
        self.assertEqual(protocols["t_test_all"]["confidence"], "inferred")
        self.assertIn("absolute gene-wise", protocols["t_test_all"]["details"])
        self.assertIn(
            "exact installed Pertpy revision remains unavailable",
            protocols["t_test_all"]["details"],
        )

    def test_dataset_aliases_resolve_without_merging_distinct_screens(self) -> None:
        identifier_map = load_dataset_identifier_map()
        expected = {
            "adamson": "adamson2016",
            "adamson_upr_corrected": "adamson2016",
            "norman": "norman2019",
            "norman19": "norman2019",
            "norman_crispra": "norman2019",
            "kang2018": "kang2018_pbmc_ifnb",
            "kang_pbmc": "kang2018_pbmc_ifnb",
            "kang_cross_cell": "kang2018_pbmc_ifnb",
            "kang_cross_patient": "kang2018_pbmc_ifnb",
            "replogle_exp6": "replogle2020_cholesterol_dna_repair_combinations",
            "replogle_exp7": "replogle2020_crispri_multiplexing",
            "replogle_exp8": "replogle2020_crispra_multiplexing",
            "replogle_rpe1": "replogle2022_rpe1_essential",
            "replogle22k562": "replogle2022_k562_essential",
            "parse_10m_pbmc_cytokine": "parse2024_pbmc_cytokines",
            "sciplex3": "srivatsan2020_sciplex3",
            "sciplex3_a549": "srivatsan2020_sciplex3",
            "sciplex3_k562": "srivatsan2020_sciplex3",
            "sciplex3_mcf7": "srivatsan2020_sciplex3",
            "srivatsan_sciplex2": "srivatsan2020_sciplex2",
            "burkhardt_openproblems": "kaggle2023_single_cell_perturbations",
            "op3": "kaggle2023_single_cell_perturbations",
            "haber_hpoly_day3": "haber2017_hpoly_infection",
            "haber_hpoly_day10": "haber2017_hpoly_infection",
            "haber_salmonella": "haber2017_salmonella_infection",
            "primary_t_cells": "zhu2025_cd4_crispri",
            "xatlas_pisces_hepg2_200": "xcell2026_pisces_hepg2",
        }
        for reported, canonical in expected.items():
            with self.subTest(reported=reported):
                self.assertEqual(
                    resolve_dataset_identifier(reported, identifier_map)["canonical"],
                    canonical,
                )

        for canonical in (
            "replogle2022_k562_essential",
            "replogle2022_k562_gwps",
            "replogle2020_cholesterol_dna_repair_combinations",
            "replogle2020_crispri_multiplexing",
            "replogle2020_crispra_multiplexing",
            "kang2018_pbmc_ifnb",
            "srivatsan2020_sciplex3",
            "srivatsan2020_sciplex2",
            "kaggle2023_single_cell_perturbations",
            "haber2017_hpoly_infection",
            "haber2017_salmonella_infection",
        ):
            with self.subTest(canonical=canonical):
                self.assertEqual(
                    resolve_dataset_identifier(canonical, identifier_map)["canonical"],
                    canonical,
                )

    def test_source_scoped_dataset_aliases_do_not_resolve_globally(self) -> None:
        identifier_map = load_dataset_identifier_map()
        compass_work_id = "lit_01M5Y5BQYY595SDGD8C277F42Q"
        self.assertEqual(
            resolve_dataset_identifier(
                "hct116", identifier_map, source_work_id=compass_work_id
            )["canonical"],
            "huang2025_xatlas_hct116",
        )
        self.assertEqual(
            resolve_dataset_identifier("hct116", identifier_map)["relation"],
            "unregistered",
        )

    def test_reconciled_dataset_schema_requires_evidence_and_valid_year(self) -> None:
        record = {
            "schema_version": 3,
            "slug": "example2025_screen",
            "short_name": "Example",
            "name": "Example 2025 screen",
            "status": "canonical",
            "source_year": 2025,
            "organism_taxonomy_ids": [9606],
            "intervention_mechanisms": ["crispri"],
            "cell_system": "Example cells",
            "originating_papers": [],
            "source_urls": ["https://example.org/source"],
            "identifiers": [{
                "identifier": "example",
                "relation": "alias_of",
                "details": "Source shorthand.",
                "evidence_urls": ["https://example.org/source"],
            }],
        }
        validate_dataset_record(record, path=Path("example.yaml"))
        validate_dataset_record(
            {**record, "slug": "stable_branded_resource"},
            path=Path("example.yaml"),
        )
        with self.assertRaisesRegex(ValueError, "four-digit year"):
            validate_dataset_record(
                {**record, "source_year": 1800}, path=Path("example.yaml")
            )
        broken = dict(record)
        broken["identifiers"] = [{
            "identifier": "example",
            "relation": "alias_of",
            "details": "Source shorthand.",
            "evidence_urls": [],
        }]
        with self.assertRaisesRegex(ValueError, "requires public evidence_urls"):
            validate_dataset_record(broken, path=Path("example.yaml"))

        with self.assertRaisesRegex(ValueError, "unknown intervention mechanisms"):
            validate_dataset_record(
                {**record, "intervention_mechanisms": ["not_a_mechanism"]},
                path=Path("example.yaml"),
            )

        for deprecated in (
            "perturbation_modalities",
            "named_subsets",
            "used_by_papers",
            "collection_id",
            "related_datasets",
        ):
            with self.subTest(deprecated=deprecated):
                with self.assertRaisesRegex(ValueError, "deprecated"):
                    validate_dataset_record(
                        {**record, deprecated: []}, path=Path("example.yaml")
                    )

    def test_dataset_collection_schema_preserves_constituent_datasets(self) -> None:
        collection = {
            "schema_version": 3,
            "record_kind": "collection",
            "slug": "example_collection",
            "short_name": "Example collection",
            "name": "Example dataset collection",
            "status": "canonical",
            "source_year": None,
            "organism_taxonomy_ids": [9606],
            "intervention_mechanisms": ["crispri"],
            "cell_system": "Several human cell lines",
            "originating_papers": [],
            "source_urls": ["https://example.org/collection"],
            "constituent_dataset_ids": ["example2025_screen"],
            "constituent_scope": "complete",
            "collection_details": "A benchmark grouping registered screens.",
        }
        validate_dataset_record(collection, path=Path("collection.yaml"))
        with self.assertRaisesRegex(ValueError, "must list its constituents"):
            validate_dataset_record(
                {**collection, "constituent_dataset_ids": []},
                path=Path("collection.yaml"),
            )
        with self.assertRaisesRegex(ValueError, "constituent_scope"):
            validate_dataset_record(
                {**collection, "constituent_scope": "unknown"},
                path=Path("collection.yaml"),
            )
        validate_dataset_record(
            {
                **collection,
                "constituent_scope": "partial",
                "constituent_dataset_ids": [],
                "collection_details": (
                    "External collection whose source members are not yet "
                    "registered locally."
                ),
            },
            path=Path("partial_collection.yaml"),
        )

        dataset_with_collection_fields = {
            **collection,
            "record_kind": "dataset",
        }
        with self.assertRaisesRegex(ValueError, "cannot declare collection fields"):
            validate_dataset_record(
                dataset_with_collection_fields,
                path=Path("dataset.yaml"),
            )

    def test_dataset_catalog_rejects_duplicate_canonical_slugs(self) -> None:
        record = {
            "schema_version": 3,
            "record_kind": "dataset",
            "slug": "duplicate2025_screen",
            "short_name": "Duplicate",
            "name": "Duplicate screen",
            "status": "canonical",
            "source_year": 2025,
            "organism_taxonomy_ids": [9606],
            "intervention_mechanisms": ["crispri"],
            "cell_system": "Example cells",
            "originating_papers": [],
            "source_urls": ["https://example.org/source"],
        }
        with tempfile.TemporaryDirectory() as directory:
            dataset_dir = Path(directory)
            for name in ("one.yaml", "two.yaml"):
                (dataset_dir / name).write_text(yaml.safe_dump(record))
            with patch("database.build.DATASET_DIR", dataset_dir):
                with self.assertRaisesRegex(ValueError, "duplicate canonical"):
                    load_dataset_identifier_map()

    def test_dataset_catalog_rejects_unknown_nested_or_mismatched_collection_members(self) -> None:
        dataset = {
            "schema_version": 3,
            "record_kind": "dataset",
            "slug": "example2025_screen",
            "short_name": "Example",
            "name": "Example screen",
            "status": "canonical",
            "source_year": 2025,
            "organism_taxonomy_ids": [9606],
            "intervention_mechanisms": ["crispri"],
            "cell_system": "Example cells",
            "originating_papers": [],
            "source_urls": ["https://example.org/source"],
        }
        collection = {
            **dataset,
            "record_kind": "collection",
            "slug": "example_collection",
            "short_name": "Collection",
            "name": "Example collection",
            "source_year": None,
            "constituent_dataset_ids": ["missing_screen"],
            "constituent_scope": "complete",
            "collection_details": "Example collection membership.",
        }
        with tempfile.TemporaryDirectory() as directory:
            dataset_dir = Path(directory)
            (dataset_dir / "dataset.yaml").write_text(yaml.safe_dump(dataset))
            (dataset_dir / "collection.yaml").write_text(yaml.safe_dump(collection))
            with patch("database.build.DATASET_DIR", dataset_dir):
                with self.assertRaisesRegex(ValueError, "unknown constituent"):
                    load_dataset_identifier_map()

            nested = {
                **collection,
                "slug": "nested_collection",
                "constituent_dataset_ids": ["example_collection"],
            }
            collection["constituent_dataset_ids"] = ["example2025_screen"]
            (dataset_dir / "collection.yaml").write_text(yaml.safe_dump(collection))
            (dataset_dir / "nested.yaml").write_text(yaml.safe_dump(nested))
            with patch("database.build.DATASET_DIR", dataset_dir):
                with self.assertRaisesRegex(ValueError, "constituents must be datasets"):
                    load_dataset_identifier_map()

            (dataset_dir / "nested.yaml").unlink()
            mismatched = {**collection, "intervention_mechanisms": ["crispr_ko"]}
            (dataset_dir / "collection.yaml").write_text(yaml.safe_dump(mismatched))
            with patch("database.build.DATASET_DIR", dataset_dir):
                with self.assertRaisesRegex(ValueError, "constituent union"):
                    load_dataset_identifier_map()

    def test_dataset_catalog_has_no_legacy_schema_records(self) -> None:
        dataset_dir = Path(__file__).resolve().parents[1] / "datasets"
        legacy = []
        for path in sorted(dataset_dir.glob("*.yaml")):
            record = yaml.safe_load(path.read_text())
            if record.get("schema_version") != 3:
                legacy.append(path.name)
        self.assertEqual(legacy, [])

    def test_migrated_dataset_metadata_is_source_level_not_context_derived(self) -> None:
        dataset_dir = Path(__file__).resolve().parents[1] / "datasets"

        def record(slug: str) -> dict:
            return yaml.safe_load((dataset_dir / f"{slug}.yaml").read_text())

        self.assertEqual(
            record("kang2018_pbmc_ifnb")["intervention_mechanisms"],
            ["cytokine_or_ligand"],
        )
        self.assertEqual(
            record("tahoe100m")["intervention_mechanisms"],
            ["small_molecule"],
        )
        self.assertEqual(
            record("wessels2023")["intervention_mechanisms"],
            ["rna_knockdown"],
        )
        self.assertEqual(
            record("frangieh2020_melanoma_perturb_citeseq")["intervention_mechanisms"],
            ["crispr_ko", "cytokine_or_ligand"],
        )
        self.assertEqual(
            record("scdeft_ibd_atlas")["intervention_mechanisms"],
            ["antibody", "small_molecule"],
        )
        self.assertEqual(record("tahoe100m")["source_year"], 2025)
        self.assertEqual(record("schiebinger_reprogramming")["source_year"], 2019)
        self.assertEqual(record("perttf_crispri_validation")["source_year"], 2026)
        self.assertEqual(
            record("cui2024_immune_dictionary")["organism_taxonomy_ids"],
            [10090],
        )
        self.assertIn(
            "prefrontal-cortex",
            record("santinha2023_mouse_brain_aav_perturbseq")["cell_system"],
        )
        for slug in ("adamson2016", "kang2018_pbmc_ifnb", "tahoe100m"):
            with self.subTest(slug=slug):
                self.assertLessEqual(len(record(slug)["source_urls"]), 2)

    def test_mechanism_projection_and_collision_override(self) -> None:
        multi_axis_ident = [
            (
                "gxe",
                {
                    "canonical": "gxe_screen",
                    "relation": "canonical",
                    "details": "",
                    "intervention_mechanisms": ["crispri", "small_molecule"],
                },
            )
        ]
        # Genetic-only context auto-projects cleanly to crispri
        mechs, comps = resolve_context_dataset_mechanisms(
            {"id": "c1", "datasets": ["gxe"], "intervention_compositions": [{"genetic": 1}]},
            multi_axis_ident,
            is_single_dataset_context=True,
            path=Path("example.yaml"),
        )
        self.assertEqual(mechs, ["crispri"])
        self.assertEqual(comps, [{"crispri": 1}])

        # Composed gene x drug context auto-projects to crispri + small_molecule
        mechs, comps = resolve_context_dataset_mechanisms(
            {
                "id": "c2",
                "datasets": ["gxe"],
                "intervention_compositions": [{"genetic": 1, "chemical": 1}],
            },
            multi_axis_ident,
            is_single_dataset_context=True,
            path=Path("example.yaml"),
        )
        self.assertEqual(mechs, ["crispri", "small_molecule"])
        self.assertEqual(comps, [{"crispri": 1, "small_molecule": 1}])

        # Same-kind collision requires explicit context-level override
        colliding_ident = [
            (
                "dual_genetic",
                {
                    "canonical": "dual_genetic",
                    "relation": "canonical",
                    "details": "",
                    "intervention_mechanisms": ["crispri", "crispra"],
                },
            )
        ]
        with self.assertRaisesRegex(ValueError, "multiple 'genetic' mechanisms"):
            resolve_context_dataset_mechanisms(
                {
                    "id": "c3",
                    "datasets": ["dual_genetic"],
                    "intervention_compositions": [{"genetic": 1}],
                },
                colliding_ident,
                is_single_dataset_context=True,
                path=Path("example.yaml"),
            )

        # Valid explicit override resolves collision
        mechs, comps = resolve_context_dataset_mechanisms(
            {
                "id": "c4",
                "datasets": ["dual_genetic"],
                "intervention_compositions": [{"genetic": 1}],
                "dataset_selections": {
                    "dual_genetic": {
                        "subset_scope": "selected",
                        "subset_details": "CRISPRi arm only.",
                        "intervention_mechanism_compositions": [{"crispri": 1}],
                    }
                },
            },
            colliding_ident,
            is_single_dataset_context=True,
            path=Path("example.yaml"),
        )
        self.assertEqual(mechs, ["crispri"])
        self.assertEqual(comps, [{"crispri": 1}])

        # Override projecting to wrong parent kind fails validation
        with self.assertRaisesRegex(ValueError, "absent from intervention_compositions"):
            resolve_context_dataset_mechanisms(
                {
                    "id": "c5",
                    "datasets": ["dual_genetic"],
                    "intervention_compositions": [{"genetic": 2}],
                    "dataset_selections": {
                        "dual_genetic": {
                            "subset_scope": "complete",
                            "intervention_mechanism_compositions": [{"crispri": 1}],
                        }
                    },
                },
                colliding_ident,
                is_single_dataset_context=True,
                path=Path("example.yaml"),
            )

        # Fallback non-screen dataset exposes curated mechanism with empty compositions
        fallback_ident = [
            (
                "ref",
                {
                    "canonical": "ref_ds",
                    "relation": "canonical",
                    "details": "",
                    "intervention_mechanisms": ["unperturbed_reference"],
                },
            )
        ]
        mechs, comps = resolve_context_dataset_mechanisms(
            {"id": "c6", "datasets": ["ref"], "intervention_compositions": [{"chemical": 1}]},
            fallback_ident,
            is_single_dataset_context=True,
            path=Path("example.yaml"),
        )
        self.assertEqual(mechs, ["unperturbed_reference"])
        self.assertEqual(comps, [])

    def test_explicit_evaluation_subsets_are_structured(self) -> None:
        record_dir = Path(__file__).resolve().parents[1] / "records"
        cases = {
            "burkhardtOpenProblemsSingleCell2023.yaml": {
                "open_problems_masked_cell_types": "kaggle2023_single_cell_perturbations",
            },
            "cpa.yaml": {
                "sciplex3_unseen_high_dose": "srivatsan2020_sciplex3",
                "chemcpa_partially_seen_compound": "srivatsan2020_sciplex3",
                "chemcpa_unseen_compound": "srivatsan2020_sciplex3",
            },
            "cellflow.yaml": {
                "sciplex3_unseen_compound": "srivatsan2020_sciplex3",
            },
            "scpram.yaml": {
                "kaggle_belinostat_unseen_donor": "kaggle2023_single_cell_perturbations",
            },
        }
        for file_name, contexts in cases.items():
            record = yaml.safe_load((record_dir / file_name).read_text())
            by_id = {item["id"]: item for item in record["contexts"]}
            for context_id, dataset_id in contexts.items():
                with self.subTest(file_name=file_name, context_id=context_id):
                    selection = by_id[context_id]["dataset_selections"][dataset_id]
                    self.assertEqual(selection["subset_scope"], "selected")
                    self.assertNotIn("subset_ids", selection)
                    self.assertTrue(selection["subset_details"].strip())

    def test_structured_dataset_selections_validate_and_flatten(self) -> None:
        context = {
            "id": "subset",
            "datasets": ["canonical", "canonical_alias"],
            "dataset_selections": {
                "canonical": {
                    "subset_scope": "selected",
                    "subset_details": "Donor D2 observations.",
                },
                "canonical_alias": {
                    "subset_scope": "selected",
                    "subset_details": "High-dose observations only.",
                },
            },
            "intervention_compositions": [{"genetic": 1}],
            "target_context_data": "perturbation_responses_available",
            "evidence": ["metric"],
        }
        validate_context(
            context,
            path=Path("example.yaml"),
            dataset_ids={"canonical", "canonical_alias"},
        )
        identifier_map = {
            identifier: {
                "canonical": "canonical",
                "relation": "canonical" if identifier == "canonical" else "alias_of",
                "details": "test",
                "intervention_mechanisms": ["crispri"],
            }
            for identifier in ("canonical", "canonical_alias")
        }
        validate_context_dataset_selections(
            context,
            identifier_map=identifier_map,
            source_work_id="work",
            path=Path("example.yaml"),
        )
        identities = [
            (identifier, resolve_dataset_identifier(identifier, identifier_map))
            for identifier in context["datasets"]
        ]
        self.assertEqual(
            context_dataset_selection(context, identities, path=Path("example.yaml")),
            ("selected", "Donor D2 observations. | High-dose observations only."),
        )

        collection_context = {
            **context,
            "datasets": ["canonical"],
            "dataset_selections": {
                "canonical": {
                    "subset_scope": "selected",
                    "reported_identifier": "source_member_label",
                    "subset_details": "One constituent only.",
                }
            },
        }
        validate_context(collection_context, path=Path("example.yaml"))
        self.assertEqual(
            context_dataset_identity(collection_context, [identities[0]]),
            (
                "source_member_label",
                "contextual_label",
                "Source-reported label for the selected constituent or subset; "
                "it is not an alias of the enclosing collection.",
            ),
        )

        conflicting = {
            **context,
            "dataset_selections": {
                **context["dataset_selections"],
                "canonical_alias": {"subset_scope": "complete"},
            },
        }
        with self.assertRaisesRegex(ValueError, "conflicting subset_scope"):
            context_dataset_selection(
                conflicting, identities, path=Path("example.yaml")
            )

    def test_dataset_selection_rejects_invalid_or_mixed_sources(self) -> None:
        base = {
            "id": "subset",
            "datasets": ["canonical"],
            "intervention_compositions": [{"genetic": 1}],
            "target_context_data": "perturbation_responses_available",
            "evidence": ["metric"],
        }
        with self.assertRaisesRegex(ValueError, "requires subset_details"):
            validate_context(
                {
                    **base,
                    "dataset_selections": {
                        "canonical": {"subset_scope": "selected"}
                    },
                },
                path=Path("example.yaml"),
            )
        with self.assertRaisesRegex(ValueError, "cannot mix"):
            validate_context(
                {
                    **base,
                    "dataset_subsets": {"canonical": "Legacy selection"},
                    "dataset_selections": {
                        "canonical": {
                            "subset_scope": "selected",
                            "subset_details": "Structured selection",
                        }
                    },
                },
                path=Path("example.yaml"),
            )

    def test_dataset_identifiers_form_a_controlled_vocabulary(self) -> None:
        registered = set(load_dataset_identifier_map())
        provisional = load_provisional_dataset_ids()
        self.assertFalse(registered & provisional)

        controlled = registered | provisional
        validate_context(
            {
                "id": "registered",
                "datasets": ["norman2019"],
                "intervention_compositions": [{"genetic": 1}],
                "target_context_data": "perturbation_responses_available",
                "evidence": ["metric"],
            },
            path=Path("example.yaml"),
            dataset_ids=controlled,
        )
        validate_context(
            {
                "id": "subset",
                "datasets": ["xatlas_pisces_hepg2_200"],
                "dataset_subsets": {
                    "xatlas_pisces_hepg2_200": "200 held-out perturbations"
                },
                "intervention_compositions": [{"genetic": 1}],
                "target_context_data": "perturbation_responses_available",
                "evidence": ["metric"],
            },
            path=Path("example.yaml"),
            dataset_ids=controlled,
        )
        validate_context(
            {
                "id": "provisional",
                "datasets": ["afriat"],
                "intervention_compositions": [{"biological": 1}],
                "target_context_data": "controls_only",
                "evidence": ["metric"],
            },
            path=Path("example.yaml"),
            dataset_ids=controlled,
        )
        with self.assertRaisesRegex(ValueError, "outside the controlled vocabulary"):
            validate_context(
                {
                    "id": "unknown",
                    "datasets": ["brand_new_unregistered_dataset"],
                    "intervention_compositions": [{"biological": 1}],
                    "target_context_data": "controls_only",
                    "evidence": ["metric"],
                },
                path=Path("example.yaml"),
                dataset_ids=controlled,
            )

    def test_only_evidence_limited_dataset_identifiers_remain_provisional(self) -> None:
        provisional = load_provisional_dataset_ids()
        self.assertEqual(
            provisional,
            {
                "otf",
                "grnpfn_combination_screens",
                "wfr_mfm_synthetic_perturbations",
                "replogle2022_k562_unspecified",
                "stamp_prjna609688_k562",
            },
        )
        identifier_map = load_dataset_identifier_map()
        for identifier in provisional:
            with self.subTest(identifier=identifier):
                self.assertEqual(
                    resolve_dataset_identifier(identifier, identifier_map)["relation"],
                    "provisional",
                )

    def test_reconciled_source_labels_remain_visible_in_generated_contexts(self) -> None:
        contexts_path = Path(__file__).resolve().parents[2] / "data" / "protocol_contexts.csv"
        with contexts_path.open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        expected = {
            "scPerb__zheng_pbmc_ifnb_unseen_cell_type": ("pbmc_zheng", "alias_of"),
        }
        for context_id, identity in expected.items():
            matching = [row for row in rows if row["context_id"] == context_id]
            self.assertTrue(matching, context_id)
            self.assertEqual(
                {(row["dataset_reported"], row["dataset_identity_relation"]) for row in matching},
                {identity},
            )

    def test_generic_replogle_k562_labels_are_resolved_paper_by_paper(self) -> None:
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )
        expected_contexts = {
            "liBenchmarkingAIModels2025.yaml": "replogle_k562_unseen_gene",
            "prescribe.yaml": "k562_unseen_gene",
            "x-pert.yaml": "k562_unseen_gene",
        }
        for file_name, context_id in expected_contexts.items():
            with self.subTest(file_name=file_name):
                data = yaml.safe_load((data_dir / file_name).read_text())
                context = next(
                    item for item in data["contexts"] if item["id"] == context_id
                )
                self.assertEqual(context["datasets"], ["replogle2022_k562_essential"])
                evidence_text = " ".join(
                    str(item.get("excerpt", "")) for item in data["evidence"]
                )
                self.assertIn("Replogle2022_K562", evidence_text)

    def test_control_reference_variants_collapse_only_in_visible_matrix(self) -> None:
        base = {
            "feature_set": "DEG-significance",
            "feature_k": 50,
            "ranking_equivalence_family": "pooled-pearson",
            "population": "DE",
            "space": "GEX",
        }

        self.assertEqual(
            matrix_column({**base, "centering": "control-ratio"}),
            matrix_column({**base, "centering": "control-centered"}),
        )

    def test_all_feature_set_never_receives_a_top_k_bin(self) -> None:
        protocol = {
            "feature_set": "All",
            "feature_k": 8561,
            "centering": "control-centered",
            "ranking_equivalence_family": "recall",
            "population": "DE",
            "space": "GEX",
            "de_object": "class",
            "de_evidence": "mixed",
            "de_calling": "threshold",
        }
        self.assertEqual(
            matrix_column(protocol),
            "recall | DE | control-centered | All | GEX | "
            "object:class | evidence:mixed | calling:threshold",
        )

    def test_nondefault_evaluation_sampling_is_visible(self) -> None:
        base = {
            "feature_set": "All",
            "centering": "control-centered",
            "ranking_equivalence_family": "recall",
            "population": "DE",
            "space": "GEX",
            "de_object": "class",
            "de_evidence": "mixed",
            "de_calling": "threshold",
        }
        self.assertNotIn(
            "sampling:",
            matrix_column({**base, "evaluation_sampling": "all_pairs"}),
        )
        self.assertIn(
            "sampling:non_de_downsampled",
            matrix_column(
                {**base, "evaluation_sampling": "non_de_downsampled"}
            ),
        )

    def test_feature_weighting_defaults_to_uniform(self) -> None:
        protocol = {
            "id": "mse",
            "contexts": ["example"],
            "population": "PBULK",
            "centering": "uncentered",
            "feature_set": "All",
            "space": "GEX",
            "metric_reported": "MSE",
            "metric_canonical": "mse",
            "ranking_equivalence_family": "squared-error",
            "post_metric_status": "not_applicable",
            "evidence": ["metric"],
            "confidence": "explicit",
        }
        validate_protocol(
            protocol,
            path=Path("example.yaml"),
            context_ids={"example"},
            evidence_ids={"metric"},
        )
        with self.assertRaisesRegex(ValueError, "invalid feature weighting"):
            validate_protocol(
                {**protocol, "weighting": "none"},
                path=Path("example.yaml"),
                context_ids={"example"},
                evidence_ids={"metric"},
            )

    def test_cross_perturbation_taxonomy_is_visible_in_matrix_column(self) -> None:
        self.assertEqual(
            matrix_column(
                {
                    "feature_set": "HVG",
                    "feature_k": 2000,
                    "centering": "control-logfc",
                    "ranking_equivalence_family": "adjusted-rand-index",
                    "population": "PBULK",
                    "space": "GEX",
                    "cross_perturbation_group": "relational_structure",
                    "cross_perturbation_method": "cluster_agreement",
                }
            ),
            "adjusted-rand-index | PBULK | control-centered | HVG-K>1000 | GEX | "
            "cross:relational_structure:cluster_agreement",
        )

    def test_hit_retrieval_taxonomy_is_visible_in_matrix_column(self) -> None:
        self.assertEqual(
            matrix_column(
                {
                    "feature_set": "Curated",
                    "centering": "control-centered",
                    "ranking_equivalence_family": "recall-at-budget",
                    "population": "PBULK",
                    "space": "BIO",
                    "cross_perturbation_group": "hit_retrieval",
                    "cross_perturbation_method": "hit_ranking",
                    "hit_target": "gene_set_upregulation",
                }
            ),
            "recall-at-budget | PBULK | control-centered | Curated | BIO | "
            "cross:hit_retrieval:hit_ranking | target:gene_set_upregulation",
        )

    def test_error_variants_use_mse_and_mae_in_visible_matrix(self) -> None:
        base = {
            "feature_set": "All",
            "centering": "uncentered",
            "population": "PBULK",
            "space": "GEX",
        }

        for family in (
            "l2-distance",
            "mean-per-perturbation-rmse",
            "pooled-squared-error",
            "squared-error",
        ):
            with self.subTest(family=family):
                self.assertEqual(
                    matrix_column({**base, "ranking_equivalence_family": family}),
                    "MSE | PBULK | uncentered | All | GEX",
                )

        self.assertEqual(
            matrix_column({**base, "ranking_equivalence_family": "absolute-error"}),
            "MAE | PBULK | uncentered | All | GEX",
        )

    def test_mean_and_variance_population_summaries_remain_distinct(self) -> None:
        base = {
            "feature_set": "HVG",
            "feature_k": 2000,
            "centering": "uncentered",
            "space": "GEX",
            "ranking_equivalence_family": "squared-pearson",
        }

        self.assertEqual(
            matrix_column({**base, "population": "PBULK"}),
            "squared-pearson | PBULK | uncentered | HVG-K>1000 | GEX",
        )
        self.assertEqual(
            matrix_column({**base, "population": "VAR"}),
            "squared-pearson | VAR | uncentered | HVG-K>1000 | GEX",
        )

    def test_biological_interventions_are_valid(self) -> None:
        for modality in ("cytokine", "other"):
            validate_context(
                {
                    "id": modality,
                    "datasets": [f"{modality}_dataset"],
                    "intervention_compositions": [{"biological": 1}],
                    "target_context_data": "controls_only",
                    "evidence": ["metric"],
                },
                path=Path("example.yaml"),
            )

    def test_context_evaluation_sampling_is_controlled(self) -> None:
        base = {
            "id": "example",
            "datasets": ["example_dataset"],
            "intervention_compositions": [{"genetic": 1}],
            "target_context_data": "perturbation_responses_available",
            "evidence": ["metric"],
        }
        for sampling in ("all_pairs", "non_de_downsampled"):
            validate_context(
                {**base, "evaluation_sampling": sampling},
                path=Path("example.yaml"),
            )
        with self.assertRaisesRegex(ValueError, "invalid evaluation_sampling"):
            validate_context(
                {**base, "evaluation_sampling": "balanced"},
                path=Path("example.yaml"),
            )
        with self.assertRaisesRegex(ValueError, "requires details"):
            validate_context(
                {**base, "evaluation_sampling": "other"},
                path=Path("example.yaml"),
            )

    def test_ranking_equivalence_families_are_canonicalized_safely(self) -> None:
        metrics = v3_load_registries()
        data_dir = (
            Path(__file__).resolve().parents[1]
            / "records"
        )
        deprecated = {
            "class-f1",
            "class-precision",
            "class-recall",
            "direction-accuracy",
            "sign-agreement",
            "direction-error",
            "opposite-direction-fraction",
            "retrieval-rank-rmse",
            "transposed-retrieval-rank-euclidean",
            "transposed-retrieval-rank-rmse",
            "transposed-retrieval-rank-l1",
            "transposed-retrieval-rank-manhattan",
            "transposed-retrieval-rank-weighted-mse",
            "transposed-retrieval-rank-weighted-pearson",
            "weighted-r2",
            "weighted-squared-error",
            "MSE",
            "MAE",
            "retrieval-rank-MSE",
            "retrieval-rank-MAE",
            "transposed-retrieval-rank-MSE",
            "transposed-retrieval-rank-MAE",
        }
        families = {}
        for path in data_dir.glob("*.yaml"):
            data = yaml.safe_load(path.read_text())
            for protocol in data["protocols"]:
                self.assertNotIn("ranking_equivalence_family", protocol)
                families[(data["paper"]["citekey"], protocol["id"])] = (
                    v3_derive_wide_display_family(
                        protocol, metrics[protocol["metric_canonical"]]
                    )
                )
        self.assertFalse(deprecated & set(families.values()))
        self.assertEqual(
            families[("attentionPert", "opposite_direction_top20_de")],
            "direction-concordance",
        )
        self.assertEqual(
            families[("sbb", "pds_wmse")],
            "transposed-retrieval-rank-mse",
        )

    def test_context_rejects_grouped_dataset_placeholder(self) -> None:
        with self.assertRaisesRegex(ValueError, "grouped dataset placeholders"):
            validate_context(
                {
                    "id": "suite",
                    "datasets": ["perturbench_benchmark_suite"],
                    "intervention_compositions": [{"genetic": 1}, {"chemical": 1}],
                    "composition_reporting": "pooled",
                    "target_context_data": "perturbation_responses_available",
                    "evidence": ["metric"],
                },
                path=Path("example.yaml"),
            )

    def test_normalization_and_aggregation_order_is_preserved(self) -> None:
        steps = [
            {
                "operation": "aggregation",
                "unit": "perturbation",
                "function": "mean",
                "evidence": ["metric"],
                "confidence": "explicit",
            },
            {
                "operation": "baseline_normalization",
                "reference_scope": ["metric"],
                "negative_reference": "training_perturbation_mean",
                "positive_reference": "theoretical_optimum",
                "formula": "fraction_of_reference_gap",
                "orientation": "higher_is_better",
                "clipping": "lower",
                "clip_lower": 0,
                "invalid_case_handling": "not_applicable",
                "evidence": ["calibration"],
                "confidence": "explicit",
            },
            {
                "operation": "aggregation",
                "unit": "metric",
                "function": "mean",
                "evidence": ["summary"],
                "confidence": "explicit",
            },
        ]

        validate_post_metric_steps(
            steps,
            path=Path("example.yaml"),
            protocol_id="example",
            evidence_ids=EVIDENCE_IDS,
        )

        self.assertEqual(
            post_metric_summary(steps),
            "aggregate:perturbation:mean > "
            "normalize:metric:fraction_of_reference_gap > "
            "aggregate:metric:mean",
        )

    def test_step_evidence_is_globalized_for_public_table(self) -> None:
        steps = [
            {
                "operation": "aggregation",
                "unit": "perturbation",
                "function": "median",
                "evidence": ["summary"],
                "confidence": "code_backed",
            }
        ]

        public = public_post_metric_steps(steps, citekey="paper")

        self.assertEqual(public[0]["evidence"], ["paper__summary"])
        self.assertEqual(steps[0]["evidence"], ["summary"])

    def test_equal_weight_mean_must_be_explicit(self) -> None:
        self.assertEqual(
            UNWEIGHTED_AGGREGATION_FUNCTIONS,
            {"mean", "median", "sum", "mean_rank", "median_rank"},
        )
        # Unweighted aggregation functions omit weight_source and [uniform] in summary
        for fn in sorted(UNWEIGHTED_AGGREGATION_FUNCTIONS):
            step = {
                "operation": "aggregation",
                "unit": "perturbation",
                "function": fn,
                "evidence": ["summary"],
                "confidence": "explicit",
            }
            if fn in {"mean_rank", "median_rank"}:
                step["tie_handling"] = "average_rank"
            validate_post_metric_steps(
                [step],
                path=Path("example.yaml"),
                protocol_id="example",
                evidence_ids=EVIDENCE_IDS,
            )
            self.assertEqual(post_metric_summary([step]), f"aggregate:perturbation:{fn}")
            self.assertNotIn("[uniform]", post_metric_summary([step]))

            # Every unweighted function rejects weight_source (including "uniform")
            for forbidden_ws in ("uniform", "cell_count"):
                with self.subTest(fn=fn, forbidden_ws=forbidden_ws):
                    with self.assertRaisesRegex(
                        ValueError, "unweighted function .* cannot set weight_source"
                    ):
                        validate_post_metric_steps(
                            [{**step, "weight_source": forbidden_ws}],
                            path=Path("example.yaml"),
                            protocol_id="example",
                            evidence_ids=EVIDENCE_IDS,
                        )

        # weighted_mean requires a valid weight_source in AGGREGATION_WEIGHT_SOURCES
        for invalid_ws in (None, "uniform", "bogus"):
            bad_weighted = {
                "operation": "aggregation",
                "unit": "perturbation",
                "function": "weighted_mean",
                "evidence": ["summary"],
                "confidence": "explicit",
            }
            if invalid_ws is not None:
                bad_weighted["weight_source"] = invalid_ws
            with self.subTest(invalid_ws=invalid_ws):
                with self.assertRaisesRegex(
                    ValueError, "weighted_mean requires weight_source"
                ):
                    validate_post_metric_steps(
                        [bad_weighted],
                        path=Path("example.yaml"),
                        protocol_id="example",
                        evidence_ids=EVIDENCE_IDS,
                    )

        for valid_ws in sorted(AGGREGATION_WEIGHT_SOURCES):
            weighted_step = {
                "operation": "aggregation",
                "unit": "perturbation",
                "function": "weighted_mean",
                "weight_source": valid_ws,
                "evidence": ["summary"],
                "confidence": "explicit",
            }
            if valid_ws == "other":
                weighted_step["details"] = "Custom weighting scheme."
            validate_post_metric_steps(
                [weighted_step],
                path=Path("example.yaml"),
                protocol_id="example",
                evidence_ids=EVIDENCE_IDS,
            )
            self.assertEqual(
                post_metric_summary([weighted_step]),
                f"aggregate:perturbation:weighted_mean[{valid_ws}]",
            )

    def test_fraction_of_gap_requires_positive_reference(self) -> None:
        with self.assertRaisesRegex(ValueError, "requires positive_reference"):
            validate_post_metric_steps(
                [
                    {
                        "operation": "baseline_normalization",
                        "reference_scope": ["perturbation"],
                        "negative_reference": "no_change",
                        "formula": "fraction_of_reference_gap",
                        "orientation": "lower_is_better",
                        "clipping": "none",
                        "invalid_case_handling": "exclude",
                        "evidence": ["calibration"],
                        "confidence": "explicit",
                    }
                ],
                path=Path("example.yaml"),
                protocol_id="example",
                evidence_ids=EVIDENCE_IDS,
            )

    def test_fraction_of_gap_is_higher_is_better(self) -> None:
        with self.assertRaisesRegex(ValueError, "must be higher_is_better"):
            validate_post_metric_steps(
                [
                    {
                        "operation": "baseline_normalization",
                        "reference_scope": ["perturbation"],
                        "negative_reference": "no_change",
                        "positive_reference": "technical_duplicate",
                        "formula": "fraction_of_reference_gap",
                        "orientation": "lower_is_better",
                        "clipping": "none",
                        "invalid_case_handling": "exclude",
                        "evidence": ["calibration"],
                        "confidence": "explicit",
                    }
                ],
                path=Path("example.yaml"),
                protocol_id="example",
                evidence_ids=EVIDENCE_IDS,
            )

    def test_other_requires_exact_details(self) -> None:
        with self.assertRaisesRegex(ValueError, "controlled value 'other' requires details"):
            validate_post_metric_steps(
                [
                    {
                        "operation": "baseline_normalization",
                        "reference_scope": ["other"],
                        "negative_reference": "other",
                        "formula": "other",
                        "orientation": "higher_is_better",
                        "clipping": "other",
                        "invalid_case_handling": "other",
                        "evidence": ["calibration"],
                        "confidence": "explicit",
                    }
                ],
                path=Path("example.yaml"),
                protocol_id="example",
                evidence_ids=EVIDENCE_IDS,
            )

    def test_post_metric_step_rejects_unknown_evidence(self) -> None:
        with self.assertRaisesRegex(ValueError, "unknown evidence"):
            validate_post_metric_steps(
                [
                    {
                        "operation": "aggregation",
                        "unit": "perturbation",
                        "function": "median",
                        "evidence": ["missing"],
                        "confidence": "explicit",
                    }
                ],
                path=Path("example.yaml"),
                protocol_id="example",
                evidence_ids=EVIDENCE_IDS,
            )

    def test_cross_metric_summary_links_atomic_protocols(self) -> None:
        summary = {
            "id": "overall",
            "label": "Overall score",
            "inputs": ["des", "pds", "mae"],
            "post_metric_steps": [
                {
                    "operation": "aggregation",
                    "unit": "metric",
                    "function": "mean",
                    "evidence": ["summary"],
                    "confidence": "explicit",
                }
            ],
            "evidence": ["summary"],
            "confidence": "explicit",
        }

        validate_summary(
            summary,
            path=Path("example.yaml"),
            protocol_ids={"des", "pds", "mae"},
            evidence_ids=EVIDENCE_IDS,
        )

    def test_post_metric_status_distinguishes_review_states(self) -> None:
        self.assertEqual(
            post_metric_status(
                {"id": "global", "post_metric_status": "not_applicable"},
                path=Path("example.yaml"),
            ),
            "not_applicable",
        )
        self.assertEqual(
            post_metric_status(
                {"id": "missing", "post_metric_status": "unresolved"},
                path=Path("example.yaml"),
            ),
            "unresolved",
        )
        self.assertEqual(
            post_metric_status(
                {
                    "id": "unreleased",
                    "post_metric_status": "not_publicly_documented",
                },
                path=Path("example.yaml"),
            ),
            "not_publicly_documented",
        )
        with self.assertRaisesRegex(ValueError, "requires post_metric_status"):
            post_metric_status({"id": "blank"}, path=Path("example.yaml"))

    def test_steps_imply_encoded_post_metric_status(self) -> None:
        self.assertEqual(
            post_metric_status(
                {
                    "id": "mean",
                    "post_metric_steps": [
                        {
                            "operation": "aggregation",
                            "unit": "perturbation",
                            "function": "mean",
                            "evidence": ["metric"],
                            "confidence": "explicit",
                        }
                    ],
                },
                path=Path("example.yaml"),
                ),
            "encoded",
        )

    def test_v3_validate_feature_weighting_enforces_scheme_and_keys(self) -> None:
        self.assertEqual(V3_WEIGHTING_SCHEMES, {"unweighted", "weighted"})
        self.assertEqual(
            V3_WEIGHT_SOURCES,
            {"de_statistic", "effect_magnitude", "variance_ratio", "other"},
        )

        # Valid unweighted
        v3_validate_feature_weighting(
            {"scheme": "unweighted"}, path=Path("example.yaml"), protocol_id="p1"
        )

        # Reject non-mapping and legacy weighting key
        with self.assertRaisesRegex(ValueError, "must be a mapping"):
            v3_validate_feature_weighting(
                "unweighted", path=Path("example.yaml"), protocol_id="p1"
            )
        with self.assertRaisesRegex(ValueError, "retired key feature_weighting.weighting"):
            v3_validate_feature_weighting(
                {"weighting": "uniform"}, path=Path("example.yaml"), protocol_id="p1"
            )
        with self.assertRaisesRegex(ValueError, "invalid feature_weighting.scheme"):
            v3_validate_feature_weighting(
                {"scheme": "uniform"}, path=Path("example.yaml"), protocol_id="p1"
            )

        # Reject extra keys on scheme: unweighted
        for extra_key, extra_val in (
            ("weight_source", "de_statistic"),
            ("details", "Should be rejected"),
            ("transform", "none"),
        ):
            with self.subTest(extra_key=extra_key):
                with self.assertRaisesRegex(
                    ValueError, "unweighted protocol .* cannot set feature_weighting keys"
                ):
                    v3_validate_feature_weighting(
                        {"scheme": "unweighted", extra_key: extra_val},
                        path=Path("example.yaml"),
                        protocol_id="p1",
                    )

        # Valid weighted schemes (including optional details) and matrix_column formatting
        metrics = v3_load_registries()
        for source in sorted(V3_WEIGHT_SOURCES):
            weighted_block = {
                "scheme": "weighted",
                "weight_source": source,
                "reference_population": "control",
                "data": "observed",
                "transform": "normalized squared t-statistic",
                "details": "Explicit weighting details.",
            }
            v3_validate_feature_weighting(
                weighted_block, path=Path("example.yaml"), protocol_id="p1"
            )
            proto = {
                "observed_representation": {
                    "output": {"population": "pseudobulk", "space": "gene_expression"},
                    "steps": [],
                },
                "comparison_features": {
                    "feature_set": "all",
                    "target_gene_policy": {"policy": "ordinary"},
                },
                "feature_weighting": weighted_block,
                "reference_population": "control",
                "metric_canonical": "mse",
                "comparison_axis": "across_features_per_condition",
            }
            col = v3_matrix_column(proto, metrics["mse"])
            self.assertIn(f"__weighted-{source}__mse", col)

        # Missing required keys on scheme: weighted
        base_weighted = {
            "scheme": "weighted",
            "weight_source": "de_statistic",
            "reference_population": "control",
            "data": "observed",
            "transform": "squared",
        }
        for req_key in ("weight_source", "reference_population", "data", "transform"):
            incomplete = {k: v for k, v in base_weighted.items() if k != req_key}
            with self.subTest(missing_key=req_key):
                with self.assertRaisesRegex(ValueError, "feature_weighting missing"):
                    v3_validate_feature_weighting(
                        incomplete, path=Path("example.yaml"), protocol_id="p1"
                    )

        # Unsupported key, invalid weight_source, or blank string fields on scheme: weighted
        with self.assertRaisesRegex(ValueError, "unsupported keys"):
            v3_validate_feature_weighting(
                {**base_weighted, "unknown_key": 1},
                path=Path("example.yaml"),
                protocol_id="p1",
            )
        with self.assertRaisesRegex(ValueError, "invalid weight_source"):
            v3_validate_feature_weighting(
                {**base_weighted, "weight_source": "continuous_DE"},
                path=Path("example.yaml"),
                protocol_id="p1",
            )
        for text_key in ("reference_population", "data", "transform"):
            with self.assertRaisesRegex(ValueError, "must be a non-empty string"):
                v3_validate_feature_weighting(
                    {**base_weighted, text_key: "   "},
                    path=Path("example.yaml"),
                    protocol_id="p1",
                )

    def test_gene_other_stat_and_single_cell_matrix_column_disambiguation(self) -> None:
        self.assertEqual(
            V3_GENE_OTHER_STATS, {"skewness", "excess_kurtosis", "zero_count"}
        )
        metrics = v3_load_registries()

        def make_stat_rep(stat: str | None, *, include_step: bool = True) -> dict:
            steps = []
            if include_step:
                step: dict = {"operation": "compute_gene_other_stat"}
                if stat is not None:
                    step["statistic"] = stat
                steps.append(step)
            return {
                "input_state": {
                    "population": "single_cell",
                    "space": "gene_expression",
                    "expression_scale": "log_expression",
                },
                "steps": steps,
                "output": {"population": "gene_other_stat", "space": "gene_expression"},
                "pipeline_completeness": "complete",
                "evidence": ["metric"],
            }

        def make_stat_protocol(obs_stat: str, pred_stat: str) -> dict:
            return {
                "id": f"rel_mae_{obs_stat}",
                "contexts": ["ctx"],
                "observed_representation": make_stat_rep(obs_stat),
                "predicted_representation": make_stat_rep(pred_stat),
                "comparison_features": {
                    "feature_set": "all",
                    "target_gene_policy": {
                        "policy": "ordinary",
                        "confidence": "explicit",
                        "evidence": ["metric"],
                        "details": "All genes scored.",
                    },
                },
                "feature_weighting": {"scheme": "unweighted"},
                "metric_family": "centroid",
                "metric_reported": f"Relative MAE ({obs_stat})",
                "metric_canonical": "relative_mae",
                "comparison_axis": "across_features_per_condition",
                "reference_population": "none",
                "code_review": {
                    "outcome": "no_verifiable_code",
                    "details": "Unit test fixture.",
                },
                "evidence": ["metric"],
                "confidence": "explicit",
            }

        # Valid statistics pass and produce distinct matrix columns
        cols = {}
        for stat in sorted(V3_GENE_OTHER_STATS):
            proto = make_stat_protocol(stat, stat)
            v3_validate_protocol(
                proto,
                path=Path("example.yaml"),
                context_ids={"ctx"},
                evidence_ids=EVIDENCE_IDS,
                metrics=metrics,
            )
            cols[stat] = v3_matrix_column(proto, metrics["relative_mae"])
            self.assertEqual(
                cols[stat],
                f"gene_other_stat__{stat}__gene_expression__uncentered__all__target-ordinary__unweighted__relative-mae",
            )
        self.assertNotEqual(cols["skewness"], cols["excess_kurtosis"])
        self.assertEqual(len(set(cols.values())), 3)

        # Missing compute_gene_other_stat when output population is gene_other_stat
        with self.assertRaisesRegex(
            ValueError, "output population 'gene_other_stat' requires a compute_gene_other_stat step"
        ):
            v3_validate_representation(
                make_stat_rep(None, include_step=False),
                path=Path("example.yaml"),
                owner="observed",
                evidence_ids=EVIDENCE_IDS,
            )

        # Invalid statistic or unsupported keys on compute_gene_other_stat
        for bad_stat in (None, "variance", "mean", "kurtosis"):
            with self.assertRaisesRegex(
                ValueError, "compute_gene_other_stat invalid statistic"
            ):
                v3_validate_representation(
                    make_stat_rep(bad_stat),
                    path=Path("example.yaml"),
                    owner="observed",
                    evidence_ids=EVIDENCE_IDS,
                )
        bad_extra_rep = make_stat_rep("skewness")
        bad_extra_rep["steps"][0]["extra"] = True
        with self.assertRaisesRegex(
            ValueError, "compute_gene_other_stat has unsupported keys"
        ):
            v3_validate_representation(
                bad_extra_rep,
                path=Path("example.yaml"),
                owner="observed",
                evidence_ids=EVIDENCE_IDS,
            )

        # Mismatched observed vs predicted statistic fails v3_validate_protocol
        with self.assertRaisesRegex(
            ValueError, "observed and predicted compute_gene_other_stat statistics differ"
        ):
            v3_validate_protocol(
                make_stat_protocol("skewness", "excess_kurtosis"),
                path=Path("example.yaml"),
                context_ids={"ctx"},
                evidence_ids=EVIDENCE_IDS,
                metrics=metrics,
            )

        # single_cell marginal vs joint disambiguation in v3_matrix_column
        sc_base = {
            "observed_representation": {
                "output": {"population": "single_cell", "space": "gene_expression"},
                "steps": [],
            },
            "comparison_features": {
                "feature_set": "hvg",
                "k": 2000,
                "target_gene_policy": {"policy": "ordinary"},
            },
            "feature_weighting": {"scheme": "unweighted"},
            "reference_population": "none",
            "metric_canonical": "wasserstein_1",
            "comparison_axis": "across_cells_and_features_per_condition",
        }
        col_marginal = v3_matrix_column(
            {**sc_base, "metric_family": "marginal_distribution"},
            metrics["wasserstein_1"],
        )
        col_joint = v3_matrix_column(
            {**sc_base, "metric_family": "joint_distribution"},
            metrics["wasserstein_1"],
        )
        self.assertEqual(
            col_marginal,
            "single_cell__marginal__gene_expression__uncentered__hvg->1000__target-ordinary__unweighted__wasserstein-1",
        )
        self.assertEqual(
            col_joint,
            "single_cell__joint__gene_expression__uncentered__hvg->1000__target-ordinary__unweighted__wasserstein-1",
        )
        self.assertNotEqual(col_marginal, col_joint)


if __name__ == "__main__":
    unittest.main()
