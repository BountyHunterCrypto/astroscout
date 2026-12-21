"""Literature-prior check: pure parsing, deduplication, grounding and export functions.

Everything here is deterministic and free of network access and logging, so it
can be unit-tested on synthetic data and reused by ``run.py`` (which performs
the HTTP calls, evidence recording, logging and reporting).

The grounding rule of this project is *no citation, no claim*: the digest text
built by :func:`build_digest` only restates fields retrieved from arXiv,
OpenAlex and Crossref, and every sentence carries either a ``[W#]`` citation
marker that maps to the references table or an explicit source status (for
example "No prior work retrieved from Crossref ...").
"""
from __future__ import annotations

import csv
import datetime as _dt
import functools
import html
import io
import re
import unicodedata
import xml.etree.ElementTree as ET
from typing import Any, Iterable

ATOM_NS = "http://www.w3.org/2005/Atom"
ARXIV_NS = "http://arxiv.org/schemas/atom"
OPENSEARCH_NS = "http://a9.com/-/spec/opensearch/1.1/"

#: canonical order of the three literature sources
SOURCE_ORDER = ("arxiv", "openalex", "crossref")
SOURCE_LABELS = {"arxiv": "arXiv", "openalex": "OpenAlex", "crossref": "Crossref"}
SOURCE_API_URLS = {
    "arxiv": "https://export.arxiv.org/api/query",
    "openalex": "https://api.openalex.org/works",
    "crossref": "https://api.crossref.org/works",
}

NO_ABSTRACT_NOTE = "abstract not available from this source"

#: CSV column order for ``artifacts/prior_works.csv``
CSV_COLUMNS = [
    "role", "object", "id", "year", "first_author", "title", "venue", "arxiv_id", "doi", "url",
    "sources", "matched_title", "matched_abstract", "abstract_available", "snippet",
]


# =========================================================================== text normalisation
def clean_text(value: Any, *, strip_tags: bool = False) -> str:
    """Unescape HTML entities, optionally strip tags (Crossref JATS), collapse whitespace."""
    if value is None:
        return ""
    s = html.unescape(str(value))
    if strip_tags:
        s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def normalize_doi(value: Any, *, strip_trailing: bool = True) -> str | None:
    """Normalise a DOI to bare lower-case form (no resolver prefix, no trailing punctuation).

    ``strip_trailing`` removes sentence punctuation such as the trailing period
    arXiv appends to some DOI fields.  Crossref's ``DOI`` field is the registered
    identifier itself, so it is normalised with ``strip_trailing=False`` (a few
    registered DOIs legitimately end with a period, e.g. ``10.2354/psj.``).
    """
    if not value:
        return None
    s = str(value).strip()
    s = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", s, flags=re.I)
    s = s.strip()
    if strip_trailing:
        s = s.rstrip(".,;")
    s = s.lower()
    return s or None


def normalize_arxiv_id(value: Any) -> str | None:
    """Extract the version-less arXiv identifier (e.g. ``2407.10294`` or ``astro-ph/9812235``)."""
    if not value:
        return None
    s = str(value).strip()
    s = re.sub(r"^https?://(?:export\.)?arxiv\.org/(?:abs|pdf)/", "", s, flags=re.I)
    s = re.sub(r"^arxiv:\s*", "", s, flags=re.I)
    s = re.sub(r"\.pdf$", "", s, flags=re.I)
    s = re.sub(r"v\d+$", "", s)
    return s.strip() or None


_NUMBER_WORDS = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7",
    "eight": "8", "nine": "9", "ten": "10",
}
_NUMBER_WORD_RE = re.compile(r"\b(" + "|".join(_NUMBER_WORDS) + r")\b")


def normalize_title(value: Any) -> str:
    """Accent-folded, lower-case, alphanumeric-only title used as a dedupe key.

    Small number words are mapped to digits so that titles differing only in
    ``2-limbs`` vs ``two-limbs`` (or ``one-dimensional`` vs ``1-dimensional``)
    produce the same key.
    """
    if not value:
        return ""
    s = html.unescape(str(value))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = _NUMBER_WORD_RE.sub(lambda m: _NUMBER_WORDS[m.group(1)], s)
    return re.sub(r"\s+", " ", s).strip()


_GREEK_WORDS = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "zeta": "ζ", "eta": "η",
    "theta": "θ", "iota": "ι", "kappa": "κ", "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ",
    "omicron": "ο", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "upsilon": "υ", "phi": "φ",
    "chi": "χ", "psi": "ψ", "omega": "ω",
}
_GREEK_RE = re.compile(r"\\(" + "|".join(_GREEK_WORDS) + r")\b")
_DASH_RE = re.compile(r"[\u2010-\u2015\u2212]")


def normalize_for_match(text: Any) -> str:
    """Normalise text for name matching only (never shown): LaTeX Greek, ``~``, dashes, ``$``."""
    if not text:
        return ""
    s = unicodedata.normalize("NFKC", str(text))
    s = _GREEK_RE.sub(lambda m: _GREEK_WORDS[m.group(1)], s)
    s = s.replace("$", "")
    s = s.replace("~", " ")
    s = _DASH_RE.sub("-", s)
    return re.sub(r"\s+", " ", s).strip()


