"""Build 14-slide PAW report inside the official HUST template matching user's Slide 2-4 typography."""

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
    """Render plain text plus _{sub} and ^{sup} exclusively in Times New Roman with explicit Pt size."""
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
    """Add a rounded card rectangle backed cleanly against template graphics."""
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.adjustments[0] = 0.03
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    shp.line.color.rgb = border_color
    shp.line.width = Pt(border_pt)


def add_hust_header_and_number(
    slide,
    slide_num: int,
    title: str,
    title_sz: float = 24.0,
    title_color: RGBColor = HUST_RED,
) -> None:
    """Render single crisp Times New Roman header above crimson divider and footer page number."""
    tb_t = slide.shapes.add_textbox(Inches(0.45), Inches(0.36), Inches(12.43), Inches(0.64))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    add_tnr_runs(tf_t.paragraphs[0], title, title_sz, title_color, bold=True)

    rule = slide.shapes.add_connector(1, Inches(0.45), Inches(1.10), Inches(12.88), Inches(1.10))
    rule.line.color.rgb = HUST_RED
    rule.line.width = Pt(1.5)

    # Slide number right-aligned inside template's bottom crimson bar
    tb_num = slide.shapes.add_textbox(Inches(10.30), Inches(6.98), Inches(2.58), Inches(0.36))
    p_num = tb_num.text_frame.paragraphs[0]
    p_num.alignment = PP_ALIGN.RIGHT
    add_tnr_runs(p_num, f"Slide {slide_num} / {TOTAL_SLIDES}", 11.5, WHITE, bold=True)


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
    fill = OxmlElement("a:solidFill")
    srgb = OxmlElement("a:srgbClr")
    srgb.set("val", "FDF3F5" if is_hdr else "FFFFFF")
    fill.append(srgb)
    tcPr.insert(0, fill)


