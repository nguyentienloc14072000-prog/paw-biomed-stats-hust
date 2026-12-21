"""Generate publication-standard IMRaD academic Word paper (output/research_paper_v3_chuan.docx)."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_MD = ROOT / "reports" / "paper_source.md"
DRAFT_MD = _DEFAULT_MD if _DEFAULT_MD.exists() else (ROOT / "debate" / "paper_standard_v4.md")
OUT_DOCX = ROOT / "reports" / "research_paper_final.docx"
OUT_DOCX_MIRROR = ROOT / "output" / "research_paper_v4_final.docx"
FIG_BASE = ROOT / "reports" if (ROOT / "reports" / "figures").exists() else (ROOT / "output")
FONT_NAME = "Times New Roman"


def apply_tnr_rfonts(rPr) -> None:
    """Explicitly set Times New Roman across ascii, hAnsi, cs, and eastAsia."""
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT_NAME)


def configure_styles(doc: Document) -> None:
    """Configure A4 margins, Times New Roman Normal, and native Word Heading 1-3 styles."""
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)   # A4 21.0 cm
    sec.page_height = Inches(11.69)  # A4 29.7 cm
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2.0)
    sec.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal.font.size = Pt(13)
    normal.font.color.rgb = RGBColor(0x11, 0x11, 0x11)
    apply_tnr_rfonts(normal.element.get_or_add_rPr())

    specs = [
        ("Heading 1", 14, True, False, 14, 6),
        ("Heading 2", 13, True, False, 10, 4),
        ("Heading 3", 13, True, True, 8, 2),
    ]
    for name, sz, bld, itl, sb, sa in specs:
        st = doc.styles[name]
        st.font.name = FONT_NAME
        st.font.size = Pt(sz)
        st.font.bold = bld
        st.font.italic = itl
        st.font.color.rgb = RGBColor(0x11, 0x11, 0x11)
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.keep_with_next = True
        apply_tnr_rfonts(st.element.get_or_add_rPr())


def setup_headers_and_footers(doc: Document) -> None:
    """Add subtle running header (suppressed on page 1) and centered page number footer on all pages."""
    sec = doc.sections[0]

    # Running header on pages >= 2
    hdr = sec.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("Phân tích thứ cấp hiệu quả khử khuẩn của PAW trên thực phẩm (2016–2026)")
    hr.italic = True
    hr.font.name = FONT_NAME
    hr.font.size = Pt(9.5)
    hr.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    apply_tnr_rfonts(hr._r.get_or_add_rPr())

    # Page number footer on both first page and subsequent pages
    for ftr in (sec.first_page_footer, sec.footer):
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = fp.add_run("Trang ")
        r1.font.name = FONT_NAME
        r1.font.size = Pt(10)
        r1.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
        apply_tnr_rfonts(r1._r.get_or_add_rPr())

        fld = parse_xml(
            f'<w:fldSimple {nsdecls("w")} w:instr="PAGE">'
            f'<w:r><w:rPr><w:rFonts w:ascii="{FONT_NAME}" w:hAnsi="{FONT_NAME}" w:cs="{FONT_NAME}"/>'
            f'<w:sz w:val="20"/></w:rPr><w:t>1</w:t></w:r></w:fldSimple>'
        )
        fp._p.append(fld)


def set_cell_margins(cell, top=55, bottom=55, left=85, right=85) -> None:
    """Set compact padding inside table cells."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders_and_fill(cell, top=None, bottom=None, is_header: bool = False) -> None:
    """Apply clean horizontal-only APA/IEEE rules plus subtle header shading."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        spec = top if side == "top" else (bottom if side == "bottom" else None)
        if spec:
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), str(spec))
            b.set(qn("w:space"), "0")
            b.set(qn("w:color"), "111111")
        else:
            b.set(qn("w:val"), "none")
        tcBorders.append(b)
    tcPr.append(tcBorders)

    if is_header:
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F5F7"/>')
        tcPr.append(shd)


def add_formatted_runs(
    p,
    text: str,
    font_size: float = 13.0,
    force_bold: bool = False,
    force_italic: bool = False,
    color: RGBColor = RGBColor(0x11, 0x11, 0x11),
) -> None:
    """Render **bold**, *italic*, _{sub}, and ^{sup} inline cleanly in Times New Roman."""
    bold = force_bold
    italic = force_italic
    sub = False
    sup = False
    buf: list[str] = []
    idx = 0

    def flush() -> None:
        if not buf:
            return
        chunk = "".join(buf)
        buf.clear()
        r = p.add_run(chunk)
        r.bold = bold
        r.italic = italic
        if sub:
            r.font.subscript = True
        if sup:
            r.font.superscript = True
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.color.rgb = color
        apply_tnr_rfonts(r._r.get_or_add_rPr())

    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        lambda m: m.group(2) if m.group(1).strip() == m.group(2).strip() else f"{m.group(1)} ({m.group(2)})",
        text,
    )
    text = text.replace("`", "")
    n = len(text)
    while idx < n:
        if text.startswith("**", idx):
            flush()
            bold = True if force_bold else (not bold)
            idx += 2
        elif text[idx] == "*" and not (sub or sup):
            flush()
            italic = True if force_italic else (not italic)
            idx += 1
        elif text.startswith("_{", idx) and not sub and not sup:
            flush()
            sub = True
            idx += 2
        elif text.startswith("^{", idx) and not sub and not sup:
            flush()
            sup = True
            idx += 2
        elif text[idx] == "}" and (sub or sup):
            flush()
            sub = False
            sup = False
            idx += 1
        else:
            buf.append(text[idx])
            idx += 1
    flush()


def _clean_len(s: str) -> int:
    s2 = re.sub(r"(\*\*|\*|_\{|\^\{|\}|`)", "", s)
    return max(2, len(s2.strip()))


def _compute_col_widths_dxa(rows: list[list[str]], total_dxa: int = 9185) -> list[int]:
    """Compute proportional fixed column widths summing exactly to total_dxa (16.2 cm usable A4)."""
    n_cols = len(rows[0])
    min_cols: list[int] = []
    weights: list[float] = []
    for c in range(n_cols):
        lens = sorted(_clean_len(r[c] if c < len(r) else "") for r in rows)
        hdr_len = _clean_len(rows[0][c])
        max_len = max(lens)
        min_cols.append(
            430
            if max_len <= 2
            else (
                490
                if max_len == 3
                else (630 if max_len <= 5 else (680 if n_cols >= 8 else 860))
            )
        )
        p90 = lens[min(len(lens) - 1, int(0.88 * len(lens)))]
        w = max(hdr_len * 0.92, min(p90, 44))
        weights.append(max(2.2, w))
    raw = [max(min_cols[c], int(round(total_dxa * weights[c] / sum(weights)))) for c in range(n_cols)]
    diff = sum(raw) - total_dxa
    while diff != 0:
        cands = sorted(range(n_cols), key=lambda i: raw[i] - min_cols[i], reverse=(diff > 0))
        changed = False
        for i in cands:
            if diff > 0 and raw[i] - 10 >= min_cols[i]:
                delta = min(diff, max(1, (raw[i] - min_cols[i]) // 2), 20)
                raw[i] -= delta
                diff -= delta
                changed = True
                break
            if diff < 0:
                delta = min(-diff, 20)
                raw[i] += delta
                diff += delta
                changed = True
                break
        if not changed:
            raw[cands[0]] -= diff
            diff = 0
    return raw


def add_three_line_table(doc: Document, rows: list[list[str]], aligns: list[WD_ALIGN_PARAGRAPH | None] | None = None) -> None:
    """Render minimalist academic 3-horizontal-line table with fixed 16.2 cm A4 width."""
    if len(rows) < 2:
        return
    n_cols = len(rows[0])
    tbl = doc.add_table(rows=len(rows), cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    col_widths_dxa = _compute_col_widths_dxa(rows, total_dxa=9185)
    tblPr = tbl._tbl.tblPr
    for old in tblPr.findall(qn("w:tblW")) + tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(old)
    tblW_el = OxmlElement("w:tblW")
    tblW_el.set(qn("w:w"), "9185")
    tblW_el.set(qn("w:type"), "dxa")
    tblPr.insert(0, tblW_el)
    tblLayout_el = OxmlElement("w:tblLayout")
    tblLayout_el.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout_el)

    tblGrid = tbl._tbl.tblGrid
    for old_gc in list(tblGrid):
        tblGrid.remove(old_gc)
    for ci, w_dxa in enumerate(col_widths_dxa):
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(w_dxa))
        tblGrid.append(gc)
        tbl.columns[ci].width = int(w_dxa * 635)

    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)

    # Usable A4 width with 2.8cm + 2.0cm margins = 21.0 - 4.8 = 16.2 cm (~9185 dxa)
    h_pad = 55 if n_cols >= 8 else 75
    tbl_font = 8.5 if n_cols >= 8 else 10.0
    for r_idx, row_vals in enumerate(rows):
        is_header = r_idx == 0
        is_last = r_idx == len(rows) - 1
        trPr = tbl.rows[r_idx]._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if is_header:
            trPr.append(OxmlElement("w:tblHeader"))
        top_sz = 12 if is_header else None
        bot_sz = 8 if is_header else (12 if is_last else 2)
        for c_idx in range(n_cols):
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            cell = tbl.cell(r_idx, c_idx)
            cell.width = int(col_widths_dxa[c_idx] * 635)
            tcPr = cell._tc.get_or_add_tcPr()
            for old_tcw in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old_tcw)
            tcW_el = OxmlElement("w:tcW")
            tcW_el.set(qn("w:w"), str(col_widths_dxa[c_idx]))
            tcW_el.set(qn("w:type"), "dxa")
            tcPr.insert(0, tcW_el)
            set_cell_margins(cell, top=55, bottom=55, left=h_pad, right=h_pad)
            set_cell_borders_and_fill(cell, top=top_sz, bottom=bot_sz, is_header=is_header)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            if is_header:
                p.paragraph_format.keep_with_next = True
            if aligns and c_idx < len(aligns) and aligns[c_idx] is not None:
                if aligns[c_idx] == WD_ALIGN_PARAGRAPH.CENTER or (not is_header or _clean_len(val) < 18):
                    p.alignment = aligns[c_idx]
            elif c_idx > 0 and re.match(r"^[\d\.\,\-\−\+\s±%<>=p×bài\*\(\)]+$", val.replace("–", "").strip()) and len(val) < 16:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            add_formatted_runs(p, val, font_size=tbl_font, force_bold=is_header)


def main() -> None:
    lines = DRAFT_MD.read_text(encoding="utf-8").splitlines()
    doc = Document()
    configure_styles(doc)
    setup_headers_and_footers(doc)

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped or stripped == "---":
            i += 1
            continue

        # Paper Title (# ...)
        if stripped.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.line_spacing = 1.18
            add_formatted_runs(p, stripped[2:].strip(), font_size=16.0, force_bold=True, color=RGBColor(0x00, 0x00, 0x00))
            i += 1
            continue

        # Centered display equation (>EQ: ...)
        if stripped.startswith(">EQ:"):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.15
            add_formatted_runs(p, stripped[4:].strip(), font_size=12.5)
            i += 1
            continue

        # Author / Course metadata (> ...)
        if stripped.startswith("> "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(12)
            p.paragraph_format.line_spacing = 1.18
            add_formatted_runs(p, stripped[2:].strip(), font_size=11.0, force_italic=True, color=RGBColor(0x33, 0x33, 0x33))
            i += 1
            continue

        # Native Word Heading 1-3
        if stripped.startswith("## "):
            p = doc.add_paragraph(style="Heading 1")
            add_formatted_runs(p, stripped[3:].strip(), font_size=14.0, force_bold=True)
            i += 1
            continue

        if stripped.startswith("### "):
            p = doc.add_paragraph(style="Heading 2")
            add_formatted_runs(p, stripped[4:].strip(), font_size=13.0, force_bold=True)
            i += 1
            continue

        if stripped.startswith("#### "):
            p = doc.add_paragraph(style="Heading 3")
            add_formatted_runs(p, stripped[5:].strip(), font_size=13.0, force_bold=True, force_italic=True)
            i += 1
            continue

        # Table caption ABOVE table (**Bảng X.** ...)
        if stripped.startswith("**Bảng "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.keep_with_next = True
            add_formatted_runs(p, stripped, font_size=11.0)
            i += 1
            continue

        # Sub-table panel label (**A. ...** .. **D. ...**)
        if re.match(r"^\*\*[A-D]\.\s+", stripped):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.keep_with_next = True
            add_formatted_runs(p, stripped, font_size=11.0)
            i += 1
            continue

        # Markdown table
        if stripped.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            parsed = []
            aligns = None
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.strip("|").split("|")]
                if all(re.match(r"^[:\-]+$", c.replace(" ", "")) for c in cells if c):
                    aligns = []
                    for c in cells:
                        cs = c.replace(" ", "")
                        if cs.startswith(":") and cs.endswith(":"):
                            aligns.append(WD_ALIGN_PARAGRAPH.CENTER)
                        elif cs.endswith(":"):
                            aligns.append(WD_ALIGN_PARAGRAPH.RIGHT)
                        else:
                            aligns.append(WD_ALIGN_PARAGRAPH.LEFT)
                    continue
                parsed.append(cells)
            add_three_line_table(doc, parsed, aligns)
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            next_s = lines[j].strip() if j < len(lines) else ""
            if not (next_s.startswith("*Ghi chú.") or re.match(r"^\*\*[A-D]\.\s+", next_s)):
                sp = doc.add_paragraph()
                sp.paragraph_format.space_before = Pt(0)
                sp.paragraph_format.space_after = Pt(6)
            continue

        # Embedded figure (![alt](path))
        img_m = re.match(r"^!\[(.*?)\]\((.*?)\)$", stripped)
        if img_m:
            img_rel = img_m.group(2)
            cand = (DRAFT_MD.parent / img_rel).resolve()
            cand_root = (ROOT / "output" / "figures" / Path(img_rel).name)
            img_path = cand if cand.exists() else (
                (FIG_BASE / "figures" / Path(img_rel).name) if (FIG_BASE / "figures" / Path(img_rel).name).exists() else cand_root
            )
            assert img_path.exists(), f"Missing embedded image: {img_path}"
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(8)
            p_img.paragraph_format.space_after = Pt(3)
            p_img.paragraph_format.keep_with_next = True
            p_img.add_run().add_picture(str(img_path), width=Inches(6.0))
            i += 1
            continue

        # Figure caption BELOW figure (*Hình X. ...*)
        if stripped.startswith("*Hình "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(10)
            p.paragraph_format.line_spacing = 1.15
            add_formatted_runs(p, stripped, font_size=11.0)
            i += 1
            continue

        # Table note (*Ghi chú.* ...)
        if stripped.startswith("*Ghi chú."):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(10)
            p.paragraph_format.line_spacing = 1.15
            add_formatted_runs(p, stripped, font_size=10.5)
            i += 1
            continue

        # APA numbered reference item ([1] ... [25] ...)
        if re.match(r"^\[\d+\]\s+", stripped):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Inches(0.36)
            p.paragraph_format.first_line_indent = Inches(-0.36)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(2.5)
            p.paragraph_format.line_spacing = 1.15
            add_formatted_runs(p, stripped, font_size=11.0)
            i += 1
            continue

        # Bullet or numbered reference item
        if re.match(r"^(\-|\d+\.)\s+", stripped):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Inches(0.28)
            if re.match(r"^\d+\.\s+", stripped):
                p.paragraph_format.first_line_indent = Inches(-0.28)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.25
            txt_clean = re.sub(r"^\-\s+", "• ", stripped)
            add_formatted_runs(p, txt_clean, font_size=12.5 if re.match(r"^\d+\.\s+.*https?://", stripped) else 13.0)
            i += 1
            continue

        # Standard body paragraph (13 pt Times New Roman, 1.3 spacing, justified)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.30
        add_formatted_runs(p, stripped, font_size=13.0)
        i += 1

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    OUT_DOCX_MIRROR.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    doc.save(str(OUT_DOCX_MIRROR))
    print(f"Saved {OUT_DOCX} and {OUT_DOCX_MIRROR} ({OUT_DOCX.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