def object_aliases(name: str) -> list[str]:
    """Name variants used for relevance flags and snippet selection.

    Examples: ``WASP-39 b`` -> ``WASP-39b``; ``pi Men c`` -> ``π Men c``;
    ``(433) Eros`` -> ``433 Eros``, ``Eros``.
    """
    n = " ".join(str(name).split())
    out: list[str] = []

    def add(x: str) -> None:
        if x and x not in out:
            out.append(x)

    add(n)
    m = re.match(r"^\((\d+)\)\s*(.+)$", n)
    if m:  # (433) Eros -> 433 Eros, Eros
        add(f"{m.group(1)} {m.group(2)}")
        add(m.group(2))
    m = re.match(r"^(.*\S)\s+([b-h])$", n)
    if m:  # WASP-39 b -> WASP-39b (only when the host ends in a digit or bracket)
        base, letter = m.group(1), m.group(2)
        if base[-1].isdigit() or base[-1] == ")":
            add(f"{base}{letter}")
    first, sep, rest = n.partition(" ")
    if first.lower() in _GREEK_WORDS:  # pi Men c -> π Men c
        add(f"{_GREEK_WORDS[first.lower()]}{sep}{rest}".strip())
    return out


@functools.lru_cache(maxsize=256)
def _alias_pattern(alias: str) -> re.Pattern[str]:
    tokens = [re.escape(t) for t in normalize_for_match(alias).split()]
    body = r"[\s~]+".join(tokens)
    # Short single-word aliases without digits (e.g. the asteroid name "Eros") are matched
    # case-sensitively so that ordinary words are not mistaken for the object.
    flags = 0 if (len(alias) <= 6 and " " not in alias.strip() and not any(ch.isdigit() for ch in alias)) else re.I
    return re.compile(r"(?<![\w])" + body + r"(?![\w])", flags)


def mentions(text: Any, aliases: Iterable[str]) -> bool:
    """True when *text* contains any alias as a whole word/phrase (case-insensitive by default)."""
    if not text:
        return False
    norm = normalize_for_match(text)
    return any(_alias_pattern(a).search(norm) for a in aliases)


# =========================================================================== sentence / snippet
_ABBREV = {
    "e.g.", "i.e.", "al.", "fig.", "figs.", "eq.", "eqs.", "no.", "nos.", "vs.", "cf.", "approx.",
    "dr.", "mr.", "mrs.", "ms.", "prof.", "st.", "jr.", "sr.", "vol.", "ref.", "refs.", "sec.",
    "ca.", "resp.", "viz.", "etc.",
}


def split_sentences(text: Any) -> list[str]:
    """Split text into sentences, keeping common abbreviations (e.g. 'et al.', 'e.g.') intact."""
    t = re.sub(r"\s+", " ", str(text or "")).strip()
    if not t:
        return []
    parts = re.split(r"(?<=[.!?])\s+", t)
    out: list[str] = []
    buf = ""
    for part in parts:
        buf = f"{buf} {part}".strip() if buf else part
        last = buf.rsplit(" ", 1)[-1]
        if last.lower() in _ABBREV or re.fullmatch(r"[A-Z]\.", last) or re.fullmatch(r"(?:[A-Za-z]\.){2,}", last):
            continue
        out.append(buf)
        buf = ""
    if buf:
        out.append(buf)
    return out


def cap_text(text: Any, max_len: int = 300) -> str:
    """Collapse whitespace and cap to *max_len* characters (ellipsis included)."""
    s = " ".join(str(text or "").split())
    if len(s) <= max_len:
        return s
    cut = s[: max_len - 1]
    if " " in cut:
        cut = cut[: cut.rfind(" ")]
    return cut.rstrip(" ,;:") + "…"


def extract_snippet(text: Any, aliases: Iterable[str], *, max_len: int = 300) -> str | None:
    """First sentence containing the object name/alias, else the first sentence; capped at *max_len*."""
    if not text or not str(text).strip():
        return None
    sentences = split_sentences(text)
    if not sentences:
        return None
    aliases = list(aliases)
    chosen = next((s for s in sentences if mentions(s, aliases)), sentences[0])
    return cap_text(chosen, max_len)


def title_only_snippet(title: Any, *, max_len: int = 300) -> str:
    """Snippet used when the source returned no abstract: the title plus an explicit note."""
    note = f"[{NO_ABSTRACT_NOTE}]"
    t = " ".join(str(title or "").split()) or "(no title in retrieved metadata)"
    room = max_len - len(note) - 1
    if len(t) > room:
        cut = t[: room - 1]
        if " " in cut:
            cut = cut[: cut.rfind(" ")]
        t = cut.rstrip(" ,;:") + "…"
    return f"{t} {note}"


