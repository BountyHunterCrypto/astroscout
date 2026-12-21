# Replay receipt — host_catalog / 20261221T195353Z

- **Status:** `reproduced`
- **Replayed (UTC):** 2026-12-21T20:16:06Z · **Runtime:** 12.41 s
- **Code commit:** `57854f4bfe2c3cfc289483fbfccbd2cb9517b72a` · **Python:** 3.15.2
- **Original run:** `runs/host_catalog/20261221T195353Z`

## What was checked

- Evidence items in original run: 44 · raw-file hashes verified: 44 (True)
- HTTP requests served from stored evidence (no network): 43
- Result fields compared: 1416 · mismatches: 0 (numeric tolerance: relative 1e-5, absolute 1e-8)
- Ignored (non-scientific) keys: artifacts_dir, created_at, elapsed_s, from_local_cache, generated_at, generated_at_utc, recorded_at_utc, replay, retrieved_at, retrieved_at_utc, run_dir, run_id, timestamp

## Notes

- evidence records not requested during replay: ['EV-HOST-0044']

## How to reproduce this replay

```bash
python scripts/replay_run.py --project host_catalog
```

The replay re-executes `projects/<project>/run.py` in a temporary directory using a `ReplayClient` that serves every HTTP response from `evidence_raw/` of this run; no network is used. The temporary replay run is deleted after the comparison; only this receipt is kept.
