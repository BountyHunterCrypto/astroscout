# Replay receipt — desi_spectra / 20261221T100714Z

- **Status:** `reproduced`
- **Replayed (UTC):** 2026-12-21T20:15:42Z · **Runtime:** 10.68 s
- **Code commit:** `57854f4bfe2c3cfc289483fbfccbd2cb9517b72a` · **Python:** 3.15.2
- **Original run:** `runs/desi_spectra/20261221T100714Z`

## What was checked

- Evidence items in original run: 21 · raw-file hashes verified: 21 (True)
- HTTP requests served from stored evidence (no network): 15
- Result fields compared: 2071 · mismatches: 0 (numeric tolerance: relative 1e-5, absolute 1e-8)
- Ignored (non-scientific) keys: artifacts_dir, created_at, elapsed_s, from_local_cache, generated_at, generated_at_utc, recorded_at_utc, replay, retrieved_at, retrieved_at_utc, run_dir, run_id, timestamp

## Notes

- DESI local caches reconstructed from evidence: {'spectra': 3, 'fibermap': True, 'extratile': True}
- evidence records not requested during replay: ['EV-DESI-0005', 'EV-DESI-0006', 'EV-DESI-0007', 'EV-DESI-0008', 'EV-DESI-0009', 'EV-DESI-0018']

## How to reproduce this replay

```bash
python scripts/replay_run.py --project desi_spectra
```

The replay re-executes `projects/<project>/run.py` in a temporary directory using a `ReplayClient` that serves every HTTP response from `evidence_raw/` of this run; no network is used. The temporary replay run is deleted after the comparison; only this receipt is kept.
