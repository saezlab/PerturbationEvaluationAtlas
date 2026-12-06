"""Tests for the cell_sample_size protocol ontology and SC corpus coverage."""

from __future__ import annotations

import csv
from pathlib import Path
import unittest

import yaml

from database.build import (
    V3_CELL_SAMPLE_SIZE_EQUAL_GUARANTEED,
    V3_CELL_SAMPLE_SIZE_N_ALLOWED,
    V3_CELL_SAMPLE_SIZE_N_REQUIRED,
    V3_CELL_SAMPLE_SIZE_POLICIES,
    V3_CELL_SAMPLE_SIZE_SUBSTANTIVE_POLICIES,
    v3_cell_sample_size_equal_guaranteed,
    v3_load_registries,
    v3_matrix_column,
    v3_validate_cell_sample_size,
    v3_validate_protocol,
)


ROOT = Path(__file__).resolve().parents[2]
RECORDS_DIR = ROOT / "database" / "records"
PROTOCOLS_CSV = ROOT / "data" / "protocols.csv"

EVIDENCE_BY_ID = {
    "paper_def": {"id": "paper_def", "source_type": "paper"},
    "code_eval": {"id": "code_eval", "source_type": "code"},
}


def make_protocol(
    *,
    population: str = "single_cell",
    cell_sample_size: dict | None = None,
    include_css_key: bool = True,
) -> dict:
    protocol = {
        "id": "example_metric",
        "contexts": ["ctx"],
        "observed_representation": {
            "input_state": {
                "population": "single_cell",
                "space": "gene_expression",
                "expression_scale": "log_expression",
            },
            "steps": [],
            "output": {"population": population, "space": "gene_expression"},
            "pipeline_completeness": "complete",
        },
        "predicted_representation": {
            "input_state": {
                "population": "single_cell",
                "space": "gene_expression",
                "expression_scale": "log_expression",
            },
            "steps": [],
            "output": {"population": population, "space": "gene_expression"},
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
        "metric_family": "joint_distribution" if population == "single_cell" else "centroid",
        "metric_reported": "Energy distance" if population == "single_cell" else "MSE",
        "metric_canonical": "energy_distance" if population == "single_cell" else "mse",
        "comparison_axis": (
            "across_cells_and_features_per_condition"
            if population == "single_cell"
            else "across_features_per_condition"
        ),
        "reference_population": "none",
        "code_review": {
            "outcome": "code_evidence_linked",
            "evidence": ["code_eval"],
            "details": "Verified in pinned code.",
        },
        "evidence": ["paper_def", "code_eval"],
        "confidence": "code_backed",
    }
    if include_css_key and cell_sample_size is not None:
        protocol["cell_sample_size"] = cell_sample_size
    return protocol


class CellSampleSizeValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.metrics = v3_load_registries()

    def test_required_on_sc_and_optional_on_non_sc(self) -> None:
        sc_missing = make_protocol(population="single_cell", include_css_key=False)
        with self.assertRaisesRegex(ValueError, "requires top-level cell_sample_size"):
            v3_validate_cell_sample_size(
                sc_missing,
                path=Path("example.yaml"),
                evidence_ids=set(EVIDENCE_BY_ID),
                evidence_by_id=EVIDENCE_BY_ID,
            )

        pbulk_missing = make_protocol(population="pseudobulk", include_css_key=False)
        v3_validate_protocol(
            pbulk_missing,
            path=Path("example.yaml"),
            context_ids={"ctx"},
            evidence_ids=set(EVIDENCE_BY_ID),
            metrics=self.metrics,
            evidence_by_id=EVIDENCE_BY_ID,
        )

    def test_valid_policies_and_equal_guaranteed_derivation(self) -> None:
        cases = [
            (
                {
                    "policy": "matched_equal",
                    "n_cells": 500,
                    "confidence": "code_backed",
                    "evidence": ["code_eval"],
                    "details": "Equalized to min(n_obs, n_pred, 500).",
                },
                "true",
            ),
            (
                {
                    "policy": "matched_equal",
                    "confidence": "explicit",
                    "evidence": ["paper_def"],
                    "details": "Equalized to min(n_obs, n_pred).",
                },
                "true",
            ),
            (
                {
                    "policy": "independent_cap",
                    "n_cells": 2000,
                    "confidence": "code_backed",
                    "evidence": ["code_eval"],
                    "details": "Independently capped at 2,000 per side.",
                },
                "false",
            ),
            (
                {
                    "policy": "fixed_predicted",
                    "n_cells": 128,
                    "confidence": "explicit",
                    "evidence": ["paper_def"],
                    "details": "All observed cells vs. 128 generated cells.",
                },
                "false",
            ),
            (
                {
                    "policy": "no_subsampling",
                    "confidence": "code_backed",
                    "evidence": ["code_eval"],
                    "details": "All supplied cells used without subsampling.",
                },
                "false",
            ),
            (
                {
                    "policy": "other",
                    "confidence": "code_backed",
                    "evidence": ["code_eval"],
                    "details": "Mini-batched equalized draws.",
                },
                "",
            ),
            (
                {
                    "policy": "not_applicable",
                    "confidence": "explicit",
                    "evidence": [],
                    "details": "Paired 1-to-1 cell-level comparison.",
                },
                "",
            ),
            (
                {
                    "policy": "unspecified",
                    "confidence": "uncertain",
                    "evidence": ["paper_def"],
                    "details": "Sample-size handling not stated.",
                    "unresolved_reason": "Paper does not mention cell subsampling.",
                },
                "",
            ),
        ]
        for block, expected_equal in cases:
            proto = make_protocol(population="single_cell", cell_sample_size=block)
            v3_validate_protocol(
                proto,
                path=Path("example.yaml"),
                context_ids={"ctx"},
                evidence_ids=set(EVIDENCE_BY_ID),
                metrics=self.metrics,
                evidence_by_id=EVIDENCE_BY_ID,
            )
            self.assertEqual(v3_cell_sample_size_equal_guaranteed(block), expected_equal)

    def test_rejects_invalid_n_cells_combinations(self) -> None:
        # Missing required n_cells on independent_cap / fixed_predicted
        for policy in ("independent_cap", "fixed_predicted"):
            proto = make_protocol(
                cell_sample_size={
                    "policy": policy,
                    "confidence": "code_backed",
                    "evidence": ["code_eval"],
                    "details": "Missing n_cells.",
                }
            )
            with self.assertRaisesRegex(ValueError, "requires positive integer n_cells"):
                v3_validate_cell_sample_size(
                    proto, path=Path("example.yaml"),
                    evidence_ids=set(EVIDENCE_BY_ID), evidence_by_id=EVIDENCE_BY_ID,
                )

        # Forbidden n_cells on no_subsampling / not_applicable / unspecified
        for policy in ("no_subsampling", "not_applicable", "unspecified"):
            block = {
                "policy": policy,
                "n_cells": 500,
                "confidence": "uncertain" if policy == "unspecified" else "explicit",
                "evidence": ["paper_def"],
                "details": "Forbidden n_cells.",
            }
            if policy == "unspecified":
                block["unresolved_reason"] = "Not documented."
            proto = make_protocol(cell_sample_size=block)
            with self.assertRaisesRegex(ValueError, "cannot set n_cells"):
                v3_validate_cell_sample_size(
                    proto, path=Path("example.yaml"),
                    evidence_ids=set(EVIDENCE_BY_ID), evidence_by_id=EVIDENCE_BY_ID,
                )

        # Non-positive or non-int n_cells
        for bad_n in (0, -10, True, "500", 500.5):
            proto = make_protocol(
                cell_sample_size={
                    "policy": "independent_cap",
                    "n_cells": bad_n,
                    "confidence": "code_backed",
                    "evidence": ["code_eval"],
                    "details": "Bad n_cells.",
                }
            )
            with self.assertRaisesRegex(ValueError, "positive integer"):
                v3_validate_cell_sample_size(
                    proto, path=Path("example.yaml"),
                    evidence_ids=set(EVIDENCE_BY_ID), evidence_by_id=EVIDENCE_BY_ID,
                )

    def test_rejects_unresolved_reason_and_evidence_violations(self) -> None:
        # Unspecified without unresolved_reason
        proto_missing_reason = make_protocol(
            cell_sample_size={
                "policy": "unspecified",
                "confidence": "uncertain",
                "evidence": ["paper_def"],
                "details": "Not specified.",
            }
        )
        with self.assertRaisesRegex(ValueError, "unresolved_reason"):
            v3_validate_cell_sample_size(
                proto_missing_reason, path=Path("example.yaml"),
                evidence_ids=set(EVIDENCE_BY_ID), evidence_by_id=EVIDENCE_BY_ID,
            )

        # Resolved with unresolved_reason
        proto_extra_reason = make_protocol(
            cell_sample_size={
                "policy": "no_subsampling",
                "confidence": "code_backed",
                "evidence": ["code_eval"],
                "details": "No subsampling.",
                "unresolved_reason": "Should not be present.",
            }
        )
        with self.assertRaisesRegex(ValueError, "cannot set unresolved_reason"):
            v3_validate_cell_sample_size(
                proto_extra_reason, path=Path("example.yaml"),
                evidence_ids=set(EVIDENCE_BY_ID), evidence_by_id=EVIDENCE_BY_ID,
            )

        # Substantive policy without evidence
        proto_no_ev = make_protocol(
            cell_sample_size={
                "policy": "no_subsampling",
                "confidence": "explicit",
                "evidence": [],
                "details": "No subsampling.",
            }
        )
        with self.assertRaisesRegex(ValueError, "non-empty list"):
            v3_validate_cell_sample_size(
                proto_no_ev, path=Path("example.yaml"),
                evidence_ids=set(EVIDENCE_BY_ID), evidence_by_id=EVIDENCE_BY_ID,
            )

        # code_backed without code evidence
        proto_non_code = make_protocol(
            cell_sample_size={
                "policy": "fixed_predicted",
                "n_cells": 100,
                "confidence": "code_backed",
                "evidence": ["paper_def"],
                "details": "Only paper evidence linked.",
            }
        )
        with self.assertRaisesRegex(ValueError, "requires at least one code evidence record"):
            v3_validate_cell_sample_size(
                proto_non_code, path=Path("example.yaml"),
                evidence_ids=set(EVIDENCE_BY_ID), evidence_by_id=EVIDENCE_BY_ID,
            )

    def test_cell_sample_size_stays_outside_matrix_column(self) -> None:
        metric = self.metrics["energy_distance"]
        p_equal = make_protocol(
            cell_sample_size={
                "policy": "matched_equal",
                "n_cells": 500,
                "confidence": "explicit",
                "evidence": ["paper_def"],
                "details": "Equalized to 500.",
            }
        )
        p_cap = make_protocol(
            cell_sample_size={
                "policy": "independent_cap",
                "n_cells": 2000,
                "confidence": "code_backed",
                "evidence": ["code_eval"],
                "details": "Capped at 2000.",
            }
        )
        self.assertEqual(
            v3_matrix_column(p_equal, metric),
            "single_cell__joint__gene_expression__uncentered__all__target-ordinary__unweighted__energy-distance",
        )
        self.assertEqual(v3_matrix_column(p_equal, metric), v3_matrix_column(p_cap, metric))

        p_marginal = {**p_equal, "metric_family": "marginal_distribution"}
        self.assertEqual(
            v3_matrix_column(p_marginal, metric),
            "single_cell__marginal__gene_expression__uncentered__all__target-ordinary__unweighted__energy-distance",
        )


class CellSampleSizeCorpusTests(unittest.TestCase):
    def test_every_sc_protocol_has_valid_cell_sample_size_and_csv_matches(self) -> None:
        with PROTOCOLS_CSV.open(newline="", encoding="utf-8") as handle:
            csv_rows = {row["protocol_id"]: row for row in csv.DictReader(handle)}

        sc_count = 0
        for path in sorted(RECORDS_DIR.glob("*.yaml")):
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            citekey = doc["paper"]["citekey"]
            ev_ids = {item["id"] for item in doc["evidence"]}
            for protocol in doc["protocols"]:
                pid = f"{citekey}__{protocol['id']}"
                row = csv_rows[pid]
                pop = protocol["observed_representation"]["output"]["population"]
                css = protocol.get("cell_sample_size")
                if pop == "single_cell":
                    sc_count += 1
                    self.assertIsInstance(css, dict, pid)
                    policy = css["policy"]
                    self.assertIn(policy, V3_CELL_SAMPLE_SIZE_POLICIES, pid)
                    self.assertFalse(set(css["evidence"]) - ev_ids, pid)
                    if policy in V3_CELL_SAMPLE_SIZE_SUBSTANTIVE_POLICIES:
                        self.assertTrue(css["evidence"], pid)
                    if policy in V3_CELL_SAMPLE_SIZE_N_REQUIRED:
                        self.assertIsInstance(css.get("n_cells"), int, pid)
                    if "n_cells" in css:
                        self.assertIn(policy, V3_CELL_SAMPLE_SIZE_N_ALLOWED, pid)
                    self.assertEqual(row["cell_sample_size_policy"], policy, pid)
                    self.assertEqual(
                        row["cell_sample_size_n"],
                        str(css["n_cells"]) if "n_cells" in css else "",
                        pid,
                    )
                    self.assertEqual(
                        row["cell_sample_size_equal_guaranteed"],
                        V3_CELL_SAMPLE_SIZE_EQUAL_GUARANTEED.get(policy, ""),
                        pid,
                    )
                elif css is None:
                    self.assertEqual(row["cell_sample_size_policy"], "", pid)
                    self.assertEqual(row["cell_sample_size_n"], "", pid)
                    self.assertEqual(row["cell_sample_size_equal_guaranteed"], "", pid)
        self.assertGreaterEqual(sc_count, 200)

    def test_seed_cell_sample_size_assignments(self) -> None:
        expected = {
            ("slim.yaml", "mmd_all"): ("matched_equal", 500),
            ("annFlux.yaml", "time_mmd_hvg"): ("matched_equal", 500),
            ("broad_obesity_ml_competition_2025.yaml", "multibandwidth_rbf_mmd"): ("matched_equal", 100),
            ("wangMultiFlowCoupledFlow2026.yaml", "mmd"): ("matched_equal", 2000),
            ("weiGeneralizableSinglecellPerturbation2026.yaml", "sciplex_energy_distance_hvg2000"): ("matched_equal", None),
            ("eVAE.yaml", "frechet_pca30"): ("matched_equal", 5000),
            ("shengURFPertUnrolledRegulatory2026.yaml", "wdist_top100"): ("matched_equal", None),
            ("shengURFPertUnrolledRegulatory2026.yaml", "edist_top100"): ("matched_equal", 2000),
            ("liSystematicComparisonSingleCell2025.yaml", "marginal_mmd_all"): ("matched_equal", 500),
            ("conciSinglecellPerturbationPrediction2026.yaml", "energy_distance_split_half"): ("independent_cap", 2048),
            ("perturbEnergy.yaml", "energy_distance_hvg2000"): ("independent_cap", 512),
            ("perturbEnergy.yaml", "sinkhorn_divergence_hvg2000"): ("independent_cap", 256),
            ("yuPerturbLDMConditionalLatent2026.yaml", "mmd"): ("independent_cap", 5000),
            ("yuPerturbLDMConditionalLatent2026.yaml", "wasserstein"): ("independent_cap", 2000),
            ("wuPerturbCellRLVerifierGuidedReinforcement2026.yaml", "energy"): ("fixed_predicted", 128),
            ("liouGraphguidedFlowMatching2026.yaml", "wasserstein2_top20_de"): ("fixed_predicted", 100),
            ("perturbench.yaml", "energy_gex"): ("fixed_predicted", 1000),
            ("doloris.yaml", "energy_all"): ("fixed_predicted", 100),
            ("popPert.yaml", "gene_averaged_emd"): ("no_subsampling", None),
            ("popPert.yaml", "energy_distance"): ("independent_cap", 2000),
            ("scREPA.yaml", "marginal_wasserstein_sum_all"): ("no_subsampling", None),
            ("scCBGM.yaml", "relative_mmd"): ("no_subsampling", None),
            ("morph.yaml", "mmd_rbf_uncentered_top50_de"): ("other", None),
            ("pengUnbalancedPerturbationDynamics2026.yaml", "latent_energy"): ("unspecified", None),
            ("cellflow.yaml", "mmd_pca30"): ("other", 10000),
            ("dcaf.yaml", "mse_lfc_non_silent"): ("not_applicable", None),
            ("samsVAE.yaml", "relative_iwelbo_norman"): ("not_applicable", None),
            ("stateXDiff.yaml", "wasserstein_top100"): ("unspecified", None),
        }
        cache: dict[str, dict] = {}
        for (filename, pid), (exp_policy, exp_n) in expected.items():
            doc = cache.setdefault(
                filename, yaml.safe_load((RECORDS_DIR / filename).read_text(encoding="utf-8"))
            )
            proto = next(item for item in doc["protocols"] if item["id"] == pid)
            css = proto["cell_sample_size"]
            self.assertEqual(css["policy"], exp_policy, f"{filename}:{pid}")
            self.assertEqual(css.get("n_cells"), exp_n, f"{filename}:{pid}")


if __name__ == "__main__":
    unittest.main()
