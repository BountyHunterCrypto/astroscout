# Replay receipt — time_audit / 20261221T190935Z

- **Status:** `reproduced`
- **Replayed (UTC):** 2026-12-21T20:16:41Z · **Runtime:** 5.63 s
- **Code commit:** `57854f4bfe2c3cfc289483fbfccbd2cb9517b72a` · **Python:** 3.15.2
- **Original run:** `runs/time_audit/20261221T190935Z`

## What was checked

- Evidence items in original run: 26 · raw-file hashes verified: 26 (True)
- HTTP requests served from stored evidence (no network): 22
- Result fields compared: 824 · mismatches: 0 (numeric tolerance: relative 1e-5, absolute 1e-8)
- Ignored (non-scientific) keys: artifacts_dir, created_at, elapsed_s, from_local_cache, generated_at, generated_at_utc, recorded_at_utc, replay, retrieved_at, retrieved_at_utc, run_dir, run_id, timestamp

## Notes

- evidence records not requested during replay: ['EV-TIME-0001', 'EV-TIME-0022', 'EV-TIME-0025', 'EV-TIME-0026']

## How to reproduce this replay

```bash
python scripts/replay_run.py --project time_audit
```

The replay re-executes `projects/<project>/run.py` in a temporary directory using a `ReplayClient` that serves every HTTP response from `evidence_raw/` of this run; no network is used. The temporary replay run is deleted after the comparison; only this receipt is kept.
