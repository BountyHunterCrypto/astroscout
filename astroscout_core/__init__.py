"""AstroScout shared core: evidence, logging, provenance, cross-matching."""
from .config import (  # noqa: F401
    CACHE_DIR, DOCS_DIR, PROJECT_PREFIXES, PROJECTS_DIR, REPORTS_DIR, ROOT, RUNS_DIR, USER_AGENT,
    ensure_dir, new_run_dir, new_run_id, rel, slugify, utc_now,
)
from .evidence import EvidenceRecord, EvidenceStore  # noqa: F401
from .glossary import GLOSSARY, Explanation, explain, explain_text, glossary_markdown  # noqa: F401
from .net import CacheMissError, HttpClient, HttpError, HttpResponse  # noqa: F401
from .provenance import SOURCES, Source, source, source_links, sources_markdown, used_sources  # noqa: F401
from .report import ReportBuilder  # noqa: F401
from .runlog import RunLogger  # noqa: F401
from .util import (  # noqa: F401
    angular_sep_arcsec, fmt_num, md_table, read_json, sha256_bytes, sha256_file, to_jsonable, write_json,
)

__version__ = "0.1.0"
