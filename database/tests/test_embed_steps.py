"""Focused tests for structured embed representation steps and corpus cleanup."""

from __future__ import annotations

from pathlib import Path
import unittest

import yaml

from database.build import (
    HIT_TRUTH_SCORE_METHODS,
    V3_EMBED_ALLOWED_KEYS,
    V3_EMBED_ENRICHMENT_METHODS,
    V3_EMBED_FIT_SCOPES,
    V3_EMBED_METHODS,
    V3_EMBED_TARGET_SPACES,
    v3_validate_representation,
)


ROOT = Path(__file__).resolve().parents[2]
RECORDS_DIR = ROOT / "database" / "records"


def make_representation(step: dict, *, output_space: str = "pca") -> dict:
    return {
        "input_state": {
            "population": "single_cell",
            "space": "gene_expression",
            "expression_scale": "log_expression",
        },
        "steps": [step],
        "output": {"population": "single_cell", "space": output_space},
        "pipeline_completeness": "complete",
    }


class EmbedStepValidationTests(unittest.TestCase):
    def test_controlled_vocabularies_are_concise_and_aligned(self) -> None:
        self.assertEqual(
            V3_EMBED_TARGET_SPACES,
            {"pca", "nonlinear_latent", "foundation_model", "biological_program", "other"},
        )
        self.assertEqual(
            V3_EMBED_ENRICHMENT_METHODS,
            HIT_TRUTH_SCORE_METHODS - {"direct_measurement", "other"},
        )
        self.assertNotIn("direct_measurement", V3_EMBED_METHODS)
        self.assertNotIn("progeny", V3_EMBED_METHODS)
        for unattested in ("mlm", "gsva", "viper", "zscore", "consensus", "mdt", "udt"):
            self.assertNotIn(unattested, V3_EMBED_METHODS)
        self.assertIn("pca", V3_EMBED_METHODS)
        self.assertIn("waggr", V3_EMBED_METHODS)
        self.assertIn("gsea", V3_EMBED_METHODS)
        self.assertEqual(
            V3_EMBED_FIT_SCOPES,
            {
                "training_split",
                "controls_only",
                "observed_data",
                "pooled_observed_and_predicted",
                "pretrained",
                "not_applicable",
                "other",
                "unknown",
            },
        )

    def test_valid_embed_steps_pass(self) -> None:
        cases = [
            (
                {
                    "operation": "embed",
                    "target_space": "pca",
                    "method": "pca",
                    "dimensions": 50,
                    "fit_scope": "training_split",
                    "evidence": ["pca_code"],
                },
                "pca",
            ),
            (
                {
                    "operation": "embed",
                    "target_space": "biological_program",
                    "method": "waggr",
                    "resource": "PROGENy",
                    "dimensions": 14,
                    "fit_scope": "not_applicable",
                    "details": "Normalized weighted mean over top 100 PROGENy pathway genes.",
                },
                "biological_program",
            ),
            (
                {
                    "operation": "embed",
                    "target_space": "pca",
                    "method": "pca",
                    "fit_scope": "observed_data",
                    "details": "Up to 50 PCs fitted on observed cells.",
                },
                "pca",
            ),
            (
                {
                    "operation": "embed",
                    "target_space": "other",
                    "method": "other",
                    "fit_scope": "training_split",
                    "details": "RandomForestClassifier fitted on training expression and cluster labels.",
                },
                "other",
            ),
        ]
        for step, output_space in cases:
            with self.subTest(step=step):
                v3_validate_representation(
                    make_representation(step, output_space=output_space),
                    path=Path("example.yaml"),
                    owner="example",
                    evidence_ids={"pca_code"},
                )

    def test_invalid_embed_fields_are_rejected(self) -> None:
        base = {
            "operation": "embed",
            "target_space": "pca",
            "method": "pca",
            "dimensions": 30,
            "fit_scope": "observed_data",
        }
        bad_steps = [
            {**base, "extra_key": "nope"},
            {**base, "target_space": "gene_expression"},
            {**base, "target_space": "not_applicable"},
            {**base, "target_space": "PCA"},
            {**base, "target_space": None},
            {**base, "method": "PCA"},
            {**base, "method": "progeny"},
            {**base, "method": "30 centered PCs"},
            {**base, "fit_scope": "test_only"},
            {**base, "fit_scope": None},
            {**base, "dimensions": 0},
            {**base, "dimensions": -10},
            {**base, "dimensions": True},
            {**base, "dimensions": "30"},
            {**base, "dimensions": 30.0},
            {**base, "dimensions": None},
            {**base, "resource": "   "},
            {**base, "details": ""},
            {**base, "method": "other"},
            {**base, "method": "unknown"},
            {**base, "fit_scope": "other"},
            {**base, "fit_scope": "unknown"},
        ]
        for bad in bad_steps:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    v3_validate_representation(
                        make_representation(bad),
                        path=Path("example.yaml"),
                        owner="example",
                        evidence_ids={"pca_code"},
                    )

    def test_corpus_embed_steps_are_structured_and_disambiguated(self) -> None:
        embed_count = 0
        progeny_steps = 0
        for path in sorted(RECORDS_DIR.glob("*.yaml")):
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            ck = doc["paper"]["citekey"]
            for proto in doc.get("protocols", []):
                for side in ("observed_representation", "predicted_representation"):
                    for step in proto.get(side, {}).get("steps", []):
                        if step.get("operation") != "embed":
                            continue
                        embed_count += 1
                        self.assertFalse(
                            set(step.keys()) - V3_EMBED_ALLOWED_KEYS,
                            f"{ck}__{proto['id']} ({side}) has unexpected embed keys",
                        )
                        self.assertIn(step.get("target_space"), V3_EMBED_TARGET_SPACES)
                        self.assertIn(step.get("method"), V3_EMBED_METHODS)
                        self.assertIn(step.get("fit_scope"), V3_EMBED_FIT_SCOPES)
                        if "dimensions" in step:
                            self.assertIsInstance(step["dimensions"], int)
                            self.assertNotIsInstance(step["dimensions"], bool)
                            self.assertGreater(step["dimensions"], 0)
                        if step["method"] in {"other", "unknown"} or step["fit_scope"] in {"other", "unknown"}:
                            self.assertTrue(str(step.get("details") or "").strip())
                        if step.get("resource") == "PROGENy":
                            progeny_steps += 1
                            if ck == "fuBenchmarkingGeneExpression2026":
                                self.assertEqual(step["method"], "ulm")
                                self.assertEqual(step["fit_scope"], "pretrained")
                            elif ck == "cgc":
                                self.assertEqual(step["method"], "other")
                                self.assertEqual(step["fit_scope"], "pretrained")
                                self.assertIn("signed pathway projection", step["details"])
                            else:
                                self.assertEqual(step["method"], "waggr")
                                self.assertEqual(step["fit_scope"], "not_applicable")
                        if ck == "broad_obesity_ml_competition_2025":
                            self.fail("broad_obesity_ml_competition_2025 should not retain placeholder embed steps")
                        if ck == "zhangCommunityMachineLearning2026" and side == "predicted_representation":
                            self.fail("zhangCommunity predicted_representation should not retain placeholder embed steps")
        self.assertEqual(embed_count, 294)
        self.assertEqual(progeny_steps, 10)


if __name__ == "__main__":
    unittest.main()
