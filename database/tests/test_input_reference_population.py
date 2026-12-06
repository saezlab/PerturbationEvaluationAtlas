"""Unit tests for orthogonal input_state.reference_population and v3_centering."""

from __future__ import annotations

from pathlib import Path
import unittest

import yaml

from database import audit_v3_semantics
from database import build as db_build


ROOT = Path(__file__).resolve().parents[2]
RECORDS_DIR = ROOT / "database" / "records"


def _rep_block(
    *,
    expression_scale: str = "log_expression",
    input_ref: str | None = None,
    steps: list[dict] | None = None,
    population: str = "pseudobulk",
) -> dict:
    input_state: dict[str, str] = {
        "population": population,
        "space": "gene_expression",
        "expression_scale": expression_scale,
    }
    if input_ref is not None:
        input_state["reference_population"] = input_ref
    return {
        "input_state": input_state,
        "steps": steps if steps is not None else [],
        "output": {"population": population, "space": "gene_expression"},
        "pipeline_completeness": "partial",
        "evidence": [],
    }


class InputReferencePopulationTests(unittest.TestCase):
    def test_vocabulary_matches_reference_bases_plus_unknown(self) -> None:
        self.assertEqual(
            db_build.V3_INPUT_REFERENCE_POPULATIONS,
            db_build.REFERENCE_BASES | {"unknown"},
        )

    def test_valid_input_reference_values_accepted(self) -> None:
        for value in [None, *sorted(db_build.V3_INPUT_REFERENCE_POPULATIONS)]:
            block = _rep_block(input_ref=value)
            db_build.v3_validate_representation(
                block, path=Path("test.yaml"), owner="rep", evidence_ids=set()
            )

    def test_invalid_input_reference_rejected(self) -> None:
        block = _rep_block(input_ref="delta_expression")
        with self.assertRaisesRegex(ValueError, "invalid input_state.reference_population"):
            db_build.v3_validate_representation(
                block, path=Path("test.yaml"), owner="rep", evidence_ids=set()
            )

    def test_redundant_subtract_reference_rejected(self) -> None:
        block = _rep_block(
            input_ref="control",
            steps=[{"operation": "subtract_reference", "reference_population": "control"}],
        )
        with self.assertRaisesRegex(ValueError, "redundantly subtracts"):
            db_build.v3_validate_representation(
                block, path=Path("test.yaml"), owner="rep", evidence_ids=set()
            )

    def test_second_distinct_subtract_reference_allowed(self) -> None:
        block = _rep_block(
            input_ref="control",
            steps=[
                {
                    "operation": "subtract_reference",
                    "reference_population": "training_perturbations",
                }
            ],
        )
        db_build.v3_validate_representation(
            block, path=Path("test.yaml"), owner="rep", evidence_ids=set()
        )

    def test_v3_centering_uses_observed_input_reference_population(self) -> None:
        ctrl_only = {
            "observed_representation": _rep_block(input_ref="control", steps=[]),
            "predicted_representation": _rep_block(input_ref="control", steps=[]),
        }
        self.assertEqual(db_build.v3_centering(ctrl_only), "control-centered")

        double_ref = {
            "observed_representation": _rep_block(
                input_ref="control",
                steps=[
                    {
                        "operation": "subtract_reference",
                        "reference_population": "training_perturbations",
                    }
                ],
            ),
            "predicted_representation": _rep_block(input_ref="control", steps=[]),
        }
        self.assertEqual(db_build.v3_centering(double_ref), "other")

        asymmetric_uncentered_obs = {
            "observed_representation": _rep_block(input_ref=None, steps=[]),
            "predicted_representation": _rep_block(input_ref="control", steps=[]),
        }
        self.assertEqual(db_build.v3_centering(asymmetric_uncentered_obs), "uncentered")

    def test_pie_splits_p_de_and_lfc_pred_representations(self) -> None:
        doc = yaml.safe_load((RECORDS_DIR / "pie.yaml").read_text(encoding="utf-8"))
        by_id = {p["id"]: p for p in doc["protocols"]}
        for pid in ("de_direction_match", "spearman_lfc"):
            inp = by_id[pid]["predicted_representation"]["input_state"]
            self.assertEqual(inp["expression_scale"], "log_expression")
            self.assertEqual(inp.get("reference_population"), "control")
        for pid in ("de_auprc", "de_jaccard", "spearman_effect_size"):
            inp = by_id[pid]["predicted_representation"]["input_state"]
            self.assertEqual(inp["expression_scale"], "not_applicable")
            self.assertIsNone(inp.get("reference_population"))

    def test_stamp_splits_probability_and_fold_change_ratio_heads(self) -> None:
        doc = yaml.safe_load((RECORDS_DIR / "stamp.yaml").read_text(encoding="utf-8"))
        by_id = {p["id"]: p for p in doc["protocols"]}
        for pid in (
            "subtask1_roc_auc_all",
            "subtask1_pr_auc_all",
            "subtask2_roc_auc_observed_deg",
            "subtask2_pr_auc_observed_deg",
            "subtask2_roc_auc_top40",
            "subtask2_pr_auc_top40",
        ):
            inp = by_id[pid]["predicted_representation"]["input_state"]
            self.assertEqual(inp["expression_scale"], "not_applicable", pid)
        for pid in (
            "subtask3_pearson_observed_deg",
            "subtask3_mse_observed_deg",
            "subtask3_pearson_top40",
            "subtask3_mse_top40",
        ):
            inp = by_id[pid]["predicted_representation"]["input_state"]
            self.assertEqual(inp["expression_scale"], "other", pid)

    def test_remaining_other_expression_scales_are_strictly_quantitative(self) -> None:
        self.assertIn("not_applicable", db_build.V3_EXPRESSION_SCALES)
        papers_with_other: set[str] = set()
        for path in sorted(RECORDS_DIR.glob("*.yaml")):
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            for pr in doc.get("protocols") or []:
                for side in ("observed_representation", "predicted_representation"):
                    if pr[side]["input_state"]["expression_scale"] == "other":
                        papers_with_other.add(path.stem)
        self.assertEqual(
            papers_with_other,
            {
                "EB-MoCAVI",  # Quantitative log fold changes.
                "brilliRetrievalNotPretraining2026",  # Cell-Eval log fold changes.
                "liangKiPERTPredictsResponses2026",  # Transfer-panel log fold changes.
                "lcd",
                "liuScRGPPredictionSinglecell2025",
                "stamp",
                "sunSinglecellDisentangledRepresentations2026",
                "wangWFRMFMOneStepInference2026",
            },
        )

    def test_observed_precomputed_deltas_export_expected_centering(self) -> None:
        ho = yaml.safe_load(
            (RECORDS_DIR / "hoEMBERContextualizedGene2026.yaml").read_text(encoding="utf-8")
        )
        ho_by_id = {p["id"]: p for p in ho["protocols"]}
        self.assertEqual(db_build.v3_centering(ho_by_id["lincs_control_reference_pearson"]), "control-centered")
        self.assertEqual(db_build.v3_centering(ho_by_id["tahoe_control_reference_pearson"]), "control-centered")
        self.assertEqual(db_build.v3_centering(ho_by_id["lincs_perturbed_reference_pearson"]), "other")
        self.assertEqual(db_build.v3_centering(ho_by_id["tahoe_perturbed_reference_pearson"]), "other")

        myllia = yaml.safe_load(
            (RECORDS_DIR / "mylliaEchoesSilencedGenes2026.yaml").read_text(encoding="utf-8")
        )
        for pr in myllia["protocols"]:
            self.assertEqual(db_build.v3_centering(pr), "control-centered")

        luo = yaml.safe_load(
            (RECORDS_DIR / "luoCrossmodalTransferEnables2026.yaml").read_text(encoding="utf-8")
        )
        self.assertEqual(len(luo["protocols"]), 26)
        for pr in luo["protocols"]:
            for side in ("observed_representation", "predicted_representation"):
                inp = pr[side]["input_state"]
                self.assertEqual(inp["expression_scale"], "standardized_expression")
                self.assertEqual(inp.get("reference_population"), "control")
            self.assertEqual(db_build.v3_centering(pr), "control-centered")

    def test_migrated_delta_papers_preserve_scale_and_avoid_other(self) -> None:
        for stem in (
            "garm",
            "kalyginaWhereSimpleBaselines",
            "perturbhd",
            "presage",
            "sungScDEBARTPredictingSilico2026",
        ):
            doc = yaml.safe_load((RECORDS_DIR / f"{stem}.yaml").read_text(encoding="utf-8"))
            for pr in doc["protocols"]:
                inp = pr["predicted_representation"]["input_state"]
                self.assertEqual(inp["expression_scale"], "log_expression", f"{stem}:{pr['id']}")
                self.assertEqual(inp.get("reference_population"), "control", f"{stem}:{pr['id']}")

    def test_audit_v3_semantics_flags_unannotated_control_asymmetry(self) -> None:
        metrics = db_build.v3_load_registries()
        doc = yaml.safe_load((RECORDS_DIR / "garm.yaml").read_text(encoding="utf-8"))
        evidence = {item["id"]: item for item in doc["evidence"]}
        pipelines = doc.get("reporting_pipelines", [])
        proto = doc["protocols"][0]

        passing = audit_v3_semantics.review_protocol(
            citekey="garm",
            protocol=proto,
            evidence=evidence,
            pipelines=pipelines,
            metrics=metrics,
            supported_code=set(),
        )
        self.assertEqual(passing["representation_review"], "pass")
        self.assertNotIn("representation:predicted_missing_control_reference_asymmetry", passing["notes"])

        del proto["predicted_representation"]["input_state"]["reference_population"]
        failing = audit_v3_semantics.review_protocol(
            citekey="garm",
            protocol=proto,
            evidence=evidence,
            pipelines=pipelines,
            metrics=metrics,
            supported_code=set(),
        )
        self.assertEqual(failing["representation_review"], "review")
        self.assertIn("representation:predicted_missing_control_reference_asymmetry", failing["notes"])


if __name__ == "__main__":
    unittest.main()
