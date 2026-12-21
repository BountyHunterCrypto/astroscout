"""AstroScout shared core: evidence, logging, provenance, cross-matching."""
from .config import (  # noqa: F401
    CACHE_DIR, DOCS_DIR, PROJECT_PREFIXES, PROJECTS_DIR, REPORTS_DIR, ROOT, RUNS_DIR, USER_AGENT,
    ensure_dir, new_run_dir, new_run_id, rel, slugify, utc_now,
)
from .citations import (  # noqa: F401
    PROJECT_CITATIONS, REFERENCES, SOFTWARE_CITATIONS, SOURCE_CITATIONS, Reference, bibliography_markdown,
    bibtex_all, citation_list, citations_for_source, get_ref, project_citations, project_citations_markdown,
    references_json, refs_markdown,
)
from .evidence import EvidenceRecord, EvidenceStore  # noqa: F401
from .negatives import NegativeRecord, NegativeStore  # noqa: F401
from .replay import ReplayClient, ReplayMiss, build_replay_index, compare_results, replay_run  # noqa: F401
from .time_audit import audit_table as time_audit_table  # noqa: F401
from .glossary import GLOSSARY, Explanation, explain, explain_text, glossary_markdown  # noqa: F401
from .net import CacheMissError, HttpClient, HttpError, HttpResponse  # noqa: F401
from .provenance import SOURCES, Source, source, source_links, sources_markdown, used_sources  # noqa: F401
from .report import ReportBuilder  # noqa: F401
from .runlog import RunLogger  # noqa: F401
from .util import (  # noqa: F401
    angular_sep_arcsec, fmt_num, md_table, read_json, sha256_bytes, sha256_file, to_jsonable, write_json,
)

__version__ = "0.1.0"
