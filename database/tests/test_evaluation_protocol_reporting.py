from __future__ import annotations

import csv
import unittest
from pathlib import Path

from database.build import (
    feature_k_bin,
    load_reporting_tier_rules,
)


class EvaluationProtocolReportingTest(unittest.TestCase):
    def test_feature_k_bins_are_derived_from_exact_values(self) -> None:
        self.assertEqual(feature_k_bin({"feature_k": 20}), "1-50")
        self.assertEqual(feature_k_bin({"feature_k": 50}), "1-50")
        self.assertEqual(feature_k_bin({"feature_k": 100}), "51-250")
        self.assertEqual(feature_k_bin({"feature_k": 1000}), "251-1000")
        self.assertEqual(feature_k_bin({"feature_k": "5000+"}), ">1000")
        self.assertEqual(
            feature_k_bin({"feature_k": "dataset-specific 1000 or 2000"}),
            "variable",
        )
        self.assertEqual(
            feature_k_bin({"feature_k": "observed significant DEG count"}),
            "truth-set-sized",
        )
        self.assertIsNone(feature_k_bin({"feature_set": "All", "feature_k": 8561}))
        self.assertIsNone(
            feature_k_bin({"comparison_features": {"feature_set": "all", "k": 8561}})
        )
        self.assertEqual(
            feature_k_bin({"comparison_features": {"feature_set": "hvg", "k": 2000}}),
            ">1000",
        )

    def test_k562_reporting_rules_use_only_two_tiers(self) -> None:
        rules = load_reporting_tier_rules()
        self.assertTrue(rules)
        tiers = {
            tier
            for rule in rules.values()
            for tier in [rule["default"], *rule.get("overrides", {}).values()]
        }
        self.assertEqual(tiers, {"main", "supplementary"})

    def test_every_configured_k562_anchor_record_has_a_reporting_tier(self) -> None:
        output = (
            Path(__file__).resolve().parents[1]
            .parent / "data"
            / "protocol_contexts.csv"
        )
        with output.open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        configured = set(load_reporting_tier_rules())
        scoped = [
            row
            for row in rows
            if (row["paper"], row["context_id"].split("__", 1)[1], row["dataset"])
            in configured
        ]
        self.assertTrue(scoped)
        self.assertEqual(
            {row["reporting_tier"] for row in scoped},
            {"main", "supplementary"},
        )
        self.assertTrue(
            all(row["reporting_tier_evidence_ids"] for row in scoped)
        )

    def test_sun_sampling_is_explicit_in_protocol_contexts(self) -> None:
        output = (
            Path(__file__).resolve().parents[1]
            .parent / "data"
            / "protocol_contexts.csv"
        )
        with output.open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        sun = {
            row["context_id"].split("__", 1)[1]: row["evaluation_sampling"]
            for row in rows
            if row["paper"] == "sunRethinkingPerturbationPrediction2026"
        }
        self.assertEqual(sun["k562_unseen_gene_full"], "all_pairs")
        self.assertEqual(
            sun["k562_unseen_gene_perturbqa"], "non_de_downsampled"
        )


if __name__ == "__main__":
    unittest.main()
