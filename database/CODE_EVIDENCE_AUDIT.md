# Code evidence audit

This network-backed audit resolves every code evidence record to the exact repository, commit, file, and line range stored in the Atlas. Token recall is a source-fidelity check, not a substitute for semantic review.

- Code evidence records: 2193
- Supported by pinned range: 2193
- Records requiring repair or manual adjudication: 0

## Status counts

- `supported_by_pinned_range`: 2193

## Records requiring attention

| Evidence | Status | Details |
|---|---|---|

## Removed repositories

Rows verified while their repository was public are kept as verified. Their `details` column records the removal.

| Repository | Pinned commit | Records | Removal |
|---|---|---:|---|
| `Royoone/GRAFT-reproducibility` | `31877d3c3d0934b8345373170edcf90eda314229` | 8 (`luoCrossmodalTransferEnables2026`) | HTTP 404 by 12 December 2026. The authors' replacement repositories, `Royoone/GRAFT` and `Royoone/GRAFT-manuscript-reproduction`, do not contain the cited files. The two ranking steps are also linked in `GRAFT-manuscript-reproduction` at `0d1bc69b7f2c97ab2bed641a03e727947facae1c`. |
