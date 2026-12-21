"""Citation registry for AstroScout: references for the data used and the conclusions made.

Three layers
------------
1. ``REFERENCES`` -- full bibliographic records (authors, year, title, venue,
   DOI or URL) for mission/data papers, discovery papers, method papers,
   software citations and data archives.  Every DOI in this registry was
   resolved against OpenAlex (Crossref-indexed works) or DataCite on
   2026-12-21; entries without a DOI are official archive pages or records
   with no DOI (e.g. ESA SP-1200, Bowell et al. 1989, Tractor ASCL record).
2. ``SOURCE_CITATIONS`` -- maps each evidence ``source_key`` (see
   ``provenance.py``) to the references that should be cited when that source
   is used.  ``EvidenceStore.add`` attaches these to every evidence record
   automatically, so every raw response carries its data citation.
3. ``PROJECT_CITATIONS`` -- for each project: the references for the data
   used, plus a list of ``{claim, refs}`` entries tying specific conclusions
   or methods in the report to the papers that support them.  ReportBuilder
   renders this as the "Citations for data used and conclusions made"
   section, and ``docs/BIBLIOGRAPHY.md`` / ``docs/references.bib`` /
   ``docs/references.json`` are generated from the same registry.

The registry is deliberately conservative: no DOI or citation is invented.
Where a DOI could not be verified, the canonical URL or arXiv/ASCL identifier
is given instead.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

VERIFIED_ON = "2026-12-21"


@dataclass(frozen=True)
class Reference:
    key: str
    short: str                 # in-text form, e.g. "Kovacs et al. 2002"
    authors: str               # author list (AAS-like, with et al. where long)
    year: int
    title: str
    venue: str                 # journal, volume, page / arXiv / archive record
    doi: str | None = None
    url: str | None = None
    type: str = "paper"        # paper | preprint | data | software | archive
    verified_via: str | None = None
    note: str | None = None

    def link(self) -> str:
        if self.doi:
            return f"https://doi.org/{self.doi}"
        return self.url or ""

    def citation(self, include_link: bool = True) -> str:
        """Full reference string: Authors (Year). Title. Venue. DOI/URL."""
        s = f"{self.authors} ({self.year}). {self.title}. {self.venue}."
        if include_link and self.link():
            s += f" {self.link()}"
        return s

    def markdown(self, include_link: bool = True) -> str:
        s = f"{self.authors} ({self.year}). *{self.title}*. {self.venue}."
        if include_link and self.link():
            s += f" [{self.doi or 'link'}]({self.link()})"
        return s

    def as_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["link"] = self.link()
        return d

    def bibtex(self) -> str:
        entry = "article" if self.type == "paper" else "misc"
        fields: list[tuple[str, str]] = [
            ("author", self.authors.replace(" et al.", " and others")),
            ("title", self.title),
            ("year", str(self.year)),
        ]
        if entry == "article":
            fields.append(("journal", self.venue))
        else:
            fields.append(("howpublished", self.venue))
        if self.doi:
            fields.append(("doi", self.doi))
        if self.url and not self.doi:
            fields.append(("url", self.url))
        if self.doi:
            fields.append(("url", f"https://doi.org/{self.doi}"))
        body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields)
        return f"@{entry}{{{self.key},\n{body}\n}}"


_R = Reference

# =========================================================================== registry
REFERENCES: dict[str, Reference] = {
    # ---------------------------------------------------------------- TESS
    "tess_ricker2015": _R(
        "tess_ricker2015", "Ricker et al. 2015",
        "Ricker, G. R., Winn, J. N., Vanderspek, R., et al.", 2015,
        "Transiting Exoplanet Survey Satellite (TESS)",
        "Journal of Astronomical Telescopes, Instruments, and Systems 1, 014003",
        "10.1117/1.JATIS.1.1.014003", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "tess_spoc_jenkins2016": _R(
        "tess_spoc_jenkins2016", "Jenkins et al. 2016",
        "Jenkins, J. M., Twicken, J. D., McCauliff, S., et al.", 2016,
        "The TESS science processing operations center",
        "Proceedings of SPIE 9913, 99133E",
        "10.1117/12.2233418", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "pimen_c_huang2018": _R(
        "pimen_c_huang2018", "Huang et al. 2018",
        "Huang, C. X., Burt, J., Vanderburg, A., et al.", 2018,
        "TESS Discovery of a Transiting Super-Earth in the pi Mensae System",
        "The Astrophysical Journal Letters 868, L39",
        "10.3847/2041-8213/aaef91", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    # ---------------------------------------------------------------- Kepler
    "kepler_borucki2010": _R(
        "kepler_borucki2010", "Borucki et al. 2010",
        "Borucki, W. J., Koch, D., Basri, G., et al.", 2010,
        "Kepler Planet-Detection Mission: Introduction and First Results",
        "Science 327, 977",
        "10.1126/science.1185402", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "kepler_koi_thompson2018": _R(
        "kepler_koi_thompson2018", "Thompson et al. 2018",
        "Thompson, S. E., Coughlin, J. L., Hoffman, K., et al.", 2018,
        "Planetary Candidates Observed by Kepler. VIII. A Fully Automated Catalog with Measured Completeness and Reliability Based on Analysis of the Q1-Q17 DR25 Data",
        "The Astrophysical Journal Supplement Series 235, 38",
        "10.3847/1538-4365/aab4f9", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "kepler_pdc_stumpe2012": _R(
        "kepler_pdc_stumpe2012", "Stumpe et al. 2012",
        "Stumpe, M. C., Smith, J. C., Van Cleve, J. E., et al.", 2012,
        "Kepler Presearch Data Conditioning I. Architecture and Algorithms for Error Correction in Kepler Light Curves",
        "Publications of the Astronomical Society of the Pacific 124, 985",
        "10.1086/667698", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "kepler_pdc_stumpe2014": _R(
        "kepler_pdc_stumpe2014", "Stumpe et al. 2014",
        "Stumpe, M. C., Smith, J. C., Catanzarite, J. H., et al.", 2014,
        "Multiscale Systematic Error Correction via Wavelet-Based Bandsplitting in Kepler Data",
        "Publications of the Astronomical Society of the Pacific 126, 100",
        "10.1086/674989", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "hatp7b_pal2008": _R(
        "hatp7b_pal2008", "Pal et al. 2008",
        "Pal, A., Bakos, G. A., Torres, G., et al.", 2008,
        "HAT-P-7b: An Extremely Hot Massive Planet Transiting a Bright Star in the Kepler Field",
        "The Astrophysical Journal 680, 1450",
        "10.1086/588010", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    # ---------------------------------------------------------------- JWST / WASP-39 b
    "jwst_gardner2006": _R(
        "jwst_gardner2006", "Gardner et al. 2006",
        "Gardner, J. P., Mather, J. C., Clampin, M., et al.", 2006,
        "The James Webb Space Telescope",
        "Space Science Reviews 123, 485",
        "10.1007/s11214-006-8315-7", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "jwst_ers_bean2018": _R(
        "jwst_ers_bean2018", "Bean et al. 2018",
        "Bean, J. L., Stevenson, K. B., Batalha, N. M., et al.", 2018,
        "The Transiting Exoplanet Community Early Release Science Program for JWST",
        "Publications of the Astronomical Society of the Pacific 130, 114402",
        "10.1088/1538-3873/aadbf3", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "wasp39b_faedi2011": _R(
        "wasp39b_faedi2011", "Faedi et al. 2011",
        "Faedi, F., Barros, S. C. C., Anderson, D. R., et al.", 2011,
        "WASP-39b: a highly inflated Saturn-mass planet orbiting a late G-type star",
        "Astronomy & Astrophysics 531, A40",
        "10.1051/0004-6361/201116671", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "wasp39b_co2_2023": _R(
        "wasp39b_co2_2023", "JWST Transiting Exoplanet Community ERS Team 2023",
        "JWST Transiting Exoplanet Community Early Release Science Team", 2023,
        "Identification of carbon dioxide in an exoplanet atmosphere",
        "Nature 614, 649",
        "10.1038/s41586-022-05269-w", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "wasp39b_prism_rustamkulov2023": _R(
        "wasp39b_prism_rustamkulov2023", "Rustamkulov et al. 2023",
        "Rustamkulov, Z., Sing, D. K., Mukherjee, S., et al.", 2023,
        "Early Release Science of the exoplanet WASP-39b with JWST NIRSpec PRISM",
        "Nature 614, 659",
        "10.1038/s41586-022-05677-y", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "wasp39b_g395h_alderson2023": _R(
        "wasp39b_g395h_alderson2023", "Alderson et al. 2023",
        "Alderson, L., Wakeford, H. R., Alam, M. K., et al.", 2023,
        "Early Release Science of the exoplanet WASP-39b with JWST NIRSpec G395H",
        "Nature 614, 664",
        "10.1038/s41586-022-05591-3", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "wasp39b_niriss_feinstein2023": _R(
        "wasp39b_niriss_feinstein2023", "Feinstein et al. 2023",
        "Feinstein, A. D., Radica, M., Welbanks, L., et al.", 2023,
        "Early Release Science of the exoplanet WASP-39b with JWST NIRISS",
        "Nature 614, 670",
        "10.1038/s41586-022-05674-1", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "wasp39b_nircam_ahrer2023": _R(
        "wasp39b_nircam_ahrer2023", "Ahrer et al. 2023",
        "Ahrer, E.-M., Stevenson, K. B., Mansfield, M., et al.", 2023,
        "Early Release Science of the exoplanet WASP-39b with JWST NIRCam",
        "Nature 614, 653",
        "10.1038/s41586-022-05590-4", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "wasp39b_benchmark_carter2024": _R(
        "wasp39b_benchmark_carter2024", "Carter et al. 2024",
        "Carter, A. L., May, E. M., Espinoza, N., et al.", 2024,
        "A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b",
        "Nature Astronomy 8, 1008",
        "10.1038/s41550-024-02292-x", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "zenodo_6959427": _R(
        "zenodo_6959427", "JWST ERS Team 2022 (Zenodo 6959427)",
        "JWST Transiting Exoplanet Community Early Release Science Team", 2022,
        "Data & model products from 'Identification of carbon dioxide in an exoplanet atmosphere'",
        "Zenodo dataset, record 6959427",
        "10.5281/zenodo.6959427", type="data", verified_via="DataCite DOI lookup",
    ),
    "zenodo_10161743": _R(
        "zenodo_10161743", "Carter et al. 2024 (Zenodo 10161743)",
        "Carter, A. L., May, E. M., Espinoza, N., et al.", 2024,
        "Products and Models for 'A benchmark JWST near-infrared spectrum for the exoplanet WASP-39 b'",
        "Zenodo dataset, record 10161743 (1.7 GB; cited, not downloaded)",
        "10.5281/zenodo.10161743", type="data", verified_via="DataCite DOI lookup",
    ),
    "zenodo_7709712": _R(
        "zenodo_7709712", "Feinstein et al. 2022 (Zenodo 7709712)",
        "Feinstein, A. D., Radica, M., Welbanks, L., et al.", 2022,
        "Products and Models for 'Early Release Science of the Exoplanet WASP-39b with JWST NIRISS'",
        "Zenodo dataset, record 7709712 (137.7 MB; cited, not downloaded)",
        "10.5281/zenodo.7709712", type="data", verified_via="DataCite DOI lookup",
    ),
    "zenodo_7185300": _R(
        "zenodo_7185300", "Alderson et al. 2022 (Zenodo 7185300)",
        "Alderson, L., Wakeford, H. R., Alam, M. K., et al.", 2022,
        "Products and Models for 'Early Release Science of the Exoplanet WASP-39b with JWST NIRSpec G395H'",
        "Zenodo dataset, record 7185300",
        "10.5281/zenodo.7185300", type="data", verified_via="DataCite DOI lookup",
    ),
    # ---------------------------------------------------------------- Rubin / LSST / Fink
    "lsst_ivezic2019": _R(
        "lsst_ivezic2019", "Ivezic et al. 2019",
        "Ivezic, Z., Kahn, S. M., Tyson, J. A., et al.", 2019,
        "LSST: From Science Drivers to Reference Design and Anticipated Data Products",
        "The Astrophysical Journal 873, 111",
        "10.3847/1538-4357/ab042c", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "fink_moller2021": _R(
        "fink_moller2021", "Moller et al. 2021",
        "Moller, A., Peloton, J., Ishida, E. E. O., et al.", 2021,
        "fink, a new generation of broker for the LSST community",
        "Monthly Notices of the Royal Astronomical Society 501, 3272",
        "10.1093/mnras/staa3602", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "rubin_alert_packets_2026": _R(
        "rubin_alert_packets_2026", "Rubin Observatory 2026 (alert packets)",
        "NSF-DOE Vera C. Rubin Observatory", 2026,
        "Legacy Survey of Space and Time Prompt Products: alert packets",
        "Rubin Observatory data release, DOI 10.71929/rubin/3020139",
        "10.71929/rubin/3020139", type="data", verified_via="DataCite DOI lookup",
    ),
    "fink_lsst_api": _R(
        "fink_lsst_api", "Fink/LSST API",
        "Fink broker collaboration", 2026,
        "Fink/LSST public REST API (objects, sources, conesearch, SSO, SSoFT)",
        "API documentation: https://api.lsst.fink-portal.org/",
        None, "https://api.lsst.fink-portal.org/", type="archive",
        verified_via="official API endpoint (no DOI)",
    ),
    # ---------------------------------------------------------------- Legacy Survey / Data Lab
    "legacy_dey2019": _R(
        "legacy_dey2019", "Dey et al. 2019",
        "Dey, A., Schlegel, D. J., Lang, D., et al.", 2019,
        "Overview of the DESI Legacy Imaging Surveys",
        "The Astronomical Journal 157, 168",
        "10.3847/1538-3881/ab089d", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "legacysurvey_dr10": _R(
        "legacysurvey_dr10", "Legacy Survey DR10",
        "Legacy Surveys project", 2023,
        "DESI Legacy Imaging Surveys Data Release 10 (griz imaging, Tractor catalogs, viewer and cutout service)",
        "Data release: https://www.legacysurvey.org/dr10/description/",
        None, "https://www.legacysurvey.org/dr10/description/", type="data",
        verified_via="official data release page (no DOI)",
    ),
    "tractor_ascl": _R(
        "tractor_ascl", "Lang et al. 2016 (Tractor)",
        "Lang, D., Hogg, D. W., & Mykytyn, D.", 2016,
        "The Tractor: Probabilistic astronomical source detection and measurement",
        "Astrophysics Source Code Library, ascl:1604.008",
        None, "https://ascl.net/1604.008", type="software",
        verified_via="ASCL record (no DOI)",
    ),
    "datalab": _R(
        "datalab", "NOIRLab Astro Data Lab",
        "NOIRLab Astro Data Lab", 2026,
        "NOIRLab Astro Data Lab TAP service (Legacy Survey DR10 tables and cross-matches)",
        "Service: https://datalab.noirlab.edu/",
        None, "https://datalab.noirlab.edu/", type="archive",
        verified_via="official service page (no DOI)",
    ),
    # ---------------------------------------------------------------- DESI
    "desi_abareshi2022": _R(
        "desi_abareshi2022", "Abareshi et al. 2022",
        "Abareshi, B., Aguilar, J., Ahlen, S., et al.", 2022,
        "Overview of the Instrumentation for the Dark Energy Spectroscopic Instrument",
        "The Astronomical Journal 164, 207",
        "10.3847/1538-3881/ac882b", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "desi_dr1_2026": _R(
        "desi_dr1_2026", "DESI Collaboration 2026 (DR1)",
        "Abdul-Karim, M., et al. (DESI Collaboration)", 2026,
        "Data Release 1 of the Dark Energy Spectroscopic Instrument",
        "The Astronomical Journal 171, 285",
        "10.3847/1538-3881/ae4c43", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "desi_pipeline_guy2023": _R(
        "desi_pipeline_guy2023", "Guy et al. 2023",
        "Guy, J., Bailey, S., Balbinot, E., et al.", 2023,
        "The Spectroscopic Data Processing Pipeline for the Dark Energy Spectroscopic Instrument",
        "The Astronomical Journal 165, 144",
        "10.3847/1538-3881/acb212", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "desi_redrock_bailey2026": _R(
        "desi_redrock_bailey2026", "Bailey et al. 2026 (Redrock)",
        "Bailey, S., et al.", 2026,
        "Redrock: Spectroscopic Classification and Redshift Fitting for the Dark Energy Spectroscopic Instrument",
        "arXiv:2611.23636",
        "10.48550/arXiv.2611.23636", type="preprint", verified_via="OpenAlex DOI lookup",
    ),
    "desi_dr1_portal": _R(
        "desi_dr1_portal", "DESI DR1 data portal",
        "DESI Collaboration", 2025,
        "DESI Data Release 1 public data portal (spectra, Redrock fits, emission-line catalogs)",
        "Data release: https://data.desi.lbl.gov/public/dr1/",
        None, "https://data.desi.lbl.gov/public/dr1/", type="data",
        verified_via="official data release portal (no DOI)",
    ),
    # ---------------------------------------------------------------- Gaia
    "gaia_dr3_2023": _R(
        "gaia_dr3_2023", "Gaia Collaboration 2023 (DR3)",
        "Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al.", 2023,
        "Gaia Data Release 3: Summary of the content and survey properties",
        "Astronomy & Astrophysics 674, A1",
        "10.1051/0004-6361/202243940", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "gaia_astrometry_lindegren2021": _R(
        "gaia_astrometry_lindegren2021", "Lindegren et al. 2021",
        "Lindegren, L., Klioner, S. A., Hernandez, J., et al.", 2021,
        "Gaia Early Data Release 3: The astrometric solution",
        "Astronomy & Astrophysics 649, A2",
        "10.1051/0004-6361/202039709", type="paper", verified_via="OpenAlex DOI lookup",
        note="Defines RUWE and astrometric excess noise; the DR3 astrometric solution is described in the DR3 documentation.",
    ),
    "gaia_nss_halbwachs2023": _R(
        "gaia_nss_halbwachs2023", "Halbwachs et al. 2023",
        "Halbwachs, J.-L., Boffin, H. M. J., Worley, C., et al.", 2023,
        "Gaia Data Release 3: Astrometric binary star processing",
        "Astronomy & Astrophysics 674, A9",
        "10.1051/0004-6361/202243969", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "gaia_sso_tanga2023": _R(
        "gaia_sso_tanga2023", "Tanga et al. 2023",
        "Tanga, P., Pauwels, T., Mignard, F., et al.", 2023,
        "Gaia Data Release 3: The Solar System survey",
        "Astronomy & Astrophysics 674, A12",
        "10.1051/0004-6361/202243796", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    # ---------------------------------------------------------------- Hipparcos
    "hipparcos_vanleeuwen2007": _R(
        "hipparcos_vanleeuwen2007", "van Leeuwen 2007",
        "van Leeuwen, F.", 2007,
        "Validation of the new Hipparcos reduction",
        "Astronomy & Astrophysics 474, 653",
        "10.1051/0004-6361:20078357", type="paper", verified_via="OpenAlex DOI lookup",
        note="Hipparcos-2 catalogue, VizieR I/311/hip2.",
    ),
    "hipparcos_esa1997": _R(
        "hipparcos_esa1997", "ESA 1997 (Hipparcos)",
        "ESA", 1997,
        "The Hipparcos and Tycho Catalogues",
        "ESA Special Publication SP-1200",
        None, "https://www.cosmos.esa.int/web/hipparcos", type="data",
        verified_via="official ESA mission page (no DOI)",
    ),
    "hgca_brandt2021": _R(
        "hgca_brandt2021", "Brandt 2021",
        "Brandt, T. D.", 2021,
        "The Hipparcos-Gaia Catalog of Accelerations: Gaia EDR3 Edition",
        "The Astrophysical Journal Supplement Series 254, 42",
        "10.3847/1538-4365/abf93c", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "pma_kervella2019": _R(
        "pma_kervella2019", "Kervella et al. 2019",
        "Kervella, P., Arenou, F., Mignard, F., & Thevenin, F.", 2019,
        "Stellar and substellar companions of nearby stars from Gaia DR2: Binarity from proper motion anomaly",
        "Astronomy & Astrophysics 623, A72",
        "10.1051/0004-6361/201834371", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    # ---------------------------------------------------------------- methods
    "bls_kovacs2002": _R(
        "bls_kovacs2002", "Kovacs et al. 2002",
        "Kovacs, G., Zucker, S., & Mazeh, T.", 2002,
        "A box-fitting algorithm in the search for periodic transits",
        "Astronomy & Astrophysics 391, 369",
        "10.1051/0004-6361:20020802", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "tls_hippke2019": _R(
        "tls_hippke2019", "Hippke & Heller 2019",
        "Hippke, M., & Heller, R.", 2019,
        "Optimized transit detection algorithm to search for periodic transits of small planets",
        "Astronomy & Astrophysics 623, A39",
        "10.1051/0004-6361/201834672", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "transit_mandelagol2002": _R(
        "transit_mandelagol2002", "Mandel & Agol 2002",
        "Mandel, K., & Agol, E.", 2002,
        "Analytic Light Curves for Planetary Transit Searches",
        "The Astrophysical Journal 580, L171",
        "10.1086/345520", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "hg_bowell1989": _R(
        "hg_bowell1989", "Bowell et al. 1989",
        "Bowell, E., Hapke, B., Domingue, D., et al.", 1989,
        "Application of photometric models to asteroids",
        "Asteroids II (eds. Binzel, Gehrels & Matthews), University of Arizona Press, pp. 524-556",
        None, "https://ui.adsabs.harvard.edu/abs/1989aste.conf..524B", type="paper",
        verified_via="ADS bibcode 1989aste.conf..524B (no DOI)",
    ),
    "hg1g2_muinonen2010": _R(
        "hg1g2_muinonen2010", "Muinonen et al. 2010",
        "Muinonen, K., Belskaya, I. N., Cellino, A., et al.", 2010,
        "A three-parameter magnitude phase function for asteroids",
        "Icarus 209, 542",
        "10.1016/j.icarus.2010.04.003", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    "vizier_ochsenbein2000": _R(
        "vizier_ochsenbein2000", "Ochsenbein et al. 2000",
        "Ochsenbein, F., Bauer, P., & Marcout, J.", 2000,
        "The VizieR database of astronomical catalogues",
        "Astronomy & Astrophysics Supplement Series 143, 23",
        "10.1051/aas:2000169", type="paper", verified_via="OpenAlex DOI lookup",
    ),
    # ---------------------------------------------------------------- software
    "astropy2022": _R(
        "astropy2022", "Astropy Collaboration 2022",
        "Astropy Collaboration, Price-Whelan, A. M., Lim, P. L., et al.", 2022,
        "The Astropy Project: Sustaining and Growing a Community-oriented Open-source Project and the Latest Major Release (v5.0) of the Core Package",
        "The Astrophysical Journal 935, 167",
        "10.3847/1538-4357/ac7c74", type="software", verified_via="OpenAlex DOI lookup",
    ),
    "numpy_harris2020": _R(
        "numpy_harris2020", "Harris et al. 2020",
        "Harris, C. R., Millman, K. J., van der Walt, S. J., et al.", 2020,
        "Array programming with NumPy",
        "Nature 585, 357",
        "10.1038/s41586-020-2649-2", type="software", verified_via="OpenAlex DOI lookup",
    ),
    "scipy_virtanen2020": _R(
        "scipy_virtanen2020", "Virtanen et al. 2020",
        "Virtanen, P., Gommers, R., Oliphant, T. E., et al.", 2020,
        "SciPy 1.0: fundamental algorithms for scientific computing in Python",
        "Nature Methods 17, 261",
        "10.1038/s41592-019-0686-2", type="software", verified_via="OpenAlex DOI lookup",
    ),
    "matplotlib_hunter2007": _R(
        "matplotlib_hunter2007", "Hunter 2007",
        "Hunter, J. D.", 2007,
        "Matplotlib: A 2D Graphics Environment",
        "Computing in Science & Engineering 9, 90",
        "10.1109/MCSE.2007.55", type="software", verified_via="OpenAlex DOI lookup",
    ),
    # ---------------------------------------------------------------- archives / services (no DOI)
    "nasa_exoplanet_archive": _R(
        "nasa_exoplanet_archive", "NASA Exoplanet Archive",
        "NASA Exoplanet Archive (Caltech/IPAC)", 2026,
        "NASA Exoplanet Archive: confirmed planets (pscomppars), TESS TOI and Kepler KOI tables (TAP service)",
        "Archive: https://exoplanetarchive.ipac.caltech.edu/",
        None, "https://exoplanetarchive.ipac.caltech.edu/", type="archive",
        verified_via="official archive (no single DOI; release DOIs vary)",
    ),
    "mast_archive": _R(
        "mast_archive", "MAST",
        "Mikulski Archive for Space Telescopes (STScI)", 2026,
        "Mikulski Archive for Space Telescopes: TESS, Kepler and JWST data products",
        "Archive: https://mast.stsci.edu/",
        None, "https://mast.stsci.edu/", type="archive",
        verified_via="official archive (no single DOI)",
    ),
    "mpc": _R(
        "mpc", "Minor Planet Center",
        "Minor Planet Center (IAU)", 2026,
        "Minor Planet Center: astrometric observations, orbits and designations of Solar System objects (get-obs API)",
        "Service: https://www.minorplanetcenter.net/",
        None, "https://www.minorplanetcenter.net/", type="archive",
        verified_via="official service (no DOI)",
    ),
    "jpl_sbdb": _R(
        "jpl_sbdb", "JPL Small-Body Database",
        "JPL Solar System Dynamics (NASA/JPL-Caltech)", 2026,
        "JPL Small-Body Database (SBDB) and API: orbits, physical parameters and close approaches",
        "Service: https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html",
        None, "https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html", type="archive",
        verified_via="official service (no DOI)",
    ),
    "jpl_horizons": _R(
        "jpl_horizons", "JPL Horizons",
        "JPL Solar System Dynamics (NASA/JPL-Caltech)", 2026,
        "JPL Horizons ephemeris system and API",
        "Service: https://ssd.jpl.nasa.gov/horizons/",
        None, "https://ssd.jpl.nasa.gov/horizons/", type="archive",
        verified_via="official service (no DOI)",
    ),
    "arxiv_api": _R(
        "arxiv_api", "arXiv API",
        "arXiv (Cornell University)", 2026,
        "arXiv API: search of preprint metadata (title, abstract, authors) and full-text PDFs",
        "Service: https://info.arxiv.org/help/api/index.html",
        None, "https://export.arxiv.org/api/query", type="archive",
        verified_via="official service (no DOI)",
    ),
    "openalex_api": _R(
        "openalex_api", "OpenAlex",
        "OpenAlex (OurResearch)", 2026,
        "OpenAlex API: scholarly works, authors, venues, DOIs and abstracts",
        "Service: https://docs.openalex.org/",
        None, "https://api.openalex.org/works", type="archive",
        verified_via="official service (no DOI)",
    ),
    "crossref_api": _R(
        "crossref_api", "Crossref REST API",
        "Crossref", 2026,
        "Crossref REST API: DOI metadata and bibliographic search",
        "Service: https://api.crossref.org/works",
        None, "https://api.crossref.org/works", type="archive",
        verified_via="official service (no DOI)",
    ),
}


# =========================================================================== source -> citation mapping
# Keys are source keys from provenance.SOURCES.  EvidenceStore.add attaches these
# references to every evidence record created from that source.
SOURCE_CITATIONS: dict[str, list[str]] = {
    "exoplanet_archive": ["nasa_exoplanet_archive"],
    "exoplanet_archive_tap_docs": ["nasa_exoplanet_archive"],
    "mast": ["mast_archive"],
    "mast_api_docs": ["mast_archive"],
    "tess_mission": ["tess_ricker2015"],
    "tess_spoc": ["tess_spoc_jenkins2016", "kepler_pdc_stumpe2012", "mast_archive"],
    "kepler_mission": ["kepler_borucki2010"],
    "kepler_koi": ["kepler_koi_thompson2018", "nasa_exoplanet_archive"],
    "jwst_ers_1366": ["jwst_ers_bean2018", "jwst_gardner2006"],
    "jwst_mission": ["jwst_gardner2006"],
    "zenodo_6959427": ["zenodo_6959427", "wasp39b_co2_2023"],
    "nature_co2_2022": ["wasp39b_co2_2023"],
    "zenodo_10161743": ["zenodo_10161743", "wasp39b_benchmark_carter2024"],
    "nature_benchmark_2024": ["wasp39b_benchmark_carter2024"],
    "zenodo_7709712": ["zenodo_7709712", "wasp39b_niriss_feinstein2023"],
    "zenodo_7185300": ["zenodo_7185300", "wasp39b_g395h_alderson2023"],
    "rubin": ["lsst_ivezic2019"],
    "rubin_alerts": ["rubin_alert_packets_2026", "lsst_ivezic2019"],
    "rubin_data_access": ["lsst_ivezic2019"],
    "fink_lsst": ["fink_moller2021", "fink_lsst_api"],
    "fink_ssoft": ["fink_moller2021", "fink_lsst_api"],
    "fink_sso": ["fink_moller2021", "rubin_alert_packets_2026", "fink_lsst_api"],
    "lsst_ivezic_2019": ["lsst_ivezic2019"],
    "legacysurvey": ["legacy_dey2019"],
    "legacysurvey_viewer": ["legacy_dey2019", "legacysurvey_dr10"],
    "datalab": ["datalab", "legacy_dey2019"],
    "legacysurvey_dr10_docs": ["legacysurvey_dr10", "legacy_dey2019"],
    "desi": ["desi_abareshi2022"],
    "desi_dr1": ["desi_dr1_2026", "desi_pipeline_guy2023", "desi_redrock_bailey2026", "desi_dr1_portal"],
    "desi_dr1_docs": ["desi_dr1_2026", "desi_dr1_portal"],
    "gaia": ["gaia_dr3_2023"],
    "gaia_archive": ["gaia_dr3_2023", "gaia_astrometry_lindegren2021"],
    "gaia_dr3_nss_paper": ["gaia_nss_halbwachs2023"],
    "gaia_dr3_sso": ["gaia_sso_tanga2023"],
    "gaia_ruwe_docs": ["gaia_astrometry_lindegren2021", "gaia_dr3_2023"],
    "hipparcos": ["hipparcos_esa1997"],
    "hip2_catalog": ["hipparcos_vanleeuwen2007", "vizier_ochsenbein2000"],
    "vizier": ["vizier_ochsenbein2000"],
    "hgca_paper": ["hgca_brandt2021"],
    "mpc": ["mpc"],
    "jpl_sbdb": ["jpl_sbdb", "hg_bowell1989"],
    "jpl_horizons": ["jpl_horizons"],
    "simbad": [],
    "sesame": [],
    "arxiv": ["arxiv_api"],
    "openalex": ["openalex_api"],
    "crossref": ["crossref_api"],
    "astropy": ["astropy2022"],
}

SOFTWARE_CITATIONS: list[str] = ["astropy2022", "numpy_harris2020", "scipy_virtanen2020", "matplotlib_hunter2007"]


def _concl(claim: str, refs: list[str]) -> dict[str, Any]:
    return {"claim": claim, "refs": list(refs)}


# =========================================================================== project -> data + conclusion citations
PROJECT_CITATIONS: dict[str, dict[str, Any]] = {
    "tess_exoplanets": {
        "data": ["tess_ricker2015", "tess_spoc_jenkins2016", "mast_archive", "nasa_exoplanet_archive"],
        "conclusions": [
            _concl("Blind transit detection and period/depth measurement with Box Least Squares (chosen over the Transit Least Squares alternative)",
                   ["bls_kovacs2002", "tls_hippke2019", "tess_ricker2015"]),
            _concl("Light-curve preparation: PDCSAP systematics correction and quality filtering",
                   ["tess_spoc_jenkins2016", "kepler_pdc_stumpe2012", "kepler_pdc_stumpe2014"]),
            _concl("Transit depth converted to Rp/R* and planet radius; box-depth vs limb-darkened model caveat",
                   ["transit_mandelagol2002"]),
            _concl("Recovery validated against the confirmed planet pi Men c (TOI-144.01)",
                   ["pimen_c_huang2018", "nasa_exoplanet_archive"]),
            _concl("Odd-even and secondary-eclipse vetting interpreted as planet-like (no stellar-companion signature)",
                   ["bls_kovacs2002", "transit_mandelagol2002"]),
        ],
    },
    "kepler_exoplanets": {
        "data": ["kepler_borucki2010", "kepler_koi_thompson2018", "kepler_pdc_stumpe2012", "mast_archive", "nasa_exoplanet_archive"],
        "conclusions": [
            _concl("Blind BLS recovery of HAT-P-7 b (= Kepler-2 b) from a Kepler long-cadence quarter",
                   ["bls_kovacs2002", "kepler_borucki2010", "hatp7b_pal2008"]),
            _concl("Long-cadence smearing and box-model depth/radius approximations",
                   ["kepler_borucki2010", "transit_mandelagol2002"]),
            _concl("Cross-match with the Kepler KOI catalog (K00002.01 = Kepler-2 b, confirmed)",
                   ["kepler_koi_thompson2018", "nasa_exoplanet_archive"]),
            _concl("Pre-search data conditioning (PDC) systematics treatment",
                   ["kepler_pdc_stumpe2012", "kepler_pdc_stumpe2014"]),
            _concl("Shallow phase-0.5 dip interpreted as a planetary occultation / systematics, not a stellar secondary",
                   ["hatp7b_pal2008", "transit_mandelagol2002"]),
        ],
    },
    "jwst_followup": {
        "data": ["jwst_gardner2006", "jwst_ers_bean2018", "zenodo_6959427", "wasp39b_co2_2023",
                 "wasp39b_benchmark_carter2024", "zenodo_10161743", "nasa_exoplanet_archive"],
        "conclusions": [
            _concl("4.2-4.4 micron CO2 absorption band detected in the WASP-39 b NIRSpec PRISM transmission spectrum",
                   ["wasp39b_co2_2023", "wasp39b_prism_rustamkulov2023", "zenodo_6959427"]),
            _concl("Full ScCHIMERA model preferred over the no-CO2 model (Delta chi2 / BIC)",
                   ["wasp39b_co2_2023", "zenodo_6959427"]),
            _concl("Consistency across independent reductions and comparison with the four-instrument benchmark",
                   ["wasp39b_benchmark_carter2024", "wasp39b_niriss_feinstein2023", "wasp39b_g395h_alderson2023",
                    "wasp39b_nircam_ahrer2023", "zenodo_10161743"]),
            _concl("Transmission spectroscopy method and (Rp/R*)^2 units; JWST as follow-up/characterisation",
                   ["jwst_ers_bean2018", "jwst_gardner2006", "wasp39b_co2_2023"]),
            _concl("WASP-39 b is a known transiting planet (discovery reference)",
                   ["wasp39b_faedi2011", "nasa_exoplanet_archive"]),
        ],
    },
    "rubin_asteroids": {
        "data": ["fink_moller2021", "fink_lsst_api", "rubin_alert_packets_2026", "lsst_ivezic2019",
                 "jpl_sbdb", "mpc", "jpl_horizons"],
        "conclusions": [
            _concl("Rubin/LSST difference-image alerts and Solar System processing; Fink SSO and SSoFT products",
                   ["rubin_alert_packets_2026", "fink_moller2021", "lsst_ivezic2019"]),
            _concl("H-G phase-curve fitting of Rubin absolute magnitudes",
                   ["hg_bowell1989", "hg1g2_muinonen2010"]),
            _concl("Observed-minus-computed astrometric residuals against JPL Horizons ephemerides",
                   ["jpl_horizons", "mpc", "jpl_sbdb"]),
            _concl("Independent identity verification of Fink designations against JPL SBDB and MPC observations",
                   ["jpl_sbdb", "mpc", "fink_moller2021"]),
        ],
    },
    "legacysurvey_asteroids": {
        "data": ["legacy_dey2019", "legacysurvey_dr10", "datalab", "gaia_dr3_2023", "nasa_exoplanet_archive",
                 "jpl_sbdb", "jpl_horizons"],
        "conclusions": [
            _concl("WASP-39 host identified in Legacy Survey DR10 and cross-matched with Gaia DR3",
                   ["legacy_dey2019", "legacysurvey_dr10", "gaia_dr3_2023", "wasp39b_faedi2011"]),
            _concl("Tractor photometry and blend/dilution analysis around the saturated host",
                   ["legacy_dey2019", "tractor_ascl"]),
            _concl("Asteroid ephemeris triage across DR10 bricks; coadd non-detection explained by exposure epochs",
                   ["jpl_horizons", "jpl_sbdb", "legacy_dey2019", "hg_bowell1989"]),
            _concl("Saturation/masking caveat for bright stars in Tractor magnitudes",
                   ["legacy_dey2019", "legacysurvey_dr10"]),
        ],
    },
    "desi_spectra": {
        "data": ["desi_abareshi2022", "desi_dr1_2026", "desi_pipeline_guy2023", "desi_redrock_bailey2026",
                 "desi_dr1_portal", "nasa_exoplanet_archive", "gaia_dr3_2023"],
        "conclusions": [
            _concl("Independent line-based verification of Redrock redshifts and spectral classifications (QSO, galaxy, star)",
                   ["desi_redrock_bailey2026", "desi_pipeline_guy2023", "desi_dr1_2026"]),
            _concl("Emission and absorption line identification in DESI DR1 spectra",
                   ["desi_dr1_2026", "desi_pipeline_guy2023"]),
            _concl("Gaia DR3 cross-match of DESI targets",
                   ["gaia_dr3_2023", "desi_dr1_2026"]),
            _concl("Negative result: no known exoplanet host within 2 arcsec of a DESI fibre in the searched tiles",
                   ["nasa_exoplanet_archive", "desi_dr1_2026"]),
        ],
    },
    "gaia_astrometry": {
        "data": ["gaia_dr3_2023", "gaia_astrometry_lindegren2021", "gaia_nss_halbwachs2023", "gaia_sso_tanga2023",
                 "nasa_exoplanet_archive", "jpl_horizons"],
        "conclusions": [
            _concl("RUWE and astrometric excess-noise screening of known exoplanet hosts",
                   ["gaia_astrometry_lindegren2021", "gaia_dr3_2023"]),
            _concl("Gaia DR3 non-single-star (NSS) orbital solutions as companion indicators",
                   ["gaia_nss_halbwachs2023", "gaia_dr3_2023"]),
            _concl("Gaia Solar System astrometry of (433) Eros compared with Horizons (O-C residuals)",
                   ["gaia_sso_tanga2023", "jpl_horizons", "gaia_dr3_2023"]),
            _concl("Interpretation of host flags alongside their known planets",
                   ["nasa_exoplanet_archive", "gaia_dr3_2023", "gaia_nss_halbwachs2023"]),
        ],
    },
    "hipparcos_astrometry": {
        "data": ["hipparcos_vanleeuwen2007", "hipparcos_esa1997", "vizier_ochsenbein2000", "gaia_dr3_2023",
                 "gaia_astrometry_lindegren2021", "nasa_exoplanet_archive"],
        "conclusions": [
            _concl("Proper-motion anomaly method (Hipparcos-Gaia long baseline vs instantaneous proper motions)",
                   ["hgca_brandt2021", "pma_kervella2019"]),
            _concl("Hipparcos-2 / Gaia DR3 epoch propagation and cross-match via hipparcos2_best_neighbour",
                   ["hipparcos_vanleeuwen2007", "gaia_dr3_2023", "gaia_astrometry_lindegren2021"]),
            _concl("Acceleration candidates interpreted alongside known companions (screening, not planet detection)",
                   ["hgca_brandt2021", "nasa_exoplanet_archive"]),
            _concl("Catalogue access through VizieR (Hipparcos-2, I/311/hip2)",
                   ["vizier_ochsenbein2000", "hipparcos_vanleeuwen2007"]),
        ],
    },
    "crossmatch_hub": {
        "data": ["nasa_exoplanet_archive", "gaia_dr3_2023", "hipparcos_vanleeuwen2007", "legacy_dey2019",
                 "datalab", "fink_moller2021", "mast_archive", "jpl_sbdb", "mpc", "jpl_horizons", "desi_dr1_2026"],
        "conclusions": [
            _concl("Positional cross-matching and object dossier assembly across archives",
                   ["nasa_exoplanet_archive", "gaia_dr3_2023", "legacy_dey2019", "hipparcos_vanleeuwen2007"]),
            _concl("Solar System dossier: SBDB physical/orbital data, Horizons ephemeris, MPC observation archive",
                   ["jpl_sbdb", "jpl_horizons", "mpc"]),
            _concl("Rubin/LSST alert and MAST observation context at a sky position",
                   ["fink_moller2021", "rubin_alert_packets_2026", "mast_archive"]),
            _concl("Master candidate ledger aggregates the verdicts and evidence of the other AstroScout projects",
                   ["nasa_exoplanet_archive", "gaia_dr3_2023", "desi_dr1_2026"]),
        ],
    },
    "host_catalog": {
        "data": ["nasa_exoplanet_archive", "gaia_dr3_2023", "gaia_astrometry_lindegren2021", "hipparcos_vanleeuwen2007",
                 "legacy_dey2019", "legacysurvey_dr10", "datalab", "mast_archive", "fink_moller2021", "fink_lsst_api"],
        "conclusions": [
            _concl("Cross-facility host dossier: stellar properties, RUWE/excess noise, NSS solutions, Hipparcos entry, archival imaging, observation coverage",
                   ["nasa_exoplanet_archive", "gaia_dr3_2023", "gaia_astrometry_lindegren2021", "hipparcos_vanleeuwen2007", "legacy_dey2019", "mast_archive"]),
            _concl("Archival blend/dilution estimate from Legacy Survey DR10 neighbours (where covered) and its effect on transit depth",
                   ["legacy_dey2019", "legacysurvey_dr10", "transit_mandelagol2002"]),
            _concl("Negative-evidence records (no Gaia NSS solution, no Hipparcos entry, no Legacy Survey counterpart, no Rubin alert) with search footprints and completeness caveats",
                   ["gaia_dr3_2023", "gaia_nss_halbwachs2023", "hipparcos_vanleeuwen2007", "fink_moller2021"]),
            _concl("Host-star radius and effective temperature context for planet-radius interpretation",
                   ["nasa_exoplanet_archive", "gaia_dr3_2023", "transit_mandelagol2002"]),
        ],
    },
    "injection_recovery": {
        "data": ["tess_ricker2015", "tess_spoc_jenkins2016", "mast_archive", "nasa_exoplanet_archive"],
        "conclusions": [
            _concl("Injection-recovery calibration of the BLS transit search: completeness as a function of transit depth and period for the actual TESS light curve",
                   ["bls_kovacs2002", "tess_ricker2015", "tls_hippke2019"]),
            _concl("Calibrated sensitivity / minimum detectable planet radius at the period of pi Men c, and where the recovered signal sits on the completeness curve",
                   ["pimen_c_huang2018", "transit_mandelagol2002", "bls_kovacs2002"]),
            _concl("Transit depth to Rp/R* conversion and its box-model / limb-darkening caveats",
                   ["transit_mandelagol2002"]),
        ],
    },
    "time_audit": {
        "data": ["fink_moller2021", "fink_lsst_api", "rubin_alert_packets_2026", "jpl_horizons", "tess_ricker2015",
                 "kepler_borucki2010", "gaia_dr3_2023", "hipparcos_vanleeuwen2007", "astropy2022"],
        "conclusions": [
            _concl("Time-scale conversions (UTC, TAI, TT, TDB, TCB; BTJD, BKJD, MJD; J2016.0, J1991.25) and their offsets at the reference epoch",
                   ["astropy2022", "gaia_astrometry_lindegren2021", "hipparcos_vanleeuwen2007"]),
            _concl("Impact of the 37 s TAI-UTC offset in Rubin/Fink alert epochs on asteroid (O-C) residuals against JPL Horizons",
                   ["fink_moller2021", "rubin_alert_packets_2026", "jpl_horizons"]),
            _concl("Epoch audit of TESS/Kepler transit times against Exoplanet Archive BJD ephemerides and of the Hipparcos-Gaia baseline",
                   ["tess_ricker2015", "kepler_borucki2010", "hipparcos_vanleeuwen2007", "gaia_dr3_2023"]),
        ],
    },
    "alert_dossier": {
        "data": ["fink_moller2021", "fink_lsst_api", "rubin_alert_packets_2026", "gaia_dr3_2023", "legacy_dey2019",
                 "legacysurvey_dr10", "datalab", "mast_archive", "nasa_exoplanet_archive", "jpl_sbdb", "mpc"],
        "conclusions": [
            _concl("Alert-to-dossier cross-matching: Rubin/Fink alert position vs Gaia DR3, Legacy Survey DR10, known exoplanet hosts, MAST coverage and Solar System catalogues",
                   ["fink_moller2021", "rubin_alert_packets_2026", "gaia_dr3_2023", "legacy_dey2019", "mast_archive"]),
            _concl("Alert time normalisation (Rubin MJD TAI to UTC/TDB) for comparison with other archives",
                   ["fink_moller2021", "astropy2022", "jpl_horizons"]),
            _concl("Service outputs are positional cross-matches with separations and caveats, not classifications or discoveries",
                   ["gaia_dr3_2023", "legacy_dey2019", "nasa_exoplanet_archive"]),
        ],
    },
    "literature_prior": {
        "data": ["arxiv_api", "openalex_api", "crossref_api", "nasa_exoplanet_archive", "jpl_sbdb", "mpc"],
        "conclusions": [
            _concl("Literature-prior check: retrieval of prior work from arXiv, OpenAlex and Crossref with sentence-level grounding to retrieved titles/abstract snippets",
                   ["arxiv_api", "openalex_api", "crossref_api"]),
            _concl("Catalogue prior check (NASA Exoplanet Archive, JPL SBDB, MPC) alongside the literature search",
                   ["nasa_exoplanet_archive", "jpl_sbdb", "mpc"]),
            _concl("Explicit 'not found' handling when a retrieval returns zero results (recorded as negative evidence)",
                   ["arxiv_api", "openalex_api"]),
        ],
    },
}


# =========================================================================== helpers
def get_ref(key: str) -> Reference:
    if key not in REFERENCES:
        raise KeyError(f"Unknown citation key {key!r}. Known keys: {', '.join(sorted(REFERENCES))}")
    return REFERENCES[key]


def citations_for_source(source_key: str) -> list[str]:
    return list(SOURCE_CITATIONS.get(source_key, []))


def refs_markdown(keys: list[str], *, link: bool = True) -> str:
    """Inline list of short citations with links, e.g. '[Kovacs et al. 2002](https://doi.org/...)'."""
    parts = []
    for k in keys:
        r = get_ref(k)
        if link and r.link():
            parts.append(f"[{r.short}]({r.link()})")
        else:
            parts.append(r.short)
    return "; ".join(parts)


def citation_list(keys: list[str]) -> list[dict[str, Any]]:
    """Resolved reference records for *keys* (deduplicated, order preserved)."""
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for k in keys:
        if k in seen:
            continue
        seen.add(k)
        out.append(get_ref(k).as_dict())
    return out


def project_citations(project: str) -> dict[str, Any]:
    """Resolved citations for a project: data, conclusions, software."""
    spec = PROJECT_CITATIONS.get(project, {})
    data_keys = list(spec.get("data", []))
    conclusions = [{"claim": c["claim"], "refs": citation_list(c["refs"])} for c in spec.get("conclusions", [])]
    used_keys: list[str] = []
    for k in data_keys:
        if k not in used_keys:
            used_keys.append(k)
    for c in spec.get("conclusions", []):
        for k in c["refs"]:
            if k not in used_keys:
                used_keys.append(k)
    for k in SOFTWARE_CITATIONS:
        if k not in used_keys:
            used_keys.append(k)
    return {
        "project": project,
        "data": citation_list(data_keys),
        "conclusions": conclusions,
        "software": citation_list(SOFTWARE_CITATIONS),
        "all_keys": used_keys,
    }


def project_citations_markdown(project: str) -> str:
    """Markdown section for reports: data citations, conclusion citations, software."""
    pc = project_citations(project)
    lines: list[str] = []
    lines.append("This section ties the data used and the conclusions drawn in this report to the literature and data archives. "
                 "Every evidence item in the register above also carries its own citations; DOIs were resolved against "
                 f"OpenAlex/DataCite on {VERIFIED_ON} (entries without a DOI cite the official archive or record).")
    lines.append("")
    lines.append("### Data used")
    lines.append("")
    if pc["data"]:
        lines.append("| Reference | What it provides | DOI / URL |")
        lines.append("| --- | --- | --- |")
        for r in pc["data"]:
            lines.append(f"| {r['authors']} ({r['year']}). *{r['title']}*. {r['venue']} | {r['type']} | [{r['doi'] or 'link'}]({r['link']}) |")
    else:
        lines.append("_No data citations registered._")
    lines.append("")
    lines.append("### Citations for conclusions and methods")
    lines.append("")
    if pc["conclusions"]:
        lines.append("| Conclusion / method in this report | Supporting citation(s) |")
        lines.append("| --- | --- |")
        for c in pc["conclusions"]:
            cites = "; ".join(
                f"{r['short']} ([{r['doi'] or 'link'}]({r['link']}))" if r.get("link") else r["short"]
                for r in c["refs"]
            )
            lines.append(f"| {c['claim']} | {cites} |")
    else:
        lines.append("_No conclusion citations registered._")
    lines.append("")
    lines.append("### Software")
    lines.append("")
    for r in pc["software"]:
        lines.append(f"- {r['authors']} ({r['year']}). *{r['title']}*. {r['venue']}. [{r['doi'] or 'link'}]({r['link']})")
    lines.append("")
    lines.append("Full bibliography for the whole workspace: `docs/BIBLIOGRAPHY.md`, `docs/references.bib`, `docs/references.json`.")
    return "\n".join(lines)


def bibliography_markdown() -> str:
    groups = [
        ("Missions, surveys and discovery papers", "paper"),
        ("Methods, catalogues and software", None),
        ("Data releases and archives", "data"),
        ("Preprints", "preprint"),
    ]
    used: set[str] = set()
    lines = ["# AstroScout bibliography", "",
             "Generated from `astroscout_core/citations.py`. Every DOI below was resolved against OpenAlex (Crossref-indexed "
             f"works) or DataCite on {VERIFIED_ON}. Entries without a DOI cite the official archive page, ADS bibcode, arXiv or "
             "ASCL record. Machine-readable versions: `docs/references.bib` (BibTeX) and `docs/references.json`.", ""]
    software = {"astropy2022", "numpy_harris2020", "scipy_virtanen2020", "matplotlib_hunter2007", "tractor_ascl"}
    method_keys = {"bls_kovacs2002", "tls_hippke2019", "transit_mandelagol2002", "hg_bowell1989", "hg1g2_muinonen2010",
                   "vizier_ochsenbein2000", "hgca_brandt2021", "pma_kervella2019", "gaia_astrometry_lindegren2021"}
    for title, _ in groups:
        lines.append(f"## {title}")
        lines.append("")
        for k, r in REFERENCES.items():
            if k in used:
                continue
            if title.startswith("Missions") and r.type == "paper" and k not in method_keys:
                pass
            elif title.startswith("Methods") and (k in method_keys or k in software):
                pass
            elif title.startswith("Data releases") and r.type in ("data", "archive") and k not in method_keys:
                pass
            elif title.startswith("Preprints") and r.type == "preprint":
                pass
            else:
                continue
            used.add(k)
            lines.append(f"- **{r.short}** — {r.markdown()} *[{r.type}; {r.verified_via or 'registry'}]*")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def bibtex_all() -> str:
    return "\n\n".join(r.bibtex() for r in REFERENCES.values()) + "\n"


def references_json() -> list[dict[str, Any]]:
    return [r.as_dict() for r in REFERENCES.values()]


def all_citation_keys_used() -> set[str]:
    keys: set[str] = set()
    for v in SOURCE_CITATIONS.values():
        keys.update(v)
    for spec in PROJECT_CITATIONS.values():
        keys.update(spec.get("data", []))
        for c in spec.get("conclusions", []):
            keys.update(c["refs"])
    keys.update(SOFTWARE_CITATIONS)
    return keys
