"""Extract structured quantitative evidence and tables from downloaded PAW PDFs."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

import pdfplumber
from pypdf import PdfReader

ROOT = Path(r"d:\PPTK")
PDF_DIR = ROOT / "00_sources" / "pdfs"
TABLE_DIR = ROOT / "00_sources" / "extracted_tables"
RAW_META_PATH = ROOT / "00_sources" / "raw_metadata.json"
CATALOG_PATH = ROOT / "00_sources" / "papers_catalog.csv"

BLOOD_TERMS = (
    "blood plasma",
    "human plasma",
    "convalescent plasma",
    "fresh frozen plasma",
    "plasma transfusion",
    "seminal plasma",
)

MICROBE_PATTERNS = [
    ("E. coli", r"\be\.?\s*coli\b|escherichia\s+coli"),
    ("S. aureus", r"\bs\.?\s*aureus\b|staphylococcus\s+aureus"),
    ("L. monocytogenes", r"\bl\.?\s*monocytogenes\b|listeria"),
    ("Salmonella", r"\bsalmonella\b"),
    ("P. aeruginosa", r"\bp\.?\s*aeruginosa\b|pseudomonas\s+aeruginosa"),
    ("B. subtilis/cereus", r"\bbacillus\b|\bb\.?\s*(subtilis|cereus)\b"),
    ("Biofilm", r"\bbiofilm"),
    ("Virus/Phage", r"\b(phage|bacteriophage|ms2|virus|sars-cov-2)\b"),
    ("Fungi/Yeast", r"\b(candida|aspergillus|fusarium|saccharomyces|yeast|fungal|mold|spore)\b"),
]

PLASMA_SOURCE_PATTERNS = [
    ("APPJ/Jet", r"\b(plasma\s*jet|appj|cap\s*jet|argon\s*jet|helium\s*jet)\b"),
    ("DBD", r"\b(dbd|dielectric\s*barrier\s*discharge)\b"),
    ("Gliding Arc", r"\b(gliding\s*arc|gad|glidarc)\b"),
    ("Corona/Spark", r"\b(corona\s*discharge|spark\s*discharge|pin-to-plate|needle-to-plate|plasma\s*torch)\b"),
    ("Microdischarge/Surface", r"\b(surface\s*micro-?discharge|smd|microplasma|hollow\s*electrode)\b"),
]

QUANT_LINE_PAT = re.compile(
    r"(?:\blog\s*10|\blog\s*reduction|\bcfu|\bpH\b|\borp\b|\bmv\b|h2o2|hydrogen\s*peroxide|nitrite|no2|nitrate|no3|conductivity|μs/cm|us/cm|ms/cm|mg/l|μm\b|mm\b|ppm\b)",
    re.I,
)
TABLE_HEADING_PAT = re.compile(r"^\s*Table\s+(\d+)\b[\.\:\s]", re.I)
REF_HEADING_PAT = re.compile(r"^\s*(?:References|Bibliography|Literature\s+Cited)\s*$", re.I)


def clean_cell(val: Any) -> str:
    """Normalize PDF table cell text."""
    if val is None:
        return ""
    s = re.sub(r"\s+", " ", str(val)).strip()
    return s.replace("|", "/")


def format_md_table(rows: list[list[Any]], max_rows: int = 30) -> str:
    """Format extracted table rows as clean Markdown."""
    cleaned = [[clean_cell(c) for c in r] for r in rows if any(clean_cell(c) for c in r)]
    if len(cleaned) < 2:
        return ""
    max_cols = max(len(r) for r in cleaned)
    if max_cols < 2 or max_cols > 15:
        return ""
    norm = [r + [""] * (max_cols - len(r)) for r in cleaned[:max_rows]]
    lines = [
        "| " + " | ".join(norm[0]) + " |",
        "| " + " | ".join(["---"] * max_cols) + " |",
    ]
    for r in norm[1:]:
        lines.append("| " + " | ".join(r) + " |")
    if len(cleaned) > max_rows:
        lines.append(f"*(truncated: {len(cleaned) - max_rows} more rows)*")
    return "\n".join(lines)


def extract_layout_table_blocks(page: Any, page_num: int) -> list[tuple[str, int, str]]:
    """Extract layout-preserved blocks around 'Table N.' headings on a page."""
    text_layout = page.extract_text(layout=True) or ""
    if not text_layout:
        return []
    lines = text_layout.splitlines()
    blocks: list[tuple[str, int, str]] = []
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        m = TABLE_HEADING_PAT.match(stripped)
        if m:
            t_num = m.group(1)
            end = min(len(lines), i + 35)
            chunk_lines = [ln.rstrip() for ln in lines[i:end] if ln.strip()]
            block_txt = "\n".join(chunk_lines)
            if len(chunk_lines) >= 3 and re.search(r"\d", block_txt):
                blocks.append((f"Table {t_num}", page_num, block_txt))
            i = end
        else:
            i += 1
    return blocks


def extract_pdf_data(pdf_path: Path, meta: dict[str, Any]) -> tuple[dict[str, Any], str]:
    """Extract full-text screening metrics, snippets, and tables from one PDF."""
    reader = PdfReader(str(pdf_path), strict=False)
    n_pages = len(reader.pages)
    page_texts: list[str] = [page.extract_text() or "" for page in reader.pages]

    full_text = "\n".join(page_texts)
    low = full_text.lower()

    first_page_l = (page_texts[0] if page_texts else "").lower()
    is_review = bool(re.search(r"\b(review article|systematic review|mini-?review|literature review)\b", first_page_l[:1500]))
    blood_flag = any(t in low for t in BLOOD_TERMS)

    has_log_cfu = bool(re.search(r"(\d+\.?\d*\s*log\s*(10)?\s*(reduction|cfu)|log10\s*cfu|cfu\s*/\s*(ml|g|cm))", low))
    has_ph = bool(re.search(r"\bph\b\s*[:=]?\s*\d", low) or re.search(r"\bph\b", low))
    has_orp = bool(re.search(r"\borp\b|oxidation[- ]reduction\s*potential|\bmv\b", low))
    has_cond = bool(re.search(r"conductivity|μs/cm|us/cm|ms/cm", low))
    has_h2o2 = bool(re.search(r"h2o2|h₂o₂|hydrogen\s*peroxide", low))
    has_no2 = bool(re.search(r"no2|no₂|nitrite", low))
    has_no3 = bool(re.search(r"no3|no₃|nitrate", low))
    has_time = bool(re.search(r"(activation|discharge|treatment|exposure|contact|storage)\s*(time|duration)", low))

    microbes = [name for name, pat in MICROBE_PATTERNS if re.search(pat, low)]
    sources = [name for name, pat in PLASMA_SOURCE_PATTERNS if re.search(pat, low)]

    extracted_tables: list[tuple[int, str]] = []
    layout_blocks: list[tuple[str, int, str]] = []
    seen_table_labels: set[str] = set()
    numeric_table_rows = 0

    try:
        with pdfplumber.open(str(pdf_path)) as pdf:
            for p_idx, page in enumerate(pdf.pages, start=1):
                tables = page.extract_tables() or []
                if not tables:
                    tables = page.extract_tables({"vertical_strategy": "text", "horizontal_strategy": "lines"}) or []
                for tbl in tables:
                    md = format_md_table(tbl)
                    if md and re.search(r"\d", md):
                        extracted_tables.append((p_idx, md))
                        numeric_table_rows += sum(
                            1 for row in tbl[1:] if sum(1 for c in row if c and re.search(r"\d", str(c))) >= 2
                        )
                ptxt = page_texts[p_idx - 1] if p_idx - 1 < len(page_texts) else ""
                if re.search(r"\bTable\s+\d+", ptxt, re.I):
                    for lbl, pg, blk in extract_layout_table_blocks(page, p_idx):
                        if lbl not in seen_table_labels:
                            seen_table_labels.add(lbl)
                            layout_blocks.append((lbl, pg, blk))
    except Exception:
        pass

    # Collect up to 80 deduplicated quantitative lines across entire body (before References)
    quant_snippets: list[str] = []
    seen_norm_lines: set[str] = set()
    hit_references = False
    for p_idx, ptxt in enumerate(page_texts, start=1):
        if hit_references:
            break
        for raw_line in ptxt.splitlines():
            line = re.sub(r"\s+", " ", raw_line).strip()
            if REF_HEADING_PAT.match(line) and p_idx >= max(3, n_pages // 2):
                hit_references = True
                break
            if 25 <= len(line) <= 260 and QUANT_LINE_PAT.search(line) and re.search(r"\d", line):
                norm_k = re.sub(r"\W+", "", line.lower())[:90]
                if norm_k not in seen_norm_lines:
                    seen_norm_lines.add(norm_k)
                    quant_snippets.append(f"- [p.{p_idx}] {line}")

    if len(quant_snippets) > 80:
        # Evenly sample across pages so later Results pages are preserved
        step = len(quant_snippets) / 80.0
        quant_snippets = [quant_snippets[int(i * step)] for i in range(80)]

    total_table_count = max(len(extracted_tables), len(layout_blocks))
    phys_count = sum([has_ph, has_orp, has_cond, has_h2o2, has_no2, has_no3])
    if is_review or blood_flag or not has_log_cfu or phys_count < 2 or not has_time:
        init_status = "CANDIDATE_DROP"
    else:
        init_status = "CANDIDATE_KEEP"

    md_parts = [
        f"# {meta.get('paper_id', pdf_path.stem)}: {meta.get('title', '')}",
        "",
        f"- **File:** `{pdf_path.name}` ({n_pages} pages)",
        f"- **Year:** {meta.get('year', '')} | **Journal:** {meta.get('journal', '')} | **Citations:** {meta.get('cited_by_count', '')}",
        f"- **DOI:** {meta.get('doi', '')}",
        f"- **OA PDF URL:** {meta.get('pdf_url', '')}",
        f"- **Detected Plasma Source(s):** {', '.join(sources) if sources else 'Unspecified'}",
        f"- **Detected Target Organism(s)/Matrix:** {', '.join(microbes) if microbes else 'Unspecified'}",
        f"- **Quantitative Flags:** log_CFU={has_log_cfu}, pH={has_ph}, ORP={has_orp}, Cond={has_cond}, H2O2={has_h2o2}, NO2={has_no2}, NO3={has_no3}, Time={has_time}, Tables={total_table_count} (grid_tables={len(extracted_tables)}, layout_blocks={len(layout_blocks)}, num_rows={numeric_table_rows})",
        f"- **Preliminary Screening:** `{init_status}` (review_flag={is_review}, blood_flag={blood_flag})",
        "",
        "## Abstract (OpenAlex Metadata)",
        meta.get("abstract") or "_Not available in metadata._",
        "",
        "## Extracted Grid Tables (pdfplumber)",
    ]
    if extracted_tables:
        for t_idx, (p_idx, t_md) in enumerate(extracted_tables[:8], start=1):
            md_parts.append(f"### Grid Table {t_idx} (Page {p_idx})")
            md_parts.append(t_md)
            md_parts.append("")
    else:
        md_parts.append("_No grid tables parsed cleanly._")
        md_parts.append("")

    md_parts.append("## Layout-Preserved Table Blocks")
    if layout_blocks:
        for lbl, pg, blk in layout_blocks[:8]:
            md_parts.append(f"### {lbl} (Page {pg})")
            md_parts.append("```text")
            md_parts.append(blk)
            md_parts.append("```")
            md_parts.append("")
    else:
        md_parts.append("_No Table N headings detected._")
        md_parts.append("")

    md_parts.append("## Key Quantitative Lines Across Body Text")
    md_parts.extend(quant_snippets if quant_snippets else ["_None matched._"])
    md_parts.append("")

    row = {
        "paper_id": meta.get("paper_id", pdf_path.stem.split("_")[0]),
        "filename": pdf_path.name,
        "year": meta.get("year", ""),
        "first_author": meta.get("first_author", ""),
        "journal": meta.get("journal", ""),
        "title": meta.get("title", ""),
        "doi": meta.get("doi", ""),
        "pdf_url": meta.get("pdf_url", ""),
        "cited_by_count": meta.get("cited_by_count", 0),
        "pages": n_pages,
        "plasma_sources": "; ".join(sources),
        "microbes": "; ".join(microbes),
        "is_review_flag": is_review,
        "blood_plasma_flag": blood_flag,
        "has_log_cfu": has_log_cfu,
        "has_ph": has_ph,
        "has_orp": has_orp,
        "has_cond": has_cond,
        "has_h2o2": has_h2o2,
        "has_no2": has_no2,
        "has_no3": has_no3,
        "has_time": has_time,
        "table_count": total_table_count,
        "numeric_table_rows": numeric_table_rows,
        "initial_status": init_status,
        "codex_audit_status": "PENDING",
    }
    return row, "\n".join(md_parts)


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    raw_meta = json.loads(RAW_META_PATH.read_text(encoding="utf-8")) if RAW_META_PATH.exists() else []
    meta_by_file = {m["filename"]: m for m in raw_meta if "filename" in m}

    old_audit = {}
    if CATALOG_PATH.exists():
        with CATALOG_PATH.open("r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                old_audit[r["paper_id"]] = r.get("codex_audit_status", "PENDING")

    pdfs = sorted(PDF_DIR.glob("P*.pdf"))
    rows: list[dict[str, Any]] = []
    for pdf_path in pdfs:
        meta = meta_by_file.get(pdf_path.name, {"paper_id": pdf_path.stem.split("_")[0], "title": pdf_path.stem})
        row, md_text = extract_pdf_data(pdf_path, meta)
        if row["paper_id"] in old_audit and old_audit[row["paper_id"]] not in ("", "PENDING"):
            row["codex_audit_status"] = old_audit[row["paper_id"]]
        rows.append(row)
        ev_path = TABLE_DIR / f"{row['paper_id']}_evidence.md"
        ev_path.write_text(md_text, encoding="utf-8")
        print(f"Extracted {pdf_path.name}: tables={row['table_count']}, num_rows={row['numeric_table_rows']}, status={row['initial_status']}")

    if rows:
        with CATALOG_PATH.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    keep_n = sum(1 for r in rows if r["initial_status"] == "CANDIDATE_KEEP")
    print(f"Catalog written to {CATALOG_PATH} ({len(rows)} papers, CANDIDATE_KEEP={keep_n}).")


if __name__ == "__main__":
    main()
