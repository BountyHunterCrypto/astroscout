"""Tests for the AstroScout shared core (no external network access).

A local HTTP server on 127.0.0.1 exercises the cached HttpClient including
offline mode and stale-cache fallback.  Evidence, logging, reporting,
provenance, glossary and parsing helpers are tested in isolation.
"""
from __future__ import annotations

import http.server
import json
import socketserver
import sys
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from astroscout_core import (  # noqa: E402
    CacheMissError, EvidenceStore, HttpClient, ReportBuilder, RunLogger, angular_sep_arcsec, explain,
    explain_text, fmt_num, glossary_markdown, md_table, new_run_dir, sha256_bytes, sha256_file, source,
    source_links, sources_markdown, to_jsonable,
)
from astroscout_core import crossmatch as cm  # noqa: E402
from astroscout_core.fits_http import _contiguous_runs  # noqa: E402
from astroscout_core.glossary import GLOSSARY  # noqa: E402
from astroscout_core.provenance import SOURCES  # noqa: E402


# --------------------------------------------------------------------------- local test server
class _Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        if self.path.startswith("/json"):
            body = json.dumps({"ok": True, "path": self.path}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path.startswith("/text"):
            body = b"colA\tcolB\n1\t2\n3\t4\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/tab-separated-values")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):  # silence test output
        pass


class _Server:
    def __init__(self):
        self.httpd = socketserver.TCPServer(("127.0.0.1", 0), _Handler)
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    @property
    def base(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self):
        self.thread.start()
        return self

    def stop(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=5)


@pytest.fixture()
def server():
    s = _Server().start()
    try:
        yield s
    finally:
        s.stop()


# --------------------------------------------------------------------------- HttpClient
def test_http_client_fetch_cache_offline_and_fallback(tmp_path, server):
    cache = tmp_path / "cache"
    client = HttpClient(project="test_core", cache_dir=cache, retries=0, backoff=0.01)
    r1 = client.get(server.base + "/json", params={"a": 1, "b": "x y"})
    assert r1.ok and r1.status_code == 200 and not r1.from_cache
    assert r1.json()["ok"] is True
    assert "a=1" in r1.url and r1.sha256 == sha256_bytes(r1.content)
    assert r1.raw_path is not None and Path(r1.raw_path).exists()

    # same request hits the same cache file deterministically
    r2 = client.get(server.base + "/json", params={"b": "x y", "a": 1})
    assert r2.cache_key == r1.cache_key

    # offline client can read the cache but refuses uncached URLs
    offline = HttpClient(project="test_core", cache_dir=cache, offline=True)
    # cache key ignores parameter order; the last cached body came from the r2 request order
    r3 = offline.get(server.base + "/json", params={"b": "x y", "a": 1})
    assert r3.from_cache and r3.cache_key == r1.cache_key and r3.content == r2.content
    assert r3.retrieved_at == r2.retrieved_at
    with pytest.raises(CacheMissError):
        offline.get(server.base + "/json", params={"a": 999})

    # 404 is returned (not raised) and cached
    r404 = client.get(server.base + "/nope")
    assert r404.status_code == 404 and not r404.ok


def test_http_client_stale_cache_fallback(tmp_path):
    srv = _Server().start()
    cache = tmp_path / "cache"
    url = srv.base + "/json"
    client = HttpClient(project="test_core", cache_dir=cache, retries=0, backoff=0.01)
    r1 = client.get(url, params={"k": 1})
    assert r1.ok
    srv.stop()  # server is now gone -> network error
    r2 = client.get(url, params={"k": 1}, timeout=1)
    assert r2.from_cache and r2.content == r1.content
    assert r2.stale_reason and ("Error" in r2.stale_reason or "refused" in r2.stale_reason.lower() or "connect" in r2.stale_reason.lower())
    with pytest.raises(Exception):
        client.get(url, params={"k": 2}, timeout=1)


