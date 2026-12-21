# Replay receipt — hipparcos_astrometry / 20261221T100903Z

- **Status:** `reproduced`
- **Replayed (UTC):** 2026-12-21T20:16:00Z · **Runtime:** 1.67 s
- **Code commit:** `57854f4bfe2c3cfc289483fbfccbd2cb9517b72a` · **Python:** 3.15.2
- **Original run:** `runs/hipparcos_astrometry/20261221T100903Z`

## What was checked

- Evidence items in original run: 22 · raw-file hashes verified: 22 (True)
- HTTP requests served from stored evidence (no network): 22
- Result fields compared: 3046 · mismatches: 0 (numeric tolerance: relative 1e-5, absolute 1e-8)
- Ignored (non-scientific) keys: artifacts_dir, created_at, elapsed_s, from_local_cache, generated_at, generated_at_utc, recorded_at_utc, replay, retrieved_at, retrieved_at_utc, run_dir, run_id, timestamp

## How to reproduce this replay

```bash
python scripts/replay_run.py --project hipparcos_astrometry
```

The replay re-executes `projects/<project>/run.py` in a temporary directory using a `ReplayClient` that serves every HTTP response from `evidence_raw/` of this run; no network is used. The temporary replay run is deleted after the comparison; only this receipt is kept.
