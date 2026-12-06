"""Tests for structured reference_construction, additive_single_perturbations, and matrix_column identity."""

from __future__ import annotations

from collections import defaultdict
import csv
import json
from pathlib import Path
import unittest

import yaml

from database import build as db_build


ROOT = Path(__file__).resolve().parents[2]
RECORDS_DIR = ROOT / "database" / "records"
PROTOCOLS_CSV = ROOT / "data" / "protocols.csv"
PROTOCOLS_JSON = ROOT / "public" / "data" / "protocols.json"


def _base_protocol(**overrides: object) -> dict[str, object]:
    rep = {
        "input_state": {
            "population": "pseudobulk",
            "space": "gene_expression",
            "expression_scale": "log_expression",
        },
        "steps": [
            {"operation": "subtract_reference", "reference_population": "control"},
        ],
        "output": {"population": "pseudobulk", "space": "gene_expression"},
        "pipeline_completeness": "complete",
        "evidence": ["ev_paper"],
    }
    proto: dict[str, object] = {
        "id": "pearson_delta",
        "contexts": ["ctx1"],
        "observed_representation": rep,
        "predicted_representation": rep,
        "comparison_features": {
            "feature_set": "all",
            "target_gene_policy": {
                "policy": "ordinary",
                "confidence": "explicit",
                "evidence": ["ev_paper"],
                "details": "All genes scored ordinarily.",
            },
        },
        "feature_weighting": {"scheme": "unweighted"},
        "metric_family": "centroid",
        "metric_reported": "Pearson delta",
        "metric_canonical": "pearson",
        "comparison_axis": "across_features_per_condition",
        "reference_population": "control",
        "reference_construction": {
            "matching_policy": "matched",
            "matching_factors": ["plate", "cell_line"],
            "pairing": "split_observed",
            "confidence": "explicit",
            "evidence": ["ev_paper"],
            "details": "Disjoint random halves of plate- and cell-line-matched DMSO controls.",
        },
        "code_review": {"outcome": "no_verifiable_code", "details": "No public code."},
        "evidence": ["ev_paper"],
        "confidence": "explicit",
    }
    proto.update(overrides)
    return proto


class ReferenceConstructionValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.metrics = db_build.v3_load_registries()
        cls.evidence_by_id = {
            "ev_paper": {"id": "ev_paper", "source_type": "paper"},
            "ev_code": {
                "id": "ev_code",
                "source_type": "code",
                "commit": "0" * 40,
                "file_path": "eval.py",
            },
        }

    def _validate(self, proto: dict[str, object]) -> None:
        db_build.v3_validate_protocol(
            proto,
            path=Path("example.yaml"),
            context_ids={"ctx1"},
            evidence_ids=set(self.evidence_by_id),
            metrics=self.metrics,
            evidence_by_id=self.evidence_by_id,
        )

    def test_valid_resolved_and_sampled_protocol(self) -> None:
        proto = _base_protocol()
        rc = dict(proto["reference_construction"])  # type: ignore[arg-type]
        rc["sampling"] = "fixed_count"
        rc["sample_size"] = 500
        rc["confidence"] = "code_backed"
        rc["evidence"] = ["ev_code"]
        proto["reference_construction"] = rc
        self._validate(proto)

    def test_none_forbids_reference_construction_and_legacy_details(self) -> None:
        uncentered_rep = {
            "input_state": {
                "population": "pseudobulk",
                "space": "gene_expression",
                "expression_scale": "log_expression",
            },
            "steps": [],
            "output": {"population": "pseudobulk", "space": "gene_expression"},
            "pipeline_completeness": "complete",
            "evidence": ["ev_paper"],
        }
        proto = _base_protocol(
            observed_representation=uncentered_rep,
            predicted_representation=uncentered_rep,
            reference_population="none",
        )
        del proto["reference_construction"]
        self._validate(proto)

        with self.assertRaisesRegex(ValueError, "cannot set reference_construction"):
            self._validate({**proto, "reference_construction": _base_protocol()["reference_construction"]})

        with self.assertRaisesRegex(ValueError, "legacy top-level reference_details"):
            self._validate({**proto, "reference_details": "stale"})

    def test_non_none_requires_reference_construction_and_rejects_legacy_details(self) -> None:
        proto = _base_protocol()
        del proto["reference_construction"]
        with self.assertRaisesRegex(ValueError, "requires top-level reference_construction"):
            self._validate(proto)

        proto_with_legacy = _base_protocol(reference_details="legacy string")
        with self.assertRaisesRegex(ValueError, "legacy top-level reference_details"):
            self._validate(proto_with_legacy)

    def test_matching_policy_and_factors_rules(self) -> None:
        # matched requires matching_factors
        proto = _base_protocol()
        rc = dict(proto["reference_construction"])  # type: ignore[arg-type]
        del rc["matching_factors"]
        proto["reference_construction"] = rc
        with self.assertRaisesRegex(ValueError, "requires matching_factors"):
            self._validate(proto)

        # no_matching forbids matching_factors
        proto2 = _base_protocol()
        rc2 = dict(proto2["reference_construction"])  # type: ignore[arg-type]
        rc2["matching_policy"] = "no_matching"
        proto2["reference_construction"] = rc2
        with self.assertRaisesRegex(ValueError, "cannot set matching_factors"):
            self._validate(proto2)

        # valid no_matching without factors
        del rc2["matching_factors"]
        self._validate(proto2)

        # reject unknown factor such as 'context'
        proto3 = _base_protocol()
        rc3 = dict(proto3["reference_construction"])  # type: ignore[arg-type]
        rc3["matching_factors"] = ["context"]
        proto3["reference_construction"] = rc3
        with self.assertRaisesRegex(ValueError, "contains invalid value"):
            self._validate(proto3)

    def test_sampling_and_sample_size_rules(self) -> None:
        proto = _base_protocol()
        rc = dict(proto["reference_construction"])  # type: ignore[arg-type]
        rc["sampling"] = "fixed_count"
        proto["reference_construction"] = rc
        with self.assertRaisesRegex(ValueError, "requires positive integer sample_size"):
            self._validate(proto)

        rc["sampling"] = "sampled_unspecified"
        rc["sample_size"] = 500
        with self.assertRaisesRegex(ValueError, "cannot set sample_size"):
            self._validate(proto)

        del rc["sample_size"]
        self._validate(proto)

        del rc["sampling"]
        rc["sample_size"] = 500
        with self.assertRaisesRegex(ValueError, "cannot set sample_size without sampling='fixed_count'"):
            self._validate(proto)

    def test_unresolved_reason_and_code_backed_rules(self) -> None:
        proto = _base_protocol()
        rc = dict(proto["reference_construction"])  # type: ignore[arg-type]
        rc["pairing"] = "unspecified"
        proto["reference_construction"] = rc
        with self.assertRaisesRegex(ValueError, "requires a non-empty unresolved_reason"):
            self._validate(proto)

        rc["unresolved_reason"] = "Source does not document control pairing."
        self._validate(proto)

        # resolved cannot set unresolved_reason
        rc["pairing"] = "shared_observed"
        with self.assertRaisesRegex(ValueError, "cannot set unresolved_reason"):
            self._validate(proto)

        # code_backed requires code evidence
        del rc["unresolved_reason"]
        rc["confidence"] = "code_backed"
        with self.assertRaisesRegex(ValueError, "requires at least one code evidence record"):
            self._validate(proto)

    def test_subtract_reference_rejects_reference_scope_and_legacy_component_perturbations(self) -> None:
        proto = _base_protocol()
        bad_rep = {
            **proto["observed_representation"],  # type: ignore[dict-item]
            "steps": [
                {
                    "operation": "subtract_reference",
                    "reference_population": "control",
                    "reference_scope": "matched_context",
                }
            ],
        }
        proto["observed_representation"] = bad_rep
        with self.assertRaisesRegex(ValueError, "subtract_reference has unsupported keys"):
            self._validate(proto)

        proto2 = _base_protocol(reference_population="component_perturbations")
        with self.assertRaisesRegex(ValueError, "invalid reference_population"):
            self._validate(proto2)

        # additive_single_perturbations is accepted
        add_rep = {
            **proto["observed_representation"],  # type: ignore[dict-item]
            "steps": [
                {
                    "operation": "subtract_reference",
                    "reference_population": "additive_single_perturbations",
                }
            ],
        }
        proto3 = _base_protocol(
            reference_population="additive_single_perturbations",
            observed_representation=add_rep,
            predicted_representation=add_rep,
        )
        self._validate(proto3)
        self.assertIn("additive_single_perturbations", db_build.NEGATIVE_REFERENCES)
        db_build.validate_post_metric_steps(
            [
                {
                    "operation": "baseline_normalization",
                    "reference_scope": ["perturbation"],
                    "negative_reference": "additive_single_perturbations",
                    "formula": "ratio_to_baseline",
                    "orientation": "lower_is_better",
                    "clipping": "none",
                    "invalid_case_handling": "not_applicable",
                    "evidence": ["ev_paper"],
                    "confidence": "explicit",
                }
            ],
            path=Path("example.yaml"),
            protocol_id="additive_norm",
            evidence_ids=set(self.evidence_by_id),
        )


