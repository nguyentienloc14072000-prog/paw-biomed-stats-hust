"""Build 14-slide PAW report inside the official HUST template using 100% Times New Roman."""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

TPL_PATH = Path(r"c:\Users\nguye\Downloads\hust_powerpoint_template_part01.pptx")
FIG_DIR = Path(r"d:\PPTK\output\figures")
OUT_PPTX = Path(r"d:\PPTK\output\presentation_HUST_official.pptx")
FONT_NAME = "Times New Roman"
TOTAL_SLIDES = 14

HUST_RED = RGBColor(0xA9, 0x1D, 0x2D)
HUST_DARK = RGBColor(0x78, 0x11, 0x1D)
BLUE_ACC = RGBColor(0x1F, 0x4E, 0x78)
CHARCOAL = RGBColor(0x1E, 0x24, 0x2B)
MUTED = RGBColor(0x52, 0x5D, 0x6D)
CARD_BG = RGBColor(0xF8, 0xF9, 0xFB)
BLUSH_BG = RGBColor(0xFD, 0xF3, 0xF5)
BORDER_GRAY = RGBColor(0xD8, 0xDF, 0xE8)
BORDER_RED = RGBColor(0xE4, 0xC5, 0xCC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

TOKEN_RE = re.compile(r"(_\{[^}]+\}|\^\{[^}]+\})")


def add_tnr_runs(
    p,
    text: str,
    font_size: float,
    color: RGBColor,
    bold: bool = False,
    italic: bool = False,
) -> None:
    """Render plain text plus _{sub} and ^{sup} exclusively in Times New Roman."""
    for part in TOKEN_RE.split(text):
        if not part:
            continue
        baseline: str | None = None
        content = part
        if part.startswith("_{") and part.endswith("}"):
            content = part[2:-1]
            baseline = "-25000"
        elif part.startswith("^{") and part.endswith("}"):
            content = part[2:-1]
            baseline = "30000"
        r = p.add_run()
        r.text = content
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        if baseline is not None:
            r._r.get_or_add_rPr().set("baseline", baseline)


def clear_text_frame(tf) -> None:
    """Clear paragraphs in an existing text frame cleanly."""
    txBody = tf._txBody
    for p_el in list(txBody.findall(qn("a:p")))[1:]:
        txBody.remove(p_el)
    p0 = tf.paragraphs[0]
    p0.text = ""
    for r_el in list(p0._p.findall(qn("a:r"))):
        p0._p.remove(r_el)


def remove_slide_at(prs: Presentation, idx: int) -> None:
    """Safely delete slide at index idx and drop its package relationship."""
    sldIdLst = prs.slides._sldIdLst
    sldId = list(sldIdLst)[idx]
    rId = sldId.get(qn("r:id"))
    sldIdLst.remove(sldId)
    prs.part.drop_rel(rId)


def strip_empty_placeholders(slide) -> None:
    """Remove unused layout placeholders so no empty prompt boxes appear."""
    spTree = slide.shapes._spTree
    for sh in list(slide.shapes):
        if sh.is_placeholder:
            spTree.remove(sh._element)


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor = CARD_BG,
    border_color: RGBColor = BORDER_GRAY,
    border_pt: float = 1.0,
) -> None:
    """Add a rounded card rectangle (white-backed so template waves stay crisp behind)."""
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.adjustments[0] = 0.03
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    shp.line.color.rgb = border_color
    shp.line.width = Pt(border_pt)


def add_hust_header_and_number(slide, slide_num: int, section_tag: str, title: str) -> None:
    """Render top section badge, Times New Roman title, crimson rule, and footer page number."""
    tb_sec = slide.shapes.add_textbox(Inches(0.45), Inches(0.14), Inches(12.40), Inches(0.26))
    p_sec = tb_sec.text_frame.paragraphs[0]
    add_tnr_runs(p_sec, f"{section_tag.upper()}  •  BÁO CÁO ĐỀ TÀI PAW", 10.5, HUST_RED, bold=True)

    tb_t = slide.shapes.add_textbox(Inches(0.45), Inches(0.40), Inches(12.43), Inches(0.66))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    add_tnr_runs(tf_t.paragraphs[0], title, 20.0, CHARCOAL, bold=True)

    rule = slide.shapes.add_connector(1, Inches(0.45), Inches(1.10), Inches(12.88), Inches(1.10))
    rule.line.color.rgb = HUST_RED
    rule.line.width = Pt(1.5)

    # Slide number right-aligned cleanly inside template's bottom crimson bar (y ~ 6.85..7.50)
    tb_num = slide.shapes.add_textbox(Inches(10.30), Inches(6.98), Inches(2.58), Inches(0.36))
    p_num = tb_num.text_frame.paragraphs[0]
    p_num.alignment = PP_ALIGN.RIGHT
    add_tnr_runs(p_num, f"Slide {slide_num} / {TOTAL_SLIDES}", 11.0, WHITE, bold=True)


def set_cell_border_bottom_top(cell, top_pt: float | None = None, bottom_pt: float | None = None, is_hdr: bool = False) -> None:
    """Apply clean 3-line academic horizontal rules."""
    tcPr = cell._tc.get_or_add_tcPr()
    for side in ("lnL", "lnR", "lnT", "lnB"):
        existing = tcPr.find(qn(f"a:{side}"))
        if existing is not None:
            tcPr.remove(existing)
        ln = OxmlElement(f"a:{side}")
        pt_val = top_pt if side == "lnT" else (bottom_pt if side == "lnB" else None)
        if pt_val:
            ln.set("w", str(int(pt_val * 12700)))
            solid = OxmlElement("a:solidFill")
            srgb = OxmlElement("a:srgbClr")
            srgb.set("val", "A91D2D" if is_hdr else "444C57")
            solid.append(srgb)
            ln.append(solid)
        else:
            ln.append(OxmlElement("a:noFill"))
        tcPr.append(ln)
    for tag in ("a:solidFill", "a:gradFill", "a:noFill"):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
    if is_hdr:
        fill = OxmlElement("a:solidFill")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", "FDF3F5")
        fill.append(srgb)
        tcPr.insert(0, fill)
    else:
        fill = OxmlElement("a:solidFill")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", "FFFFFF")
        fill.append(srgb)
        tcPr.insert(0, fill)


