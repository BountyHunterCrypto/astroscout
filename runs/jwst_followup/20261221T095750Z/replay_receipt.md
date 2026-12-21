# Replay receipt — jwst_followup / 20261221T095750Z

- **Status:** `reproduced`
- **Replayed (UTC):** 2026-12-21T20:15:11Z · **Runtime:** 3.93 s
- **Code commit:** `57854f4bfe2c3cfc289483fbfccbd2cb9517b72a` · **Python:** 3.15.2
- **Original run:** `runs/jwst_followup/20261221T095750Z`

## What was checked

- Evidence items in original run: 24 · raw-file hashes verified: 19 (True)
- HTTP requests served from stored evidence (no network): 4
- Result fields compared: 1270 · mismatches: 0 (numeric tolerance: relative 1e-5, absolute 1e-8)
- Ignored (non-scientific) keys: artifacts_dir, created_at, elapsed_s, from_local_cache, generated_at, generated_at_utc, recorded_at_utc, replay, retrieved_at, retrieved_at_utc, run_dir, run_id, timestamp

## Notes

- evidence records not requested during replay: ['EV-JWST-0005', 'EV-JWST-0006', 'EV-JWST-0007', 'EV-JWST-0008', 'EV-JWST-0009', 'EV-JWST-0010', 'EV-JWST-0011', 'EV-JWST-0012', 'EV-JWST-0013', 'EV-JWST-0014', 'EV-JWST-0015', 'EV-JWST-0016', 'EV-JWST-0017', 'EV-JWST-0018', 'EV-JWST-0019']

## How to reproduce this replay

```bash
python scripts/replay_run.py --project jwst_followup
```

The replay re-executes `projects/<project>/run.py` in a temporary directory using a `ReplayClient` that serves every HTTP response from `evidence_raw/` of this run; no network is used. The temporary replay run is deleted after the comparison; only this receipt is kept.