# =========================================================================== source parsers
def parse_arxiv_atom(content: bytes | str) -> list[dict[str, Any]]:
    """Parse an arXiv Atom XML feed into normalised entry dicts.

    Entry fields: ``id``, ``title``, ``abstract`` (Atom summary), ``authors``,
    ``published``, ``updated``, ``doi``, ``journal_ref``, ``primary_category``,
    ``link`` (rel=alternate) plus the normalised ``arxiv_id`` and ``year``.
    """
    if isinstance(content, str):
        content = content.encode("utf-8")
    root = ET.fromstring(content)
    ns = {"a": ATOM_NS, "arxiv": ARXIV_NS}
    out: list[dict[str, Any]] = []
    for e in root.findall("a:entry", ns):
        raw_id = (e.findtext("a:id", default="", namespaces=ns) or "").strip()
        title = clean_text(e.findtext("a:title", default="", namespaces=ns))
        if raw_id.endswith("/api/errors") or (title.lower() == "error" and not e.findall("a:author", ns)):
            continue  # arXiv API error entry
        summary = clean_text(e.findtext("a:summary", default="", namespaces=ns))
        authors = [clean_text(a.findtext("a:name", default="", namespaces=ns)) for a in e.findall("a:author", ns)]
        authors = [a for a in authors if a]
        published = (e.findtext("a:published", default="", namespaces=ns) or "").strip() or None
        updated = (e.findtext("a:updated", default="", namespaces=ns) or "").strip() or None
        doi = normalize_doi(e.findtext("arxiv:doi", default=None, namespaces=ns))
        journal_ref = clean_text(e.findtext("arxiv:journal_ref", default="", namespaces=ns)) or None
        pc = e.find("arxiv:primary_category", ns)
        primary_category = pc.attrib.get("term") if pc is not None else None
        links = [
            {"rel": l.attrib.get("rel"), "href": l.attrib.get("href"), "type": l.attrib.get("type"),
             "title": l.attrib.get("title")}
            for l in e.findall("a:link", ns)
        ]
        alternate = next((l["href"] for l in links if l.get("rel") == "alternate" and l.get("href")), None)
        link = alternate or raw_id or None
        arxiv_id = normalize_arxiv_id(raw_id or link)
        year = None
        if published:
            m = re.match(r"(\d{4})", published)
            if m:
                year = int(m.group(1))
        out.append({
            "source": "arxiv",
            "id": raw_id or None,
            "arxiv_id": arxiv_id,
            "arxiv_id_full": (raw_id.rsplit("/", 1)[-1] if raw_id else None),
            "link": link,
            "links": links,
            "url": link,
            "title": title,
            "abstract": summary or None,
            "authors": authors,
            "first_author": authors[0] if authors else None,
            "author_count": len(authors),
            "published": published,
            "updated": updated,
            "year": year,
            "doi": doi,
            "journal_ref": journal_ref,
            "primary_category": primary_category,
            "venue": journal_ref,
        })
    return out


def reconstruct_abstract(inverted_index: Any) -> str | None:
    """Rebuild abstract text from OpenAlex ``abstract_inverted_index`` ({word: [positions]})."""
    if not inverted_index or not isinstance(inverted_index, dict):
        return None
    positions: dict[int, str] = {}
    for word, idxs in inverted_index.items():
        if not isinstance(idxs, (list, tuple)):
            continue
        for i in idxs:
            if isinstance(i, int) and not isinstance(i, bool):
                positions[i] = str(word)
    if not positions:
        return None
    return " ".join(positions[i] for i in sorted(positions))


def parse_openalex_works(payload: Any) -> list[dict[str, Any]]:
    """Parse an OpenAlex ``/works`` JSON payload into normalised work dicts."""
    if isinstance(payload, dict):
        items = payload.get("results") or []
    elif isinstance(payload, list):
        items = payload
    else:
        items = []
    out: list[dict[str, Any]] = []
    for w in items:
        if not isinstance(w, dict):
            continue
        oa_url = w.get("id") or None
        short_id = oa_url.rsplit("/", 1)[-1] if oa_url else None
        doi = normalize_doi(w.get("doi"))
        authors: list[str] = []
        for a in w.get("authorships") or []:
            if not isinstance(a, dict):
                continue
            author = a.get("author") or {}
            name = author.get("display_name") if isinstance(author, dict) else None
            if name:
                authors.append(clean_text(name))
        pl = w.get("primary_location") or {}
        if not isinstance(pl, dict):
            pl = {}
        src = pl.get("source") or {}
        if not isinstance(src, dict):
            src = {}
        venue = clean_text(src.get("display_name")) or None
        year = w.get("publication_year")
        try:
            year = int(year) if year is not None else None
        except (TypeError, ValueError):
            year = None
        abstract = reconstruct_abstract(w.get("abstract_inverted_index"))
        out.append({
            "source": "openalex",
            "id": oa_url,
            "openalex_id": short_id,
            "openalex_url": oa_url,
            "doi": doi,
            "title": clean_text(w.get("title")),
            "abstract": abstract,
            "year": year,
            "authors": authors,
            "first_author": authors[0] if authors else None,
            "author_count": len(authors),
            "venue": venue,
            "url": oa_url or (f"https://doi.org/{doi}" if doi else None),
            "type": w.get("type"),
            "landing_page_url": pl.get("landing_page_url"),
        })
    return out


