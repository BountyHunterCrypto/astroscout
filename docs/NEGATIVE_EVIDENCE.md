# Negative evidence — recording non-detections with their search footprints

Astronomers routinely record what they detect, but rarely record in a reusable machine-readable form what they **did not** detect and how hard they looked. AstroScout makes non-detections first-class evidence.

## What is a negative-evidence record?

`astroscout_core.negatives.NegativeStore` creates records with identifiers `NEG-<PREFIX>-NNNN`:

| Field | Meaning |
|---|---|
| `question` | What was searched for (e.g. "Gaia DR3 NSS orbital solution for WASP-39") |
| `catalogue` | Catalogue/service name (e.g. "Gaia DR3 non-single-star (nss_two_body_orbit)") |
| `source_key`, `source_name`, `source_url` | Provenance registry entry |
| `search_center` | `{"ra": ..., "dec": ..., "frame": "ICRS"}` when the search was positional |
| `search_radius_arcsec` | Cone radius when positional |
| `epoch_or_date` | Epoch/date of the search or catalogue (e.g. "Gaia DR3 (epoch J2016.0)") |
| `n_results` | Always **0** (the store refuses records with `n_results != 0`; detections belong in the evidence register) |
| `query_url`, `query` | Exact query URL and parameters |
| `retrieved_at_utc`, `status_code`, `from_cache`, `stale_reason` | Retrieval metadata (same semantics as evidence) |
| `raw_file`, `sha256`, `bytes`, `content_type` | Byte-exact copy of the raw empty response in `negatives_raw/` and its SHA-256 |
| `excerpt` | Short quote of the raw response |
| `completeness_note` | **Required.** What the non-detection does and does not imply given the catalogue's footprint, depth, resolution and selection function |
| `interpretation`, `caveats` | Why it matters and its limits |
| `citations` | Automatically attached from `SOURCE_CITATIONS[source_key]` |
| `links`, `tags` | Reader links and searchable tags |

A `NegativeStore` writes `negatives.json`, `negatives.jsonl`, `negatives.md` and `negatives_raw/` into the run directory, alongside the ordinary evidence files. `scripts/verify_evidence.py` re-hashes both `evidence_raw/` and `negatives_raw/`.

## Why completeness notes matter

Absence of a detection in a catalogue is never proof of absence of the object. Every negative record must state the limits, for example:

- **Gaia DR3 NSS:** no orbital/acceleration solution for this source; DR3 NSS completeness is limited to companions producing astrometric/spectroscopic non-single-star signatures (mostly stellar binaries and brown dwarfs at suitable periods/separations); absence does not rule out planets.
- **Hipparcos-2:** no entry within 30″; Hipparcos is complete only to V ≈ 7.3–9, so for a V = 11 host the absence is expected and says nothing about companions.
- **Legacy Survey DR10 Tractor:** no source within 15″; the position may be outside the ~20,000 deg² DR10 footprint (mostly northern sky) or simply not catalogued there.
- **DESI DR1 fibre search:** no fibre within 2″ of the host in the specific tiles searched; the search is limited to those tiles and to the catalogue epoch positions.
- **arXiv / OpenAlex:** metadata search for an exact string returned zero entries; this is not a full-text/ADS search and does not prove absence from the literature.

## Aggregated registry

`python scripts/build_negative_registry.py` collects every `runs/*/*/negatives.json` into:

- `reports/negative_evidence_registry.md` — runs contributing negatives, per-catalogue counts, a master table (ID, project, catalogue, search centre/radius, question, completeness note, query link, SHA-256) and per-project details;
- `reports/negative_evidence_registry.json` — machine-readable version.

Projects that currently record negatives: `host_catalog` (Gaia NSS, Hipparcos-2, Legacy Survey DR10, …), `alert_dossier` (empty Gaia/Legacy/NEA cones), `literature_prior` (zero-result literature searches and a non-existent-name control), and any future project that uses `NegativeStore`.

## Using negatives in practice

- **Follow-up triage:** "no Gaia NSS solution and no Hipparcos entry, and the host is V = 12" is a different statement from "no data".
- **Population questions:** the registry lets you ask what fraction of a sample has no X, with the footprint of each search attached.
- **Avoiding duplicated effort:** an empty cross-match recorded with its query is reusable; an undocumented "we checked, nothing there" is not.
- **Provenance:** every negative has a raw empty response and hash, so a reader can confirm the query really returned nothing.

## Example

```python
from astroscout_core import NegativeStore

nstore = NegativeStore("host_catalog", run_dir, logger=log)
nstore.add(
    "Gaia DR3 NSS two-body/acceleration solution for WASP-39 (source_id 3643098875168270592)",
    "Gaia DR3 non-single-star (nss_two_body_orbit)",
    "gaia_archive",
    response=nss_resp,
    query={"ADQL": nss_adql},
    search_center={"ra": 217.3266, "dec": -3.4445, "frame": "ICRS"},
    search_radius_arcsec=3.0,
    epoch_or_date="Gaia DR3 (epoch J2016.0)",
    completeness_note="No NSS solution; DR3 NSS completeness is limited to astrometric/spectroscopic "
                      "non-single-star signatures; absence does not rule out planets.",
    caveats="Only sources with an NSS solution appear in the table.",
    tags=["gaia", "nss", "negative"],
)
nstore.save()
```
