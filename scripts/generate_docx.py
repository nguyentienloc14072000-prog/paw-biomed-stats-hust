"""Convert debate/round2_draft.md into an APA/IEEE academic Word document (output/research_paper.docx)."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(r"d:\PPTK")
DRAFT_MD = ROOT / "debate" / "round2_draft.md"
OUT_DOCX = ROOT / "output" / "research_paper.docx"
FIG_BASE = ROOT / "output"


def set_cell_margins(cell, top=60, bottom=60, left=90, right=90) -> None:
    """Set compact padding inside table cells."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None) -> None:
    """Apply minimalist horizontal-only borders (no vertical lines)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        spec = top if side == "top" else (bottom if side == "bottom" else None)
        if spec:
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), str(spec))
            b.set(qn("w:space"), "0")
            b.set(qn("w:color"), "000000")
        else:
            b.set(qn("w:val"), "none")
        tcBorders.append(b)
    tcPr.append(tcBorders)


SUPERSCRIPT_MAP = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")


def add_formatted_runs(p, text: str, font_name: str = "Times New Roman", font_size: int = 11, force_bold: bool = False) -> None:
    """Render inline markdown (**bold**, *italic*, `code`, simple LaTeX symbols) cleanly with nesting support."""
    clean = re.sub(
        r"\^\{([0-9+\-]+)\}",
        lambda m: m.group(1).translate(SUPERSCRIPT_MAP),
        text,
    )
    clean = clean.replace("\\log_{10}", "log₁₀").replace("\\text{", "").replace("}", "").replace("{", "")
    clean = clean.replace("$", "").replace("\\times", "×").replace("\\le", "≤").replace("\\ge", "≥")
    clean = clean.replace("\\varepsilon^2", "ε²").replace("\\eta^2", "η²").replace("\\rho", "ρ")
    clean = clean.replace("\\beta", "β").replace("\\chi^2", "χ²").replace("\\cdot", "·")
    clean = re.sub(r"R\^2_\{?adj\}?", "R²_adj", clean)
    clean = clean.replace("R^2", "R²")
    clean = re.sub(r"(?<=[A-Za-z])_([23])(?![0-9A-Za-z_])", lambda m: "₂" if m.group(1) == "2" else "₃", clean)
    # Protect literal P04* marker and strip markdown backticks
    clean = clean.replace("P04*", "P04\x00STAR\x00").replace("`", "")

    bold = force_bold
    italic = False
    buf: list[str] = []
    idx = 0

    def flush() -> None:
        if not buf:
            return
        chunk = "".join(buf).replace("P04\x00STAR\x00", "P04*")
        buf.clear()
        r = p.add_run(chunk)
        r.bold = bold
        r.italic = italic
        r.font.name = font_name
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(0x11, 0x11, 0x11)

    n = len(clean)
    while idx < n:
        if clean.startswith("**", idx):
            flush()
            bold = not bold if not force_bold else True
            idx += 2
        elif clean[idx] == "*":
            flush()
            italic = not italic
            idx += 1
        else:
            buf.append(clean[idx])
            idx += 1
    flush()


def add_three_line_table(doc: Document, rows: list[list[str]]) -> None:
    """Render minimalist black-and-white 3-horizontal-line APA/IEEE table."""
    if len(rows) < 2:
        return
    n_cols = len(rows[0])
    tbl = doc.add_table(rows=len(rows), cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = True

    # Remove default table borders
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)

    for r_idx, row_vals in enumerate(rows):
        is_header = r_idx == 0
        is_last = r_idx == len(rows) - 1
        trPr = tbl.rows[r_idx]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if is_header:
            trPr.append(OxmlElement("w:tblHeader"))
        top_sz = 12 if is_header else None
        bot_sz = 8 if is_header else (12 if is_last else None)
        for c_idx in range(n_cols):
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            cell = tbl.cell(r_idx, c_idx)
            set_cell_margins(cell, top=50, bottom=50, left=70, right=70)
            set_cell_borders(cell, top=top_sz, bottom=bot_sz)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            if is_header:
                p.paragraph_format.keep_with_next = True
            # Right-align pure numeric columns (excluding first column)
            if c_idx > 0 and re.match(r"^[\d\.\,\-\+\s±%<>=*p×]+$", val.replace("–", "").strip()):
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            add_formatted_runs(p, val, font_name="Times New Roman", font_size=9, force_bold=is_header)


def add_page_number_footer(doc: Document) -> None:
    """Add centered page number to document footer."""
    section = doc.sections[0]
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("Trang ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(9)
    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
    p._p.append(fld)


def main() -> None:
    md_text = DRAFT_MD.read_text(encoding="utf-8")
    lines = md_text.splitlines()

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(0.85)
    sec.bottom_margin = Inches(0.85)
    sec.left_margin = Inches(0.95)
    sec.right_margin = Inches(0.95)
    add_page_number_footer(doc)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(11)

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue

        # Title
        if line.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(10)
            r = p.add_run(line[2:].strip())
            r.bold = True
            r.font.name = "Times New Roman"
            r.font.size = Pt(15)
            r.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
            sub = doc.add_paragraph()
            sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
            sub.paragraph_format.space_after = Pt(12)
            rs = sub.add_run("Học phần: Phương pháp Thống kê | Phân tích thứ cấp & Hồi quy kiểm duyệt PAW (N = 22 nghiên cứu, 120 điều kiện)")
            rs.italic = True
            rs.font.name = "Times New Roman"
            rs.font.size = Pt(10)
            i += 1
            continue

        # Horizontal rule
        if line.strip() == "---":
            i += 1
            continue

        # Section Headings
        if line.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(line[3:].strip())
            r.bold = True
            r.font.name = "Times New Roman"
            r.font.size = Pt(13)
            i += 1
            continue

        if line.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            add_formatted_runs(p, line[4:].strip(), font_name="Times New Roman", font_size=11.5, force_bold=True)
            i += 1
            continue

        if line.startswith("#### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            add_formatted_runs(p, line[5:].strip(), font_name="Times New Roman", font_size=11, force_bold=True)
            for run in p.runs:
                run.italic = True
            i += 1
            continue

        # Markdown Table
        if line.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            parsed = []
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.strip("|").split("|")]
                if all(re.match(r"^[:\-]+$", c.replace(" ", "")) for c in cells if c):
                    continue
                parsed.append(cells)
            add_three_line_table(doc, parsed)
            sp = doc.add_paragraph()
            sp.paragraph_format.space_before = Pt(0)
            sp.paragraph_format.space_after = Pt(4)
            continue

        # Image embed: ![alt](...)
        img_m = re.match(r"^!\[(.*?)\]\((.*?)\)$", line.strip())
        if img_m:
            img_rel = img_m.group(2)
            cand = (DRAFT_MD.parent / img_rel).resolve()
            img_path = cand if cand.exists() else (FIG_BASE / "figures" / Path(img_rel).name)
            assert img_path.exists(), f"Missing embedded image: {img_path}"
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(6)
            p_img.paragraph_format.space_after = Pt(2)
            p_img.paragraph_format.keep_with_next = True
            p_img.add_run().add_picture(str(img_path), width=Inches(6.2))
            i += 1
            continue

        # Caption italic paragraph right after image/table (*Bảng ...* or *Hình ...*)
        if line.startswith("*Bảng ") or line.startswith("*Hình "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if line.startswith("*Hình ") else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(8)
            add_formatted_runs(p, line, font_name="Times New Roman", font_size=9.5)
            i += 1
            continue

        # Bullet or numbered list
        if re.match(r"^(\-|\d+\.)\s+", line.strip()):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.15
            txt_clean = re.sub(r"^\-\s+", "• ", line.strip())
            add_formatted_runs(p, txt_clean, font_name="Times New Roman", font_size=11)
            i += 1
            continue

        # Standard paragraph
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        add_formatted_runs(p, line.strip(), font_name="Times New Roman", font_size=11)
        i += 1

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    saved_path = OUT_DOCX
    try:
        doc.save(str(saved_path))
    except PermissionError:
        saved_path = OUT_DOCX.with_stem("research_paper_v2")
        doc.save(str(saved_path))
        print(f"[WARN] {OUT_DOCX} is locked by an open viewer; saved upgraded file to {saved_path}")

    # Strict QA check on saved Word file
    check_doc = Document(str(saved_path))
    bad_hits = []
    for idx, para in enumerate(check_doc.paragraphs):
        t = para.text.replace("P04*", "")
        if any(ch in t for ch in ("{", "}", "^", "`", "*")):
            bad_hits.append(f"para {idx}: {para.text[:90]}")
    for t_i, tbl in enumerate(check_doc.tables):
        for r_i, row in enumerate(tbl.rows):
            for c_i, cell in enumerate(row.cells):
                t = cell.text.replace("P04*", "")
                if any(ch in t for ch in ("{", "}", "^", "`", "*")):
                    bad_hits.append(f"table {t_i} ({r_i},{c_i}): {cell.text[:70]}")
    assert not bad_hits, f"Broken markup in DOCX: {bad_hits}"
    assert len(check_doc.inline_shapes) == 7, f"Expected 7 embedded figures, found {len(check_doc.inline_shapes)}"
    print(f"Saved {saved_path} ({saved_path.stat().st_size // 1024} KB), paras={len(check_doc.paragraphs)}, tables={len(check_doc.tables)}, imgs={len(check_doc.inline_shapes)}, clean_markup=True")


if __name__ == "__main__":
    main()