def _crossref_author(a: Any) -> str | None:
    if not isinstance(a, dict):
        return None
    name = a.get("name") or " ".join(x for x in (a.get("given"), a.get("family")) if x) or a.get("family")
    return clean_text(name) or None


def parse_crossref_works(payload: Any) -> list[dict[str, Any]]:
    """Parse a Crossref ``/works`` JSON payload into normalised work dicts."""
    msg = payload.get("message") if isinstance(payload, dict) else None
    items = msg.get("items") if isinstance(msg, dict) else (payload if isinstance(payload, list) else None)
    out: list[dict[str, Any]] = []
    for it in items or []:
        if not isinstance(it, dict):
            continue
        doi = normalize_doi(it.get("DOI"), strip_trailing=False)   # Crossref DOI is the registered identifier
        raw_titles = it.get("title")
        if isinstance(raw_titles, list):
            title = clean_text(raw_titles[0], strip_tags=True) if raw_titles else ""
        elif isinstance(raw_titles, str):
            title = clean_text(raw_titles, strip_tags=True)
        else:
            title = ""
        authors = [n for n in (_crossref_author(a) for a in (it.get("author") or [])) if n]
        issued = it.get("issued") or {}
        year = None
        dp = issued.get("date-parts") if isinstance(issued, dict) else None
        if isinstance(dp, list) and dp and isinstance(dp[0], list) and dp[0]:
            try:
                year = int(dp[0][0])
            except (TypeError, ValueError):
                year = None
        ct = it.get("container-title") or []
        venue = None
        if isinstance(ct, list) and ct:
            venue = clean_text(ct[0], strip_tags=True) or None
        elif isinstance(ct, str):
            venue = clean_text(ct, strip_tags=True) or None
        out.append({
            "source": "crossref",
            "doi": doi,
            "title": title,
            "abstract": None,
            "year": year,
            "authors": authors,
            "first_author": authors[0] if authors else None,
            "author_count": len(authors),
            "venue": venue,
            "url": f"https://doi.org/{doi}" if doi else None,
            "type": it.get("type"),
        })
    return out


def parse_nea_rows(payload: Any) -> list[dict[str, Any]]:
    """Return the NASA Exoplanet Archive TAP JSON rows (a list of dicts)."""
    if not isinstance(payload, list):
        return []
    return [r for r in payload if isinstance(r, dict)]


def parse_sbdb(payload: Any) -> dict[str, Any]:
    """Extract the catalogue fields used by the prior check from a JPL SBDB lookup payload."""
    payload = payload if isinstance(payload, dict) else {}
    obj = payload.get("object") or {}
    if not isinstance(obj, dict):
        obj = {}
    phys: dict[str, dict[str, Any]] = {}
    for p in payload.get("phys_par") or []:
        if isinstance(p, dict) and p.get("name"):
            phys.setdefault(str(p["name"]), p)

    def pv(name: str) -> tuple[Any, Any, Any]:
        p = phys.get(name) or {}
        return p.get("value"), p.get("units"), p.get("sigma")

    h_val, h_units, h_sig = pv("H")
    d_val, d_units, d_sig = pv("diameter")
    oc = obj.get("orbit_class") or {}
    if not isinstance(oc, dict):
        oc = {}
    return {
        "designation": obj.get("des"),
        "fullname": obj.get("fullname"),
        "shortname": obj.get("shortname"),
        "orbit_class": oc.get("name"),
        "orbit_class_code": oc.get("code"),
        "neo": obj.get("neo"),
        "pha": obj.get("pha"),
        "spkid": obj.get("spkid"),
        "orbit_id": obj.get("orbit_id"),
        "H": h_val,
        "H_units": h_units,
        "H_sigma": h_sig,
        "diameter": d_val,
        "diameter_units": d_units,
        "diameter_sigma": d_sig,
    }


def parse_mpc_obs80(lines: Iterable[str]) -> dict[str, Any]:
    """Summarise MPC 80-column observation lines (count, date span, observatory codes).

    The observation lines themselves are never returned or printed; only the
    summary is used in logs and reports.  In OBS80 the date occupies columns
    16-32 (0-based 15:32): ``YYYY MM DD.dddddd``.
    """
    n = 0
    dates: list[tuple[int, int, float]] = []
    unparsed = 0
    codes: set[str] = set()
    for ln in lines or []:
        if not isinstance(ln, str) or not ln.strip():
            continue
        n += 1
        if len(ln) >= 32:
            try:
                y = int(ln[15:19])
                m = int(ln[20:22])
                d = float(ln[23:32])
                if 1 <= m <= 12 and 1.0 <= d < 32.0:
                    dates.append((y, m, d))
                else:
                    unparsed += 1
            except (TypeError, ValueError):
                unparsed += 1
        else:
            unparsed += 1
        if len(ln) >= 80:
            code = ln[77:80].strip()
            if code:
                codes.add(code)

    def iso(d: tuple[int, int, float] | None) -> str | None:
        if d is None:
            return None
        try:
            return _dt.date(d[0], d[1], int(d[2])).isoformat()
        except ValueError:
            return None

    earliest = min(dates) if dates else None
    latest = max(dates) if dates else None
    return {
        "n_observations": n,
        "n_dated": len(dates),
        "n_unparsed_dates": unparsed,
        "earliest_date": iso(earliest),
        "latest_date": iso(latest),
        "n_observatory_codes": len(codes),
    }


