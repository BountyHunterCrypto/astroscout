"""Unit tests for the literature-prior pipeline (no network access).

Synthetic Atom XML, OpenAlex JSON, Crossref JSON, SBDB and MPC payloads verify
the parsing, deduplication, alias matching, snippet extraction, grounded-digest
and export helpers.  An optional test uses cached real responses from
``data/cache/literature_prior/`` when a live run has populated the cache.
"""
from __future__ import annotations

import csv
import glob
import importlib.util as _ilu
import io
import json
import re
import sys
from pathlib import Path

import pytest

PROJECT_DIR = Path(__file__).resolve().parents[1]
ROOT = PROJECT_DIR.parents[1]
for p in (str(PROJECT_DIR), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

_spec = _ilu.spec_from_file_location("literature_prior_pipeline", PROJECT_DIR / "pipeline.py")
pl = _ilu.module_from_spec(_spec)
sys.modules["literature_prior_pipeline"] = pl
_spec.loader.exec_module(pl)


# --------------------------------------------------------------------------- synthetic payloads
ATOM_XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom"
      xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/">
  <title>arXiv Query: search_query=all:"WASP-39 b"</title>
  <opensearch:totalResults>2</opensearch:totalResults>
  <entry>
    <id>http://arxiv.org/abs/2407.10294v1</id>
    <title>Inhomogeneous terminators on the exoplanet
      WASP-39 b</title>
    <summary>Transmission spectroscopy probes exoplanet atmospheres.
      Here we show that the terminator of WASP-39 b is inhomogeneous. A third sentence.</summary>
    <published>2024-07-14T18:59:36Z</published>
    <updated>2024-08-01T10:00:00Z</updated>
    <author><name>Néstor Espinoza</name></author>
    <author><name>Maria E. Steinrueck</name></author>
    <arxiv:doi>10.1038/s41586-024-07768-4.</arxiv:doi>
    <arxiv:journal_ref>Nature 632, 1 (2024)</arxiv:journal_ref>
    <arxiv:primary_category term="astro-ph.EP"/>
    <link href="https://arxiv.org/abs/2407.10294v1" rel="alternate" type="text/html"/>
    <link href="https://arxiv.org/pdf/2407.10294v1" rel="related" type="application/pdf" title="pdf"/>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2504.07823v2</id>
    <title>A new look into the atmospheric composition of WASP-39 b</title>
    <summary>WASP-39 b has become an iconic target. We revisit its spectrum.</summary>
    <published>2025-04-10T15:01:28Z</published>
    <updated>2026-05-07T15:09:10Z</updated>
    <author><name>Sushuang Ma</name></author>
    <link href="https://arxiv.org/abs/2504.07823v2" rel="alternate" type="text/html"/>
    <arxiv:primary_category term="astro-ph.EP"/>
  </entry>
</feed>
"""

OPENALEX_JSON = {
    "meta": {"count": 2},
    "results": [
        {
            "id": "https://openalex.org/W4400650635",
            "doi": "https://doi.org/10.1038/S41586-024-07768-4",
            "title": "Inhomogeneous terminators on the exoplanet WASP-39 b",
            "publication_year": 2024,
            "authorships": [
                {"author": {"display_name": "Néstor Espinoza"}},
                {"author": {"display_name": "Maria E. Steinrueck"}},
            ],
            "primary_location": {"source": {"display_name": "Nature"}},
            "abstract_inverted_index": {"Transmission": [0], "spectroscopy": [1], "of": [2], "WASP-39": [3], "b.": [4],
                                         "It": [5], "is": [6], "hot.": [7]},
        },
        {
            "id": "https://openalex.org/W9999999999",
            "doi": None,
            "title": "A study with no abstract and no venue",
            "publication_year": "2019",
            "authorships": [],
            "primary_location": None,
            "abstract_inverted_index": None,
        },
    ],
}

CROSSREF_JSON = {
    "status": "ok",
    "message": {
        "total-results": 3,
        "items": [
            {
                "DOI": "10.1086/103232",
                "title": ["Observations of (433) Eros"],
                "author": [{"given": "E.", "family": "Millosevich"}, {"given": "A.", "family": "Second"}],
                "issued": {"date-parts": [[1900, 11]]},
                "container-title": ["The Astronomical Journal"],
                "type": "journal-article",
            },
            {
                "DOI": "10.1353/plc.2019.0043",
                "title": ["Wasp <i>Allegory</i> &amp; other stories"],
                "author": [],
                "issued": {"date-parts": [[2019]]},
                "container-title": ["Pleiades: Literature in Context"],
                "type": "journal-article",
            },
            {"DOI": "10.1000/no-title", "issued": {"date-parts": []}},
        ],
    },
}

SBDB_JSON = {
    "object": {
        "orbit_id": "659", "spkid": "20000433", "neo": True, "kind": "an", "des": "433",
        "fullname": "433 Eros (A898 PA)", "pha": False, "shortname": "433 Eros",
        "orbit_class": {"name": "Amor", "code": "AMO"},
    },
    "phys_par": [
        {"name": "H", "value": "10.40", "units": None, "sigma": None},
        {"name": "diameter", "value": "16.84", "units": "km", "sigma": "0.06"},
        {"name": "G", "value": "0.46", "units": None, "sigma": None},
    ],
}

OBS80_LINES = [
    "00433         A1893 10 29.4132  06 08 59.32 +53 39 04.2                 HA053802",
    "00433          1898 09 20.88897 20 42 53.05 -05 59 42.4                m24429000",
    "00433        0C2026 09 19.02560315 11 42.132-24 07 59.70         13.79oVES080W68",
    "00433        KB2026 09 22.08637706 57 34.279+23 05 31.42          8.8 GX     Y84",
]


def _arxiv_rec(arxiv_id="2407.10294", doi="10.1038/s41586-024-07768-4",
               title="Inhomogeneous terminators on the exoplanet WASP-39 b", year=2024,
               abstract="Transmission spectroscopy probes atmospheres. Here we show that the terminator of WASP-39 b is inhomogeneous.",
               authors=("Néstor Espinoza", "Maria E. Steinrueck"), venue=None):
    return {
        "source": "arxiv", "arxiv_id": arxiv_id, "id": f"http://arxiv.org/abs/{arxiv_id}v1",
        "url": f"https://arxiv.org/abs/{arxiv_id}v1", "title": title, "abstract": abstract, "year": year,
        "authors": list(authors), "first_author": authors[0] if authors else None, "author_count": len(authors),
        "doi": pl.normalize_doi(doi), "venue": venue,
    }


def _openalex_rec(openalex_id="W4400650635", doi="10.1038/s41586-024-07768-4",
                  title="Inhomogeneous terminators on the exoplanet WASP-39 b", year=2024,
                  abstract="Transmission spectroscopy probes atmospheres. Here we show that the terminator of WASP-39 b is inhomogeneous.",
                  authors=("Néstor Espinoza", "Maria E. Steinrueck"), venue="Nature"):
    return {
        "source": "openalex", "openalex_id": openalex_id, "id": f"https://openalex.org/{openalex_id}",
        "openalex_url": f"https://openalex.org/{openalex_id}", "doi": pl.normalize_doi(doi), "title": title,
        "abstract": abstract, "year": year, "authors": list(authors), "first_author": authors[0] if authors else None,
        "author_count": len(authors), "venue": venue, "url": f"https://openalex.org/{openalex_id}",
    }


def _crossref_rec(doi="10.1000/xyz", title="A Crossref only work about WASP-39 b", year=2021,
                  authors=("A. Author",), venue="Journal of Tests"):
    return {
        "source": "crossref", "doi": pl.normalize_doi(doi), "title": title, "abstract": None, "year": year,
        "authors": list(authors), "first_author": authors[0] if authors else None, "author_count": len(authors),
        "venue": venue, "url": f"https://doi.org/{doi}" if doi else None,
    }


def _grounded_sentences(digest: str) -> list[str]:
    """Split the digest into sentences after blanking single-quoted titles (punctuation inside them is not a boundary)."""
    stripped = re.sub(r"'[^']*'", "''", digest)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", stripped) if s.strip()]


def _assert_grounded(digest: str) -> None:
    for s in _grounded_sentences(digest):
        assert re.search(r"\[W\d+\]", s) or any(n in s for n in ("arXiv", "OpenAlex", "Crossref")), \
            f"sentence lacks a [W#] marker or source status: {s!r}"


# --------------------------------------------------------------------------- parsers
def test_parse_arxiv_atom_synthetic():
    entries = pl.parse_arxiv_atom(ATOM_XML.encode("utf-8"))
    assert len(entries) == 2
    e = entries[0]
    assert e["source"] == "arxiv"
    assert e["id"] == "http://arxiv.org/abs/2407.10294v1"
    assert e["arxiv_id"] == "2407.10294"            # version stripped
    assert e["arxiv_id_full"] == "2407.10294v1"
    assert e["title"] == "Inhomogeneous terminators on the exoplanet WASP-39 b"  # whitespace collapsed
    assert e["abstract"].startswith("Transmission spectroscopy probes exoplanet atmospheres.")
    assert "WASP-39 b is inhomogeneous" in e["abstract"]
    assert e["authors"] == ["Néstor Espinoza", "Maria E. Steinrueck"]
    assert e["first_author"] == "Néstor Espinoza" and e["author_count"] == 2
    assert e["published"] == "2024-07-14T18:59:36Z" and e["updated"] == "2024-08-01T10:00:00Z"
    assert e["doi"] == "10.1038/s41586-024-07768-4"   # trailing period stripped
    assert e["journal_ref"] == "Nature 632, 1 (2024)"
    assert e["primary_category"] == "astro-ph.EP"
    assert e["link"] == "https://arxiv.org/abs/2407.10294v1"
    assert e["year"] == 2024
    assert any(l["rel"] == "related" and l["title"] == "pdf" for l in e["links"])
    e2 = entries[1]
    assert e2["arxiv_id"] == "2504.07823" and e2["doi"] is None and e2["journal_ref"] is None
    assert e2["year"] == 2025 and e2["primary_category"] == "astro-ph.EP"
    assert len(e2["authors"]) == 1


def test_parse_arxiv_atom_old_style_id_and_error_entry():
    xml = """<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
      <entry><id>http://arxiv.org/abs/astro-ph/9812235v1</id><title>1620 Geographos and 433 Eros</title>
        <summary>Old style identifier.</summary><published>1998-12-15T00:00:00Z</published>
        <author><name>D. Author</name></author></entry>
      <entry><id>http://arxiv.org/api/errors#incorrect_id_format</id><title>Error</title>
        <summary>incorrect id format</summary></entry>
    </feed>"""
    entries = pl.parse_arxiv_atom(xml)
    assert len(entries) == 1
    assert entries[0]["arxiv_id"] == "astro-ph/9812235"
    assert entries[0]["year"] == 1998 and entries[0]["doi"] is None


def test_reconstruct_abstract_inverted_index():
    inv = {"We": [0], "study": [1], "WASP-39": [2], "b.": [3], "It": [4], "is": [5], "hot.": [6]}
    assert pl.reconstruct_abstract(inv) == "We study WASP-39 b. It is hot."
    assert pl.reconstruct_abstract(None) is None
    assert pl.reconstruct_abstract({}) is None
    assert pl.reconstruct_abstract({"word": "not-a-list"}) is None

    works = pl.parse_openalex_works(OPENALEX_JSON)
    assert len(works) == 2
    w = works[0]
    assert w["source"] == "openalex"
    assert w["id"] == "https://openalex.org/W4400650635" and w["openalex_id"] == "W4400650635"
    assert w["doi"] == "10.1038/s41586-024-07768-4"      # prefix + case normalised
    assert w["title"] == "Inhomogeneous terminators on the exoplanet WASP-39 b"
    assert w["year"] == 2024
    assert w["abstract"] == "Transmission spectroscopy of WASP-39 b. It is hot."
    assert w["first_author"] == "Néstor Espinoza" and w["author_count"] == 2
    assert w["venue"] == "Nature"
    w2 = works[1]
    assert w2["abstract"] is None and w2["venue"] is None and w2["year"] == 2019
    assert w2["first_author"] is None and w2["author_count"] == 0 and w2["doi"] is None
    assert pl.parse_openalex_works({"results": []}) == []


def test_parse_crossref_works():
    works = pl.parse_crossref_works(CROSSREF_JSON)
    assert len(works) == 3
    w = works[0]
    assert w["source"] == "crossref"
    assert w["doi"] == "10.1086/103232"
    assert w["title"] == "Observations of (433) Eros"
    assert w["year"] == 1900
    assert w["first_author"] == "E. Millosevich" and w["author_count"] == 2
    assert w["venue"] == "The Astronomical Journal"
    assert w["abstract"] is None
    assert w["url"] == "https://doi.org/10.1086/103232"
    w2 = works[1]
    assert w2["title"] == "Wasp Allegory & other stories"   # tags stripped, entities unescaped
    assert w2["first_author"] is None and w2["author_count"] == 0 and w2["year"] == 2019
    w3 = works[2]
    assert w3["title"] == "" and w3["year"] is None and w3["venue"] is None and w3["first_author"] is None
    assert pl.parse_crossref_works({"message": {"items": []}}) == []


def test_parse_sbdb_and_mpc_obs80():
    o = pl.parse_sbdb(SBDB_JSON)
    assert o["designation"] == "433"
    assert o["fullname"] == "433 Eros (A898 PA)"
    assert o["shortname"] == "433 Eros"
    assert o["orbit_class"] == "Amor" and o["orbit_class_code"] == "AMO"
    assert o["neo"] is True and o["pha"] is False
    assert o["H"] == "10.40" and o["diameter"] == "16.84" and o["diameter_units"] == "km"
    assert o["diameter_sigma"] == "0.06"

    s = pl.parse_mpc_obs80(OBS80_LINES)
    assert s["n_observations"] == 4
    assert s["earliest_date"] == "1893-10-29" and s["latest_date"] == "2026-09-22"
    assert s["n_unparsed_dates"] == 0 and s["n_dated"] == 4
    assert s["n_observatory_codes"] == 4      # 802, 900, W68, Y84
    assert pl.parse_mpc_obs80([])["n_observations"] == 0
    assert pl.parse_mpc_obs80(["short bad line"])["n_unparsed_dates"] == 1


# --------------------------------------------------------------------------- dedupe
def test_normalizers_and_dedupe_by_doi_arxiv_id_and_title():
    assert pl.normalize_doi("https://doi.org/10.1038/S41586-024-07768-4.") == "10.1038/s41586-024-07768-4"
    assert pl.normalize_doi("doi:10.1086/103232") == "10.1086/103232"
    # Crossref DOIs are registered identifiers: a legitimate trailing period is kept
    assert pl.normalize_doi("10.2354/PSJ.", strip_trailing=False) == "10.2354/psj."
    assert pl.normalize_doi("10.2354/PSJ.") == "10.2354/psj"
    assert pl.normalize_doi(None) is None
    assert pl.normalize_arxiv_id("http://arxiv.org/abs/2407.10294v1") == "2407.10294"
    assert pl.normalize_arxiv_id("arXiv:2407.10294") == "2407.10294"
    assert pl.normalize_title("  WASP-39 b:  A  Benchmark! ") == "wasp 39 b a benchmark"
    # number words fold to digits so that "2-Limbs" and "Two-limbs" merge on the title key
    assert pl.normalize_title("Asymmetry in 2-Limbs Retrieval") == pl.normalize_title("Asymmetry in Two-limbs Retrieval")
    assert pl.normalize_title("Asymmetry in 2-Limbs Retrieval") == "asymmetry in 2 limbs retrieval"

    # (a) same work in all three sources via DOI (arXiv DOI has a trailing period, OpenAlex has a prefix)
    recs = [
        _arxiv_rec(),
        _openalex_rec(),
        _crossref_rec(doi="10.1038/s41586-024-07768-4", title="Inhomogeneous terminators on the exoplanet WASP-39 b",
                      year=2024, authors=("N. Espinoza",)),
    ]
    merged = pl.deduplicate_works(recs)
    assert len(merged) == 1
    m = merged[0]
    assert m["sources"] == ["arxiv", "openalex", "crossref"]
    assert m["doi"] == "10.1038/s41586-024-07768-4"
    assert m["arxiv_id"] == "2407.10294"
    assert m["venue"] == "Nature"                       # OpenAlex venue preferred over Crossref when arXiv has no journal_ref
    assert m["abstract"].startswith("Transmission spectroscopy probes atmospheres.")
    assert m["first_author"] == "Néstor Espinoza" and m["author_count"] == 2
    assert m["url"] == "https://doi.org/10.1038/s41586-024-07768-4"

    # (b) title-only merge (no shared DOI, different case/punctuation) between OpenAlex and Crossref
    recs = [
        _openalex_rec(openalex_id="W1", doi=None, title="A new look into the atmospheric composition of WASP-39 b",
                      year=2025, abstract=None, authors=("Sushuang Ma",), venue="ApJ"),
        _crossref_rec(doi="10.3847/0004-0001", title="A NEW LOOK INTO THE ATMOSPHERIC COMPOSITION OF WASP-39 B!",
                      year=2025, authors=("S. Ma",), venue="The Astrophysical Journal"),
    ]
    merged = pl.deduplicate_works(recs)
    assert len(merged) == 1
    assert merged[0]["sources"] == ["openalex", "crossref"]
    assert merged[0]["doi"] == "10.3847/0004-0001"       # OpenAlex had none, Crossref supplies it
    assert merged[0]["venue"] == "ApJ"
    assert merged[0]["abstract"] is None

    # (c) arXiv id merge even when titles differ
    recs = [
        _arxiv_rec(arxiv_id="2407.10294", doi=None, title="Title one of the same preprint"),
        dict(_arxiv_rec(arxiv_id="2407.10294", doi=None, title="Title two variant metadata"), source="openalex",
             openalex_id="W2", id="https://openalex.org/W2", openalex_url="https://openalex.org/W2"),
    ]
    merged = pl.deduplicate_works(recs)
    assert len(merged) == 1 and merged[0]["sources"] == ["arxiv", "openalex"]
    assert merged[0]["arxiv_id"] == "2407.10294"

    # (d) unrelated records stay separate; very short titles are not merged on title alone
    recs = [_arxiv_rec(), _crossref_rec(doi="10.1000/other", title="A completely different paper about Mars"),
            _crossref_rec(doi="10.1000/short1", title="Short"), _crossref_rec(doi="10.1000/short2", title="Short")]
    merged = pl.deduplicate_works(recs)
    assert len(merged) == 4
    # (d2) title merge across number-word spelling ("2-Limbs" vs "Two-limbs") with the arXiv record having no DOI
    recs = [
        _arxiv_rec(arxiv_id="2504.00419", doi=None, title="Asymmetry and Dynamical Constraints in 2-Limbs Retrieval of WASP-39 b",
                   year=2025, authors=("Zixin Chen",)),
        _openalex_rec(openalex_id="W7", doi="10.3847/1538-3881/adc803",
                      title="Asymmetry and Dynamical Constraints in Two-limbs Retrieval of WASP-39 b", year=2025,
                      authors=("Zixin Chen",), venue="The Astronomical Journal"),
    ]
    merged = pl.deduplicate_works(recs)
    assert len(merged) == 1
    assert merged[0]["sources"] == ["arxiv", "openalex"] and merged[0]["doi"] == "10.3847/1538-3881/adc803"
    assert merged[0]["arxiv_id"] == "2504.00419" and merged[0]["venue"] == "The Astronomical Journal"
    # (e) transitive merge: A~B by title, B~C by DOI
    recs = [
        _crossref_rec(doi=None, title="Transitive merging of the same work across sources", year=2020),
        _openalex_rec(openalex_id="W5", doi="10.1000/transitive", title="Transitive merging of the same work across sources!", year=2020),
        _arxiv_rec(arxiv_id="2101.00001", doi="10.1000/transitive", title="A different arXiv title for the same DOI", year=2021),
    ]
    merged = pl.deduplicate_works(recs)
    assert len(merged) == 1 and merged[0]["sources"] == ["arxiv", "openalex", "crossref"]


# --------------------------------------------------------------------------- matching & snippets
def test_aliases_and_match_flags():
    assert pl.object_aliases("WASP-39 b") == ["WASP-39 b", "WASP-39b"]
    assert pl.object_aliases("pi Men c") == ["pi Men c", "π Men c"]
    assert pl.object_aliases("(433) Eros") == ["(433) Eros", "433 Eros", "Eros"]
    assert pl.object_aliases("AstroScout-99999 b") == ["AstroScout-99999 b", "AstroScout-99999b"]

    a = pl.object_aliases("WASP-39 b")
    assert pl.mentions("Inhomogeneous terminators on the exoplanet WASP-39 b", a)
    assert pl.mentions("The atmosphere of WASP-39b revisited", a)
    assert pl.mentions("Precise C/O of WASP-39~b from a single mode", a)      # LaTeX tilde
    assert not pl.mentions("A study of WASP-39 c and WASP-40 b", a)
    assert not pl.mentions("WASPS are social insects", a)
    assert not pl.mentions(None, a)

    p = pl.object_aliases("pi Men c")
    assert pl.mentions("Is pi Men c's atmosphere hydrogen-dominated?", p)
    assert pl.mentions("On the thermal atmospheric escape of π Men c", p)
    assert pl.mentions("Kinetic modeling of the upper atmosphere of $$\\pi$$ Men c", p)   # LaTeX Greek
    assert not pl.mentions("TESS's first planet transiting the star π Mensae", p)
    assert not pl.mentions("Periodontal status in men with hypergonadotropic hypogonadism", p)

    e = pl.object_aliases("(433) Eros")
    assert pl.mentions("The Surface Roughness of (433) Eros", e)
    assert pl.mentions("Capillary action ... with an application to 433 Eros", e)
    assert pl.mentions("Spacecraft orbit around Eros", e)
    assert not pl.mentions("A study of 25143 Itokawa and 1620 Geographos", e)
    assert not pl.mentions("eros is a Greek word", e)     # bare short alias is case-sensitive

    works = [
        {"title": "A new look into the atmospheric composition of WASP-39 b", "abstract": "We revisit WASP-39 b."},
        {"title": "An unrelated paper about wasps", "abstract": "Nothing here mentions the planet."},
    ]
    flagged = pl.annotate_matches(works, a)
    assert flagged[0]["matched_title"] is True and flagged[0]["matched_abstract"] is True
    assert flagged[1]["matched_title"] is False and flagged[1]["matched_abstract"] is False


def test_snippet_extraction():
    a = pl.object_aliases("WASP-39 b")
    abstract = ("Transmission spectroscopy probes exoplanet atmospheres. "
                "Here we show that the terminator of WASP-39 b is inhomogeneous. A third sentence.")
    assert pl.split_sentences(abstract) == [
        "Transmission spectroscopy probes exoplanet atmospheres.",
        "Here we show that the terminator of WASP-39 b is inhomogeneous.",
        "A third sentence.",
    ]
    assert pl.extract_snippet(abstract, a) == "Here we show that the terminator of WASP-39 b is inhomogeneous."
    # no sentence mentions the object -> first sentence
    assert pl.extract_snippet("First sentence is unrelated. Second sentence too.", a) == "First sentence is unrelated."
    # abbreviations do not split sentences
    sents = pl.split_sentences("As shown by Smith et al. 2020, the planet is hot. Next sentence.")
    assert len(sents) == 2 and sents[0].endswith("the planet is hot.")
    # LaTeX/Greek alias in the abstract
    p = pl.object_aliases("pi Men c")
    abs2 = "Atmospheric escape is important. The escape rate of $\\pi$ Men c is estimated here. Done."
    assert pl.extract_snippet(abs2, p) == "The escape rate of $\\pi$ Men c is estimated here."
    # cap length
    long_text = "WASP-39 b " + "word " * 200 + "end."
    snip = pl.extract_snippet(long_text, a, max_len=300)
    assert snip.endswith("…") and len(snip) <= 300
    assert pl.extract_snippet("", a) is None and pl.extract_snippet(None, a) is None
    # title-only fallback when no abstract was returned
    t = pl.title_only_snippet("A very long title " + "x" * 400, max_len=300)
    assert pl.NO_ABSTRACT_NOTE in t and len(t) <= 300
    t2 = pl.title_only_snippet("A Crossref only work about WASP-39 b")
    assert t2 == "A Crossref only work about WASP-39 b [abstract not available from this source]"


def test_classify_and_query_helpers():
    assert pl.classify_object("WASP-39 b") == "planet"        # contains digits but is a planet
    assert pl.classify_object("pi Men c") == "planet"
    assert pl.classify_object("AstroScout-99999 b") == "planet"
    assert pl.classify_object("(433) Eros") == "asteroid"
    assert pl.classify_object("433 Eros") == "asteroid"
    assert pl.classify_object("2015 QM18") == "asteroid"
    assert pl.asteroid_designation("(433) Eros") == "433"
    assert pl.asteroid_designation("433 Eros") == "433"
    assert pl.asteroid_designation("2015 QM18") == "2015 QM18"
    assert pl.fallback_query_name("WASP-39 b") == "WASP-39"
    assert pl.fallback_query_name("pi Men c") == "pi Men"
    assert pl.fallback_query_name("(433) Eros") == "433 Eros"
    assert pl.fallback_query_name("AstroScout-99999 b") == "AstroScout-99999"
    assert pl.fallback_query_name("Eros") == "Eros"


# --------------------------------------------------------------------------- rows & exports
def test_assemble_rows_sorting_flags_and_exports():
    a = pl.object_aliases("WASP-39 b")
    recs = [
        _arxiv_rec(arxiv_id="2407.10294", title="Inhomogeneous terminators on the exoplanet WASP-39 b", year=2024),
        _openalex_rec(openalex_id="W1", doi=None, title="A new look into the atmospheric composition of WASP-39 b",
                      year=2025, abstract="WASP-39 b is revisited in this work. Second sentence.", authors=("Sushuang Ma",)),
        _crossref_rec(doi="10.1000/unrelated", title="Wasp Allegory and other stories", year=2019, authors=("Doug Ramspeck",)),
        _crossref_rec(doi="10.1000/undated", title="An undated work mentioning WASP-39 b", year=None, authors=()),
    ]
    merged = pl.deduplicate_works(recs)
    rows = pl.assemble_rows(merged, a, object_name="WASP-39 b")
    # sorted by year descending, unknown year last
    assert [r["id"] for r in rows] == ["W1", "W2", "W3", "W4"]
    assert [r["year"] for r in rows] == [2025, 2024, 2019, None]
    assert [r["matched_title"] for r in rows] == [True, True, False, True]
    assert rows[0]["snippet"] == "WASP-39 b is revisited in this work."
    assert rows[0]["abstract_available"] is True and rows[0]["first_author"] == "Sushuang Ma"
    assert rows[1]["sources"] == ["arxiv"] and rows[1]["doi"] == "10.1038/s41586-024-07768-4"
    assert rows[2]["abstract_available"] is False
    assert "abstract not available from this source" in rows[2]["snippet"]
    assert rows[2]["matched_title"] is False and rows[2]["matched_abstract"] is False
    assert rows[3]["year"] is None and rows[3]["first_author"] is None
    assert rows[3]["sources"] == ["crossref"]

    summary = pl.summarise_rows(rows)
    assert summary == {"unique_works": 4, "matched_title": 3, "matched_abstract": 2, "matched_any": 3,
                       "abstract_available": 2}

    # JSON export
    js = pl.rows_to_json(rows)
    roundtrip = json.loads(json.dumps(js))
    assert roundtrip == js
    for key in ("id", "doi", "title", "year", "first_author", "sources", "matched_title", "matched_abstract"):
        assert key in js[0]
    assert js[0]["id"] == "W1" and js[0]["sources"] == ["openalex"]

    # CSV export (all rows, with roles)
    csv_text = pl.rows_to_csv(rows, roles=["object"] * 3 + ["control"])
    assert "\r" not in csv_text
    parsed = list(csv.DictReader(io.StringIO(csv_text)))
    assert list(parsed[0].keys()) == pl.CSV_COLUMNS
    assert len(parsed) == 4
    assert parsed[0]["id"] == "W1" and parsed[0]["object"] == "WASP-39 b" and parsed[0]["role"] == "object"
    assert parsed[0]["sources"] == "openalex" and parsed[0]["matched_title"] == "true"
    assert parsed[0]["matched_abstract"] == "true" and parsed[0]["abstract_available"] == "true"
    assert parsed[2]["abstract_available"] == "false" and parsed[2]["doi"] == "10.1000/unrelated"
    assert parsed[3]["role"] == "control" and parsed[3]["year"] == ""
    assert parsed[2]["snippet"] == rows[2]["snippet"]


# --------------------------------------------------------------------------- grounded digest
def test_grounded_digest_restates_only_retrieved_fields_and_explicit_not_found():
    a = pl.object_aliases("WASP-39 b")
    recs = [
        _arxiv_rec(arxiv_id="2407.10294", title="Inhomogeneous terminators on the exoplanet WASP-39 b", year=2024),
        _openalex_rec(openalex_id="W1", doi=None, title="A new look into the atmospheric composition of WASP-39 b",
                      year=2025, abstract="WASP-39 b is revisited in this work.", authors=("Sushuang Ma",), venue="ApJ"),
    ]
    rows = pl.assemble_rows(pl.deduplicate_works(recs), a, object_name="WASP-39 b")
    status = {
        "arxiv": {"status": "ok", "returned": 1, "attempts": 1,
                  "queries": [{"search_query": 'all:"WASP-39 b"', "kind": "exact", "returned": 1}]},
        "openalex": {"status": "ok", "returned": 1, "attempts": 1},
        "crossref": {"status": "empty", "returned": 0, "attempts": 1},
    }
    digest = pl.build_digest("WASP-39 b", rows, status, negative_ids={"crossref": "NEG-LIT-0007"})
    # counts sentence
    assert "Retrieved 2 unique works for the query 'WASP-39 b'" in digest
    assert "arXiv: 1, OpenAlex: 1, Crossref: 0 [0 results]" in digest
    # only retrieved titles appear
    assert "Inhomogeneous terminators on the exoplanet WASP-39 b" in digest
    assert "A new look into the atmospheric composition of WASP-39 b" in digest
    assert "NOT_A_RETRIEVED_TITLE" not in digest and "definitely invented" not in digest
    # earliest / most recent among matching works
    assert "Earliest dated work among those mentioning the object: 2024, Néstor Espinoza et al." in digest
    assert "Most recent dated work among those mentioning the object: 2025, Sushuang Ma" in digest
    assert "[W1]" in digest and "[W2]" in digest
    # explicit not-found sentence for the zero-result source, with the negative-evidence id
    assert "No prior work retrieved from Crossref for 'WASP-39 b'" in digest
    assert "NEG-LIT-0007" in digest
    # every sentence is grounded
    _assert_grounded(digest)

    # references: [W#] -> full citation with DOI/arXiv URL and source API
    refs = pl.build_references(rows)
    assert len(refs) == 2
    assert refs[0].startswith("[W1] Sushuang Ma (2025). A new look into the atmospheric composition of WASP-39 b.")
    assert "OpenAlex API (https://api.openalex.org/works)" in refs[0]
    assert "URL: https://openalex.org/W1" in refs[0]
    assert refs[1].startswith("[W2] Néstor Espinoza, et al. (2024).")
    assert "DOI: https://doi.org/10.1038/s41586-024-07768-4" in refs[1]
    assert "arXiv: https://arxiv.org/abs/2407.10294" in refs[1]
    assert "arXiv API (https://export.arxiv.org/api/query)" in refs[1]

    # punctuation: no doubled "?." after a question-mark title, trailing comma in an author name is trimmed
    rows_q = pl.assemble_rows(pl.deduplicate_works([
        _arxiv_rec(arxiv_id="astro-ph/9812235", doi=None, title="1620 Geographos and 433 Eros: Shaped by Planetary Tides?",
                   year=1998, authors=("W. F. Bottke,", "Second Author")),
    ]), pl.object_aliases("(433) Eros"), object_name="(433) Eros")
    ref_q = pl.build_references(rows_q)[0]
    assert ref_q == ("[W1] W. F. Bottke, et al. (1998). 1620 Geographos and 433 Eros: Shaped by Planetary Tides? "
                     "arXiv: https://arxiv.org/abs/astro-ph/9812235. Retrieved via arXiv API (https://export.arxiv.org/api/query).")


def test_grounded_digest_rate_limited_and_error_sources_are_caveats_not_negatives():
    a = pl.object_aliases("WASP-39 b")
    rows = pl.assemble_rows([_arxiv_rec()], a, object_name="WASP-39 b")
    status = {
        "arxiv": {"status": "ok", "returned": 1, "attempts": 1},
        "openalex": {"status": "rate_limited", "returned": 0, "attempts": 3, "http_status": 429},
        "crossref": {"status": "error", "returned": 0, "attempts": 1, "http_status": 503, "error": "HTTP 503"},
    }
    digest = pl.build_digest("WASP-39 b", rows, status, negative_ids={})
    assert "OpenAlex: 0 [rate-limited], Crossref: 0 [unavailable]" in digest
    assert "No prior work retrieved from OpenAlex for 'WASP-39 b' (HTTP 429 rate limit after 3 attempts" in digest
    assert "not as negative evidence" in digest
    assert "No prior work retrieved from Crossref for 'WASP-39 b' (HTTP 503, HTTP 503" in digest
    assert "recorded as negative evidence" not in digest
    _assert_grounded(digest)


def test_grounded_digest_all_sources_empty():
    status = {
        "arxiv": {"status": "empty", "returned": 0, "attempts": 2,
                  "queries": [{"search_query": 'all:"AstroScout-99999 b"', "kind": "exact", "returned": 0},
                              {"search_query": 'all:"AstroScout-99999"', "kind": "fallback", "returned": 0}]},
        "openalex": {"status": "empty", "returned": 0, "attempts": 1},
        "crossref": {"status": "empty", "returned": 0, "attempts": 1},
    }
    digest = pl.build_digest("AstroScout-99999 b", [], status,
                             negative_ids={"arxiv": "NEG-LIT-0001", "openalex": "NEG-LIT-0002", "crossref": "NEG-LIT-0003"})
    assert "Retrieved 0 unique works for the query 'AstroScout-99999 b'" in digest
    assert "arXiv: 0 [0 results], OpenAlex: 0 [0 results], Crossref: 0 [0 results]" in digest
    assert "No prior work retrieved from arXiv for 'AstroScout-99999 b'" in digest and "NEG-LIT-0001" in digest
    assert "No prior work retrieved from OpenAlex for 'AstroScout-99999 b'" in digest and "NEG-LIT-0002" in digest
    assert "No prior work retrieved from Crossref for 'AstroScout-99999 b'" in digest and "NEG-LIT-0003" in digest
    assert "arXiv query record (status: empty)" in digest and "fallback" in digest
    assert "Earliest" not in digest and "Most recent" not in digest
    assert pl.build_references([]) == []
    _assert_grounded(digest)


def test_grounded_digest_unmatched_hits_are_not_prior_work():
    a = pl.object_aliases("AstroScout-99999 b")
    recs = [
        _crossref_rec(doi="10.1000/junk1", title="Experimental Animals volume 63", year=2014),
        _crossref_rec(doi="10.1000/junk2", title="Primate Research volume 28", year=2012),
    ]
    rows = pl.assemble_rows(pl.deduplicate_works(recs), a, object_name="AstroScout-99999 b")
    assert all(not r["matched_title"] and not r["matched_abstract"] for r in rows)
    status = {
        "arxiv": {"status": "empty", "returned": 0, "attempts": 2,
                  "queries": [{"search_query": 'all:"AstroScout-99999 b"', "kind": "exact", "returned": 0},
                              {"search_query": 'all:"AstroScout-99999"', "kind": "fallback", "returned": 0}]},
        "openalex": {"status": "empty", "returned": 0, "attempts": 1},
        "crossref": {"status": "ok", "returned": 2, "attempts": 1},
    }
    digest = pl.build_digest("AstroScout-99999 b", rows, status,
                             negative_ids={"arxiv": "NEG-LIT-0001", "openalex": "NEG-LIT-0002"})
    assert "Retrieved 2 unique works for the query 'AstroScout-99999 b'" in digest
    assert "None of the 2 retrieved works mentions 'AstroScout-99999 b' or an alias in the title or abstract" in digest
    assert "not counted as prior work on the object" in digest
    assert "No prior work retrieved from arXiv" in digest and "No prior work retrieved from OpenAlex" in digest
    assert "No prior work retrieved from Crossref" not in digest      # Crossref returned items (unmatched, not zero)
    assert "Earliest dated work" not in digest
    assert "[W1]" in digest and "[W2]" in digest
    _assert_grounded(digest)


def test_grounded_digest_mixed_matched_and_unmatched_and_fallback_note():
    a = pl.object_aliases("WASP-39 b")
    recs = [
        _arxiv_rec(arxiv_id="2407.10294", title="Inhomogeneous terminators on the exoplanet WASP-39 b", year=2024),
        _crossref_rec(doi="10.1000/junk", title="Wasp Allegory and other stories", year=2019),
    ]
    rows = pl.assemble_rows(pl.deduplicate_works(recs), a, object_name="WASP-39 b")
    status = {
        "arxiv": {"status": "ok", "returned": 2, "attempts": 2,
                  "queries": [{"search_query": 'all:"WASP-39 b"', "kind": "exact", "returned": 1},
                              {"search_query": 'all:"WASP-39"', "kind": "fallback", "returned": 1}]},
        "openalex": {"status": "ok", "returned": 1, "attempts": 2},   # second attempt succeeded after a 429
        "crossref": {"status": "ok", "returned": 1, "attempts": 1},
    }
    digest = pl.build_digest("WASP-39 b", rows, status, negative_ids={})
    assert "Of these, 1 mention 'WASP-39 b' or an alias in the title or abstract (1 in the title, 1 in the abstract/summary): [W1]." in digest
    assert "Works mentioning the object name or an alias in the title (1): [W1] 'Inhomogeneous terminators on the exoplanet WASP-39 b'." in digest
    assert "Retrieved works that do not mention 'WASP-39 b' or an alias in the title or abstract" in digest
    assert "[W2] 'Wasp Allegory and other stories'" in digest
    assert "OpenAlex returned 1 results on attempt 2 after an earlier HTTP 429 rate-limit response (status: ok)." in digest
    assert "arXiv query record (status: ok): 'all:\"WASP-39 b\"' (exact) returned 1; 'all:\"WASP-39\"' (fallback) returned 1." in digest
    _assert_grounded(digest)


def test_digest_is_deterministic_under_input_permutation():
    a = pl.object_aliases("WASP-39 b")
    recs = [
        _arxiv_rec(),
        _openalex_rec(openalex_id="W1", doi=None, title="A new look into the atmospheric composition of WASP-39 b", year=2025,
                      abstract="WASP-39 b is revisited.", authors=("Sushuang Ma",)),
        _crossref_rec(doi="10.1000/junk", title="Wasp Allegory", year=2019),
    ]
    status = {"arxiv": {"status": "ok", "returned": 1, "attempts": 1},
              "openalex": {"status": "ok", "returned": 1, "attempts": 1},
              "crossref": {"status": "ok", "returned": 1, "attempts": 1}}
    d1 = pl.build_digest("WASP-39 b", pl.assemble_rows(pl.deduplicate_works(recs), a, object_name="WASP-39 b"), status)
    d2 = pl.build_digest("WASP-39 b", pl.assemble_rows(pl.deduplicate_works(list(reversed(recs))), a, object_name="WASP-39 b"), status)
    assert d1 == d2


# --------------------------------------------------------------------------- optional cached real data
def test_parse_cached_real_responses_if_present():
    files = glob.glob(str(ROOT / "data" / "cache" / "literature_prior" / "*.bin"))
    if not files:
        pytest.skip("no cached literature_prior HTTP responses available")
    checked = 0
    for f in files:
        raw = Path(f).read_bytes()
        head = raw[:400]
        if b"<feed" in head and b"http://www.w3.org/2005/Atom" in head:
            entries = pl.parse_arxiv_atom(raw)
            if entries:
                assert all(e["title"] and e["arxiv_id"] for e in entries)
                assert all(not re.search(r"v\d+$", e["arxiv_id"]) for e in entries)
                checked += 1
            else:
                assert b"<entry>" not in raw      # only a genuinely empty feed (e.g. the control) parses to []
        elif b'"results"' in head and b'"meta"' in head and b"openalex" in head:
            works = pl.parse_openalex_works(json.loads(raw.decode("utf-8")))
            assert works and all(w["title"] for w in works)
            checked += 1
        elif b'"message-type": "work-list"' in head or b'"message-type":"work-list"' in head:
            works = pl.parse_crossref_works(json.loads(raw.decode("utf-8")))
            assert works and all(w["doi"] for w in works)
            checked += 1
        elif raw[:1] == b"[" and b"pl_name" in head:
            rows = pl.parse_nea_rows(json.loads(raw.decode("utf-8")))
            assert rows and all("pl_name" in r for r in rows)
            checked += 1
    if checked == 0:
        pytest.skip("cache present but no recognised literature_prior response found")
    assert checked >= 1