# --------------------------------------------------------------------------- evidence / logging / report
def test_evidence_store_roundtrip_and_tamper_detection(tmp_path, server):
    run_dir = new_run_dir("test_core", "run1", base=tmp_path / "runs")
    store = EvidenceStore("test_core", run_dir, prefix="TEST", base_dir=tmp_path)
    client = HttpClient(project="test_core", cache_dir=tmp_path / "cache", retries=0)
    resp = client.get(server.base + "/json", params={"q": "evidence"})

    ev = store.add("Local JSON endpoint returned ok=true", "mast", response=resp,
                   query={"q": "evidence"}, excerpt=resp.text[:80],
                   interpretation="unit-test evidence", caveats="none", tags=["test"])
    assert ev.id == "EV-TEST-0001"
    raw = tmp_path / ev.raw_file
    assert raw.exists() and raw.read_bytes() == resp.content
    assert ev.sha256 == sha256_bytes(resp.content) and ev.bytes == len(resp.content)
    assert ev.query_url == resp.url and ev.status_code == 200
    # citations are attached automatically from the provenance source key ("mast" -> mast_archive)
    assert ev.citations == ["mast_archive"]

    cite = store.add("A pure citation with no raw bytes", "gaia", raw_bytes=b"abc", raw_name="note.txt")
    assert cite.id == "EV-TEST-0002" and cite.sha256 == sha256_bytes(b"abc")

    payload = store.save()
    assert payload["count"] == 2
    assert (run_dir / "evidence.json").exists()
    md = (run_dir / "evidence.md").read_text(encoding="utf-8")
    assert "EV-TEST-0001" in md and resp.url in md and ev.sha256 in md
    assert "Citations for this data/source" in md and "Mikulski Archive for Space Telescopes" in md
    assert json.loads((run_dir / "evidence.jsonl").read_text(encoding="utf-8").splitlines()[0])["id"] == "EV-TEST-0001"

    results = store.verify(base_dir=tmp_path)
    assert all(r["ok"] for r in results)
    # tamper with a raw file -> verification must fail
    raw.write_bytes(raw.read_bytes() + b"tampered")
    results2 = store.verify(base_dir=tmp_path)
    assert any(r["status"] == "HASH-MISMATCH" for r in results2)


def test_run_logger_and_report_builder(tmp_path, monkeypatch, server):
    import astroscout_core.report as report_mod

    monkeypatch.setattr(report_mod, "REPORTS_DIR", tmp_path / "reports")
    run_dir = new_run_dir("test_core", "run2", base=tmp_path / "runs")
    log = RunLogger("test_core", "Core test run", run_dir, console=False, base_dir=tmp_path)
    store = EvidenceStore("test_core", run_dir, prefix="TEST", base_dir=tmp_path, logger=log)
    client = HttpClient(project="test_core", cache_dir=tmp_path / "cache", retries=0)
    resp = client.get(server.base + "/json", params={"q": "report"})
    ev = store.add("Local JSON endpoint for report", "mast", response=resp, query={"q": "report"})

    log.begin("Does the test pass?", description="Unit test", targets={"x": 1},
              astronomer_context="Context for astronomers.", explanation_keys=["bls"])
    n = log.step("do_thing", "Do a thing", why="Because astronomers need to know why.", how="By doing it.",
                 inputs={"a": 1}, result={"value": 42}, interpretation="It worked.",
                 evidence=[ev], caveats=["toy caveat"], explanation_keys=["transit_depth"])
    assert n == 1
    log.finish("completed", summary="All good.", artifacts={"report": "report.md"})

    log_md = (run_dir / "log.md").read_text(encoding="utf-8")
    assert "Why (for astronomers)" in log_md and "EV-TEST-0001" in log_md and "toy caveat" in log_md
    lines = [json.loads(x) for x in (run_dir / "log.jsonl").read_text(encoding="utf-8").splitlines()]
    non_debug = [x for x in lines if x["type"] != "debug"]
    assert [x["type"] for x in non_debug] == ["run_started", "step", "run_finished"]
    assert non_debug[1]["evidence"] == ["EV-TEST-0001"]

    rep = ReportBuilder("test_core", "Core test report", run_dir, log, store, base_dir=tmp_path)
    rep.summary("A short summary with **bold** text.")
    rep.findings_table(["A", "B"], [[1, 2]])
    rep.section("Details", "Some details.")
    rep.limitations(["limitation one"])
    rep.reproduction(["python run.py"])
    path = rep.write(results={"verdict": "test", "source_keys": ["gaia"]})
    text = path.read_text(encoding="utf-8")
    assert "# Core test report" in text and "A short summary" in text and "EV-TEST-0001" in text
    assert "limitation one" in text and "Sources and further reading" in text
    assert "## Citations for data used and conclusions made" in text
    assert "Software" in text and "Astropy" in text
    rj = json.loads((run_dir / "report.json").read_text(encoding="utf-8"))
    assert rj["evidence_count"] == 1 and rj["results"]["verdict"] == "test"
    assert rj["citations"]["software"] and rj["reproduction"] == ["python run.py"]
    assert (tmp_path / "reports" / "test_core.md").exists()


