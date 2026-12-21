"""Fetch Open Access experimental papers on Plasma-Activated Water (PAW) microbial inactivation."""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from pypdf import PdfReader

ROOT = Path(r"d:\PPTK")
PDF_DIR = ROOT / "00_sources" / "pdfs"
RAW_META_PATH = ROOT / "00_sources" / "raw_metadata.json"

BLOOD_EXCLUSION_TERMS = [
    "blood plasma",
    "human plasma",
    "plasma concentration",
    "serum",
    "platelet",
    "erythrocyte",
    "coagulation",
    "hematology",
    "pharmacokinetic",
    "venous",
    "leukocyte",
    "plasma levels",
    "convalescent plasma",
    "fresh frozen plasma",
    "plasma protein",
    "plasma transfusion",
    "plasma-derived",
    "seminal plasma",
]

REVIEW_TITLE_TERMS = [
    "review",
    "overview",
    "recent advances",
    "progress in",
    "state of the art",
    "perspective",
    "mini-review",
    "minireview",
    "editorial",
    "commentary",
    "erratum",
    "corrigendum",
    "retraction",
    "meta-analysis",
    "systematic review",
]

MICROBIAL_TERMS = [
    "inactivation",
    "bacterial",
    "bactericidal",
    "antimicrobial",
    "antibacterial",
    "escherichia",
    "staphylococcus",
    "listeria",
    "salmonella",
    "pseudomonas",
    "biofilm",
    "disinfection",
    "microbial",
    "decontamination",
    "sterilization",
    "pathogen",
    "spore",
    "fungal",
    "yeast",
]

HOST_PRIORITY = [
    "journals.plos.org",
    "mdpi.com",
    "frontiersin.org",
    "nature.com",
    "link.springer.com",
    "biomedcentral.com",
    "springeropen.com",
    "pmc.ncbi.nlm.nih.gov",
    "europepmc.org",
    "arxiv.org",
    "iopscience.iop.org",
]

SSL_CTX = ssl.create_default_context()
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) PPTK-AcademicResearch/1.0",
    "Accept": "application/pdf,application/json,*/*",
}


def reconstruct_abstract(inv_idx: dict[str, list[int]] | None) -> str:
    """Reconstruct plain text abstract from OpenAlex inverted index."""
    if not inv_idx:
        return ""
    max_pos = max((pos for positions in inv_idx.values() for pos in positions), default=-1)
    if max_pos < 0:
        return ""
    words = [""] * (max_pos + 1)
    for word, positions in inv_idx.items():
        for pos in positions:
            if 0 <= pos < len(words):
                words[pos] = word
    return " ".join(w for w in words if w)


def host_rank(url: str) -> tuple[int, str]:
    """Sort PDF URLs by reliability of direct OA PDF download."""
    lower = url.lower()
    for idx, host in enumerate(HOST_PRIORITY):
        if host in lower:
            return (idx, lower)
    return (len(HOST_PRIORITY) + 1, lower)


def fetch_json(url: str, timeout: int = 20) -> dict[str, Any]:
    """Fetch JSON via urllib using system SSL context."""
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, context=SSL_CTX, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def query_openalex_candidates(supplement: bool = False) -> list[dict[str, Any]]:
    """Query OpenAlex for OA primary research articles on PAW microbial inactivation."""
    queries = [
        'title.search:"plasma-activated water",open_access.is_oa:true,type:article,publication_year:2016-2026',
        'title.search:"plasma activated water",open_access.is_oa:true,type:article,publication_year:2016-2026',
    ]
    if supplement:
        queries.extend(
            [
                'title.search:"plasma-activated"|"plasma activated",abstract.search:inactivation|disinfection|CFU,open_access.is_oa:true,type:article,publication_year:2016-2026',
                'title.search:"cold atmospheric plasma" AND inactivation,abstract.search:CFU,open_access.is_oa:true,type:article,publication_year:2016-2026',
            ]
        )

    seen_ids: set[str] = set()
    works: list[dict[str, Any]] = []
    for flt in queries:
        for page in range(1, 5):
            encoded_flt = urllib.parse.quote(flt, safe=":,|\"")
            url = (
                f"https://api.openalex.org/works?filter={encoded_flt}"
                f"&sort=cited_by_count:desc&per-page=50&page={page}"
            )
            try:
                data = fetch_json(url, timeout=20)
            except Exception as exc:
                print(f"[WARN] OpenAlex query error ({flt} p.{page}): {exc}")
                break
            results = data.get("results") or []
            if not results:
                break
            for w in results:
                wid = w.get("id") or ""
                if wid and wid not in seen_ids:
                    seen_ids.add(wid)
                    works.append(w)
            time.sleep(0.2)
    return works


