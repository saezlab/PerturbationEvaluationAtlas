# Perturbation evaluation admissions · 12 December 2026

Twenty Zotero items added between 2 and 12 December 2026 were not yet in LiteratureDB. Three meet the Atlas admission rule and were admitted to LiteratureDB and curated here. The batch adds **27 atomic protocols**, **36 evaluation contexts**, **48 reporting pipelines**, **44 evidence entries** and **1 dataset record**.

The remaining items were not admitted. Among them, four duplicate entries of the curators' own manuscript are handled separately, and a study of how the ground truth is defined uses a bulk RNA-seq readout. UniPerturb, Tahoe Signatures, HiMAP-seq, PhysiSpatial and the cell-state-language paper were checked against their full text and set aside.

## Decisions by work

| Work | Disposition | Protocols | Evaluation decision |
|---|---|---:|---|
| [Small-model zero-shot predictor](../../database/records/mukhtarovSmallModelApproachZeroShot2026.yaml) | Added | 7 | Virtual Cell Challenge H1 responses withheld; the same perturbations measured in other cell lines are inputs. Seven cell-eval 0.7.2 metrics on the official test split, on all 300 H1 perturbations across three splits, and on a K562 target with K562 cells removed from every source profile. The scorer, the predicted-cell construction and the composite are linked at pinned commits of the authors' repository, cell-eval and pdex. pdex 0.2.2 applies Benjamini–Hochberg within each perturbation, as the paper states. |
| [CrispyDrug](../../database/records/saabCrispyDrugCausalFramework2026.yaml) | Added | 10 | Ten held-out drugs (sci-Plex 3) and ten held-out genes (Replogle K562) in K562, and the same drugs plus 11 Jiang 2025 genes across K562, A549 and MCF7. MAE, MSE, R², Pearson and Spearman on post-perturbation expression. Table 7 is per perturbation. Table 2 does not say whether scores pool cells and genes, so its comparison axis is unresolved. The only code is an anonymous repository without the script that produced the tables. The undefined DE-consistency metrics of Tables 3 and 8 are not recorded. |
| [CellGemma](../../database/records/wangPredictingTranscriptionalResponses2026.yaml) | Added | 10 | 27 of 32 benchmark settings across eight single-cell datasets and seven holdout regimes. Top-K DEG R², MMD and 1-Wasserstein, Pearson delta and six DE metrics, with per-setting means, Normalized Recovery and Benchmark Score. LINCS L1000 (bulk) and the two TISCH2 clinical-cohort settings are not recorded. The Hugging Face release contains inference code only, without evaluation code or split files. |

## Dataset records

- [svensson2026_emerald_bay](../../database/datasets/svensson2026_emerald_bay.yaml), introduced in the Rhaister preprint and used by CellGemma.

The CellGemma Nadig & Replogle K562 setting uses the provisional identifier `replogle2022_k562_unspecified` because the paper does not say which Replogle K562 screen it used.

## Evidence state

Paper evidence is anchored to line ranges in the Mathpix Markdown of each primary PDF, imported into LiteratureDB with local figures on 13 December 2026. A repeated table caption in the CellGemma appendix is pinned to Table A.9, the table its locator names.

## Open items

- LiteratureDB held CellGemma twice. `lit_01M8TSJQ6EC6VF1887TGYQFCW0` (citekey `wangPredictingTranscriptionalResponses`) came from Zotero item AD4WQAGE, which is now in the Zotero trash. This admission created `lit_01M9MSQKTRBYR953584VM2QRXR` from the replacement bioRxiv item FKNZP6QF, which the record uses. The older work is now inactive in LiteratureDB.
- The `dong_cytokines` dataset record cited the scDRP preprint, which uses the data, as its source. It now cites Dong et al. 2023 (CINEMA-OT, [10.1038/s41592-023-02040-5](https://doi.org/10.1038/s41592-023-02040-5)) and the Dryad release ([10.5061/dryad.4xgxd25g1](https://doi.org/10.5061/dryad.4xgxd25g1)), which C2S, STACK, scDRP and CellGemma all cite.
- `Royoone/GRAFT-reproducibility`, which the Luo 2026 record cites for all 26 code-backed protocols, returned HTTP 404 by 12 December 2026. No archived copy exists, and the authors' replacement repositories (`GRAFT`, `GRAFT-manuscript-reproduction`) lack the metric code. The protocols stay code-backed because the code was checked at a pinned commit while public and the record keeps the quoted lines. Each code review and code evidence entry now notes the removal. The internal and external ranking steps are also linked to `reproduce.py` in `GRAFT-manuscript-reproduction` at `0d1bc69`.

## Primary source files

| Work | Public source | PDF SHA-256 |
|---|---|---|
| Small-model zero-shot predictor | [arXiv 2612.12026](https://arxiv.org/abs/2612.12026) | `ede2c0e907b3ea23c9dcb07b498daacd388af0070a84ac68c3665ffbfab3e510` |
| CrispyDrug | [arXiv 2612.06605](https://arxiv.org/abs/2612.06605) | `4568d577cb1823ae2babae2bdb45cdd52df1dfe7e1edfdcfa2dbe4f9ff70c654` |
| CellGemma | [Technical report](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf), [bioRxiv](https://doi.org/10.64898/2026.12.02.770332) | `2bc6a2c2274f14bbab0afdad8dfdecb010e6844645d7f0885d92acf4bac69df8` |

The CellGemma PDF is the Google DeepMind technical report dated 1 December 2026, attached to the bioRxiv Zotero item.