# =========================================================================== object classification
def classify_object(name: str) -> str:
    """Classify a target name as ``"asteroid"`` (numbered/provisional Solar System designation) or ``"planet"``."""
    n = " ".join(str(name).split())
    if re.match(r"^\(\d+\)\s*\S", n) or re.match(r"^\d+\s+[A-Za-z]", n) or re.match(r"^\d{4}\s+[A-Z]{2}\d*$", n):
        return "asteroid"
    return "planet"


def asteroid_designation(name: str) -> str:
    """Designation used for JPL SBDB and MPC lookups: ``(433) Eros`` -> ``433``."""
    n = " ".join(str(name).split())
    m = re.match(r"^\((\d+)\)", n)
    if m:
        return m.group(1)
    m = re.match(r"^(\d{4}\s+[A-Z]{2}\d*)$", n)      # provisional designation, e.g. 2015 QM18
    if m:
        return m.group(1)
    m = re.match(r"^(\d+)\s", n)
    if m:
        return m.group(1)
    return n


def fallback_query_name(name: str) -> str:
    """Broader phrase used as an arXiv fallback when the exact phrase returns fewer than 3 entries.

    ``WASP-39 b`` -> ``WASP-39``; ``pi Men c`` -> ``pi Men``; ``(433) Eros`` -> ``433 Eros``.
    """
    n = " ".join(str(name).split())
    m = re.match(r"^(.+?)\s+[b-h]$", n)
    if m:
        return m.group(1)
    m = re.match(r"^\((\d+)\)\s*(.+)$", n)
    if m:
        return f"{m.group(1)} {m.group(2)}"
    return n


# =========================================================================== deduplication
def dedupe_keys(rec: dict[str, Any]) -> list[tuple[str, str]]:
    """Keys under which a source record can be merged: normalised DOI, arXiv id, normalised title."""
    keys: list[tuple[str, str]] = []
    doi = normalize_doi(rec.get("doi"))
    if doi:
        keys.append(("doi", doi))
    aid = normalize_arxiv_id(rec.get("arxiv_id")) if rec.get("arxiv_id") else None
    if aid:
        keys.append(("arxiv", aid))
    nt = normalize_title(rec.get("title"))
    if len(nt) >= 12:  # very short titles are too collision-prone to merge on
        keys.append(("title", nt))
    return keys


def _merge_cluster(records_by_source: dict[str, dict[str, Any]]) -> dict[str, Any]:
    ordered = [records_by_source[s] for s in SOURCE_ORDER if s in records_by_source]

    def first(field: str, accept: Any = None) -> Any:
        for r in ordered:
            v = r.get(field)
            if v is None or v == "" or v == []:
                continue
            if accept is not None and not accept(v):
                continue
            return v
        return None

    def nonempty(v: Any) -> bool:
        return bool(v)

    titles = {s: records_by_source[s].get("title") for s in SOURCE_ORDER
              if s in records_by_source and records_by_source[s].get("title")}
    doi = first("doi")
    arxiv_id = first("arxiv_id")
    title = first("title") or ""
    abstract = first("abstract")
    year = first("year", lambda v: isinstance(v, int) and not isinstance(v, bool))
    first_author = first("first_author")
    author_count = first("author_count", lambda v: isinstance(v, int) and v > 0) or 0
    authors = first("authors", nonempty) or []
    venue = first("venue")
    if not venue and arxiv_id:
        venue = f"arXiv:{arxiv_id}"
    if doi:
        url = f"https://doi.org/{doi}"
    elif arxiv_id:
        url = f"https://arxiv.org/abs/{arxiv_id}"
    else:
        url = first("url")
    return {
        "title": title,
        "abstract": abstract,
        "year": year,
        "first_author": first_author,
        "author_count": author_count,
        "authors": list(authors),
        "doi": doi,
        "arxiv_id": arxiv_id,
        "arxiv_url": f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else None,
        "openalex_id": first("openalex_id"),
        "openalex_url": first("openalex_url"),
        "venue": venue or "",
        "url": url,
        "sources": [s for s in SOURCE_ORDER if s in records_by_source],
        "source_titles": titles,
        "source_urls": {s: records_by_source[s].get("url") for s in SOURCE_ORDER if s in records_by_source},
    }


