"""Tests for the perturbation_discrimination cross-perturbation ontology and corpus coverage."""

from __future__ import annotations

import csv
from pathlib import Path
import unittest

import yaml

from database.build import (
    CROSS_PERTURBATION_GROUPS,
    V3_DISCRIMINATION_CANDIDATE_POOLS,
    V3_DISCRIMINATION_DISTANCE_GROUPS,
    V3_DISCRIMINATION_DISTANCE_METRICS,
    V3_DISCRIMINATION_METRICS,
    V3_DISCRIMINATION_RANK_DENOMINATORS,
    V3_TIE_HANDLINGS,
    validate_post_metric_steps,
    v3_derive_wide_display_family,
    v3_load_registries,
    v3_matrix_column,
    v3_validate_de,
    v3_validate_perturbation_discrimination,
    v3_validate_protocol,
)


ROOT = Path(__file__).resolve().parents[2]
RECORDS_DIR = ROOT / "database" / "records"
PROTOCOLS_CSV = ROOT / "data" / "protocols.csv"

EVIDENCE_BY_ID = {
    "paper_def": {"id": "paper_def", "source_type": "paper"},
    "code_eval": {"id": "code_eval", "source_type": "code"},
}


def make_discrimination_protocol(
    *,
    metric_canonical: str = "perturbation_discrimination_score",
    cross_perturbation_group: str | None = "perturbation_discrimination",
    cross_perturbation_method: str | None = "predicted_query_rank",
    perturbation_discrimination: dict | None = None,
    include_pd_key: bool = True,
) -> dict:
    protocol: dict = {
        "id": "example_pds",
        "contexts": ["ctx"],
        "observed_representation": {
            "input_state": {
                "population": "single_cell",
                "space": "gene_expression",
                "expression_scale": "log_expression",
            },
            "steps": [],
            "output": {"population": "pseudobulk", "space": "gene_expression"},
            "pipeline_completeness": "complete",
        },
        "predicted_representation": {
            "input_state": {
                "population": "single_cell",
                "space": "gene_expression",
                "expression_scale": "log_expression",
            },
            "steps": [],
            "output": {"population": "pseudobulk", "space": "gene_expression"},
            "pipeline_completeness": "complete",
        },
        "comparison_features": {
            "feature_set": "all",
            "target_gene_policy": {
                "policy": "ordinary",
                "confidence": "code_backed",
                "evidence": ["code_eval"],
                "details": "All aligned genes are scored uniformly.",
            },
        },
        "feature_weighting": {"scheme": "unweighted"},
        "metric_family": "centroid",
        "metric_reported": "Perturbation Discrimination Score",
        "metric_canonical": metric_canonical,
        "comparison_axis": (
            "across_conditions"
            if cross_perturbation_group is not None
            else "across_features_per_condition"
        ),
        "reference_population": "control",
        "reference_construction": {
            "matching_policy": "matched",
            "matching_factors": ["cell_line"],
            "pairing": "shared_observed",
            "confidence": "code_backed",
            "evidence": ["code_eval"],
            "details": "Cell-line-matched observed control mean shared across sides.",
        },
        "code_review": {
            "outcome": "code_evidence_linked",
            "evidence": ["code_eval"],
            "details": "Verified in pinned code.",
        },
        "evidence": ["paper_def", "code_eval"],
        "confidence": "code_backed",
    }
    if cross_perturbation_group is not None:
        protocol["cross_perturbation_group"] = cross_perturbation_group
    if cross_perturbation_method is not None:
        protocol["cross_perturbation_method"] = cross_perturbation_method
    if include_pd_key:
        if perturbation_discrimination is not None:
            protocol["perturbation_discrimination"] = perturbation_discrimination
        else:
            default_pd: dict = {
                "distance_metric": "l1_distance",
                "candidate_pool": "held_out_only",
                "tie_handling": "ordinal",
                "rank_denominator": (
                    "n"
                    if metric_canonical == "perturbation_discrimination_score"
                    else "not_applicable"
                ),
            }
            if metric_canonical == "topk_retrieval_accuracy":
                default_pd["top_k"] = 1
            protocol["perturbation_discrimination"] = default_pd
    return protocol


class PerturbationDiscriminationValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.metrics = v3_load_registries()

    def test_group_renamed_from_identity_matching(self) -> None:
        self.assertIn("perturbation_discrimination", CROSS_PERTURBATION_GROUPS)
        self.assertNotIn("identity_matching", CROSS_PERTURBATION_GROUPS)

    def test_required_on_perturbation_discrimination_and_forbidden_elsewhere(self) -> None:
        missing = make_discrimination_protocol(include_pd_key=False)
        with self.assertRaisesRegex(ValueError, "requires top-level perturbation_discrimination"):
            v3_validate_perturbation_discrimination(missing, path=Path("example.yaml"))

        unexpected = make_discrimination_protocol(
            metric_canonical="mse",
            cross_perturbation_group=None,
            cross_perturbation_method=None,
            include_pd_key=True,
        )
        with self.assertRaisesRegex(ValueError, "cannot set perturbation_discrimination"):
            v3_validate_perturbation_discrimination(unexpected, path=Path("example.yaml"))

    def test_valid_protocol_passes_full_v3_validation(self) -> None:
        for method in (
            "predicted_query_rank",
            "observed_query_rank",
            "unspecified_query_rank",
        ):
            for metric_id in sorted(V3_DISCRIMINATION_METRICS):
                with self.subTest(method=method, metric_id=metric_id):
                    proto = make_discrimination_protocol(
                        metric_canonical=metric_id,
                        cross_perturbation_method=method,
                    )
                    v3_validate_protocol(
                        proto,
                        path=Path("example.yaml"),
                        context_ids={"ctx"},
                        evidence_ids=set(EVIDENCE_BY_ID),
                        metrics=self.metrics,
                        evidence_by_id=EVIDENCE_BY_ID,
                    )

        bad_method_proto = make_discrimination_protocol(
            cross_perturbation_method="neighborhood_agreement"
        )
        with self.assertRaisesRegex(
            ValueError,
            "requires cross_perturbation_method in",
        ):
            v3_validate_perturbation_discrimination(
                bad_method_proto, path=Path("example.yaml")
            )

        retired_field_proto = make_discrimination_protocol()
        retired_field_proto["ranking_equivalence_family"] = "transposed-retrieval-rank-mae"
        with self.assertRaisesRegex(
            ValueError, "sets retired field ranking_equivalence_family"
        ):
            v3_validate_protocol(
                retired_field_proto,
                path=Path("example.yaml"),
                context_ids={"ctx"},
                evidence_ids=set(EVIDENCE_BY_ID),
                metrics=self.metrics,
                evidence_by_id=EVIDENCE_BY_ID,
            )

    def test_distance_metrics_reuse_canonical_metric_registry(self) -> None:
        self.assertTrue(
            (V3_DISCRIMINATION_DISTANCE_METRICS - {"unspecified"}).issubset(
                set(self.metrics)
            )
        )
        self.assertEqual(
            set(V3_DISCRIMINATION_DISTANCE_GROUPS),
            V3_DISCRIMINATION_DISTANCE_METRICS,
        )
        self.assertEqual(V3_DISCRIMINATION_DISTANCE_GROUPS["rmse"], "mse")
        self.assertEqual(V3_DISCRIMINATION_DISTANCE_GROUPS["l1_distance"], "mae")
        for group_slug in V3_DISCRIMINATION_DISTANCE_GROUPS.values():
            self.assertRegex(group_slug, r"^[a-z0-9]+(-[a-z0-9]+)*$")

    def test_rejects_inconsistent_rank_denominator(self) -> None:
        bad_pds_denom = make_discrimination_protocol(
            perturbation_discrimination={
                "distance_metric": "l1_distance",
                "candidate_pool": "held_out_only",
                "tie_handling": "ordinal",
                "rank_denominator": "not_applicable",
            },
        )
        with self.assertRaisesRegex(ValueError, "cannot set rank_denominator='not_applicable'"):
            v3_validate_perturbation_discrimination(bad_pds_denom, path=Path("example.yaml"))

        for non_pds_metric in (
            "topk_retrieval_accuracy",
            "retrieval_median_rank",
            "retrieval_reciprocal_rank",
        ):
            pd_block: dict = {
                "distance_metric": "cosine_similarity",
                "candidate_pool": "held_out_only",
                "tie_handling": "average_rank",
                "rank_denominator": "n",
            }
            if non_pds_metric == "topk_retrieval_accuracy":
                pd_block["top_k"] = 1
            bad_denom = make_discrimination_protocol(
                metric_canonical=non_pds_metric,
                perturbation_discrimination=pd_block,
            )
            with self.assertRaisesRegex(ValueError, "requires rank_denominator='not_applicable'"):
                v3_validate_perturbation_discrimination(bad_denom, path=Path("example.yaml"))

    def test_top_k_required_on_topk_retrieval_accuracy_and_forbidden_elsewhere(self) -> None:
        for valid_k in (1, 5, 10):
            valid_topk = make_discrimination_protocol(
                metric_canonical="topk_retrieval_accuracy",
                perturbation_discrimination={
                    "distance_metric": "mse",
                    "top_k": valid_k,
                    "candidate_pool": "held_out_only",
                    "tie_handling": "average_rank",
                    "rank_denominator": "not_applicable",
                },
            )
            v3_validate_protocol(
                valid_topk,
                path=Path("example.yaml"),
                context_ids={"ctx"},
                evidence_ids=set(EVIDENCE_BY_ID),
                metrics=self.metrics,
                evidence_by_id=EVIDENCE_BY_ID,
            )

        missing_k = make_discrimination_protocol(
            metric_canonical="topk_retrieval_accuracy",
            perturbation_discrimination={
                "distance_metric": "mse",
                "candidate_pool": "held_out_only",
                "tie_handling": "average_rank",
                "rank_denominator": "not_applicable",
            },
        )
        with self.assertRaisesRegex(
            ValueError, "topk_retrieval_accuracy requires perturbation_discrimination.top_k"
        ):
            v3_validate_perturbation_discrimination(missing_k, path=Path("example.yaml"))

        for bad_k in (True, False, 0, -1, -5, 1.5, "5", None):
            with self.subTest(bad_k=bad_k):
                invalid_k = make_discrimination_protocol(
                    metric_canonical="topk_retrieval_accuracy",
                    perturbation_discrimination={
                        "distance_metric": "mse",
                        "top_k": bad_k,
                        "candidate_pool": "held_out_only",
                        "tie_handling": "average_rank",
                        "rank_denominator": "not_applicable",
                    },
                )
                with self.assertRaisesRegex(ValueError, "expected positive integer"):
                    v3_validate_perturbation_discrimination(
                        invalid_k, path=Path("example.yaml")
                    )

        for non_topk_metric in (
            "perturbation_discrimination_score",
            "retrieval_median_rank",
            "retrieval_reciprocal_rank",
        ):
            with self.subTest(metric_canonical=non_topk_metric):
                forbidden_k = make_discrimination_protocol(
                    metric_canonical=non_topk_metric,
                    perturbation_discrimination={
                        "distance_metric": "l1_distance",
                        "top_k": 1,
                        "candidate_pool": "held_out_only",
                        "tie_handling": "ordinal",
                        "rank_denominator": (
                            "n"
                            if non_topk_metric == "perturbation_discrimination_score"
                            else "not_applicable"
                        ),
                    },
                )
                with self.assertRaisesRegex(
                    ValueError, "cannot set perturbation_discrimination.top_k"
                ):
                    v3_validate_perturbation_discrimination(
                        forbidden_k, path=Path("example.yaml")
                    )

    def test_v3_derive_wide_display_family_covers_all_discrimination_axes_and_uniform_mse(self) -> None:
        non_disc = make_discrimination_protocol(
            metric_canonical="rmse",
            cross_perturbation_group=None,
            cross_perturbation_method=None,
            include_pd_key=False,
        )
        self.assertEqual(
            v3_derive_wide_display_family(non_disc, self.metrics["rmse"]),
            "mse",
        )

        cases = [
            (
                "perturbation_discrimination_score",
                "observed_query_rank",
                {"distance_metric": "rmse"},
                "retrieval-rank-mse",
            ),
            (
                "perturbation_discrimination_score",
                "observed_query_rank",
                {"distance_metric": "l1_distance"},
                "retrieval-rank-mae",
            ),
            (
                "perturbation_discrimination_score",
                "observed_query_rank",
                {"distance_metric": "cosine_distance"},
                "retrieval-rank-cosine",
            ),
            (
                "perturbation_discrimination_score",
                "predicted_query_rank",
                {"distance_metric": "rmse"},
                "transposed-retrieval-rank-mse",
            ),
            (
                "perturbation_discrimination_score",
                "predicted_query_rank",
                {"distance_metric": "l2_distance"},
                "transposed-retrieval-rank-mse",
            ),
            (
                "topk_retrieval_accuracy",
                "predicted_query_rank",
                {"distance_metric": "cosine_similarity", "top_k": 1},
                "transposed-retrieval-top1-cosine",
            ),
            (
                "topk_retrieval_accuracy",
                "predicted_query_rank",
                {"distance_metric": "mse", "top_k": 5},
                "transposed-retrieval-top5-mse",
            ),
            (
                "topk_retrieval_accuracy",
                "observed_query_rank",
                {"distance_metric": "mae", "top_k": 1},
                "retrieval-top1-mae",
            ),
            (
                "retrieval_median_rank",
                "predicted_query_rank",
                {"distance_metric": "mse"},
                "transposed-retrieval-median-rank-mse",
            ),
            (
                "retrieval_reciprocal_rank",
                "observed_query_rank",
                {"distance_metric": "pearson"},
                "retrieval-reciprocal-rank-pearson",
            ),
            (
                "perturbation_discrimination_score",
                "predicted_query_rank",
                {"distance_metric": "energy_distance"},
                "transposed-retrieval-rank-energy",
            ),
            (
                "perturbation_discrimination_score",
                "predicted_query_rank",
                {"distance_metric": "topk_overlap"},
                "transposed-retrieval-rank-topk-recall",
            ),
            (
                "perturbation_discrimination_score",
                "predicted_query_rank",
                {"distance_metric": "unspecified"},
                "transposed-retrieval-rank-unspecified",
            ),
            (
                "perturbation_discrimination_score",
                "unspecified_query_rank",
                {"distance_metric": "cosine_distance"},
                "unspecified-retrieval-rank-cosine",
            ),
            (
                "perturbation_discrimination_score",
                "unspecified_query_rank",
                {"distance_metric": "mse"},
                "unspecified-retrieval-rank-mse",
            ),
            (
                "topk_retrieval_accuracy",
                "unspecified_query_rank",
                {"distance_metric": "mae", "top_k": 1},
                "unspecified-retrieval-top1-mae",
            ),
            (
                "retrieval_median_rank",
                "unspecified_query_rank",
                {"distance_metric": "pearson"},
                "unspecified-retrieval-median-rank-pearson",
            ),
            (
                "retrieval_reciprocal_rank",
                "unspecified_query_rank",
                {"distance_metric": "l1_distance"},
                "unspecified-retrieval-reciprocal-rank-mae",
            ),
        ]
        for metric_id, method, pd_extra, expected_wide in cases:
            with self.subTest(metric_id=metric_id, method=method, pd_extra=pd_extra):
                pd_block = {
                    "candidate_pool": "held_out_only",
                    "tie_handling": "ordinal",
                    "rank_denominator": (
                        "n"
                        if metric_id == "perturbation_discrimination_score"
                        else "not_applicable"
                    ),
                    **pd_extra,
                }
                proto = make_discrimination_protocol(
                    metric_canonical=metric_id,
                    cross_perturbation_method=method,
                    perturbation_discrimination=pd_block,
                )
                self.assertEqual(
                    v3_derive_wide_display_family(proto, self.metrics[metric_id]),
                    expected_wide,
                )

        top1 = make_discrimination_protocol(
            metric_canonical="topk_retrieval_accuracy",
            perturbation_discrimination={
                "distance_metric": "mse",
                "top_k": 1,
                "candidate_pool": "held_out_only",
                "tie_handling": "ordinal",
                "rank_denominator": "not_applicable",
            },
        )
        top5 = make_discrimination_protocol(
            metric_canonical="topk_retrieval_accuracy",
            perturbation_discrimination={
                "distance_metric": "mse",
                "top_k": 5,
                "candidate_pool": "held_out_only",
                "tie_handling": "ordinal",
                "rank_denominator": "not_applicable",
            },
        )
        col_top1 = v3_matrix_column(top1, self.metrics["topk_retrieval_accuracy"])
        col_top5 = v3_matrix_column(top5, self.metrics["topk_retrieval_accuracy"])
        self.assertNotEqual(col_top1, col_top5)
        self.assertIn("__transposed-retrieval-top1-mse__perturbation_discrimination", col_top1)
        self.assertIn("__transposed-retrieval-top5-mse__perturbation_discrimination", col_top5)

    def test_other_requires_non_empty_details(self) -> None:
        no_details = make_discrimination_protocol(
            perturbation_discrimination={
                "distance_metric": "l1_distance",
                "candidate_pool": "other",
                "tie_handling": "best_rank",
                "rank_denominator": "n_minus_1",
            },
        )
        with self.assertRaisesRegex(ValueError, "controlled value 'other' requires details"):
            v3_validate_perturbation_discrimination(no_details, path=Path("example.yaml"))

    def test_shared_tie_handling_validates_on_reporting_pipelines_and_de(self) -> None:
        validate_post_metric_steps(
            [
                {
                    "operation": "aggregation",
                    "unit": "metric",
                    "function": "mean_rank",
                    "tie_handling": "average_rank",
                    "evidence": ["code_eval"],
                    "confidence": "code_backed",
                }
            ],
            path=Path("example.yaml"),
            protocol_id="example",
            evidence_ids=set(EVIDENCE_BY_ID),
        )
        with self.assertRaisesRegex(ValueError, "requires tie_handling"):
            validate_post_metric_steps(
                [
                    {
                        "operation": "aggregation",
                        "unit": "metric",
                        "function": "mean_rank",
                        "evidence": ["code_eval"],
                        "confidence": "code_backed",
                    }
                ],
                path=Path("example.yaml"),
                protocol_id="example",
                evidence_ids=set(EVIDENCE_BY_ID),
            )
        with self.assertRaisesRegex(ValueError, "only allowed on rank aggregation"):
            validate_post_metric_steps(
                [
                    {
                        "operation": "aggregation",
                        "unit": "metric",
                        "function": "mean",
                        "tie_handling": "average_rank",
                        "evidence": ["code_eval"],
                        "confidence": "code_backed",
                    }
                ],
                path=Path("example.yaml"),
                protocol_id="example",
                evidence_ids=set(EVIDENCE_BY_ID),
            )
        v3_validate_de(
            {
                "method": "effect_size_only",
                "reference_population": "control",
                "multiple_testing": "not_applicable",
                "evidence_basis": "effect_size",
                "evaluated_object": "top_k_set",
                "thresholds": [],
                "applies_to": "both",
                "ranking_basis": "effect",
                "top_k": 20,
                "tie_handling": "ordinal",
            },
            path=Path("example.yaml"),
            owner="example de_definition",
        )
        with self.assertRaisesRegex(ValueError, "tie_handling requires top_k"):
            v3_validate_de(
                {
                    "method": "wilcoxon_mann_whitney",
                    "reference_population": "control",
                    "multiple_testing": "benjamini_hochberg",
                    "evidence_basis": "adjusted_p_value",
                    "evaluated_object": "binary_calls",
                    "thresholds": [{"quantity": "adjusted_p_value", "operator": "lt", "value": 0.05}],
                    "applies_to": "both",
                    "tie_handling": "ordinal",
                },
                path=Path("example.yaml"),
                owner="example de_definition",
            )

    def test_subblock_does_not_split_coarse_matrix_column(self) -> None:
        a = make_discrimination_protocol(
            perturbation_discrimination={
                "distance_metric": "l2_distance",
                "candidate_pool": "held_out_only",
                "tie_handling": "best_rank",
                "rank_denominator": "n_minus_1",
            },
        )
        b = make_discrimination_protocol(
            perturbation_discrimination={
                "distance_metric": "mse",
                "candidate_pool": "cross_context_pooled",
                "tie_handling": "average_rank",
                "rank_denominator": "n",
            },
        )
        c = make_discrimination_protocol(
            perturbation_discrimination={
                "distance_metric": "rmse",
                "candidate_pool": "held_out_plus_training",
                "tie_handling": "ordinal",
                "rank_denominator": "n",
            },
        )
        metric = self.metrics["perturbation_discrimination_score"]
        self.assertEqual(v3_matrix_column(a, metric), v3_matrix_column(b, metric))
        self.assertEqual(v3_matrix_column(a, metric), v3_matrix_column(c, metric))
        self.assertTrue(
            v3_matrix_column(a, metric).endswith(
                "__transposed-retrieval-rank-mse__perturbation_discrimination"
            )
        )