def sanitize_filename_token(text: str) -> str:
    """Return safe ASCII alphanumeric token for filenames."""
    clean = re.sub(r"[^A-Za-z0-9]+", "", text or "Unknown")
    return (clean[:18] or "Unknown")


def first_author_surname(work: dict[str, Any]) -> str:
    """Extract first author surname."""
    auths = work.get("authorships") or []
    if not auths:
        return "Unknown"
    name = ((auths[0].get("author") or {}).get("display_name") or "Unknown").strip()
    parts = [p for p in re.split(r"\s+", name) if p]
    return sanitize_filename_token(parts[-1] if parts else "Unknown")


def is_candidate_relevant(work: dict[str, Any]) -> tuple[bool, str, str]:
    """Screen metadata before downloading PDF."""
    title = (work.get("title") or "").strip()
    abstract = reconstruct_abstract(work.get("abstract_inverted_index"))
    combined = f"{title} {abstract}".lower()
    title_l = title.lower()

    if not title:
        return False, "empty_title", abstract
    if any(term in title_l for term in REVIEW_TITLE_TERMS):
        return False, "review_title", abstract
    if any(term in combined for term in BLOOD_EXCLUSION_TERMS):
        return False, "blood_plasma_term", abstract
    if not any(term in combined for term in MICROBIAL_TERMS):
        return False, "non_microbial_topic", abstract
    if "plasma" not in combined:
        return False, "no_plasma_term", abstract
    return True, "ok", abstract


def collect_pdf_urls(work: dict[str, Any]) -> list[str]:
    """Gather deduplicated candidate PDF URLs ordered by host reliability."""
    urls: list[str] = []
    best = work.get("best_oa_location") or {}
    if best.get("pdf_url"):
        urls.append(best["pdf_url"])
    for loc in work.get("locations") or []:
        pu = loc.get("pdf_url")
        if pu and pu not in urls:
            urls.append(pu)
    pmcid_raw = (work.get("ids") or {}).get("pmcid") or ""
    m = re.search(r"(PMC\d+)", pmcid_raw, re.I)
    if m:
        pmcid = m.group(1).upper()
        for extra in (
            f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/pdf/",
            f"https://europepmc.org/articles/{pmcid}?pdf=render",
        ):
            if extra not in urls:
                urls.append(extra)
    urls.sort(key=host_rank)
    return urls


def download_and_validate_pdf(url: str, timeout: int = 25) -> tuple[bytes | None, str, dict[str, Any]]:
    """Download URL and validate it as a physical-plasma quantitative research PDF."""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, context=SSL_CTX, timeout=timeout) as resp:
            data = resp.read(25 * 1024 * 1024)
    except Exception as exc:
        return None, f"http_err:{type(exc).__name__}", {}

    if len(data) < 50_000 or not data.startswith(b"%PDF"):
        return None, "not_pdf_or_too_small", {}

    try:
        reader = PdfReader(io.BytesIO(data), strict=False)
        n_pages = len(reader.pages)
        if n_pages < 4:
            return None, f"too_few_pages:{n_pages}", {}
        text_chunks = []
        for page in reader.pages[:15]:
            text_chunks.append(page.extract_text() or "")
        full_text = "\n".join(text_chunks)
    except Exception as exc:
        return None, f"pypdf_err:{type(exc).__name__}", {}

    if len(full_text) < 3000:
        return None, "low_text_extract", {}

    low = full_text.lower()
    if any(term in low for term in ("blood plasma", "convalescent plasma", "fresh frozen plasma", "plasma transfusion", "seminal plasma")):
        return None, "fulltext_blood_plasma", {}

    has_microbial = bool(re.search(r"\b(cfu|log10|log\s*reduction|inactivat|survival|bactericidal)\b", low))
    phys_hits = sum(
        1
        for pat in (
            r"\bph\b",
            r"\borp\b|oxidation[- ]reduction",
            r"h2o2|hydrogen peroxide",
            r"no2|nitrite",
            r"no3|nitrate",
            r"conductivity",
            r"\btable\s*[1-9]\b",
        )
        if re.search(pat, low)
    )
    if not has_microbial or phys_hits < 2:
        return None, f"weak_quant_signal(micro={has_microbial},phys={phys_hits})", {}

    return data, "ok", {"pages": n_pages, "text_chars": len(full_text), "phys_hits": phys_hits}