def add_tnr_table(
    slide,
    left: float,
    top: float,
    height: float,
    data: list[list[str]],
    col_widths: list[float],
    font_sz: float = 14.0,
    hdr_font_sz: float | None = None,
) -> None:
    """Add minimalist 3-line academic table formatted 100% in Times New Roman."""
    rows, cols = len(data), len(data[0])
    hdr_sz = hdr_font_sz if hdr_font_sz is not None else font_sz + 0.5
    shp = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(sum(col_widths)), Inches(height))
    tbl = shp.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)
    for r_i, row in enumerate(data):
        is_hdr = r_i == 0
        is_last = r_i == rows - 1
        top_w = 1.75 if is_hdr else None
        bot_w = 1.25 if is_hdr else (1.5 if is_last else None)
        row_sz = hdr_sz if is_hdr else font_sz
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_border_bottom_top(cell, top_pt=top_w, bottom_pt=bot_w, is_hdr=is_hdr)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            add_tnr_runs(p, val, row_sz, HUST_DARK if is_hdr else CHARCOAL, bold=is_hdr)


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str]],
    font_sz: float = 15.5,
    space_between: float = 6.0,
    line_spacing: float = 1.12,
) -> None:
    """Add bold-lead bullets exclusively in Times New Roman with explicit Pt sizes."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = Pt(0 if i == 0 else space_between)
        p.space_after = Pt(1.5)
        p.line_spacing = line_spacing
        add_tnr_runs(p, "▪  ", font_sz, HUST_RED, bold=True)
        if lead:
            add_tnr_runs(p, f"{lead}: ", font_sz, CHARCOAL, bold=True)
        add_tnr_runs(p, body, font_sz, CHARCOAL, bold=False)


def add_figure_zone(
    slide,
    fig_path: Path,
    left: float = 0.45,
    top: float = 1.24,
    max_w: float = 7.45,
    max_h: float = 5.32,
) -> None:
    """Embed PNG cleanly on left figure pane while preserving exact aspect ratio."""
    with Image.open(fig_path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    pw, ph = iw * scale, ih * scale
    py = top + max(0.0, (max_h - ph) * 0.35)
    px = left + max(0.0, (max_w - pw) * 0.5)
    slide.shapes.add_picture(str(fig_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))


def build_cover_slide(slide) -> None:
    """Customize original template Slide 3 (official HUST logo preserved) into Slide 1 Cover."""
    spTree = slide.shapes._spTree
    for sh in list(slide.shapes):
        if sh.shape_type == 13:  # Keep official HUST Picture 3 logo
            continue
        spTree.remove(sh._element)

    tb_tag = slide.shapes.add_textbox(Inches(0.45), Inches(1.50), Inches(8.20), Inches(0.42))
    add_tnr_runs(
        tb_tag.text_frame.paragraphs[0],
        "BÁO CÁO BÀI TẬP LỚN HỌC PHẦN: PHƯƠNG PHÁP THỐNG KÊ",
        15.0,
        HUST_RED,
        bold=True,
    )

    tb_title = slide.shapes.add_textbox(Inches(0.45), Inches(1.96), Inches(8.30), Inches(1.85))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    p_t.line_spacing = 1.15
    add_tnr_runs(
        p_t,
        "Đánh giá Hiệu quả Khử khuẩn của Nước Hoạt hóa Plasma (PAW) trong Bảo quản Thực phẩm",
        28.0,
        CHARCOAL,
        bold=True,
    )

    tb_sub = slide.shapes.add_textbox(Inches(0.45), Inches(3.84), Inches(7.90), Inches(0.90))
    tf_s = tb_sub.text_frame
    tf_s.word_wrap = True
    p_s = tf_s.paragraphs[0]
    p_s.line_spacing = 1.15
    add_tnr_runs(
        p_s,
        "Từ khái niệm nền, đối tượng – 2 nhóm đối chứng, lấy mẫu & biến số đến 6 bước kiểm định thống kê trên 22 nghiên cứu độc lập (120 điều kiện).",
        16.0,
        MUTED,
    )

    add_card(slide, 0.45, 4.84, 6.25, 1.76, fill_color=BLUSH_BG, border_color=BORDER_RED, border_pt=1.25)
    tb_m = slide.shapes.add_textbox(Inches(0.66), Inches(4.96), Inches(5.85), Inches(1.55))
    tf_m = tb_m.text_frame
    tf_m.word_wrap = True
    for i, ln in enumerate([
        "Sinh viên thực hiện: [Điền Họ và tên — MSSV — Lớp]",
        "Giảng viên hướng dẫn: [Điền Học vị, Họ tên Giảng viên]",
        "Đơn vị: Đại học Bách khoa Hà Nội (HUST)  |  2026",
    ]):
        pm = tf_m.paragraphs[0] if i == 0 else tf_m.add_paragraph()
        pm.space_before = Pt(0 if i == 0 else 7)
        add_tnr_runs(pm, ln, 14.5, CHARCOAL, bold=(i == 2))


def build_thankyou_slide(slide) -> None:
    """Customize original template Slide 15 (HUST campus art + wave) into Slide 14 Q&A."""
    spTree = slide.shapes._spTree
    for sh in list(slide.shapes):
        if sh.has_text_frame and "THANK YOU" in sh.text.upper():
            spTree.remove(sh._element)
        elif sh.is_placeholder:
            spTree.remove(sh._element)

    add_card(slide, 1.50, 1.28, 10.33, 3.10, fill_color=BLUSH_BG, border_color=HUST_RED, border_pt=1.5)
    tb = slide.shapes.add_textbox(Inches(1.80), Inches(1.56), Inches(9.73), Inches(2.60))
    tf = tb.text_frame
    tf.word_wrap = True

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    add_tnr_runs(p1, "TRÂN TRỌNG CẢM ƠN THẦY/CÔ VÀ CÁC BẠN!", 30.0, HUST_RED, bold=True)

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(14)
    add_tnr_runs(p2, "PHẦN HỎI ĐÁP & TRAO ĐỔI (Q&A)", 20.0, CHARCOAL, bold=True)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(16)
    p3.line_spacing = 1.20
    add_tnr_runs(
        p3,
        "Học phần Phương pháp Thống kê — Đại học Bách khoa Hà Nội (HUST)\nToàn bộ mã nguồn Python, 22 PDF gốc & biên bản kiểm toán: d:\\PPTK",
        15.0,
        MUTED,
    )

    tb_n = slide.shapes.add_textbox(Inches(10.30), Inches(0.28), Inches(2.58), Inches(0.36))
    p_n = tb_n.text_frame.paragraphs[0]
    p_n.alignment = PP_ALIGN.RIGHT
    add_tnr_runs(p_n, f"Slide {TOTAL_SLIDES} / {TOTAL_SLIDES}", 11.5, HUST_RED, bold=True)


def main() -> None:
    prs = Presentation(str(TPL_PATH))
    # Append 12 layout-7 content slides first so part names never collide
    content_layout = prs.slide_layouts[7]  # '2_Comparison' with official bottom HUST bar
    for _ in range(12):
        ns = prs.slides.add_slide(content_layout)
        strip_empty_placeholders(ns)

    # Remove unused original slides (keep original idx 2 = Cover, idx 14 = Thank You)
    for idx in range(14, -1, -1):
        if idx not in (2, 14):
            remove_slide_at(prs, idx)

    # Move Thank You slide to index 13
    sldIdLst = prs.slides._sldIdLst
    thank_el = list(sldIdLst)[1]
    sldIdLst.remove(thank_el)
    sldIdLst.append(thank_el)

    slides = list(prs.slides)
    assert len(slides) == TOTAL_SLIDES, f"Expected {TOTAL_SLIDES}, got {len(slides)}"

    # Slide 1: Cover
    build_cover_slide(slides[0])

    # Slide 2: Roadmap (exact user style anchor: 22pt crimson title, 18pt card headings, 16pt body)
    s2 = slides[1]
    add_hust_header_and_number(
        s2, 2,
        "Lộ trình 4 phần: Từ khái niệm nền tảng đến 6 bước kiểm định thống kê.",
        title_sz=22.0,
        title_color=HUST_RED,
    )
    cards2 = [
        ("01", "Khái niệm & Đối tượng", "Plasma lạnh & PAW là gì? Ý nghĩa thang đo log_{10} CFU, chế độ tại chỗ vs tạo sẵn và nghịch lý thực tế."),
        ("02", "Lấy mẫu, 2 Nhóm & Biến số", "Sàng lọc 40 bài báo còn 22 bài sạch (11 vs 11), phân tách đối chứng nước và hệ biến Y – X."),
        ("03", "6 Bước Kiểm định Thống kê", "Mô tả/Chuẩn → 2 nhóm & Bị chặn → ANOVA/Kruskal–Wallis → Hồi quy Tobit/OLS → Bảng chéo."),
        ("04", "Độ nhạy & Kết luận", "Kiểm chứng 6 kịch bản độ nhạy (LOSO 16 vòng, loại P04, nước/PBS) và hàm ý ứng dụng thực tế."),
    ]
    for (num, heading, desc), (cx, cy) in zip(cards2, [(0.45, 1.30), (6.80, 1.30), (0.45, 4.02), (6.80, 4.02)]):
        add_card(s2, cx, cy, 6.08, 2.48, fill_color=CARD_BG, border_color=BORDER_GRAY)
        nb = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx + 0.25), Inches(cy + 0.25), Inches(0.74), Inches(0.60))
        nb.adjustments[0] = 0.15
        nb.fill.solid()
        nb.fill.fore_color.rgb = HUST_RED
        nb.line.fill.background()
        tbn = s2.shapes.add_textbox(Inches(cx + 0.25), Inches(cy + 0.30), Inches(0.74), Inches(0.48))
        pn = tbn.text_frame.paragraphs[0]
        pn.alignment = PP_ALIGN.CENTER
        add_tnr_runs(pn, num, 18.0, WHITE, bold=True)

        tbc = s2.shapes.add_textbox(Inches(cx + 1.12), Inches(cy + 0.20), Inches(4.74), Inches(2.10))
        tfc = tbc.text_frame
        tfc.word_wrap = True
        add_tnr_runs(tfc.paragraphs[0], heading, 18.0, HUST_DARK, bold=True)
        pc = tfc.add_paragraph()
        pc.space_before = Pt(8)
        pc.line_spacing = 1.18
        add_tnr_runs(pc, desc, 16.0, CHARCOAL)

    # Slide 3: Phần 1 • Khái niệm nền
    s3 = slides[2]
    add_hust_header_and_number(s3, 3, "PHẦN 1 • KHÁI NIỆM NỀN")
    col3 = [
        ("1. PAW là gì?", BLUSH_BG, BORDER_RED, [
            ("Bản chất", "Nước phóng điện plasma lạnh (jet, DBD, gliding arc)."),
            ("Axit hóa", "pH nước giảm sâu xuống mức 2,0–3,5."),
            ("Sinh RONS", "Tạo H_{2}O_{2}, O_{3}, NO_{2}^{-}, NO_{3}^{-}; ORP 500–600 mV."),
            ("Ưu điểm", "Không để lại dư lượng clo độc hại trên thực phẩm."),
        ]),
        ("2. Thang log_{10} CFU", CARD_BG, BORDER_GRAY, [
            ("Lý do dùng log", "Mật độ vi khuẩn thường đạt 10^{6} CFU."),
            ("Giảm 1 log_{10}", "Diệt 90% vi khuẩn (còn 1/10)."),
            ("Giảm 2 log_{10}", "Diệt 99% vi khuẩn (còn 1/100)."),
            ("Giảm ≥ 3 log_{10}", "Diệt ≥ 99,9% — mốc khử nhiễm tốt."),
            ("Giảm 6 log_{10}", "Diệt 99,9999% (gần như sạch hoàn toàn)."),
        ]),
        ("3. Hai chế độ xử lý", CARD_BG, BORDER_GRAY, [
            ("Tại chỗ (In-situ)", "Vừa phóng điện vừa rửa; gốc ngắn hạn sinh liên tục."),
            ("Tạo sẵn (Off-site)", "Tạo bình PAW trước rồi mới mang đi ngâm thực phẩm."),
            ("Hệ quả thực tế", "PAW tạo sẵn mất gốc ngắn hạn và bị dịch thịt/rau trung hòa."),
        ]),
    ]
    for idx, (ctitle, bgc, bdc, items) in enumerate(col3):
        cx = 0.45 + idx * 4.22
        add_card(s3, cx, 1.24, 4.00, 5.34, fill_color=bgc, border_color=bdc)
        tbh = s3.shapes.add_textbox(Inches(cx + 0.18), Inches(1.38), Inches(3.64), Inches(0.42))
        add_tnr_runs(tbh.text_frame.paragraphs[0], ctitle, 18.0, HUST_RED, bold=True)
        add_bullets(s3, cx + 0.18, 1.86, 3.64, 4.62, items, font_sz=16.0, space_between=7.0, line_spacing=1.12)

    # Slide 4: Phần 1 • Đối tượng & Vấn đề
    s4 = slides[3]
    add_hust_header_and_number(s4, 4, "PHẦN 1 • ĐỐI TƯỢNG & VẤN ĐỀ")
    add_card(s4, 0.45, 1.24, 6.05, 2.24, fill_color=CARD_BG, border_color=BLUE_ACC, border_pt=1.5)
    tb4l = s4.shapes.add_textbox(Inches(0.66), Inches(1.34), Inches(5.64), Inches(0.40))
    add_tnr_runs(tb4l.text_frame.paragraphs[0], "Ống nghiệm / Tại chỗ (In-situ)", 18.0, BLUE_ACC, bold=True)
    add_bullets(
        s4, 0.66, 1.78, 5.64, 1.64,
        [
            ("Môi trường", "Vi khuẩn bơi tự do trong nước hoặc vỏ trứng trơn đang phóng điện."),
            ("Hiệu quả", "Đạt 3,0 đến >6,0 log_{10} CFU (diệt 99,9%–99,9999%)."),
        ],
        font_sz=16.0, space_between=6.0, line_spacing=1.12,
    )
    add_card(s4, 6.83, 1.24, 6.05, 2.24, fill_color=BLUSH_BG, border_color=HUST_RED, border_pt=1.5)
    tb4r = s4.shapes.add_textbox(Inches(7.04), Inches(1.34), Inches(5.64), Inches(0.40))
    add_tnr_runs(tb4r.text_frame.paragraphs[0], "Thực phẩm rắn tạo sẵn (Off-site)", 18.0, HUST_RED, bold=True)
    add_bullets(
        s4, 7.04, 1.78, 5.64, 1.64,
        [
            ("Môi trường", "Thịt gà, cá, tôm, rau bina, giá đỗ, khoai tây có đạm, mỡ, khe nhám."),
            ("Hiệu quả", "Nhiều thử nghiệm tụt còn −0,01 đến 1,60 log_{10} CFU/g."),
        ],
        font_sz=16.0, space_between=6.0, line_spacing=1.12,
    )
    add_card(s4, 0.45, 3.66, 12.43, 2.92, fill_color=CARD_BG, border_color=BORDER_GRAY)
    tbo4 = s4.shapes.add_textbox(Inches(0.66), Inches(3.80), Inches(12.00), Inches(0.42))
    add_tnr_runs(tbo4.text_frame.paragraphs[0], "Đối tượng nghiên cứu & Mục tiêu cốt lõi (Phân tích thứ cấp)", 18.0, HUST_DARK, bold=True)
    add_bullets(
        s4, 0.66, 4.28, 12.00, 2.22,
        [
            ("Nguyên tắc dữ liệu", "Không tự bịa số liệu; trích xuất trực tiếp từ PDF gốc Open Access (2016–2026)."),
            ("Mục tiêu 1", "Đo độ chênh hiệu quả diệt khuẩn giữa tầng Huyền phù/Tại chỗ và Thực phẩm rắn tạo sẵn."),
            ("Mục tiêu 2", "Kiểm chứng tác động tầng rắn khi giữ cố định pH, thời gian và 2 bài bị chặn LOD (P15, P21)."),
        ],
        font_sz=16.0, space_between=7.0, line_spacing=1.14,
    )

    # Slide 5: Phần 2 • Cách lấy mẫu & Làm sạch
    s5 = slides[4]
    add_hust_header_and_number(s5, 5, "PHẦN 2 • CÁCH LẤY MẪU & LÀM SẠCH")
    add_tnr_table(
        s5, 0.45, 1.24, 3.62,
        [
            ["Bước sàng lọc & Lấy mẫu", "Số bài", "Tiêu chí kiểm toán trực tiếp trên PDF gốc"],
            ["1. Truy vấn OpenAlex API", "40 PDF", "Đợt 1: 26 bài PAW tổng quát (P01–P26); Đợt 2: 14 bài rắn (P27–P40). Loại tổng quan & y học."],
            ["2. Loại bài không đạt chuẩn", "−15 bài", "Phối hợp siêu âm/tannic (P34), đệm TRIS pH 7,3 (P36), cây/nhện (P31, P39), thiếu bảng (P40), trùng (P32)."],
            ["3. Tách bài chỉ làm nền", "−3 bài", "P03 (mô chuột), P13 (đếm nảy mầm ngày 7), P23 (mâu thuẫn pH nội bộ 3,10 vs 3,24)."],
            ["4. Kho định lượng sạch", "22 bài", "120 điều kiện PAW đơn thuần; cân bằng 11 vs 11 bài; 16 bài đủ cả pH và thời gian."],
        ],
        [3.00, 1.18, 8.25], font_sz=14.0, hdr_font_sz=14.5,
    )
    add_card(s5, 0.45, 4.98, 12.43, 1.60, fill_color=BLUSH_BG, border_color=BORDER_RED)
    tbh5 = s5.shapes.add_textbox(Inches(0.66), Inches(5.06), Inches(12.00), Inches(0.40))
    add_tnr_runs(tbh5.text_frame.paragraphs[0], "Quy tắc làm sạch dữ liệu trước khi chạy thống kê:", 17.5, HUST_RED, bold=True)
    add_bullets(
        s5, 0.66, 5.48, 12.00, 1.05,
        [
            ("Chống lặp giả & Sửa nguồn", "Mỗi bài lấy 1 đại diện; bỏ 8 ô lỗi in nhầm Smooth skin (P02) & 1 số mô phỏng (P08)."),
            ("Minh bạch biến số", "Không mã hóa 'ND' = 0; truy xuất Y 120/120 & X 118/120; bổ sung 20 phút của P08 (tr. 16)."),
        ],
        font_sz=15.5, space_between=4.0, line_spacing=1.12,
    )

    # Slide 6: Phần 2 • 2 Nhóm so sánh & Đối chứng
    s6 = slides[5]
    add_hust_header_and_number(s6, 6, "PHẦN 2 • 2 NHÓM SO SÁNH & ĐỐI CHỨNG")
    add_card(s6, 0.45, 1.24, 6.05, 3.46, fill_color=CARD_BG, border_color=BLUE_ACC, border_pt=1.5)
    tbg1 = s6.shapes.add_textbox(Inches(0.66), Inches(1.36), Inches(5.64), Inches(0.42))
    add_tnr_runs(tbg1.text_frame.paragraphs[0], "Nhóm 1: Huyền phù / Tại chỗ (11 bài)", 18.0, BLUE_ACC, bold=True)
    add_bullets(
        s6, 0.66, 1.84, 5.64, 2.78,
        [
            ("9 bài Huyền phù lỏng", "Vi khuẩn bơi tự do (P01, P04, P08, P11, P14, P15, P20, P21, P26) — không có thịt/rau che chắn."),
            ("2 bài Rửa tại chỗ", "Vỏ trứng đặt ngay trong bồn phóng điện (P05 = 3,63; P10 = 3,70 log_{10})."),
            ("Đặc điểm chung", "Cấp RONS thuận lợi; gồm 2 bài chạm trần LOD (P15 ≥ 4,0; P21 > 6,0)."),
        ],
        font_sz=15.5, space_between=6.0, line_spacing=1.12,
    )
    add_card(s6, 6.83, 1.24, 6.05, 3.46, fill_color=BLUSH_BG, border_color=HUST_RED, border_pt=1.5)
    tbg2 = s6.shapes.add_textbox(Inches(7.04), Inches(1.36), Inches(5.64), Inches(0.42))
    add_tnr_runs(tbg2.text_frame.paragraphs[0], "Nhóm 2: Thực phẩm rắn Tạo sẵn (11 bài)", 18.0, HUST_RED, bold=True)
    add_bullets(
        s6, 7.04, 1.84, 5.64, 2.78,
        [
            ("3 bài Giàu đạm động vật", "Thịt gà P02 (0,18), cá chép P33 (−0,01), tôm thẻ P35 (2,49 log_{10})."),
            ("6 bài Nông sản tự nhiên", "Rau bina P06, váng đậu P24, rau mầm P27, giá P29, dâu P37, khoai P38 (0,84–1,60)."),
            ("2 bài Nông sản trơn nhiễm", "Dâu tây P28 (3,13) & xà lách P30 (3,46) — cấy thuần + PAW pH ≤ 2,8."),
        ],
        font_sz=15.5, space_between=6.0, line_spacing=1.12,
    )
    add_card(s6, 0.45, 4.84, 12.43, 1.74, fill_color=CARD_BG, border_color=BORDER_GRAY)
    tbc6 = s6.shapes.add_textbox(Inches(0.66), Inches(4.92), Inches(12.00), Inches(0.40))
    add_tnr_runs(tbc6.text_frame.paragraphs[0], "Phân biệt 2 loại Đối chứng (Control) gốc:", 17.5, CHARCOAL, bold=True)
    add_bullets(
        s6, 0.66, 5.34, 12.00, 1.18,
        [
            ("Đối chứng Nước / PBS", "Hiệu quả thực so với rửa nước (7 vs 6 gồm P28; 7 vs 5 nghiêm ngặt loại P28 do thiếu số đếm nước phút 15)."),
            ("Đối chứng Mẫu chưa rửa", "So thẳng với mật độ ban đầu trước rửa (P01, P04, P06, P15, P24, P29, P35, P38) — tách kiểm chứng ở Bước 6."),
        ],
        font_sz=15.5, space_between=4.0, line_spacing=1.12,
    )

    # Slide 7: Phần 2 • Hệ biến số & Kiến trúc 2 tầng
    s7 = slides[6]
    add_hust_header_and_number(s7, 7, "PHẦN 2 • HỆ BIẾN SỐ & KIẾN TRÚC 2 TẦNG")
    add_tnr_table(
        s7, 0.45, 1.24, 3.48,
        [
            ["Nhóm biến", "Tên biến & Đơn vị", "Vai trò trong mô hình"],
            ["Biến đầu ra (Y)", "Mức giảm (log_{10} CFU/mL hoặc g); Cờ đạt ≥ 3 log_{10}; Cờ LOD (δ=0 với P15, P21)", "Đo hiệu quả liên tục (N=20 / N=22) và tỷ lệ đạt 99,9%."],
            ["Biến giải thích (X)", "Tầng mẫu (Huyền phù/Tại chỗ vs Rắn); pH; Thời gian (phút); Đối chứng", "Kiểm định 2 nhóm, 3 tầng và hồi quy đa biến (Tobit, OLS)."],
            ["Biến nội bài", "H_{2}O_{2}, NO_{2}^{-}, NO_{3}^{-}, O_{3} (mg/L), ORP (mV), Số đầu phun, Thể tích, Độ dày, Gram", "Giải thích cơ chế lý–hóa bên trong P02, P05, P08, P10."],
        ],
        [2.35, 5.55, 4.53], font_sz=14.0, hdr_font_sz=14.5,
    )
    add_card(s7, 0.45, 4.84, 12.43, 1.74, fill_color=BLUSH_BG, border_color=BORDER_RED)
    tbb7 = s7.shapes.add_textbox(Inches(0.66), Inches(4.92), Inches(12.00), Inches(0.42))
    add_tnr_runs(tbb7.text_frame.paragraphs[0], "Bước 0 — Kiến trúc thống kê 2 tầng (chống lặp giả):", 18.0, HUST_RED, bold=True)
    add_bullets(
        s7, 0.66, 5.38, 12.00, 1.15,
        [
            ("Tầng 1 (Cấp nghiên cứu: N=20 & N=22)", "Mỗi bài = 1 quan sát độc lập → tránh P02 (36 dòng) và P10 (27 dòng) lấn át kết quả."),
            ("Tầng 2 (Nội bài & Thăm dò)", "Ghép cặp, ANOVA, hồi quy ngay trên bài đủ bảng; tập 117 dòng chỉ dùng mô tả thăm dò."),
        ],
        font_sz=15.5, space_between=5.0, line_spacing=1.12,
    )

    # Slide 8: Bước 1 — Mô tả & Chuẩn
    s8 = slides[7]
    add_hust_header_and_number(s8, 8, "PHẦN 3 • BƯỚC 1: MÔ TẢ & KIỂM ĐỊNH CHUẨN")
    add_figure_zone(s8, FIG_DIR / "fig1_study_overview.png")
    add_card(s8, 8.05, 1.24, 4.83, 5.32, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb8h = s8.shapes.add_textbox(Inches(8.24), Inches(1.38), Inches(4.45), Inches(0.42))
    add_tnr_runs(tb8h.text_frame.paragraphs[0], "Kết quả Bước 1 (N=20 & N=22)", 18.0, HUST_RED, bold=True)
    add_bullets(
        s8, 8.24, 1.88, 4.45, 4.56,
        [
            ("Tập chính (N=20)", "TB 2,555 ± 1,730; trung vị 2,745 (IQR 2,498); từ −0,01 đến 6,00 log_{10}."),
            ("Độ chuẩn & phương sai", "Shapiro W = 0,952 (p = 0,400); Levene p = 0,563 → đủ chuẩn kiểm định tham số."),
            ("Gộp cận dưới LOD (N=22)", "TB 2,778 ± 1,822; trung vị 3,065 log_{10}."),
            ("Nhận xét Hình 1", "Nhóm thực phẩm rắn (đỏ) tụm ở nửa dưới; 9/11 bài dưới mốc 3,0 log_{10}."),
        ],
        font_sz=15.0, space_between=8.0, line_spacing=1.12,
    )

    # Slide 9: Bước 2 — 2 nhóm & Bị chặn phải
    s9 = slides[8]
    add_hust_header_and_number(s9, 9, "PHẦN 3 • BƯỚC 2: SO SÁNH 2 NHÓM & BỊ CHẶN")
    add_figure_zone(s9, FIG_DIR / "fig2_two_group_comparisons.png")
    add_card(s9, 8.05, 1.24, 4.83, 5.32, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb9h = s9.shapes.add_textbox(Inches(8.24), Inches(1.38), Inches(4.45), Inches(0.42))
    add_tnr_runs(tb9h.text_frame.paragraphs[0], "Kết quả Bước 2", 18.0, HUST_RED, bold=True)
    add_bullets(
        s9, 8.24, 1.88, 4.45, 4.56,
        [
            ("N=20 (9 vs 11)", "3,828 ± 1,501 vs 1,514 ± 1,111; Welch t = 3,842 (p = 0,0017); MW U = 87,0 (p = 0,0049)."),
            ("Kích thước hiệu ứng", "Cohen's d = 1,78; rank-biserial r = 0,76 (khác biệt thực tiễn rất lớn)."),
            ("Giữ 2 bài LOD (N=22)", "Log-Rank χ^{2} = 14,90 (p = 0,0001); Peto–Prentice p = 0,0014; Tobit p = 3,44×10^{-6}."),
            ("Ghép cặp (Hình 2B)", "P02: 18/18 cặp E. coli > S. aureus (p = 0,00019); P10: 2 jets > 1 jet (p = 0,0049)."),
        ],
        font_sz=15.0, space_between=7.0, line_spacing=1.12,
    )

    # Slide 10: Bước 3 — ANOVA & Kruskal-Wallis
    s10 = slides[9]
    add_hust_header_and_number(s10, 10, "PHẦN 3 • BƯỚC 3: ANOVA & KRUSKAL–WALLIS")
    add_figure_zone(s10, FIG_DIR / "fig3_multigroup_anova.png")
    add_card(s10, 8.05, 1.24, 4.83, 5.32, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb10h = s10.shapes.add_textbox(Inches(8.24), Inches(1.38), Inches(4.45), Inches(0.42))
    add_tnr_runs(tb10h.text_frame.paragraphs[0], "Kết quả Bước 3", 18.0, HUST_RED, bold=True)
    add_bullets(
        s10, 8.24, 1.88, 4.45, 4.56,
        [
            ("Kruskal–Wallis 3 tầng", "Tách Huyền phù / Tại chỗ / Rắn: H = 8,17 (p = 0,0168, N=20); H = 10,16 (p = 0,0062, N=22)."),
            ("ANOVA 1 chiều P05 (3A)", "Thời gian rửa vỏ trứng (30–120 s): F(3,20) = 244,61 (p = 6,32×10^{-16}; n=3 vẫn p < 0,0001)."),
            ("2-Way ANOVA P10 (3B)", "Tương tác Đầu phun × Thể tích F(3,14) = 27,78 (p = 3,74×10^{-6}): 1 L tụt 0,04 vs 3,22 log."),
        ],
        font_sz=15.0, space_between=9.5, line_spacing=1.12,
    )

    # Slide 11: Bước 4 — Hồi quy đa biến (Tobit, OLS, LOSO)
    s11 = slides[10]
    add_hust_header_and_number(s11, 11, "PHẦN 3 • BƯỚC 4: HỒI QUY ĐA BIẾN (TOBIT & OLS)")
    add_figure_zone(s11, FIG_DIR / "fig7_censored_tobit_and_multivar.png")
    add_card(s11, 8.05, 1.24, 4.83, 5.32, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb11h = s11.shapes.add_textbox(Inches(8.24), Inches(1.38), Inches(4.45), Inches(0.42))
    add_tnr_runs(tb11h.text_frame.paragraphs[0], "Kết quả Bước 4", 18.0, HUST_RED, bold=True)
    add_bullets(
        s11, 8.24, 1.88, 4.45, 4.56,
        [
            ("Tobit MLE (N=16, 7 rắn)", "LR χ^{2}(3) = 11,01 (p = 0,0117); β_{rắn} = −1,998 (p = 0,0032); bỏ P05 giữ p = 0,0081."),
            ("OLS bỏ LOD (N=14)", "β_{rắn} = −1,720 (p = 0,0485; HC3 p = 0,0407); VIF ≤ 1,13; Shapiro p = 0,473; BP p = 0,748."),
            ("LOSO 16 vòng Tobit", "β_{rắn} trong [−2,331; −1,787], mọi Wald p ≤ 0,0148."),
            ("Nội bài P02 & P10", "P02 R^{2} = 0,908; P10 2-jet R^{2} = 0,846 (H_{2}O_{2} p = 0,0029; t p < 0,0001)."),
        ],
        font_sz=15.0, space_between=7.0, line_spacing=1.12,
    )

    # Slide 12: Bước 5 — Bảng chéo 2x2
    s12 = slides[11]
    add_hust_header_and_number(s12, 12, "PHẦN 3 • BƯỚC 5: BẢNG CHÉO 2×2 (MỐC 3 LOG_{10})")
    add_figure_zone(s12, FIG_DIR / "fig6_threshold_3log_rates.png")
    add_card(s12, 8.05, 1.24, 4.83, 5.32, fill_color=WHITE, border_color=BORDER_GRAY, border_pt=1.25)
    tb12h = s12.shapes.add_textbox(Inches(8.24), Inches(1.38), Inches(4.45), Inches(0.42))
    add_tnr_runs(tb12h.text_frame.paragraphs[0], "Kết quả Bước 5", 18.0, HUST_RED, bold=True)
    add_bullets(
        s12, 8.24, 1.88, 4.45, 4.56,
        [
            ("Cấp bài (N=22, 6A)", "10/11 (90,9%) vs 2/11 (18,2%); Fisher p = 0,0019; χ^{2} = 11,73 (p = 0,0006); V = 0,730."),
            ("Đạt chuẩn Chi-square", "Tần số kỳ vọng ô nhỏ nhất = 5,00 (100% ô ≥ 5)."),
            ("2 ngoại lệ nhóm rắn", "P28 (3,13) & P30 (3,46) đều bề mặt trơn + pH ≤ 2,8; 0/9 bài rắn còn lại đạt mốc."),
            ("Thăm dò 68 ĐK (bỏ P05)", "20/20 ca đạt ≥ 3 log_{10} đều ở pH < 3,5 (p = 0,0134)."),
        ],
        font_sz=15.0, space_between=7.0, line_spacing=1.12,
    )

    # Slide 13: Bước 6 — Độ nhạy & Kết luận
    s13 = slides[12]
    add_hust_header_and_number(s13, 13, "PHẦN 4 • BƯỚC 6: ĐỘ NHẠY & KẾT LUẬN")
    add_tnr_table(
        s13, 0.45, 1.24, 5.32,
        [
            ["Kịch bản độ nhạy (Bước 6)", "2 nhóm / Hồi quy", "Fisher ≥ 3 log_{10}"],
            ["Chính không bị chặn (N=20)", "Welch 0,0017 | MW 0,0049", "0,0055 (8/9 vs 2/11)"],
            ["Loại bản thảo arXiv P04 (N=19)", "Welch 0,0037 | MW 0,0068", "0,0055 (7/8 vs 2/11)"],
            ["Đổi 4 ĐD (P02/P10/P28 APC/P30)", "Welch 0,0027 | MW 0,0049", "0,0045 (7/9 vs 1/11)"],
            ["Đổi 6 ĐD (+P08/P28 3,60/P38)", "Welch 0,0046 | MW 0,0078", "0,0216 (7/9 vs 2/11)"],
            ["Nước/PBS gồm P28 (7v6)", "Welch 0,0444 | MW 0,0513", "0,1026 (6/7 vs 2/6)"],
            ["Nước/PBS bỏ P28 (7v5)", "Welch 0,0292 | MW 0,0480", "0,0720 (6/7 vs 1/5)"],
            ["Tobit N=16 & LOSO 16 vòng", "β_{rắn}=−1,998 (0,0032); LOSO ≤ 0,0148", "N=22: 0,0019 (10/11 vs 2/11)"],
        ],
        [3.00, 2.55, 1.90], font_sz=12.5, hdr_font_sz=13.0,
    )
    add_card(s13, 8.08, 1.24, 4.80, 5.32, fill_color=BLUSH_BG, border_color=BORDER_RED, border_pt=1.25)
    tb13h = s13.shapes.add_textbox(Inches(8.26), Inches(1.38), Inches(4.44), Inches(0.42))
    add_tnr_runs(tb13h.text_frame.paragraphs[0], "Kết luận & Hàm ý thực tiễn", 18.0, HUST_RED, bold=True)
    add_bullets(
        s13, 8.26, 1.88, 4.44, 4.56,
        [
            ("Không suy rộng mù quáng", "Hiệu quả ống nghiệm (3,83 log_{10}) giảm ~2,0 log_{10} trên thực phẩm rắn tạo sẵn."),
            ("Điều kiện khả thi tạo sẵn", "Trong N=22, chỉ nông sản trơn gây nhiễm + PAW pH ≤ 2,8 đạt > 3 log_{10}."),
            ("Gợi ý cho thịt cá", "Ưu tiên phóng điện tại chỗ (2 đầu phun) hoặc kết hợp vật lý thay vì ngâm PAW đơn thuần."),
        ],
        font_sz=15.0, space_between=9.0, line_spacing=1.14,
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