class ReferenceConstructionCorpusTests(unittest.TestCase):
    def test_no_matrix_column_collides_across_reference_populations(self) -> None:
        with PROTOCOLS_CSV.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        by_col: dict[str, set[str]] = defaultdict(set)
        for row in rows:
            by_col[row["matrix_column"]].add(row["reference_population"])
        collisions = {col: sorted(rps) for col, rps in by_col.items() if len(rps) > 1}
        self.assertEqual(collisions, {})

    def test_corpus_clean_of_legacy_reference_fields_and_tokens(self) -> None:
        Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
        for path in sorted(RECORDS_DIR.glob("*.yaml")):
            doc = yaml.load(path.read_text(encoding="utf-8"), Loader=Loader)
            for proto in doc.get("protocols") or []:
                self.assertNotIn("reference_details", proto, f"{path.name}:{proto['id']}")
                self.assertNotEqual(
                    proto.get("reference_population"),
                    "component_perturbations",
                    f"{path.name}:{proto['id']}",
                )
                for side in ("observed_representation", "predicted_representation"):
                    for step in proto[side].get("steps") or []:
                        if step.get("operation") == "subtract_reference":
                            self.assertNotIn("reference_scope", step, f"{path.name}:{proto['id']}")
                            self.assertNotEqual(
                                step.get("reference_population"),
                                "component_perturbations",
                                f"{path.name}:{proto['id']}",
                            )

    def test_spot_checked_reference_assignments_in_public_export(self) -> None:
        rows = {
            row["protocol_id"]: row
            for row in json.loads(PROTOCOLS_JSON.read_text(encoding="utf-8"))
        }
        conci = rows["conciSinglecellPerturbationPrediction2026__pearson_delta_split_half"]
        self.assertEqual(conci["reference_population"], "control")
        self.assertEqual(conci["reference_pairing"], "split_observed")

        kawsar = rows["kawsarTransferringCRISPRiKnockdown2026__pearson_delta"]
        self.assertEqual(kawsar["reference_population"], "control")
        self.assertEqual(kawsar["reference_pairing"], "shared_observed")
        self.assertEqual(kawsar["reference_sampling"], "fixed_count")
        self.assertEqual(kawsar["reference_sample_size"], "500")

        luo = rows["luoCrossmodalTransferEnables2026__pearson_all_976_genes"]
        self.assertEqual(luo["reference_population"], "control")
        self.assertEqual(luo["reference_pairing"], "observed_only")

        scarchon = rows["scArchon__squared_pearson_top20_de"]
        self.assertEqual(scarchon["reference_population"], "none")
        self.assertEqual(scarchon["reference_pairing"], "")
        self.assertEqual(scarchon["reference_details"], "")

        dcaf = rows["dcaf__mse_remaining_silent"]
        self.assertEqual(dcaf["reference_population"], "none")
        self.assertEqual(dcaf["reference_details"], "")

        strand = rows["strand__delta_pearson_absolute"]
        self.assertEqual(strand["reference_population"], "control")
        self.assertEqual(strand["reference_matching_policy"], "matched")
        self.assertEqual(strand["reference_matching_factors"], "cell_line")

        clamp = rows["clamp__pearson_nonadditive_residual"]
        self.assertEqual(clamp["reference_population"], "additive_single_perturbations")
        self.assertEqual(clamp["reference_pairing"], "separate_predicted")


if __name__ == "__main__":
    unittest.main()
