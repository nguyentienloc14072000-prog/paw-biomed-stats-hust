"""Targeted OpenAlex expansion to download Open Access solid-food off-site PAW papers (P27+)."""

from __future__ import annotations

import json
import re
import time
import urllib.parse
from pathlib import Path
from typing import Any

from fetch_plasma_papers import (
    PDF_DIR,
    RAW_META_PATH,
    collect_pdf_urls,
    download_and_validate_pdf,
    fetch_json,
    first_author_surname,
    is_candidate_relevant,
    reconstruct_abstract,
)

SOLID_FOOD_TERMS = [
    "strawberry", "strawberries", "lettuce", "apple", "apples", "tomato", "tomatoes",
    "blueberry", "blueberries", "grape", "grapes", "cucumber", "mushroom", "mushrooms",
    "spinach", "pork", "beef", "chicken", "shrimp", "salmon", "fillet", "meat",
    "fresh-cut", "produce", "fruit", "vegetable", "cherry", "peach", "broccoli",
    "cabbage", "radish", "sprout", "sprouts", "fish", "seafood", "pear", "mango",
    "berry", "berries", "celery", "pepper", "rice", "seed", "eggplant", "carrot",
]

HYBRID_ONLY_TITLE_TERMS = [
    "nanoparticle", "silver", "agnp", "alginate", "chitosan", "coating",
    "essential oil", "nanoemulsion", "hydrogel", "ultrasound combined",
    "synergistic", "pulsed electric",
]


def query_solid_food_openalex() -> list[dict[str, Any]]:
    """Query OpenAlex for OA articles on PAW solid-food surface decontamination."""
    queries = [
        'title.search:"plasma-activated water",abstract.search:CFU,open_access.is_oa:true,type:article,publication_year:2016-2026',
        'title.search:"plasma activated water",abstract.search:CFU,open_access.is_oa:true,type:article,publication_year:2016-2026',
        'title.search:"plasma-activated water",abstract.search:strawberry|lettuce|tomato|apple|beef|pork|chicken|shrimp|fresh-cut|spinach|mushroom|cucumber|blueberry,open_access.is_oa:true,type:article,publication_year:2016-2026',
        'title.search:"plasma activated water",abstract.search:strawberry|lettuce|tomato|apple|beef|pork|chicken|shrimp|fresh-cut|spinach|mushroom|cucumber|blueberry,open_access.is_oa:true,type:article,publication_year:2016-2026',
    ]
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


def score_solid_food_candidate(work: dict[str, Any], abstract: str) -> tuple[bool, int, list[str]]:
    """Require solid-food matrix terms and score quantitative PAW suitability."""
    title = (work.get("title") or "").lower()
    comb = f"{title} {abstract}".lower()
    matched_foods = [t for t in SOLID_FOOD_TERMS if re.search(rf"\b{re.escape(t)}\b", comb)]
    if not matched_foods:
        return False, 0, []
    # Prefer pure PAW over hybrid/coating-only papers (allow some dual-arm papers, penalize hybrid-only titles)
    score = len(matched_foods) * 2
    if re.search(r"cfu\s*/\s*g|cfu\s*g|cfu\s*/\s*cm|log\s*cfu/g|log10\s*cfu/g", comb):
        score += 6
    if "log" in comb and ("reduction" in comb or "decrease" in comb or "inactivat" in comb or "reduced" in comb):
        score += 4
    if re.search(r"\bph\b", comb):
        score += 3
    if any(t in title for t in matched_foods):
        score += 4
    if any(h in title for h in HYBRID_ONLY_TITLE_TERMS):
        score -= 5
    return score >= 4, score, matched_foods


def main() -> None:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    saved_records: list[dict[str, Any]] = json.loads(RAW_META_PATH.read_text(encoding="utf-8"))
    existing_dois = {(r.get("doi") or "").lower() for r in saved_records if r.get("doi")}
    existing_titles = {re.sub(r"\W+", "", (r.get("title") or "").lower()) for r in saved_records}
    max_idx = max((int(r["paper_id"][1:]) for r in saved_records if r.get("paper_id", "").startswith("P")), default=26)

    works = query_solid_food_openalex()
    print(f"OpenAlex solid-food candidates fetched: {len(works)}")

    ranked: list[tuple[int, dict[str, Any], str, list[str]]] = []
    for w in works:
        doi = (w.get("doi") or "").lower()
        nt = re.sub(r"\W+", "", (w.get("title") or "").lower())
        if (doi and doi in existing_dois) or (nt and nt in existing_titles):
            continue
        ok_rel, _, abstract = is_candidate_relevant(w)
        if not ok_rel:
            continue
        ok_sf, sc, foods = score_solid_food_candidate(w, abstract)
        if ok_sf:
            ranked.append((sc, w, abstract, foods))

    ranked.sort(key=lambda x: (x[0], x[1].get("cited_by_count") or 0), reverse=True)
    print(f"Qualified unseen solid-food candidates after pre-screen: {len(ranked)}")

    next_idx = max_idx + 1
    added = 0
    max_to_add = 14

    for sc, w, abstract, foods in ranked:
        if added >= max_to_add:
            break
        pdf_urls = collect_pdf_urls(w)
        if not pdf_urls:
            continue

        title_short = (w.get("title") or "")[:75]
        print(f"[score={sc}, foods={foods[:3]}] Trying ({w.get('publication_year')}): {title_short}")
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
            "expansion_foods": foods,
        }
        saved_records.append(record)
        if w.get("doi"):
            existing_dois.add(w["doi"].lower())
        existing_titles.add(re.sub(r"\W+", "", (w.get("title") or "").lower()))
        RAW_META_PATH.write_text(json.dumps(saved_records, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"    SAVED {fname} ({val_info.get('pages')}p, {len(downloaded_bytes)//1024} KB)")
        next_idx += 1
        added += 1
        time.sleep(0.2)

    print(f"Expansion complete: added {added} new solid-food PAW PDFs (now {len(saved_records)} total in raw_metadata.json).")


if __name__ == "__main__":
    main()
