"""Focused tests for normalize_counts.target.strategy validation and corpus cleanup."""

from __future__ import annotations

from pathlib import Path
import unittest

import yaml

from database.build import (
    V3_NORMALIZE_COUNTS_METHODS,
    V3_NORMALIZE_COUNTS_TARGET_STRATEGIES,
    v3_validate_representation,
)


ROOT = Path(__file__).resolve().parents[2]
RECORDS_DIR = ROOT / "database" / "records"


def make_representation(target: object, *, method: str = "total_count") -> dict:
    return {
        "input_state": {
            "population": "single_cell",
            "space": "gene_expression",
            "expression_scale": "counts",
        },
        "steps": [
            {
                "operation": "normalize_counts",
                "method": method,
                "target": target,
                "evidence": ["preprocessing"],
            }
        ],
        "output": {"population": "single_cell", "space": "gene_expression"},
        "pipeline_completeness": "partial",
    }


class NormalizationTargetStrategyTests(unittest.TestCase):
    def test_controlled_vocabulary_includes_unknown(self) -> None:
        self.assertEqual(
            V3_NORMALIZE_COUNTS_TARGET_STRATEGIES,
            {"fixed", "median_input_total", "not_applicable", "unknown", "other"},
        )
        self.assertEqual(
            V3_NORMALIZE_COUNTS_METHODS,
            {"total_count", "transcripts_per_million", "deseq2_median_of_ratios", "other"},
        )

    def test_unknown_strategy_valid_with_null_or_omitted_value(self) -> None:
        for target in ({"strategy": "unknown", "value": None}, {"strategy": "unknown"}):
            with self.subTest(target=target):
                v3_validate_representation(
                    make_representation(target),
                    path=Path("example.yaml"),
                    owner="example",
                    evidence_ids={"preprocessing"},
                )

    def test_non_fixed_strategies_reject_non_null_values(self) -> None:
        for strategy in ("unknown", "median_input_total", "not_applicable", "other"):
            for bad_value in (10000, 1e4, "10000", False):
                with self.subTest(strategy=strategy, bad_value=bad_value):
                    with self.assertRaisesRegex(ValueError, "must use value: null"):
                        v3_validate_representation(
                            make_representation({"strategy": strategy, "value": bad_value}),
                            path=Path("example.yaml"),
                            owner="example",
                            evidence_ids={"preprocessing"},
                        )

    def test_fixed_strategy_requires_non_bool_numeric_value(self) -> None:
        v3_validate_representation(
            make_representation({"strategy": "fixed", "value": 10000}),
            path=Path("example.yaml"),
            owner="example",
            evidence_ids={"preprocessing"},
        )
        for bad_target in (
            {"strategy": "fixed", "value": None},
            {"strategy": "fixed", "value": True},
            {"strategy": "fixed", "value": "10000"},
            {"strategy": "bogus"},
            "unknown",
        ):
            with self.subTest(bad_target=bad_target):
                with self.assertRaises(ValueError):
                    v3_validate_representation(
                        make_representation(bad_target),
                        path=Path("example.yaml"),
                        owner="example",
                        evidence_ids={"preprocessing"},
                    )

    def test_corpus_remaining_other_targets_are_documented_heterogeneous_cases(self) -> None:
        remaining_other: set[str] = set()
        for path in sorted(RECORDS_DIR.glob("*.yaml")):
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            for proto in doc.get("protocols", []):
                for side in ("observed_representation", "predicted_representation"):
                    for step in proto.get(side, {}).get("steps", []):
                        if step.get("operation") == "normalize_counts":
                            target = step.get("target", {})
                            if target.get("strategy") == "other":
                                remaining_other.add(path.name)
                                self.assertIsNone(target.get("value"))
                                self.assertTrue(
                                    bool(str(step.get("details") or "").strip()),
                                    f"{path.name} {proto['id']} {side} normalize_counts other missing details",
                                )
        self.assertEqual(
            remaining_other,
            {
                "conciSinglecellPerturbationPrediction2026.yaml",
                "scCBGM.yaml",
                "wangPredictingTranscriptionalResponses2026.yaml",
            },
        )


if __name__ == "__main__":
    unittest.main()