def deduplicate_works(records: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Merge records that describe the same work across (and within) sources.

    Two records are merged when they share a normalised DOI, an arXiv identifier
    or a normalised title (>= 12 characters); merging is transitive.  The merged
    work keeps the first-seen order of clusters and prefers arXiv > OpenAlex >
    Crossref for shared fields.
    """
    clusters: list[dict[str, Any]] = []
    for rec in records:
        keys = set(dedupe_keys(rec))
        target: dict[str, Any] | None = None
        remaining: list[dict[str, Any]] = []
        for c in clusters:
            if c["keys"] & keys:
                if target is None:
                    target = c
                    remaining.append(c)
                else:
                    target["keys"] |= c["keys"]
                    for src, r in c["records"].items():
                        target["records"].setdefault(src, r)
                continue
            remaining.append(c)
        if target is None:
            target = {"keys": set(), "records": {}}
            remaining.append(target)
        target["keys"] |= keys
        target["records"].setdefault(rec.get("source") or "unknown", rec)
        clusters = remaining
    return [_merge_cluster(c["records"]) for c in clusters]


# =========================================================================== matching / rows
def annotate_matches(works: Iterable[dict[str, Any]], aliases: Iterable[str]) -> list[dict[str, Any]]:
    """Add ``matched_title`` / ``matched_abstract`` flags (object name or alias in title / abstract)."""
    aliases = list(aliases)
    out: list[dict[str, Any]] = []
    for w in works:
        w2 = dict(w)
        w2["matched_title"] = mentions(w.get("title"), aliases)
        w2["matched_abstract"] = mentions(w.get("abstract"), aliases)
        out.append(w2)
    return out


def sort_works(works: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deterministic order: year descending (unknown years last), then normalised title, DOI, arXiv id."""
    def key(w: dict[str, Any]) -> tuple[Any, ...]:
        y = w.get("year")
        return (0 if isinstance(y, int) else 1, -(y if isinstance(y, int) else 0),
                normalize_title(w.get("title")), w.get("doi") or "", w.get("arxiv_id") or "", w.get("title") or "")

    return sorted(works, key=key)


def assemble_rows(works: Iterable[dict[str, Any]], aliases: Iterable[str], *, object_name: str | None = None,
                  max_snippet: int = 300) -> list[dict[str, Any]]:
    """Prior-work row assembly: annotate matches, sort, assign ``W1..`` and extract snippets."""
    aliases = list(aliases)
    ordered = sort_works(annotate_matches(works, aliases))
    rows: list[dict[str, Any]] = []
    for i, w in enumerate(ordered, start=1):
        abstract = w.get("abstract")
        if abstract and str(abstract).strip():
            snippet = extract_snippet(abstract, aliases, max_len=max_snippet)
            abstract_available = True
        else:
            snippet = title_only_snippet(w.get("title") or "", max_len=max_snippet)
            abstract_available = False
        rows.append({
            "id": f"W{i}",
            "object": object_name,
            "title": w.get("title") or "",
            "year": w.get("year"),
            "first_author": w.get("first_author"),
            "author_count": w.get("author_count") or 0,
            "authors": list(w.get("authors") or []),
            "doi": w.get("doi"),
            "arxiv_id": w.get("arxiv_id"),
            "arxiv_url": w.get("arxiv_url"),
            "openalex_id": w.get("openalex_id"),
            "openalex_url": w.get("openalex_url"),
            "venue": w.get("venue") or "",
            "url": w.get("url"),
            "sources": list(w.get("sources") or []),
            "matched_title": bool(w.get("matched_title")),
            "matched_abstract": bool(w.get("matched_abstract")),
            "abstract_available": abstract_available,
            "snippet": snippet or "",
        })
    return rows


def summarise_rows(rows: Iterable[dict[str, Any]]) -> dict[str, int]:
    """Counts of unique, title-matched, abstract-matched and abstract-available rows."""
    rows = list(rows)
    return {
        "unique_works": len(rows),
        "matched_title": sum(1 for w in rows if w.get("matched_title")),
        "matched_abstract": sum(1 for w in rows if w.get("matched_abstract")),
        "matched_any": sum(1 for w in rows if w.get("matched_title") or w.get("matched_abstract")),
        "abstract_available": sum(1 for w in rows if w.get("abstract_available")),
    }


# =========================================================================== grounded digest
def _fmt_author(first_author: Any, author_count: Any) -> str:
    if not first_author:
        return "author not listed"
    name = " ".join(str(first_author).split()).rstrip(",;")
    try:
        n = int(author_count or 0)
    except (TypeError, ValueError):
        n = 0
    return f"{name} et al." if n > 1 else name


def _title_short(title: Any, n: int = 90) -> str:
    t = " ".join(str(title or "").split()) or "(no title in retrieved metadata)"
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def _cite_list(works: list[dict[str, Any]], *, max_items: int = 8, title_len: int = 80) -> str:
    parts = [f"[{w['id']}] '{_title_short(w.get('title'), title_len)}'" for w in works[:max_items]]
    s = "; ".join(parts)
    if len(works) > max_items:
        rest = ", ".join(f"[{w['id']}]" for w in works[max_items:])
        s += f"; and {len(works) - max_items} more {rest}"
    return s


def _source_status_sentence(name: str, src: str, st: dict[str, Any], neg_id: str | None = None) -> str | None:
    label = SOURCE_LABELS.get(src, src)
    status = (st or {}).get("status", "error")
    if status == "empty":
        neg = f"recorded as negative evidence {neg_id}" if neg_id else "recorded as negative evidence"
        return f"No prior work retrieved from {label} for '{name}' (0 results returned by the metadata query; {neg})."
    if status == "rate_limited":
        code = st.get("http_status") or 429
        attempts = st.get("attempts")
        att = f" after {attempts} attempts" if attempts else ""
        return (f"No prior work retrieved from {label} for '{name}' (HTTP {code} rate limit{att}; "
                "recorded as a caveat, not as negative evidence).")
    if status != "ok":
        code = st.get("http_status")
        detail = " ".join(str(st.get("error") or "source unavailable").split())[:160]
        code_txt = f"HTTP {code}, " if code else ""
        return (f"No prior work retrieved from {label} for '{name}' ({code_txt}{detail}; "
                "recorded as a caveat, not as negative evidence).")
    return None


def build_digest(name: str, rows: Iterable[dict[str, Any]], source_status: dict[str, dict[str, Any]] | None, *,
                 negative_ids: dict[str, str] | None = None, max_title_len: int = 90) -> str:
    """Build the deterministic grounded digest for one object.

    Every sentence only restates retrieved fields (counts, titles, years, first
    authors, identifiers) and carries either ``[W#]`` citation markers that map
    to :func:`build_references` or an explicit source status.  Zero-result and
    failed/rate-limited sources get explicit "No prior work retrieved from
    <source>" sentences.
    """
    rows = list(rows)
    ss = source_status or {}
    negative_ids = dict(negative_ids or {})
    returned = {s: int((ss.get(s) or {}).get("returned") or 0) for s in SOURCE_ORDER}
    suffix = {}
    for s in SOURCE_ORDER:
        status = (ss.get(s) or {}).get("status", "error")
        suffix[s] = {"ok": "", "empty": " [0 results]", "rate_limited": " [rate-limited]",
                     "error": " [unavailable]"}.get(status, " [unavailable]")
    n_unique = len(rows)
    sentences: list[str] = []
    sentences.append(
        f"Retrieved {n_unique} unique work{'s' if n_unique != 1 else ''} for the query '{name}' after deduplication by DOI, "
        f"arXiv identifier and normalised title (arXiv: {returned['arxiv']}{suffix['arxiv']}, "
        f"OpenAlex: {returned['openalex']}{suffix['openalex']}, Crossref: {returned['crossref']}{suffix['crossref']})."
    )
    if rows:
        uniq = {s: sum(1 for w in rows if s in (w.get("sources") or [])) for s in SOURCE_ORDER}
        span = "[W1]" if n_unique == 1 else f"[W1]–[W{n_unique}]"
        sentences.append(
            f"Unique works by contributing source: arXiv {uniq['arxiv']}, OpenAlex {uniq['openalex']}, Crossref {uniq['crossref']} "
            f"(a work may be indexed by several sources) {span}."
        )
    matched = [w for w in rows if w.get("matched_title") or w.get("matched_abstract")]
    title_matched = [w for w in rows if w.get("matched_title")]
    abstract_matched = [w for w in rows if w.get("matched_abstract")]
    abs_only = [w for w in rows if w.get("matched_abstract") and not w.get("matched_title")]
    unmatched = [w for w in rows if not w.get("matched_title") and not w.get("matched_abstract")]
    if rows:
        if matched:
            sentences.append(
                f"Of these, {len(matched)} mention '{name}' or an alias in the title or abstract "
                f"({len(title_matched)} in the title, {len(abstract_matched)} in the abstract/summary): "
                + ", ".join(f"[{w['id']}]" for w in matched) + "."
            )
        else:
            sentences.append(
                f"None of the {n_unique} retrieved work{'s' if n_unique != 1 else ''} mentions '{name}' or an alias in the title "
                "or abstract " + ", ".join(f"[{w['id']}]" for w in rows)
                + "; these records are possible name-ambiguity hits from the metadata search and are not counted as prior work on the object."
            )
    if title_matched:
        sentences.append(
            f"Works mentioning the object name or an alias in the title ({len(title_matched)}): "
            f"{_cite_list(title_matched, title_len=max_title_len)}."
        )
    if abs_only:
        sentences.append(
            f"Works mentioning the object only in the abstract/summary ({len(abs_only)}): "
            f"{_cite_list(abs_only, title_len=max_title_len)}."
        )
    if matched:
        dated = [w for w in matched if isinstance(w.get("year"), int)]
        if dated:
            earliest = min(dated, key=lambda w: (w["year"], normalize_title(w.get("title")), w["id"]))
            latest = max(dated, key=lambda w: (w["year"], normalize_title(w.get("title")), w["id"]))
            sentences.append(
                f"Earliest dated work among those mentioning the object: {earliest['year']}, "
                f"{_fmt_author(earliest.get('first_author'), earliest.get('author_count'))}, "
                f"'{_title_short(earliest.get('title'), max_title_len)}' [{earliest['id']}]."
            )
            sentences.append(
                f"Most recent dated work among those mentioning the object: {latest['year']}, "
                f"{_fmt_author(latest.get('first_author'), latest.get('author_count'))}, "
                f"'{_title_short(latest.get('title'), max_title_len)}' [{latest['id']}]."
            )
        else:
            sentences.append(
                f"No publication year is available for the {len(matched)} work{'s' if len(matched) != 1 else ''} "
                "mentioning the object: " + ", ".join(f"[{w['id']}]" for w in matched) + "."
            )
    if unmatched and matched:
        sentences.append(
            f"Retrieved works that do not mention '{name}' or an alias in the title or abstract (possible name-ambiguity "
            f"hits; not counted as prior work on the object): {_cite_list(unmatched, title_len=max_title_len)}."
        )
    for s in SOURCE_ORDER:
        st = ss.get(s) or {}
        sentence = _source_status_sentence(name, s, st, negative_ids.get(s))
        if sentence:
            sentences.append(sentence)
    for s in SOURCE_ORDER:
        st = ss.get(s) or {}
        if int(st.get("attempts") or 0) > 1 and st.get("status") == "ok":
            sentences.append(
                f"{SOURCE_LABELS[s]} returned {returned[s]} results on attempt {st['attempts']} after an earlier HTTP 429 "
                "rate-limit response (status: ok)."
            )
    ax = ss.get("arxiv") or {}
    queries = ax.get("queries") or []
    if len(queries) > 1:
        parts = "; ".join(
            f"'{q.get('search_query')}' ({q.get('kind', 'query')}) returned {q.get('returned', 0)}" for q in queries
        )
        sentences.append(f"arXiv query record (status: {ax.get('status', 'error')}): {parts}.")
    return " ".join(sentences)


def _sentence(text: str) -> str:
    """Terminate *text* with a period unless it already ends with sentence punctuation."""
    t = str(text).strip()
    return t if not t or t[-1] in ".?!" else t + "."


def build_references(rows: Iterable[dict[str, Any]]) -> list[str]:
    """References table: ``[W#]`` -> full citation with DOI/URL and the source API(s) that returned it."""
    out: list[str] = []
    for w in rows:
        authors = " ".join(str(w.get("first_author") or "Author not listed").split()).rstrip(",;")
        if int(w.get("author_count") or 0) > 1:
            authors += ", et al."
        year = w.get("year") if w.get("year") is not None else "n.d."
        title = " ".join(str(w.get("title") or "").split()) or "(no title in retrieved metadata)"
        bits = [f"[{w['id']}] {authors} ({year}). {_sentence(title)}"]
        venue = str(w.get("venue") or "").strip()
        if venue and venue != f"arXiv:{w.get('arxiv_id')}":
            bits.append(_sentence(venue))
        if w.get("doi"):
            bits.append(f"DOI: https://doi.org/{w['doi']}.")
        if w.get("arxiv_id"):
            bits.append(f"arXiv: https://arxiv.org/abs/{w['arxiv_id']}.")
        if not w.get("doi") and not w.get("arxiv_id") and w.get("url"):
            bits.append(f"URL: {w['url']}.")
        apis = [f"{SOURCE_LABELS.get(s, s)} API ({SOURCE_API_URLS.get(s, '')})" for s in (w.get("sources") or [])]
        if apis:
            bits.append("Retrieved via " + " and ".join(apis) + ".")
        out.append(" ".join(bits))
    return out


# =========================================================================== export helpers
def work_result_entry(row: dict[str, Any]) -> dict[str, Any]:
    """Compact work dict used in ``results.json`` and ``artifacts/prior_works.json``."""
    return {
        "id": row.get("id"),
        "title": row.get("title") or "",
        "year": row.get("year"),
        "first_author": row.get("first_author"),
        "author_count": row.get("author_count") or 0,
        "doi": row.get("doi"),
        "arxiv_id": row.get("arxiv_id"),
        "url": row.get("url"),
        "venue": row.get("venue") or "",
        "sources": list(row.get("sources") or []),
        "matched_title": bool(row.get("matched_title")),
        "matched_abstract": bool(row.get("matched_abstract")),
        "abstract_available": bool(row.get("abstract_available")),
        "snippet": row.get("snippet") or "",
    }


def rows_to_json(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """JSON-serialisable list of prior-work rows (same fields as ``results.json`` works)."""
    return [work_result_entry(r) for r in rows]


def row_to_csv_dict(row: dict[str, Any], role: str = "object") -> dict[str, Any]:
    """Flatten one row to the CSV column set."""
    return {
        "role": role,
        "object": row.get("object") or "",
        "id": row.get("id") or "",
        "year": "" if row.get("year") is None else row.get("year"),
        "first_author": row.get("first_author") or "",
        "title": row.get("title") or "",
        "venue": row.get("venue") or "",
        "arxiv_id": row.get("arxiv_id") or "",
        "doi": row.get("doi") or "",
        "url": row.get("url") or "",
        "sources": ";".join(row.get("sources") or []),
        "matched_title": "true" if row.get("matched_title") else "false",
        "matched_abstract": "true" if row.get("matched_abstract") else "false",
        "abstract_available": "true" if row.get("abstract_available") else "false",
        "snippet": row.get("snippet") or "",
    }


def rows_to_csv(rows: Iterable[dict[str, Any]], roles: Iterable[str] | None = None) -> str:
    """CSV text (``\\n`` line endings) for prior-work rows; *roles* is parallel to *rows* when given."""
    rows = list(rows)
    role_list = list(roles) if roles is not None else [r.get("role", "object") for r in rows]
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    for row, role in zip(rows, role_list):
        writer.writerow(row_to_csv_dict(row, role=role))
    return buf.getvalue()