def load_existing_dois() -> tuple[set[str], int]:
    """Read already downloaded DOIs/IDs from raw_metadata.json and pdfs dir."""
    existing_pdfs = sorted(PDF_DIR.glob("P*.pdf"))
    max_idx = 0
    for p in existing_pdfs:
        m = re.match(r"P(\d+)_", p.name)
        if m:
            max_idx = max(max_idx, int(m.group(1)))
    dois: set[str] = set()
    if RAW_META_PATH.exists():
        try:
            meta = json.loads(RAW_META_PATH.read_text(encoding="utf-8"))
            for item in meta:
                if item.get("doi"):
                    dois.add(item["doi"].lower())
        except Exception:
            pass
    return dois, max_idx


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=int, default=26, help="Target total valid PDFs")
    parser.add_argument("--supplement", action="store_true", help="Run supplementary expanded queries")
    args = parser.parse_args()

    PDF_DIR.mkdir(parents=True, exist_ok=True)
    existing_dois, max_idx = load_existing_dois()
    saved_records: list[dict[str, Any]] = []
    if RAW_META_PATH.exists():
        try:
            saved_records = json.loads(RAW_META_PATH.read_text(encoding="utf-8"))
        except Exception:
            saved_records = []

    current_count = len(list(PDF_DIR.glob("P*.pdf")))
    print(f"Existing PDFs: {current_count}, Target: {args.target}")
    if current_count >= args.target:
        print("Target already reached.")
        return

    works = query_openalex_candidates(supplement=args.supplement)
    print(f"OpenAlex unique candidates fetched: {len(works)}")

    seen_titles = {re.sub(r"\W+", "", (r.get("title") or "").lower()) for r in saved_records}
    next_idx = max_idx + 1
    attempted = 0

    for w in works:
        if current_count >= args.target:
            break
        doi = (w.get("doi") or "").lower()
        norm_title = re.sub(r"\W+", "", (w.get("title") or "").lower())
        if (doi and doi in existing_dois) or (norm_title and norm_title in seen_titles):
            continue

        ok, reason, abstract = is_candidate_relevant(w)
        if not ok:
            continue

        pdf_urls = collect_pdf_urls(w)
        if not pdf_urls:
            continue

        attempted += 1
        title_short = (w.get("title") or "")[:70]
        print(f"[{attempted}] Trying ({w.get('publication_year')}, cites={w.get('cited_by_count')}): {title_short}")

        downloaded_bytes = None
        used_url = ""
        val_info: dict[str, Any] = {}
        last_err = ""
        for pu in pdf_urls[:4]:
            data, status, info = download_and_validate_pdf(pu)
            if data is not None:
                downloaded_bytes = data
                used_url = pu
                val_info = info
                break
            last_err = f"{pu[:50]}->{status}"

        if downloaded_bytes is None:
            print(f"    Skipped: {last_err}")
            continue

        author = first_author_surname(w)
        year = w.get("publication_year") or "0000"
        pid = f"P{next_idx:02d}"
        fname = f"{pid}_{author}_{year}.pdf"
        out_path = PDF_DIR / fname
        out_path.write_bytes(downloaded_bytes)

        journal = (((w.get("primary_location") or {}).get("source") or {}).get("display_name") or "").strip()
        record = {
            "paper_id": pid,
            "filename": fname,
            "openalex_id": w.get("id"),
            "doi": w.get("doi") or "",
            "title": (w.get("title") or "").strip(),
            "first_author": author,
            "year": year,
            "journal": journal,
            "cited_by_count": w.get("cited_by_count") or 0,
            "pdf_url": used_url,
            "pages": val_info.get("pages", 0),
            "phys_hits": val_info.get("phys_hits", 0),
            "abstract": abstract,
        }
        saved_records.append(record)
        if doi:
            existing_dois.add(doi)
        if norm_title:
            seen_titles.add(norm_title)
        next_idx += 1
        current_count += 1
        print(f"    SAVED {fname} ({val_info.get('pages')}p, {len(downloaded_bytes)//1024} KB)")
        RAW_META_PATH.write_text(json.dumps(saved_records, indent=2, ensure_ascii=False), encoding="utf-8")
        time.sleep(0.2)

    RAW_META_PATH.write_text(json.dumps(saved_records, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Done. Total valid PDFs in {PDF_DIR}: {current_count}")


if __name__ == "__main__":
    main()
