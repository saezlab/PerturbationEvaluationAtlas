"""Tests verifying public/data/ontology_reference.json stays synced with schema sources."""

from __future__ import annotations

import json
from pathlib import Path
import unittest

import yaml

from database import build as db_build
from tools.build_ontology_reference import (
    _authoritative_sets,
    _build_metric_hierarchy,
    _canonical_enum_map,
    _de_object_band,
    _wide_bands_for_protocol,
)
from tools.build_public_data import scan_private


ROOT = Path(__file__).resolve().parents[2]
ONTOLOGY_REF_PATH = ROOT / "public" / "data" / "ontology_reference.json"


class OntologyReferenceBuilderUnitTests(unittest.TestCase):
    def test_no_ranking_equivalence_registry_exists(self) -> None:
        self.assertFalse(
            (ROOT / "database" / "ranking_equivalence_registry.yaml").exists()
        )

    def test_authoritative_sets_and_enum_map_include_de_target_class(self) -> None:
        auth = _authoritative_sets()
        enums = _canonical_enum_map()
        self.assertEqual(set(auth), set(enums))
        self.assertEqual(auth["de_target_class"], set(db_build.V3_DE_TARGET_CLASSES))
        self.assertEqual(enums["de_target_class"], ["up", "down", "unchanged"])
        self.assertEqual(auth["population"], set(db_build.POPULATIONS))
        self.assertEqual(auth["space"], set(db_build.SPACES))
        self.assertEqual(auth["feature_set"], set(db_build.V3_FEATURE_SETS))
        weighting_key = "weighting" if "weighting" in auth else "weighting_scheme"
        self.assertEqual(auth[weighting_key], set(db_build.V3_WEIGHTING_SCHEMES))

    def test_metric_hierarchy_builder_uses_scalar_and_derived_wide_families(self) -> None:
        registries = db_build.v3_load_registries()
        synthetic_protocols = [
            {
                "paper": "paper_a",
                "metric_canonical": "mse",
                "wide_display_family": "mse",
                "metric_reported": "MSE",
                "comparison_axis": "across_features_per_condition",
                "cross_perturbation_group": "",
            },
            {
                "paper": "paper_b",
                "metric_canonical": "rmse",
                "wide_display_family": "mse",
                "metric_reported": "RMSE",
                "comparison_axis": "across_features_per_condition",
                "cross_perturbation_group": "",
            },
            {
                "paper": "paper_c",
                "metric_canonical": "perturbation_discrimination_score",
                "wide_display_family": "retrieval-rank-mse",
                "metric_reported": "PDS",
                "comparison_axis": "across_conditions",
                "cross_perturbation_group": "perturbation_discrimination",
            },
            {
                "paper": "paper_c",
                "metric_canonical": "topk_retrieval_accuracy",
                "wide_display_family": "transposed-retrieval-top5-mse",
                "metric_reported": "Top-5 accuracy",
                "comparison_axis": "across_conditions",
                "cross_perturbation_group": "perturbation_discrimination",
            },
        ]
        hierarchy = _build_metric_hierarchy(synthetic_protocols, {})
        self.assertEqual(
            set(hierarchy),
            {"wide_display_families", "canonical_metrics"},
        )
        self.assertNotIn("ranking_equivalence_families", hierarchy)
        self.assertEqual(len(hierarchy["canonical_metrics"]), len(registries))
        self.assertEqual(len(hierarchy["canonical_metrics"]), 105)
        self.assertGreater(
            len(hierarchy["canonical_metrics"]),
            len(hierarchy["wide_display_families"]),
        )
        by_canonical = {item["id"]: item for item in hierarchy["canonical_metrics"]}
        for mid, item in by_canonical.items():
            self.assertRegex(mid, r"^[a-z][a-z0-9_]*$")
            self.assertTrue(item["definition"].strip())
            self.assertFalse(
                item["definition"].strip().startswith("Controlled canonical metric key")
            )
            self.assertIn(item.get("scope_kind"), db_build.V3_METRIC_SCOPE_KINDS)
            if mid in db_build.V3_DISCRIMINATION_METRICS:
                self.assertEqual(
                    item["wide_display_derivation"], "perturbation_discrimination"
                )
            else:
                self.assertEqual(item["wide_display_derivation"], "registry")
                self.assertEqual(len(item["wide_display_families"]), 1)
                self.assertRegex(
                    item["wide_display_families"][0], r"^[a-z0-9]+(-[a-z0-9]+)*$"
                )
        for wide_item in hierarchy["wide_display_families"]:
            self.assertRegex(wide_item["id"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertIn(wide_item.get("scope_kind"), db_build.V3_METRIC_SCOPE_KINDS)
        self.assertEqual(
            by_canonical["perturbation_discrimination_score"]["wide_display_families"],
            ["retrieval-rank-mse"],
        )
        self.assertEqual(
            by_canonical["topk_retrieval_accuracy"]["wide_display_families"],
            ["transposed-retrieval-top5-mse"],
        )

    def test_de_object_band_projection_covers_all_de_objects(self) -> None:
        self.assertEqual(_de_object_band("", "centroid", "pseudobulk"), "N/A")
        expected = {
            "continuous_evidence": "DE score",
            "ranked_genes": "DE ranking",
            "top_k_set": "DEG set",
            "binary_calls": "DEG set",
            "signed_classes": "DEG direction",
        }
        for eval_obj, expected_band in expected.items():
            raw = json.dumps({"evaluated_object": eval_obj})
            self.assertEqual(
                _de_object_band(raw, "differential_expression", "differential_expression"),
                expected_band,
            )
            bands = _wide_bands_for_protocol(
                {
                    "population": "differential_expression",
                    "metric_family": "differential_expression",
                    "metric_canonical": "f1",
                    "wide_display_family": "f1",
                    "space": "gene_expression",
                    "reference_population": "control",
                    "feature_set": "all",
                    "target_gene_policy": "ordinary",
                    "weighting": "unweighted",
                    "de_definition": raw,
                    "cross_perturbation_group": "",
                }
            )
            self.assertEqual(bands["deObject"], expected_band)
            self.assertEqual(bands["metric"], "f1")


class OntologyReferenceExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads(ONTOLOGY_REF_PATH.read_text(encoding="utf-8"))
        cls.metric_registry = yaml.safe_load(
            (ROOT / "database" / "metric_registry.yaml").read_text(encoding="utf-8")
        )["metrics"]

    def test_no_private_paths_in_export(self) -> None:
        self.assertEqual(scan_private(self.data), [])

    def test_controlled_vocabularies_match_database_build(self) -> None:
        by_id = {v["id"]: {t["value"] for t in v["values"]} for v in self.data["vocabularies"]}
        required_core = {
            "record_type": set(db_build.V3_RECORD_TYPES),
            "role": set(db_build.V3_ROLES),
            "population": set(db_build.POPULATIONS),
            "space": set(db_build.SPACES),
            "expression_scale": set(db_build.V3_EXPRESSION_SCALES),
            "input_reference_population": set(db_build.V3_INPUT_REFERENCE_POPULATIONS),
            "representation_operation": set(db_build.V3_REPRESENTATION_OPERATIONS),
            "normalization_target_strategy": set(db_build.V3_NORMALIZE_COUNTS_TARGET_STRATEGIES),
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
            "metric_family": set(db_build.METRIC_FAMILIES),
            "de_evaluated_object": set(db_build.V3_DE_OBJECTS),
            "de_target_class": set(db_build.V3_DE_TARGET_CLASSES),
            "de_method": set(db_build.V3_DE_METHODS),
            "de_multiple_testing": set(db_build.V3_DE_MULTIPLE_TESTING),
            "de_evidence_basis": set(db_build.V3_DE_EVIDENCE_BASES),
            "comparison_axis": set(db_build.V3_COMPARISON_AXES),
            "cross_perturbation_group": set(db_build.CROSS_PERTURBATION_GROUPS),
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
            "normalization_formula": set(db_build.NORMALIZATION_FORMULAS),
            "code_review_outcome": set(db_build.V3_CODE_REVIEW_OUTCOMES),
            "code_review_discrepancy_kinds": set(db_build.V3_DISCREPANCY_KINDS),
            "code_review_discrepancy_ranking_impact": set(db_build.V3_DISCREPANCY_RANKING_IMPACTS),
            "confidence": set(db_build.CONFIDENCE),
            "evidence_source_type": set(db_build.EVIDENCE_SOURCE_TYPES),
        }
        weighting_vocab_id = "weighting" if "weighting" in by_id else "weighting_scheme"
        required_core[weighting_vocab_id] = set(db_build.V3_WEIGHTING_SCHEMES)
        optional_v4 = {
            "embed_target_space": set(db_build.V3_EMBED_TARGET_SPACES),
            "weight_source": set(db_build.V3_WEIGHT_SOURCES),
            "gene_other_stat": set(db_build.V3_GENE_OTHER_STATS),
            "cross_perturbation_method": set(db_build.V3_CROSS_METHODS),
            "aggregation_function": set(db_build.AGGREGATION_FUNCTIONS),
            "aggregation_weight_source": set(db_build.AGGREGATION_WEIGHT_SOURCES),
            "negative_reference": set(db_build.NEGATIVE_REFERENCES),
        }
        for vocab_id, expected_values in required_core.items():
            self.assertIn(vocab_id, by_id, f"Missing vocabulary {vocab_id}")
            self.assertEqual(by_id[vocab_id], expected_values, f"Drift in {vocab_id}")
        for vocab_id, expected_values in optional_v4.items():
            if vocab_id in by_id:
                self.assertEqual(by_id[vocab_id], expected_values, f"Drift in {vocab_id}")
        self.assertEqual(by_id, _authoritative_sets())

    def test_every_entity_field_and_band_vocabulary_link_resolves(self) -> None:
        vocab_ids = {v["id"] for v in self.data["vocabularies"]}
        self.assertNotIn("feature_k_bin", vocab_ids)
        for vocab in self.data["vocabularies"]:
            self.assertIsNone(vocab.get("matrix_band_key"))
        for entity in self.data["entities"]:
            for field in entity["fields"]:
                if field.get("vocabulary_id"):
                    self.assertIn(field["vocabulary_id"], vocab_ids)
        for band in self.data["matrix_bands"]:
            if band.get("vocabulary_id"):
                self.assertIn(band["vocabulary_id"], vocab_ids)

    def test_matrix_bands_projection_complete(self) -> None:
        bands_by_key = {band["key"]: band for band in self.data["matrix_bands"]}
        self.assertEqual(
            set(bands_by_key),
            {
                "population",
                "metric",
                "space",
                "referencePopulation",
                "featureSet",
                "size",
                "targetPolicy",
                "weighting",
                "deObject",
            },
        )
        size_values = {item["value"] for item in bands_by_key["size"]["values"]}
        self.assertEqual(size_values, set(db_build.FEATURE_K_BINS) | {"N/A"})
        total_protocols = next(
            e["record_count"] for e in self.data["entities"] if e["id"] == "atomic_protocol"
        )
        for key, band in bands_by_key.items():
            if key == "metric":
                continue
            self.assertEqual(
                sum(item["protocol_count"] for item in band["values"]),
                total_protocols,
                f"Band {key} protocol counts do not partition all AtomicProtocols",
            )

    def test_metric_hierarchy_complete_and_strictly_coarsens(self) -> None:
        self.assertFalse(
            (ROOT / "database" / "ranking_equivalence_registry.yaml").exists()
        )
        hierarchy = self.data["metric_hierarchy"]
        self.assertNotIn("ranking_equivalence_families", hierarchy)
        self.assertNotIn("ranking_equivalence_families", self.data["summary"])

        exported_metrics = {m["id"] for m in hierarchy["canonical_metrics"]}
        expected_metrics = {m["id"] for m in self.metric_registry}
        self.assertEqual(exported_metrics, expected_metrics)
        self.assertEqual(len(exported_metrics), 105)

        self.assertGreater(len(hierarchy["wide_display_families"]), 0)
        for wide in hierarchy["wide_display_families"]:
            self.assertRegex(wide["id"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertGreater(
            len(hierarchy["canonical_metrics"]),
            len(hierarchy["wide_display_families"]),
        )
        self.assertGreater(
            self.data["summary"]["canonical_metrics"],
            self.data["summary"]["wide_display_families"],
        )
        for metric in hierarchy["canonical_metrics"]:
            self.assertRegex(metric["id"], r"^[a-z][a-z0-9_]*$")
            self.assertTrue(metric["definition"].strip(), metric["id"])
            self.assertFalse(
                metric["definition"].strip().startswith("Controlled canonical metric key"),
                metric["id"],
            )
            self.assertIn(
                metric.get("scope_kind"), db_build.V3_METRIC_SCOPE_KINDS, metric["id"]
            )
            self.assertGreaterEqual(metric["protocol_count"], 0)
            self.assertGreaterEqual(metric["paper_count"], 0)
            self.assertIn(
                metric["wide_display_derivation"],
                {"registry", "perturbation_discrimination"},
            )
            if metric["wide_display_derivation"] == "registry":
                self.assertEqual(len(metric["wide_display_families"]), 1, metric["id"])
                self.assertRegex(
                    metric["wide_display_families"][0], r"^[a-z0-9]+(-[a-z0-9]+)*$"
                )

    def test_examples_populated(self) -> None:
        self.assertGreaterEqual(len(self.data["examples"]), 4)
        for example in self.data["examples"]:
            self.assertTrue(example["yaml_snippet"])
            self.assertTrue(example["atlas_link"].startswith("#/atlas?"))
            self.assertIn("population", example["matrix_bands"])
            self.assertIn("metric", example["matrix_bands"])


if __name__ == "__main__":
    unittest.main()
