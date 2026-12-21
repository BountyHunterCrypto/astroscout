# Replayable claims — reproducibility receipts

Hash verification (`scripts/verify_evidence.py`) proves that the stored raw evidence bytes have not changed. **Replay** goes one step further: it re-executes each project's pipeline from `evidence_raw/` with **no network and no cache**, recomputes `results.json`, and compares every scientific field with the committed result. The output is a *reproducibility receipt* stored in the run directory (`replay_receipt.json` and `replay_receipt.md`), plus a workspace index in `reports/replay_index.md`.

## How it works

1. **`ReplayClient`** (`astroscout_core/replay.py`) is an `HttpClient`-compatible object built from a run's `evidence.json` and `evidence_raw/`.
   - Each evidence record stores the exact request URL (`request_url`, before redirects), the final URL (`query_url`), the structured query/body (`query`), status code, content type, retrieval time, raw file and SHA-256.
   - When the replayed pipeline calls `client.get(...)` / `client.post(...)`, `ReplayClient` prepares the request URL the same way `requests` does, finds the matching **unused** evidence record (exact URL first, then parameter-order-insensitive URL, then body match for POSTs such as MAST `Mast.Caom.Filtered`), and returns the stored raw bytes. It never touches the network or `data/cache/`.
   - If the pipeline makes a request that has no evidence record, `ReplayMiss` is raised — a replay miss is a failure, not a silent live call.
2. **Re-execution.** `scripts/replay_run.py --project <name>` imports `projects/<name>/run.py` in a fresh process, monkeypatches its `HttpClient` with the `ReplayClient`, redirects `RUNS_DIR` and `REPORTS_DIR` to a temporary directory, and calls the project's `run()` / `run_demo()` entry point. The temporary replay run directory is deleted afterwards; only the receipt is kept.
   - `desi_spectra` reconstructs its local range-read caches (the three extracted-spectrum `.npz` arrays, the FIBERMAP and the extra-tile probe cache) from the evidence CSV/JSON files before re-running, and blocks remote FITS range reads.
   - `crossmatch_hub` copies the other projects' `results.json` files into the temporary runs directory so its master ledger is rebuilt identically.
3. **Comparison.** The replayed `results.json` is compared recursively with the committed one:
   - numbers within **relative 1e-5 / absolute 1e-8** (exact for most projects; the tolerance absorbs the 6-decimal rounding of the DESI extracted-spectrum evidence CSVs),
   - booleans, strings, nulls and list lengths exactly,
   - non-scientific keys ignored: `run_id`, `generated_at(_utc)`, `retrieved_at(_utc)`, `recorded_at_utc`, `timestamp`, `from_local_cache`, `run_dir`, `elapsed_s`, and any key containing `_utc`, `retrieved_at`, `generated_at` or `timestamp`.
4. **Receipt.** `replay_receipt.json` / `replay_receipt.md` record:
   - status: `reproduced` (all fields matched, zero network requests, original evidence hashes verified), `mismatch` (fields differ) or `error` (exception, replay miss, hash failure);
   - code commit, Python/platform and package versions (numpy, scipy, astropy, pandas, matplotlib, requests, pyarrow, fsspec);
   - number of evidence items and how many raw-file SHA-256 hashes verified;
   - how many HTTP requests were served from stored evidence;
   - fields compared, mismatches (path, reason, original, replay), ignored keys, runtime, notes (e.g. evidence records not requested because they were reconstructed as caches, or records not needed by the replayed code path).

## Commands

```bash
python scripts/replay_run.py --project tess_exoplanets      # one project (latest run)
python scripts/replay_run.py --project jwst_followup --run-id 20261221T095750Z
python scripts/replay_run.py --all                          # every project in a fresh subprocess + index
python scripts/replay_run.py --index-only                   # rebuild reports/replay_index.md/json
```

Exit code is 0 only if every replayed project is `reproduced`. The CI workflow runs `python scripts/replay_run.py --all` on every push, so a change that alters a committed result without updating the evidence fails CI.

## What replay does and does not prove

**Proves:** the committed `results.json` numbers follow deterministically from the stored raw evidence and the current code; no hidden network call or local cache is needed to obtain them; the evidence files still match their recorded hashes.

**Does not prove:** that the original query was the best or complete search of the archive; that the archive data itself is correct; that the interpretation is right. Those are covered by the evidence register (URLs, timestamps, raw responses), citations, negative-evidence completeness notes and the reports' limitations sections.

## Reference results (2026-12-21)

All committed projects replayed offline with zero mismatches — see `reports/replay_index.md` for the per-project table (fields compared, requests served from evidence, evidence hashes, runtime). Typical runtimes are 2–12 s per project.

## Adding replay support to a new project

- Make all HTTP calls through the `HttpClient(project=PROJECT, offline=offline)` created in `run()` (no direct `requests`/`urllib` calls in pipeline code).
- Keep `results.json` deterministic: no timestamps, random values without a fixed seed, or unsorted set iteration. (Keys listed as ignored above may vary, but it is cleaner to keep them out of `results.json`.)
- Pass every external response through `EvidenceStore.add(...)` (with the raw response) so the replay client can serve it.
- Run `python scripts/replay_run.py --project <name>` after the live run; it should print `[reproduced] ... mismatches=0`.