# --------------------------------------------------------------------------- registry / glossary / helpers
def test_citation_registry_integrity_and_rendering():
    from astroscout_core.citations import (
        PROJECT_CITATIONS, REFERENCES, SOFTWARE_CITATIONS, SOURCE_CITATIONS, all_citation_keys_used,
        bibliography_markdown, bibtex_all, get_ref, project_citations, project_citations_markdown, refs_markdown,
    )

    assert len(REFERENCES) >= 45
    for key, r in REFERENCES.items():
        assert r.key == key and r.short and r.title and r.venue and r.authors
        assert isinstance(r.year, int)
        if r.doi:
            assert r.doi.startswith("10.") and r.link() == f"https://doi.org/{r.doi}"
        else:
            assert r.url and r.link() == r.url
        assert f"@{'article' if r.type == 'paper' else 'misc'}{{{key}," in r.bibtex()
        assert r.title in r.citation()
    # no duplicate DOIs
    dois = [r.doi.lower() for r in REFERENCES.values() if r.doi]
    assert len(dois) == len(set(dois))

    # every mapped key exists; source mappings reference real provenance sources
    for sk, keys in SOURCE_CITATIONS.items():
        assert sk in SOURCES, sk
        for k in keys:
            get_ref(k)
    projects = {"tess_exoplanets", "kepler_exoplanets", "jwst_followup", "rubin_asteroids", "legacysurvey_asteroids",
                "desi_spectra", "gaia_astrometry", "hipparcos_astrometry", "crossmatch_hub"}
    assert projects <= set(PROJECT_CITATIONS)
    for p in projects:
        spec = PROJECT_CITATIONS[p]
        assert spec["data"] and spec["conclusions"], p
        for k in spec["data"]:
            get_ref(k)
        for c in spec["conclusions"]:
            assert c["claim"] and c["refs"], p
            for k in c["refs"]:
                get_ref(k)
    for k in SOFTWARE_CITATIONS:
        get_ref(k)
    used = all_citation_keys_used()
    assert projects and len(used) >= 40
    assert set(used) <= set(REFERENCES)

    md = project_citations_markdown("tess_exoplanets")
    assert "### Data used" in md and "### Citations for conclusions and methods" in md
    assert "Kovacs et al. 2002" in md and "Ricker et al. 2015" in md and "Huang et al. 2018" in md
    assert "Kovacs et al. 2002" in refs_markdown(["bls_kovacs2002"])
    assert "https://doi.org/10.1051/0004-6361:20020802" in refs_markdown(["bls_kovacs2002"])
    pc = project_citations("jwst_followup")
    assert any("CO2" in c["claim"] for c in pc["conclusions"])
    bib = bibtex_all()
    assert bib.count("@") == len(REFERENCES)
    biblio = bibliography_markdown()
    assert "AstroScout bibliography" in biblio and "Kovacs et al. 2002" in biblio
    with pytest.raises(KeyError):
        get_ref("no_such_reference")