def add_tnr_table(
    slide,
    left: float,
    top: float,
    height: float,
    data: list[list[str]],
    col_widths: list[float],
    font_sz: float = 11.0,
) -> None:
    """Add minimalist 3-line table formatted 100% in Times New Roman."""
    rows, cols = len(data), len(data[0])
    shp = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(sum(col_widths)), Inches(height))
    tbl = shp.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)
    for r_i, row in enumerate(data):
        is_hdr = r_i == 0
        is_last = r_i == rows - 1
        top_w = 1.75 if is_hdr else None
        bot_w = 1.25 if is_hdr else (1.5 if is_last else None)
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_border_bottom_top(cell, top_pt=top_w, bottom_pt=bot_w, is_hdr=is_hdr)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            add_tnr_runs(p, val, font_sz, HUST_DARK if is_hdr else CHARCOAL, bold=is_hdr)


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str]],
    font_sz: float = 12.5,
    space_between: float = 8.0,
) -> None:
    """Add bold-lead bullets exclusively in Times New Roman."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = Pt(0 if i == 0 else space_between)
        p.space_after = Pt(2)
        p.line_spacing = 1.15
        add_tnr_runs(p, "▪  ", font_sz, HUST_RED, bold=True)
        if lead:
            add_tnr_runs(p, f"{lead}: ", font_sz, CHARCOAL, bold=True)
        add_tnr_runs(p, body, font_sz, CHARCOAL, bold=False)


def add_figure_zone(slide, fig_path: Path, left: float = 0.45, top: float = 1.26, max_w: float = 7.80, max_h: float = 5.15) -> None:
    """Embed PNG inside clean white-framed card while preserving exact aspect ratio."""
    with Image.open(fig_path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    pw, ph = iw * scale, ih * scale
    py = top + max(0.0, (max_h - ph) * 0.30)
    px = left + max(0.0, (max_w - pw) * 0.5)
    slide.shapes.add_picture(str(fig_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))


def build_cover_slide(slide) -> None:
    """Customize original template Slide 3 (official HUST logo preserved) into Slide 1 Cover."""
    # Remove placeholder textboxes and old slide number, keep Picture 3 (HUST logo) intact
    spTree = slide.shapes._spTree
    for sh in list(slide.shapes):
        if sh.shape_type == 13:  # Keep official HUST Picture 3 logo!
            continue
        spTree.remove(sh._element)

    # Safe left/center white zone avoiding top-right sketch (x>8.8, y<2.0) and bottom-right wave
    tb_tag = slide.shapes.add_textbox(Inches(0.45), Inches(1.56), Inches(8.10), Inches(0.38))
    add_tnr_runs(
        tb_tag.text_frame.paragraphs[0],
        "BÁO CÁO BÀI TẬP LỚN HỌC PHẦN: PHƯƠNG PHÁP THỐNG KÊ",
        13.0,
        HUST_RED,
        bold=True,
    )

    tb_title = slide.shapes.add_textbox(Inches(0.45), Inches(2.00), Inches(8.25), Inches(1.75))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    p_t.line_spacing = 1.15
    add_tnr_runs(
        p_t,
        "Đánh giá Hiệu quả Khử khuẩn của Nước Hoạt hóa Plasma (PAW) trong Bảo quản Thực phẩm",
        27.0,
        CHARCOAL,
        bold=True,
    )

    tb_sub = slide.shapes.add_textbox(Inches(0.45), Inches(3.82), Inches(7.70), Inches(0.88))
    tf_s = tb_sub.text_frame
    tf_s.word_wrap = True
    p_s = tf_s.paragraphs[0]
    p_s.line_spacing = 1.18
    add_tnr_runs(
        p_s,
        "Từ khái niệm nền, đối tượng – 2 nhóm đối chứng, quy trình lấy mẫu & biến số đến 6 bước kiểm định thống kê trên 22 nghiên cứu độc lập (120 điều kiện).",
        13.5,
        MUTED,
    )

    add_card(slide, 0.45, 4.86, 5.75, 1.76, fill_color=BLUSH_BG, border_color=BORDER_RED, border_pt=1.25)
    tb_m = slide.shapes.add_textbox(Inches(0.68), Inches(5.00), Inches(5.30), Inches(1.50))
    tf_m = tb_m.text_frame
    tf_m.word_wrap = True
    for i, ln in enumerate([
        "Sinh viên thực hiện: [Điền Họ và tên — MSSV — Lớp]",
        "Giảng viên hướng dẫn: [Điền Học vị, Họ tên Giảng viên]",
        "Đơn vị: Đại học Bách khoa Hà Nội (HUST)  |  2026",
    ]):
        pm = tf_m.paragraphs[0] if i == 0 else tf_m.add_paragraph()
        pm.space_before = Pt(0 if i == 0 else 7)
        add_tnr_runs(pm, ln, 12.5, CHARCOAL, bold=(i == 2))


def build_thankyou_slide(slide) -> None:
    """Customize original template Slide 15 (HUST campus art + wave) into Slide 14 Q&A."""
    spTree = slide.shapes._spTree
    for sh in list(slide.shapes):
        if sh.has_text_frame and "THANK YOU" in sh.text.upper():
            spTree.remove(sh._element)
        elif sh.is_placeholder:
            spTree.remove(sh._element)

    # Place cleanly in upper-middle open canvas (well above bottom-left sketch & bottom-right wave)
    add_card(slide, 1.80, 1.35, 9.73, 2.95, fill_color=BLUSH_BG, border_color=HUST_RED, border_pt=1.5)
    tb = slide.shapes.add_textbox(Inches(2.10), Inches(1.65), Inches(9.13), Inches(2.40))
    tf = tb.text_frame
    tf.word_wrap = True

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    add_tnr_runs(p1, "TRÂN TRỌNG CẢM ƠN THẦY/CÔ VÀ CÁC BẠN!", 28.0, HUST_RED, bold=True)

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(14)
    add_tnr_runs(p2, "PHẦN HỎI ĐÁP & TRAO ĐỔI (Q&A)", 18.0, CHARCOAL, bold=True)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(16)
    p3.line_spacing = 1.22
    add_tnr_runs(
        p3,
        "Học phần Phương pháp Thống kê — Đại học Bách khoa Hà Nội (HUST)\nToàn bộ mã nguồn Python, 22 PDF gốc & biên bản kiểm toán: d:\\PPTK",
        13.0,
        MUTED,
    )

    tb_n = slide.shapes.add_textbox(Inches(10.30), Inches(6.95), Inches(2.58), Inches(0.36))
    p_n = tb_n.text_frame.paragraphs[0]
    p_n.alignment = PP_ALIGN.RIGHT
    add_tnr_runs(p_n, f"Slide {TOTAL_SLIDES} / {TOTAL_SLIDES}", 11.0, HUST_RED, bold=True)


def main() -> None:
    prs = Presentation(str(TPL_PATH))
    # Original Slide 3 (idx 2) = Cover; Original Slide 15 (idx 14) = Thank You
    # Delete indices in reverse excluding idx 2 and idx 14
    for idx in range(len(prs.slides) - 1, -1, -1):
        if idx not in (2, 14):
            remove_slide_at(prs, idx)
    # Now prs.slides has [Cover (0), ThankYou (1)]

    content_layout = prs.slide_layouts[7]  # '2_Comparison' with official bottom HUST bar
    for _ in range(12):
        ns = prs.slides.add_slide(content_layout)
        strip_empty_placeholders(ns)

    # Reorder slides so [Cover, Content_2..Content_13, ThankYou]
    sldIdLst = prs.slides._sldIdLst
    elems = list(sldIdLst)
    thank_el = elems[1]
    sldIdLst.remove(thank_el)
    sldIdLst.append(thank_el)

    slides = list(prs.slides)
    assert len(slides) == TOTAL_SLIDES, f"Expected {TOTAL_SLIDES}, got {len(slides)}"

    # Slide 1: Cover
    build_cover_slide(slides[0])

    # Slide 2: Roadmap
    s2 = slides[1]
    add_hust_header_and_number(s2, 2, "Cấu trúc trình bày", "Lộ trình 4 phần: Từ khái niệm nền tảng đến 6 bước kiểm định thống kê.")
    cards2 = [
        ("01", "Khái niệm & Đối tượng", "Plasma lạnh & PAW là gì? Ý nghĩa thang đo log_{10} CFU, chế độ tại chỗ vs tạo sẵn và nghịch lý thực tế."),
        ("02", "Lấy mẫu, 2 Nhóm & Biến số", "Sàng lọc 40 bài báo còn 22 bài sạch (11 vs 11), phân tách đối chứng nước và hệ biến Y – X."),
        ("03", "6 Bước Kiểm định Thống kê", "Mô tả/Chuẩn → 2 nhóm & Bị chặn → ANOVA/Kruskal–Wallis → Hồi quy Tobit/OLS → Bảng chéo."),
        ("04", "Độ nhạy & Kết luận", "Kiểm chứng 6 kịch bản độ nhạy (LOSO 16 vòng, loại P04, nước/PBS) và hàm ý ứng dụng thực tế."),
    ]
    for (num, heading, desc), (cx, cy) in zip(cards2, [(0.45, 1.32), (6.80, 1.32), (0.45, 4.02), (6.80, 4.02)]):
        add_card(s2, cx, cy, 6.08, 2.45, fill_color=CARD_BG, border_color=BORDER_GRAY)
        nb = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx + 0.25), Inches(cy + 0.25), Inches(0.72), Inches(0.58))
        nb.adjustments[0] = 0.15
        nb.fill.solid()
        nb.fill.fore_color.rgb = HUST_RED
        nb.line.fill.background()
        tbn = s2.shapes.add_textbox(Inches(cx + 0.25), Inches(cy + 0.31), Inches(0.72), Inches(0.46))
        pn = tbn.text_frame.paragraphs[0]
        pn.alignment = PP_ALIGN.CENTER
        add_tnr_runs(pn, num, 17.0, WHITE, bold=True)

        tbc = s2.shapes.add_textbox(Inches(cx + 1.12), Inches(cy + 0.22), Inches(4.74), Inches(2.05))
        tfc = tbc.text_frame
        tfc.word_wrap = True
        add_tnr_runs(tfc.paragraphs[0], heading, 16.0, HUST_DARK, bold=True)
        pc = tfc.add_paragraph()
        pc.space_before = Pt(8)
        pc.line_spacing = 1.20
        add_tnr_runs(pc, desc, 13.0, CHARCOAL)

    # Slide 3: Khái niệm nền tảng
    s3 = slides[2]
    add_hust_header_and_number(s3, 3, "Phần 1 • Khái niệm nền", "PAW diệt khuẩn bằng độ axit và gốc oxy hóa (RONS), đo theo thang log_{10} CFU.")
    col3 = [
        ("1. PAW là gì?", BLUSH_BG, BORDER_RED, [
            ("Bản chất", "Nước thường được phóng điện plasma lạnh áp suất khí quyển (jet, DBD, gliding arc)."),
            ("Axit hóa", "pH nước giảm sâu xuống mức 2,0–3,5."),
            ("Sinh RONS", "Tạo H_{2}O_{2}, O_{3}, NO_{2}^{-}, NO_{3}^{-}; đẩy thế oxy hóa–khử ORP lên 500–600 mV."),
            ("Ưu điểm", "Không để lại dư lượng clo độc hại trên thực phẩm."),
        ]),
        ("2. Đọc hiểu log_{10} CFU", CARD_BG, BORDER_GRAY, [
            ("Lý do dùng log", "Mật độ vi khuẩn thường đạt hàng triệu tế bào (10^{6} CFU)."),
            ("Giảm 1 log_{10}", "Diệt 90% vi khuẩn (còn 1/10)."),
            ("Giảm 2 log_{10}", "Diệt 99% vi khuẩn (còn 1/100)."),
            ("Giảm ≥ 3 log_{10}", "Diệt ≥ 99,9% — mốc đạt hiệu quả khử nhiễm tốt."),
            ("Giảm 6 log_{10}", "Diệt 99,9999% (sạch gần như hoàn toàn)."),
        ]),
        ("3. Hai chế độ xử lý", CARD_BG, BORDER_GRAY, [
            ("Tại chỗ (In-situ)", "Vừa bật máy phóng điện vừa rửa mẫu; các gốc sống siêu ngắn được tạo mới liên tục."),
            ("Tạo sẵn (Off-site)", "Tạo bình PAW trước, tắt máy rồi mới mang đi ngâm rửa thực phẩm."),
            ("Hệ quả thực tế", "Dùng tạo sẵn dễ bị mất gốc ngắn hạn và bị dịch thịt/rau trung hòa."),
        ]),
    ]
    for idx, (ctitle, bgc, bdc, items) in enumerate(col3):
        cx = 0.45 + idx * 4.22
        add_card(s3, cx, 1.26, 4.00, 5.20, fill_color=bgc, border_color=bdc)
        tbh = s3.shapes.add_textbox(Inches(cx + 0.22), Inches(1.42), Inches(3.56), Inches(0.42))
        add_tnr_runs(tbh.text_frame.paragraphs[0], ctitle, 15.0, HUST_RED, bold=True)
        add_bullets(s3, cx + 0.22, 1.92, 3.56, 4.40, items, font_sz=12.4, space_between=9.0)

    # Slide 4: Đối tượng & Mục tiêu
    s4 = slides[3]
    add_hust_header_and_number(s4, 4, "Phần 1 • Đối tượng & Vấn đề", "Nghịch lý giữa ống nghiệm/tại chỗ (4–6 log_{10}) và thực phẩm rắn thật (0–1,6 log_{10}).")
    add_card(s4, 0.45, 1.26, 6.05, 2.22, fill_color=CARD_BG, border_color=BLUE_ACC, border_pt=1.5)
    add_bullets(
        s4, 0.68, 1.40, 5.60, 1.98,
        [
            ("Ống nghiệm / Tại chỗ", "Vi khuẩn bơi tự do trong nước sạch (huyền phù) hoặc vỏ trứng trơn đang phóng điện liên tục."),
            ("Hiệu quả thường thấy", "Đạt 3,0 đến >6,0 log_{10} CFU (diệt 99,9% đến 99,9999%)."),
        ],
        font_sz=12.5, space_between=10.0,
    )
    add_card(s4, 6.83, 1.26, 6.05, 2.22, fill_color=BLUSH_BG, border_color=HUST_RED, border_pt=1.5)
    add_bullets(
        s4, 7.06, 1.40, 5.60, 1.98,
        [
            ("Thực phẩm rắn tạo sẵn", "Thịt gà, cá chép, tôm, rau bina, giá đỗ, khoai tây có đạm, mỡ và khe nhám che chắn."),
            ("Hiệu quả thực tế", "Nhiều thử nghiệm tụt xuống còn −0,01 đến 1,60 log_{10} CFU/g."),
        ],
        font_sz=12.5, space_between=10.0,
    )
    add_card(s4, 0.45, 3.70, 12.43, 2.78, fill_color=CARD_BG, border_color=BORDER_GRAY)
    tbo4 = s4.shapes.add_textbox(Inches(0.68), Inches(3.84), Inches(11.95), Inches(0.40))
    add_tnr_runs(tbo4.text_frame.paragraphs[0], "Đối tượng nghiên cứu & 3 Mục tiêu cốt lõi (Phân tích Thứ cấp — Secondary Analysis)", 15.0, HUST_DARK, bold=True)
    add_bullets(
        s4, 0.68, 4.30, 11.95, 2.08,
        [
            ("Nguyên tắc dữ liệu", "Không tự bịa số liệu; chỉ khai thác số liệu thực nghiệm trích từ PDF gốc công bố Open Access (2016–2026)."),
            ("Mục tiêu 1", "Đo chính xác độ chênh hiệu quả diệt khuẩn giữa tầng Huyền phù/Tại chỗ và Thực phẩm rắn tạo sẵn."),
            ("Mục tiêu 2", "Kiểm chứng tầng rắn còn làm giảm hiệu lực khi giữ cố định pH, thời gian và 2 bài bị chặn LOD (P15, P21) hay không."),
        ],
        font_sz=12.4, space_between=8.0,
    )

    # Slide 5: Cách lấy mẫu & Làm sạch
    s5 = slides[4]
    add_hust_header_and_number(s5, 5, "Phần 2 • Cách lấy mẫu", "Quy trình lấy mẫu: Từ 40 bài báo OpenAlex sàng lọc còn 22 nghiên cứu độc lập sạch.")
    add_tnr_table(
        s5, 0.45, 1.24, 3.68,
        [
            ["Bước sàng lọc & Lấy mẫu", "Số bài", "Tiêu chí kiểm toán trực tiếp trên PDF gốc"],
            ["1. Truy vấn OpenAlex API (2 đợt)", "40 PDF", "Đợt 1: 26 bài PAW tổng quát (P01–P26); Đợt 2: 14 bài thực phẩm rắn (P27–P40). Loại huyết tương máu & tổng quan."],
            ["2. Loại bài không đạt chuẩn (DROP)", "−15 bài", "Phối hợp siêu âm/axit tannic (P34), đệm TRIS pH 7,3 (P36), cây trồng/nhện (P31, P39), thiếu bảng CFU (P40), trùng dữ liệu (P32)."],
            ["3. Tách bài chỉ làm nền (KEEP nền)", "−3 bài", "P03 (cận chung mô chuột), P13 (đếm nảy mầm ngày 7), P23 (mâu thuẫn pH nội bộ 3,10 vs 3,24)."],
            ["4. Kho định lượng sạch cuối cùng", "22 bài", "120 dòng điều kiện PAW đơn thuần; cân bằng 11 Huyền phù/Tại chỗ vs 11 Thực phẩm rắn; 16 bài đủ pH & thời gian."],
        ],
        [3.35, 1.15, 7.93], font_sz=11.0,
    )
    add_card(s5, 0.45, 5.12, 12.43, 1.38, fill_color=BLUSH_BG, border_color=BORDER_RED)
    tbh5 = s5.shapes.add_textbox(Inches(0.68), Inches(5.22), Inches(11.95), Inches(0.36))
    add_tnr_runs(tbh5.text_frame.paragraphs[0], "Quy tắc làm sạch dữ liệu trước khi chạy thống kê:", 13.0, HUST_RED, bold=True)
    add_bullets(
        s5, 0.68, 5.58, 11.95, 0.88,
        [
            ("Chống lặp giả & Sửa lỗi nguồn", "Mỗi bài chỉ lấy 1 đại diện ở cấp bài; bỏ 8 ô lỗi in nhầm Smooth skin (P02) & 1 số mô phỏng (P08)."),
            ("Minh bạch biến số", "Không mã hóa 'ND' thành 0; truy xuất Y 120/120 & X 118/120; bổ sung 20 phút tiếp xúc của P08 từ tr. 16."),
        ],
        font_sz=11.5, space_between=4.0,
    )

    # Slide 6: 2 Nhóm so sánh & Đối chứng
    s6 = slides[5]
    add_hust_header_and_number(s6, 6, "Phần 2 • 2 Nhóm & Đối chứng", "Thiết kế cân bằng 11 vs 11 bài và cách phân biệt hai loại đối chứng gốc.")
    add_card(s6, 0.45, 1.24, 6.05, 3.45, fill_color=CARD_BG, border_color=BLUE_ACC, border_pt=1.5)
    tbg1 = s6.shapes.add_textbox(Inches(0.68), Inches(1.36), Inches(5.60), Inches(0.38))
    add_tnr_runs(tbg1.text_frame.paragraphs[0], "Nhóm 1: Huyền phù lỏng / Tại chỗ (11 bài)", 14.5, BLUE_ACC, bold=True)
    add_bullets(
        s6, 0.68, 1.80, 5.60, 2.75,
        [
            ("9 bài Huyền phù lỏng", "Vi khuẩn bơi tự do trong ống nghiệm nước sạch (P01, P04, P08, P11, P14, P15, P20, P21, P26) — không có thịt/rau che chắn."),
            ("2 bài Rửa tại chỗ (In-situ)", "Vỏ trứng đặt ngay trong bồn đang phóng điện plasma (P05 = 3,63; P10 = 3,70 log_{10})."),
            ("Đặc điểm chung", "Điều kiện cấp RONS thuận lợi nhất; gồm 2 bài chạm trần phát hiện LOD (P15 ≥ 4,0; P21 > 6,0)."),
        ],
        font_sz=12.0, space_between=7.0,
    )
    add_card(s6, 6.83, 1.24, 6.05, 3.45, fill_color=BLUSH_BG, border_color=HUST_RED, border_pt=1.5)
    tbg2 = s6.shapes.add_textbox(Inches(7.06), Inches(1.36), Inches(5.60), Inches(0.38))
    add_tnr_runs(tbg2.text_frame.paragraphs[0], "Nhóm 2: Thực phẩm rắn Tạo sẵn Off-site (11 bài)", 14.5, HUST_RED, bold=True)
    add_bullets(
        s6, 7.06, 1.80, 5.60, 2.75,
        [
            ("3 bài Giàu đạm động vật", "Thịt gà P02 (0,18), phi-lê cá chép P33 (-0,01), tôm thẻ P35 (2,49 log_{10})."),
            ("6 bài Nông sản vi sinh tự nhiên", "Rau bina P06, váng đậu P24, rau mầm P27, giá đỗ P29, dâu tây P37, khoai tây P38 (0,84–1,60)."),
            ("2 bài Nông sản trơn gây nhiễm", "Dâu tây P28 (3,13) và xà lách P30 (3,46) — đều cấy vi khuẩn thuần + pH ≤ 2,8."),
        ],
        font_sz=12.0, space_between=7.0,
    )
    add_card(s6, 0.45, 4.90, 12.43, 1.58, fill_color=CARD_BG, border_color=BORDER_GRAY)
    tbc6 = s6.shapes.add_textbox(Inches(0.68), Inches(5.02), Inches(11.95), Inches(0.36))
    add_tnr_runs(tbc6.text_frame.paragraphs[0], "Phân biệt Đối chứng (Control) — Tách hiệu quả rửa trôi nước với diệt khuẩn PAW:", 13.0, CHARCOAL, bold=True)
    add_bullets(
        s6, 0.68, 5.40, 11.95, 1.00,
        [
            ("Đối chứng Nước vô trùng / PBS", "Hiệu quả thực so với rửa nước thường (7 vs 6 gồm P28; 7 vs 5 nghiêm ngặt loại P28 do P28 không tách riêng số đếm nước phút 15)."),
            ("Đối chứng Mẫu chưa rửa", "So thẳng với mẫu ban đầu trước rửa (P01, P04, P06, P15, P24, P29, P35, P38) — đã kiểm chứng tách riêng ở Bước 6."),
        ],
        font_sz=11.6, space_between=5.0,
    )

    # Slide 7: Biến số & Bước 0
    s7 = slides[6]
    add_hust_header_and_number(s7, 7, "Phần 2 • Biến số & Bước 0", "Hệ thống biến số nghiên cứu và Kiến trúc thống kê 2 tầng (chống lặp giả).")
    add_tnr_table(
        s7, 0.45, 1.24, 3.38,
        [
            ["Nhóm biến", "Tên biến & Đơn vị", "Vai trò trong mô hình thống kê"],
            ["Biến đầu ra (Y)", "Mức giảm vi sinh (log_{10} CFU/mL hoặc CFU/g); Cờ đạt ≥ 3 log_{10}; Cờ bị chặn LOD (δ=0 với P15, P21)", "Đo hiệu quả khử khuẩn liên tục (N=20 / N=22) và tỷ lệ đạt ngưỡng 99,9%."],
            ["Biến giải thích cấp bài (X)", "Tầng mẫu (Huyền phù/Tại chỗ vs Rắn off-site); Độ axit PAW (pH); Thời gian tiếp xúc (phút); Loại đối chứng", "Kiểm định 2 nhóm, 3 tầng và chạy hồi quy đa biến cấp bài (Tobit N=16, OLS N=14)."],
            ["Biến nội bài (P02, P05, P08, P10)", "H_{2}O_{2}, NO_{2}^{-}, NO_{3}^{-}, O_{3} (mg/L), ORP (mV), Số đầu phun, Thể tích nước (mL), Nhiệt độ, Độ dày thịt, Gram", "Giải thích cơ chế lý–hóa bên trong các thiết kế hoàn chỉnh (không gây lặp giả)."],
        ],
        [2.35, 5.25, 4.83], font_sz=11.0,
    )
    add_card(s7, 0.45, 4.84, 12.43, 1.64, fill_color=BLUSH_BG, border_color=BORDER_RED)
    tbb7 = s7.shapes.add_textbox(Inches(0.68), Inches(4.96), Inches(11.95), Inches(0.36))
    add_tnr_runs(tbb7.text_frame.paragraphs[0], "Bước 0 — Kiến trúc 2 tầng trước khi tính toán:", 13.5, HUST_RED, bold=True)
    add_bullets(
        s7, 0.68, 5.36, 11.95, 1.05,
        [
            ("Tầng 1 (Cấp nghiên cứu độc lập: N=20 & N=22)", "Mỗi bài báo = 1 quan sát độc lập → tránh P02 (36 dòng) và P10 (27 dòng) lấn át kết quả chung."),
            ("Tầng 2 (Cấp nội bài & Thăm dò)", "Phân tích ghép cặp, ANOVA và hóa lý ngay trên từng bài đủ bảng; bảng 117 điều kiện chỉ dùng làm thăm dò mô tả."),
        ],
        font_sz=12.0, space_between=6.0,
    )

    # Slide 8: Bước 1 — Mô tả & Chuẩn
    s8 = slides[7]
    add_hust_header_and_number(s8, 8, "Bước 1 • Mô tả & Chuẩn", "Trung vị đạt 2,745 log_{10} (N=20); dữ liệu chưa vi phạm chuẩn (Shapiro p = 0,400).")
    add_figure_zone(s8, FIG_DIR / "fig1_study_overview.png")
    add_card(s8, 8.42, 1.24, 4.46, 5.24, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb8h = s8.shapes.add_textbox(Inches(8.64), Inches(1.38), Inches(4.02), Inches(0.38))
    add_tnr_runs(tb8h.text_frame.paragraphs[0], "Kết quả Bước 1 (N=20 & N=22)", 14.5, HUST_RED, bold=True)
    add_bullets(
        s8, 8.64, 1.84, 4.02, 4.50,
        [
            ("Tập chính N=20 (không bị chặn)", "Trung bình 2,555 ± 1,730; Trung vị 2,745 (IQR = 2,498); biên độ −0,01 đến 6,00 log_{10}."),
            ("Kiểm định chuẩn & phương sai", "Shapiro–Wilk W = 0,952 (p = 0,400 > 0,05); Levene p = 0,563 → đủ chuẩn dùng kiểm định tham số."),
            ("Gộp cận dưới LOD (N=22)", "Trung bình 2,778 ± 1,822 (trung vị 3,065)."),
            ("Nhận xét nhanh Hình 1", "Nhóm đỏ (thực phẩm rắn) tụm ở nửa dưới; 9/11 bài nằm dưới đường nét đứt 3,0 log_{10}."),
        ],
        font_sz=12.2, space_between=10.0,
    )

    # Slide 9: Bước 2 — 2 nhóm & Bị chặn phải
    s9 = slides[8]
    add_hust_header_and_number(s9, 9, "Bước 2 • So sánh 2 nhóm", "Huyền phù/Tại chỗ vượt 2,313 log_{10} so với Thực phẩm rắn (Welch p = 0,0017; Log-Rank p = 0,0001).")
    add_figure_zone(s9, FIG_DIR / "fig2_two_group_comparisons.png")
    add_card(s9, 8.42, 1.24, 4.46, 5.24, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb9h = s9.shapes.add_textbox(Inches(8.64), Inches(1.38), Inches(4.02), Inches(0.38))
    add_tnr_runs(tb9h.text_frame.paragraphs[0], "Kết quả Bước 2", 14.5, HUST_RED, bold=True)
    add_bullets(
        s9, 8.64, 1.84, 4.02, 4.50,
        [
            ("Tập chính N=20 (9 vs 11)", "3,828 ± 1,501 vs 1,514 ± 1,111 log_{10}. Welch t = 3,842 (p = 0,0017); Mann–Whitney U = 87,0 (p = 0,0049)."),
            ("Kích thước hiệu ứng", "Cohen's d = 1,78; rank-biserial r = 0,76 (khác biệt thực tiễn rất lớn)."),
            ("Giữ 2 bài bị chặn LOD (N=22)", "Log-Rank χ^{2} = 14,90 (p = 0,0001); Peto–Prentice χ^{2} = 10,17 (p = 0,0014); Tobit 2 nhóm p = 3,44×10^{-6}."),
            ("Ghép cặp nội bài (Hình 2B)", "P02 (18 khối): E. coli > S. aureus ở 18/18 cặp (Wilcoxon p = 0,00019). P10: 2 jets > 1 jet (p = 0,0049)."),
        ],
        font_sz=12.0, space_between=9.5,
    )

    # Slide 10: Bước 3 — >= 3 nhóm (ANOVA & Kruskal-Wallis)
    s10 = slides[9]
    add_hust_header_and_number(s10, 10, "Bước 3 • ANOVA & Kruskal–Wallis", "Khác biệt 3 tầng có ý nghĩa (p = 0,0168); tương tác đầu phun × thể tích rất mạnh ở P10.")
    add_figure_zone(s10, FIG_DIR / "fig3_multigroup_anova.png")
    add_card(s10, 8.42, 1.24, 4.46, 5.24, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb10h = s10.shapes.add_textbox(Inches(8.64), Inches(1.38), Inches(4.02), Inches(0.38))
    add_tnr_runs(tb10h.text_frame.paragraphs[0], "Kết quả Bước 3", 14.5, HUST_RED, bold=True)
    add_bullets(
        s10, 8.64, 1.84, 4.02, 4.50,
        [
            ("Kruskal–Wallis 3 tầng cấp bài", "Tách riêng Huyền phù lỏng / Vỏ trứng tại chỗ / Rắn: H = 8,17 (p = 0,0168 trên N=20) và H = 10,16 (p = 0,0062 trên N=22)."),
            ("ANOVA 1 chiều P05 (Hình 3A)", "Thời gian rửa vỏ trứng (30–120 s): F(3,20) = 244,61 (p = 6,32×10^{-16}; bảo thủ n=3 vẫn p < 0,0001)."),
            ("Blocked 2-Way ANOVA P10 (Hình 3B)", "Tương tác Đầu phun × Thể tích đạt F(3,14) = 27,78 (p = 3,74×10^{-6}): 1 jet tụt về 0,04 log tại 1 L, 2 jets giữ ở 3,22 log."),
        ],
        font_sz=12.0, space_between=11.0,
    )

    # Slide 11: Bước 4 — Hồi quy đa biến (Tobit, OLS, LOSO)
    s11 = slides[10]
    add_hust_header_and_number(s11, 11, "Bước 4 • Hồi quy Đa biến", "Giữ cố định pH và thời gian, tầng thực phẩm rắn vẫn giảm −1,998 log_{10} (Tobit N=16, p = 0,0032).")
    add_figure_zone(s11, FIG_DIR / "fig7_censored_tobit_and_multivar.png")
    add_card(s11, 8.42, 1.24, 4.46, 5.24, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb11h = s11.shapes.add_textbox(Inches(8.64), Inches(1.38), Inches(4.02), Inches(0.38))
    add_tnr_runs(tb11h.text_frame.paragraphs[0], "Kết quả Bước 4", 14.5, HUST_RED, bold=True)
    add_bullets(
        s11, 8.64, 1.84, 4.02, 4.50,
        [
            ("Gaussian Tobit MLE (N=16, 7 rắn)", "LR χ^{2}(3) = 11,01 (p = 0,0117): hiệu chỉnh pH & thời gian cho β_{rắn} = −1,998 (Wald p = 0,0032). Bỏ P05 (N=15) giữ p = 0,0081."),
            ("OLS bỏ cận LOD (N=14)", "β_{rắn} = −1,720 (p = 0,0485; HC3 p = 0,0407); VIF ≤ 1,13; Shapiro p = 0,473; BP p = 0,748."),
            ("LOSO rút từng bài toàn kho", "Tobit (16 vòng): β_{rắn} trong [−2,331; −1,787], mọi Wald p ≤ 0,0148. OLS (14 vòng): giữ hạng 4."),
            ("Hồi quy nội bài P02 & P10", "P02 R^{2} = 0,908 (VIF=1,00); P10 2-jet R^{2} = 0,846 (H_{2}O_{2} p = 0,0029; thời gian p < 0,0001)."),
        ],
        font_sz=11.8, space_between=8.5,
    )

    # Slide 12: Bước 5 — Bảng chéo 2x2
    s12 = slides[11]
    add_hust_header_and_number(s12, 12, "Bước 5 • Bảng chéo 2×2", "Tỷ lệ đạt mốc diệt ≥ 99,9% (3 log_{10}) chênh 90,9% vs 18,2% (Fisher p = 0,0019).")
    add_figure_zone(s12, FIG_DIR / "fig6_threshold_3log_rates.png")
    add_card(s12, 8.42, 1.24, 4.46, 5.24, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb12h = s12.shapes.add_textbox(Inches(8.64), Inches(1.38), Inches(4.02), Inches(0.38))
    add_tnr_runs(tb12h.text_frame.paragraphs[0], "Kết quả Bước 5", 14.5, HUST_RED, bold=True)
    add_bullets(
        s12, 8.64, 1.84, 4.02, 4.50,
        [
            ("Cấp bài độc lập (N=22, Hình 6A)", "10/11 bài nhóm 1 đạt ≥ 3 log_{10} so với 2/11 bài thực phẩm rắn (Fisher p = 0,0019; χ^{2} = 11,73, p = 0,0006; V = 0,730)."),
            ("Đạt chuẩn kỳ vọng Chi-square", "Tần số kỳ vọng ô nhỏ nhất đạt đúng 5,00 (100% ô ≥ 5)."),
            ("2 ngoại lệ trong nhóm rắn", "P28 (dâu tây 3,13) & P30 (xà lách 3,46) đều là bề mặt trơn gây nhiễm pH ≤ 2,8; 0/9 bài rắn còn lại đạt mốc."),
            ("Thăm dò 68 ĐK (bỏ pH chuyển P05)", "20/20 ca đạt ≥ 3 log_{10} đều nằm ở pH < 3,5 (mô tả p = 0,0134)."),
        ],
        font_sz=12.0, space_between=9.0,
    )

    # Slide 13: Bước 6 — Độ nhạy & Kết luận
    s13 = slides[12]
    add_hust_header_and_number(s13, 13, "Bước 6 • Độ nhạy & Kết luận", "Kết luận giữ vững qua 6 kịch bản độ nhạy và mở ra 3 định hướng thực tiễn.")
    add_tnr_table(
        s13, 0.45, 1.24, 5.24,
        [
            ["Kịch bản kiểm tra độ nhạy (Bước 6)", "So sánh 2 nhóm / Hồi quy", "Fisher ≥ 3 log_{10}"],
            ["Chính không bị chặn (N=20: 9 vs 11)", "Welch 0,0017 | MW 0,0049", "0,0055 (8/9 vs 2/11)"],
            ["Loại bản thảo arXiv P04 (N=19)", "Welch 0,0037 | MW 0,0068", "0,0055 (7/8 vs 2/11)"],
            ["Đổi 4 ĐD (P02/P10/P28 APC/P30)", "Welch 0,0027 | MW 0,0049", "0,0045 (7/9 vs 1/11)"],
            ["Đổi 6 ĐD (+P08 5,30/P28 3,60/P38)", "Welch 0,0046 | MW 0,0078", "0,0216 (7/9 vs 2/11)"],
            ["Nước/PBS gồm P28 (7v6): 3,350 vs 1,578", "Welch 0,0444 | MW 0,0513", "0,1026 (6/7 vs 2/6)"],
            ["Nước/PBS bỏ P28 (7v5): 3,350 vs 1,268", "Welch 0,0292 | MW 0,0480", "0,0720 (6/7 vs 1/5)"],
            ["Tobit N=16 & LOSO 16 vòng", "β_{rắn} = −1,998 (p = 0,0032); LOSO p ≤ 0,0148", "N=22: 0,0019 (10/11 vs 2/11)"],
        ],
        [3.35, 2.58, 1.92], font_sz=10.3,
    )
    add_card(s13, 8.48, 1.24, 4.40, 5.24, fill_color=BLUSH_BG, border_color=BORDER_RED, border_pt=1.25)
    tb13h = s13.shapes.add_textbox(Inches(8.70), Inches(1.38), Inches(3.96), Inches(0.38))
    add_tnr_runs(tb13h.text_frame.paragraphs[0], "Kết luận & Hàm ý thực tiễn", 14.5, HUST_RED, bold=True)
    add_bullets(
        s13, 8.70, 1.84, 3.96, 4.50,
        [
            ("Không suy rộng mù quáng", "Hiệu quả ống nghiệm (3,83 log_{10}) giảm trung bình ~2,0 log_{10} khi gặp thực phẩm rắn tạo sẵn."),
            ("Điều kiện khả thi tạo sẵn", "Trong kho N=22, chỉ nông sản trơn gây nhiễm + PAW pH ≤ 2,8 đạt > 3 log_{10}."),
            ("Gợi ý cho thịt cá & vi sinh tự nhiên", "Ưu tiên thử nghiệm phóng điện tại chỗ (2 đầu phun) hoặc kết hợp vật lý thay vì PAW ngâm đơn thuần."),
        ],
        font_sz=12.0, space_between=11.0,
    )

    # Slide 14: Thank you (original template Slide 15)
    build_thankyou_slide(slides[13])

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    chk = Presentation(str(OUT_PPTX))
    assert len(chk.slides) == TOTAL_SLIDES, f"Expected {TOTAL_SLIDES}, got {len(chk.slides)}"
    print(f"Saved {OUT_PPTX} ({OUT_PPTX.stat().st_size // 1024} KB, {len(chk.slides)} slides)")


if __name__ == "__main__":
    main()
