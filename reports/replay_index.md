# AstroScout replay index — reproducibility receipts

Generated (UTC): 2026-12-21T20:18:36Z

Each project's latest run was re-executed offline from its stored raw evidence (`evidence_raw/`) with the `ReplayClient` and compared field-by-field with the committed `results.json`. A `reproduced` status means every scientific field matched within tolerance (relative 1e-5 / absolute 1e-8) with zero network requests. See `docs/REPLAY.md` for the method and each run's `replay_receipt.md` for details.

| Project | Run | Status | Fields compared | Mismatches | Evidence hashes | Requests served from evidence | Runtime (s) | Receipt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `tess_exoplanets` | 20261221T095710Z | reproduced | 345 | 0 | 4/4 | 4 | 15.2 | [receipt](../runs/tess_exoplanets/20261221T095710Z/replay_receipt.md) |
| `kepler_exoplanets` | 20261221T095732Z | reproduced | 392 | 0 | 6/6 | 6 | 12.85 | [receipt](../runs/kepler_exoplanets/20261221T095732Z/replay_receipt.md) |
| `jwst_followup` | 20261221T095750Z | reproduced | 1270 | 0 | 19/24 | 4 | 3.93 | [receipt](../runs/jwst_followup/20261221T095750Z/replay_receipt.md) |
| `rubin_asteroids` | 20261221T095757Z | reproduced | 2358 | 0 | 32/32 | 32 | 14.42 | [receipt](../runs/rubin_asteroids/20261221T095757Z/replay_receipt.md) |
| `legacysurvey_asteroids` | 20261221T095826Z | reproduced | 1762 | 0 | 36/36 | 36 | 7.19 | [receipt](../runs/legacysurvey_asteroids/20261221T095826Z/replay_receipt.md) |
| `desi_spectra` | 20261221T100714Z | reproduced | 2071 | 0 | 21/21 | 15 | 10.68 | [receipt](../runs/desi_spectra/20261221T100714Z/replay_receipt.md) |
| `gaia_astrometry` | 20261221T100743Z | reproduced | 3258 | 0 | 22/22 | 22 | 4.33 | [receipt](../runs/gaia_astrometry/20261221T100743Z/replay_receipt.md) |
| `hipparcos_astrometry` | 20261221T100903Z | reproduced | 3046 | 0 | 22/22 | 22 | 1.67 | [receipt](../runs/hipparcos_astrometry/20261221T100903Z/replay_receipt.md) |
| `crossmatch_hub` | 20261221T200334Z | reproduced | 2057 | 0 | 17/17 | 17 | 2.58 | [receipt](../runs/crossmatch_hub/20261221T200334Z/replay_receipt.md) |
| `host_catalog` | 20261221T195353Z | reproduced | 1416 | 0 | 44/44 | 43 | 12.41 | [receipt](../runs/host_catalog/20261221T195353Z/replay_receipt.md) |
| `injection_recovery` | 20261221T190251Z | reproduced | 2080 | 0 | 8/8 | 3 | 19.01 | [receipt](../runs/injection_recovery/20261221T190251Z/replay_receipt.md) |
| `time_audit` | 20261221T190935Z | reproduced | 824 | 0 | 26/26 | 22 | 5.63 | [receipt](../runs/time_audit/20261221T190935Z/replay_receipt.md) |
| `alert_dossier` | 20261221T190830Z | reproduced | 497 | 0 | 7/7 | 6 | 1.43 | [receipt](../runs/alert_dossier/20261221T190830Z/replay_receipt.md) |
| `literature_prior` | 20261221T190315Z | reproduced | 1741 | 0 | 17/17 | 17 | 3.65 | [receipt](../runs/literature_prior/20261221T190315Z/replay_receipt.md) |

Regenerate with `python scripts/replay_run.py --all`.