def test_provenance_registry_consistency():
    assert len(SOURCES) > 25
    for key, s in SOURCES.items():
        assert s.key == key
        assert s.url.startswith("https://")
        if s.doi:
            assert not s.doi.startswith("http")
        for link in source_links(key):
            assert link.startswith("https://")
    with pytest.raises(KeyError):
        source("definitely_not_a_source")
    md = sources_markdown(["gaia_archive", "mast"])
    assert "Gaia Archive" in md and "Mikulski" in md


def test_glossary_entries_are_well_formed():
    assert len(GLOSSARY) >= 35
    for key, e in GLOSSARY.items():
        assert e.key == key and len(e.text) > 80, key
        assert all(r.startswith("https://") for r in e.refs), key
    assert "Box Least Squares" in explain("bls").title
    assert "Box Least Squares" in explain_text("bls")
    with pytest.raises(KeyError):
        explain("no_such_concept")
    assert "RUWE" in glossary_markdown()


def test_util_math_and_formatting():
    assert angular_sep_arcsec(0.0, 0.0, 1.0, 0.0) == pytest.approx(3600.0, rel=1e-6)
    assert angular_sep_arcsec(10.0, 20.0, 10.0, 20.0) == pytest.approx(0.0, abs=1e-9)
    sep = angular_sep_arcsec(150.0, 2.0, 150.0, 2.001)
    assert 3.5 < sep < 3.7  # ~1 arcsec * cos(2 deg) = 3.6 arcsec per 0.001 deg
    tbl = md_table(["a", "b"], [[1, "x|y"], [None, 2.5]])
    assert "x\\|y" in tbl and "| a | b |" in tbl
    assert fmt_num(0.000123) == "0.000123" and fmt_num(float("nan")) == "n/a"
    assert to_jsonable({"x": [1, 2], "y": float("nan")}) == {"x": [1, 2], "y": None}
    assert sha256_bytes(b"abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_crossmatch_parsing_helpers(tmp_path):
    assert cm.sexagesimal_to_deg("18 37 02.38") == pytest.approx(18 + 37 / 60 + 2.38 / 3600, rel=1e-9)
    assert cm.sexagesimal_to_deg("-34 46 44.3") == pytest.approx(-(34 + 46 / 60 + 44.3 / 3600), rel=1e-9)
    assert cm.sexagesimal_to_deg("+02 27 00.4") == pytest.approx(2 + 27 / 60 + 0.4 / 3600, rel=1e-9)

    tsv = "# comment\nHIP\tPlx\tName\n1\t2.5\tabc\n2\t\tdef\n"
    recs = cm.parse_tsv(tsv)
    assert recs[0] == {"HIP": 1.0, "Plx": 2.5, "Name": "abc"}
    assert recs[1]["Plx"] is None

    tap = {"metadata": [{"name": "source_id"}, {"name": "ruwe"}], "data": [[123, 1.02]]}
    assert cm.parse_json_tap(tap) == [{"source_id": 123, "ruwe": 1.02}]

    vot = ('<?xml version="1.0"?><VOTABLE xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE>'
           '<INFO name="QUERY_STATUS" value="OK"/><TABLE><FIELD name="ra" datatype="double"/>'
           '<FIELD name="name" datatype="char" arraysize="*"/><DATA><TABLEDATA>'
           '<TR><TD>10.5</TD><TD>star</TD></TR></TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>')
    recs2, err = cm.parse_votable(vot)
    assert err is None and recs2[0]["ra"] == pytest.approx(10.5) and recs2[0]["name"] == "star"
    recs3, err3 = cm.parse_votable('<VOTABLE><RESOURCE><INFO name="QUERY_STATUS" value="ERROR">boom</INFO></RESOURCE></VOTABLE>')
    assert recs3 == [] and "boom" in err3

    assert _contiguous_runs([5, 1, 2, 3, 9]) == [(1, 4), (5, 6), (9, 10)]