class PerturbationDiscriminationCorpusTests(unittest.TestCase):
    def test_corpus_has_no_identity_matching_and_all_discrimination_protocols_have_subblocks(self) -> None:
        disc_protocols = []
        for path in sorted(RECORDS_DIR.glob("*.yaml")):
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            citekey = doc["paper"]["citekey"]
            for proto in doc.get("protocols", []):
                self.assertNotIn("ranking_equivalence_family", proto, f"{citekey}__{proto['id']}")
                group = proto.get("cross_perturbation_group")
                self.assertNotEqual(group, "identity_matching", f"Stale group in {citekey}__{proto['id']}")
                if group == "perturbation_discrimination":
                    disc_protocols.append((citekey, proto))
                    self.assertIn(proto["metric_canonical"], V3_DISCRIMINATION_METRICS)
                    pd = proto.get("perturbation_discrimination")
                    self.assertIsInstance(pd, dict)
                    self.assertIn(pd["distance_metric"], V3_DISCRIMINATION_DISTANCE_METRICS)
                    self.assertIn(pd["candidate_pool"], V3_DISCRIMINATION_CANDIDATE_POOLS)
                    self.assertIn(pd["tie_handling"], V3_TIE_HANDLINGS)
                    self.assertIn(pd["rank_denominator"], V3_DISCRIMINATION_RANK_DENOMINATORS)
                    if proto["metric_canonical"] == "topk_retrieval_accuracy":
                        self.assertIn("top_k", pd, f"{citekey}__{proto['id']}")
                        self.assertIsInstance(pd["top_k"], int, f"{citekey}__{proto['id']}")
                        self.assertNotIsInstance(pd["top_k"], bool, f"{citekey}__{proto['id']}")
                        self.assertGreater(pd["top_k"], 0, f"{citekey}__{proto['id']}")
                    else:
                        self.assertNotIn("top_k", pd, f"{citekey}__{proto['id']}")
                else:
                    self.assertNotIn("perturbation_discrimination", proto)

        self.assertEqual(len(disc_protocols), 128)

    def test_weicapra_median_rank_has_dedicated_mse_median_family(self) -> None:
        metrics = v3_load_registries()
        doc = yaml.safe_load(
            (RECORDS_DIR / "weiCAPRAPredictsSinglecell2026.yaml").read_text(encoding="utf-8")
        )
        protos = {p["id"]: p for p in doc["protocols"]}
        median = protos["centroid_median_rank"]
        self.assertEqual(median["metric_canonical"], "retrieval_median_rank")
        self.assertNotIn("ranking_equivalence_family", median)
        self.assertEqual(
            v3_derive_wide_display_family(median, metrics["retrieval_median_rank"]),
            "transposed-retrieval-median-rank-mse",
        )
        self.assertEqual(median["perturbation_discrimination"]["rank_denominator"], "not_applicable")
        self.assertNotIn("top_k", median["perturbation_discrimination"])

    def test_protocols_csv_exports_discrimination_columns(self) -> None:
        with PROTOCOLS_CSV.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        disc_rows = [r for r in rows if r["cross_perturbation_group"] == "perturbation_discrimination"]
        self.assertEqual(len(disc_rows), 128)
        for row in disc_rows:
            self.assertTrue(row["discrimination_distance_metric"])
            self.assertTrue(row["discrimination_candidate_pool"])
            self.assertTrue(row["discrimination_tie_handling"])
            self.assertTrue(row["discrimination_rank_denominator"])
            if row["metric_canonical"] == "topk_retrieval_accuracy":
                self.assertGreater(int(row["discrimination_top_k"]), 0)
            else:
                self.assertEqual(row["discrimination_top_k"], "")
        non_disc_rows = [r for r in rows if r["cross_perturbation_group"] != "perturbation_discrimination"]
        for row in non_disc_rows:
            self.assertEqual(row["discrimination_distance_metric"], "")
            self.assertEqual(row["discrimination_top_k"], "")
            self.assertEqual(row["discrimination_candidate_pool"], "")
            self.assertEqual(row["discrimination_tie_handling"], "")
            self.assertEqual(row["discrimination_rank_denominator"], "")


if __name__ == "__main__":
    unittest.main()
