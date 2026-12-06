"""Tests for explicit AtomicProtocol.comparison_axis semantics and validation."""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
from pathlib import Path
import unittest

import yaml

from database import build as db_build


ROOT = Path(__file__).resolve().parents[1]
RECORDS_DIR = ROOT / "records"


def _minimal_protocol(
    *,
    population: str = "pseudobulk",
    metric_family: str = "centroid",
    metric_canonical: str = "pearson",
    comparison_axis: str = "across_features_per_condition",
    cross_perturbation_group: str | None = None,
    cross_perturbation_method: str | None = None,
    details: str | None = None,
) -> dict:
    rep = {
        "input_state": {
            "population": population,
            "space": "gene_expression",
            "expression_scale": "log_expression",
        },
        "steps": [],
        "output": {"population": population, "space": "gene_expression"},
        "pipeline_completeness": "partial",
        "evidence": ["ev1"],
    }
    proto: dict = {
        "id": "p1",
        "contexts": ["ctx1"],
        "observed_representation": deepcopy(rep),
        "predicted_representation": deepcopy(rep),
        "comparison_features": {
            "feature_set": "all",
            "target_gene_policy": {
                "policy": "ordinary",
                "confidence": "explicit",
                "evidence": ["ev1"],
                "details": "All genes scored ordinarily.",
            },
        },
        "feature_weighting": {"scheme": "unweighted"},
        "metric_family": metric_family,
        "metric_reported": "Pearson",
        "metric_canonical": metric_canonical,
        "comparison_axis": comparison_axis,
        "reference_population": "none",
        "code_review": {
            "outcome": "no_verifiable_code",
            "details": "Unit test fixture.",
        },
        "evidence": ["ev1"],
        "confidence": "explicit",
    }
    if population == "single_cell":
        proto["cell_sample_size"] = {
            "policy": "no_subsampling",
            "confidence": "explicit",
            "evidence": ["ev1"],
            "details": "All cells used.",
        }
    if cross_perturbation_group is not None:
        proto["cross_perturbation_group"] = cross_perturbation_group
    if cross_perturbation_method is not None:
        proto["cross_perturbation_method"] = cross_perturbation_method
    if details is not None:
        proto["details"] = details
    return proto


class ComparisonAxisValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.metrics = db_build.v3_load_registries()

    def _validate(self, proto: dict) -> None:
        db_build.v3_validate_protocol(
            proto,
            path=Path("test.yaml"),
            context_ids={"ctx1"},
            evidence_ids={"ev1"},
            metrics=self.metrics,
        )

    def test_valid_default_and_cross_condition_axes_pass(self) -> None:
        self._validate(_minimal_protocol())
        self._validate(
            _minimal_protocol(
                comparison_axis="across_conditions_and_features",
            )
        )
        self._validate(
            _minimal_protocol(
                comparison_axis="across_conditions_per_feature",
            )
        )
        self._validate(
            _minimal_protocol(
                comparison_axis="other",
                details="Correlates scores across held-out cell lines.",
            )
        )
        self._validate(
            _minimal_protocol(
                comparison_axis="across_conditions",
                cross_perturbation_group="effect_size",
                cross_perturbation_method="cross_perturbation_effect_size_agreement",
            )
        )

    def test_missing_or_invalid_comparison_axis_rejected(self) -> None:
        proto = _minimal_protocol()
        del proto["comparison_axis"]
        with self.assertRaisesRegex(ValueError, "missing.*comparison_axis"):
            self._validate(proto)

        with self.assertRaisesRegex(ValueError, "invalid comparison_axis"):
            self._validate(_minimal_protocol(comparison_axis="pooled_matrix"))

    def test_other_comparison_axis_requires_details(self) -> None:
        with self.assertRaisesRegex(ValueError, "requires non-empty details"):
            self._validate(_minimal_protocol(comparison_axis="other"))
        with self.assertRaisesRegex(ValueError, "requires non-empty details"):
            self._validate(_minimal_protocol(comparison_axis="other", details="   "))

    def test_pooled_response_group_is_retired(self) -> None:
        self.assertNotIn("pooled_response", db_build.CROSS_PERTURBATION_GROUPS)
        with self.assertRaisesRegex(ValueError, "invalid cross group"):
            self._validate(
                _minimal_protocol(
                    comparison_axis="across_conditions_and_features",
                    cross_perturbation_group="pooled_response",
                )
            )

    def test_cross_perturbation_group_axis_and_method_coherence(self) -> None:
        # Group without method is rejected
        with self.assertRaisesRegex(ValueError, "requires cross_perturbation_method"):
            self._validate(
                _minimal_protocol(
                    comparison_axis="across_conditions",
                    cross_perturbation_group="effect_size",
                    cross_perturbation_method=None,
                )
            )
        # across_conditions without group is rejected
        with self.assertRaisesRegex(ValueError, "requires a cross_perturbation_group"):
            self._validate(
                _minimal_protocol(comparison_axis="across_conditions")
            )
        # effect_size with across_conditions_per_feature is rejected
        with self.assertRaisesRegex(ValueError, "requires comparison_axis='across_conditions'"):
            self._validate(
                _minimal_protocol(
                    comparison_axis="across_conditions_per_feature",
                    cross_perturbation_group="effect_size",
                    cross_perturbation_method="cross_perturbation_effect_size_agreement",
                )
            )

    def test_matrix_column_appends_only_non_default_comparison_axes(self) -> None:
        pearson = self.metrics["pearson"]
        mmd = self.metrics["unbiased_singlebandwidth_rbf_mmd_squared"]

        pbulk_default = _minimal_protocol(comparison_axis="across_features_per_condition")
        pbulk_pooled = _minimal_protocol(comparison_axis="across_conditions_and_features")
        pbulk_per_feat = _minimal_protocol(comparison_axis="across_conditions_per_feature")
        pbulk_unresolved = _minimal_protocol(comparison_axis="unresolved")

        col_default = db_build.v3_matrix_column(pbulk_default, pearson)
        col_pooled = db_build.v3_matrix_column(pbulk_pooled, pearson)
        col_per_feat = db_build.v3_matrix_column(pbulk_per_feat, pearson)
        col_unresolved = db_build.v3_matrix_column(pbulk_unresolved, pearson)

        self.assertEqual(
            col_default,
            "pseudobulk__gene_expression__uncentered__all__target-ordinary__unweighted__pearson",
        )
        self.assertNotIn("axis-", col_default)
        self.assertTrue(col_pooled.endswith("__axis-across_conditions_and_features"))
        self.assertTrue(col_per_feat.endswith("__axis-across_conditions_per_feature"))
        self.assertTrue(col_unresolved.endswith("__axis-unresolved"))
        self.assertEqual(len({col_default, col_pooled, col_per_feat, col_unresolved}), 4)

        sc_default = _minimal_protocol(
            population="single_cell",
            metric_family="joint_distribution",
            metric_canonical="unbiased_singlebandwidth_rbf_mmd_squared",
            comparison_axis="across_cells_and_features_per_condition",
        )
        sc_other = _minimal_protocol(
            population="single_cell",
            metric_family="joint_distribution",
            metric_canonical="unbiased_singlebandwidth_rbf_mmd_squared",
            comparison_axis="other",
            details="Cells pooled across perturbations.",
        )
        self.assertEqual(
            db_build.v3_matrix_column(sc_default, mmd),
            "single_cell__joint__gene_expression__uncentered__all__target-ordinary__unweighted__mmd-rbf",
        )
        self.assertNotIn("axis-", db_build.v3_matrix_column(sc_default, mmd))
        self.assertTrue(db_build.v3_matrix_column(sc_other, mmd).endswith("__axis-other"))


class ComparisonAxisCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.records: dict[str, dict] = {}
        cls.protocols_by_key: dict[tuple[str, str], dict] = {}
        for path in sorted(RECORDS_DIR.glob("*.yaml")):
            doc = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
            ck = doc["paper"]["citekey"]
            cls.records[ck] = doc
            for proto in doc.get("protocols") or []:
                cls.protocols_by_key[(ck, proto["id"])] = proto

    def test_every_protocol_has_valid_axis_and_no_pooled_response_remains(self) -> None:
        counts = Counter()
        for (ck, pid), proto in self.protocols_by_key.items():
            axis = proto.get("comparison_axis")
            self.assertIn(axis, db_build.V3_COMPARISON_AXES, f"{ck}__{pid}")
            self.assertNotEqual(
                proto.get("cross_perturbation_group"),
                "pooled_response",
                f"{ck}__{pid} still uses retired pooled_response",
            )
            counts[axis] += 1

        self.assertEqual(sum(counts.values()), 2378)
        self.assertEqual(
            dict(counts),
            {
                "across_features_per_condition": 1536,
                "across_cells_and_features_per_condition": 254,
                "across_features_per_cell": 27,
                "unresolved": 44,
                "across_conditions": 175,
                "across_conditions_and_features": 252,
                "across_conditions_per_feature": 51,
                "other": 39,
            },
        )

    def test_seed_protocol_assignments_and_pipeline_cleanup(self) -> None:
        expected_axes = {
            ("c3tl", "gene_wise_pearson_hvg2000"): ("across_conditions_per_feature", None),
            ("c3tl", "mse_hvg2000"): ("unresolved", None),
            ("garm", "perturbation_ranking_pearson"): ("across_conditions_per_feature", None),
            ("garm", "upregulation_hit_auroc"): ("across_conditions_per_feature", "hit_retrieval"),
            ("weiHowMuchCan2026", "delta_pert_r_hvg2000"): ("across_conditions_per_feature", None),
            ("perturbQA", "de_macro_auroc"): ("across_conditions_per_feature", None),
            ("zhengTransferringDenseResponse2026", "perturbqa_de_auc"): ("across_conditions_per_feature", None),
            ("coleFoundationModelsImprove2026", "signed_deg_macro_f1"): ("across_conditions_per_feature", None),
            ("cradleVAE", "ate_r2_all"): ("across_conditions_and_features", None),
            ("stamp", "subtask1_roc_auc_all"): ("across_conditions_and_features", None),
            ("stamp", "subtask3_pearson_observed_deg"): ("across_conditions_and_features", None),
            ("decant", "gene_rmse_delta_hvg2000"): ("across_conditions_and_features", None),
            ("decant", "gene_pearson_delta_hvg2000"): ("across_features_per_condition", None),
            ("dcaf", "upregulated_f1"): ("unresolved", None),
            ("samsVAE", "relative_iwelbo_norman"): ("across_features_per_cell", None),
            ("samsVAE", "ate_pearson"): ("across_conditions_and_features", None),
            ("zhaoMultiPertAdversarialAlignment2026", "mse_rna"): ("across_features_per_cell", None),
            ("zhaoMultiPertAdversarialAlignment2026", "pearson_rna"): ("across_cells_and_features_per_condition", None),
            ("eVAE", "mmd2_pca30"): ("other", None),
            ("squidiff", "pearson_sciplex_pooled"): ("other", None),
            ("weiGeneralizableSinglecellPerturbation2026", "combo_pearson_hvg2000"): ("other", None),
            ("conciSinglecellPerturbationPrediction2026", "progeny_pearson_across_cell_lines"): ("other", None),
            ("cupaioliWhereSinglecellFoundation2026", "choose_deg_count_spearman"): ("other", None),
        }
        for key, (expected_axis, expected_cg) in expected_axes.items():
            proto = self.protocols_by_key[key]
            self.assertEqual(proto["comparison_axis"], expected_axis, f"{key}")
            self.assertEqual(proto.get("cross_perturbation_group"), expected_cg, f"{key}")

        # Verify pooled pseudo-aggregation steps were removed from decant and weiGeneralizable
        for citekey, expected_step_units in [
            ("decant", {
                "gene_rmse_delta_hvg2000__reported": ["seed"],
                "program_rmse_delta_pca128__reported": ["seed"],
                "response_dominance_weighted_treated_r2__reported": ["seed"],
            }),
            ("weiGeneralizableSinglecellPerturbation2026", {
                "combo_pearson_hvg2000__reported": ["resample"],
                "combo_multiscale_rbf_mmd2_hvg2000__reported": ["resample"],
                "combo_energy_distance_hvg2000__reported": ["resample"],
                "combo_sinkhorn_divergence_hvg2000__reported": ["resample"],
            }),
        ]:
            by_id = {p["id"]: p for p in self.records[citekey]["reporting_pipelines"]}
            for pipe_id, units in expected_step_units.items():
                actual_units = [step.get("unit") for step in by_id[pipe_id]["steps"]]
                self.assertEqual(actual_units, units, f"{citekey}:{pipe_id}")


if __name__ == "__main__":
    unittest.main()
