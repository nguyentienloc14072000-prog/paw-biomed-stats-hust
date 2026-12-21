"""Build a publication-grade A1 Portrait (594 x 841 mm) academic research poster
for the PAW secondary analysis project using the official HUST logo and real
300-DPI matplotlib figures (zero AI illustrations / zero decorative clutter).
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "output" / "figures"
LOGO_PATH = ROOT / "reports" / "templates" / "hust_logo_official.png"
OUT_PPTX = ROOT / "reports" / "poster_PAW_A1_HUST.pptx"

# Official A1 Portrait dimensions: 594 mm x 841 mm
PAGE_W = Inches(594 / 25.4)  # 23.386 in
PAGE_H = Inches(841 / 25.4)  # 33.110 in

# Minimal, strict academic palette aligned with HUST 2026 identity
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CRIMSON = RGBColor(0xB5, 0x19, 0x23)
NAVY = RGBColor(0x1F, 0x4E, 0x78)
INK = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x52, 0x60, 0x6D)
RULE = RGBColor(0xCB, 0xD2, 0xD9)
RULE_LIGHT = RGBColor(0xE4, 0xE7, 0xEB)
TINT = RGBColor(0xF7, 0xF8, 0xFA)
FONT = "Lato"


def add_rect(slide, x, y, w, h, fill_color):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    shp.line.fill.background()
    return shp


def add_tb(slide, x, y, w, h, paragraphs, anchor=MSO_ANCHOR.TOP, ml=0.0, mr=0.0, mt=0.0, mb=0.0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(ml)
    tf.margin_right = Inches(mr)
    tf.margin_top = Inches(mt)
    tf.margin_bottom = Inches(mb)
    for idx, pspec in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = pspec.get("align", PP_ALIGN.LEFT)
        p.space_before = Pt(pspec.get("space_before", 0))
        p.space_after = Pt(pspec.get("space_after", 4))
        p.line_spacing = pspec.get("line_spacing", 1.22)
        for run_spec in pspec["runs"]:
            r = p.add_run()
            r.text = run_spec["text"]
            r.font.name = FONT
            r.font.size = Pt(run_spec.get("size", 16))
            r.font.bold = run_spec.get("bold", False)
            r.font.italic = run_spec.get("italic", False)
            r.font.color.rgb = run_spec.get("color", INK)
    return tb


def p(text, size=16, color=INK, bold=False, italic=False, align=PP_ALIGN.LEFT, space_after=4, space_before=0, line_spacing=1.22):
    return {
        "align": align,
        "space_after": space_after,
        "space_before": space_before,
        "line_spacing": line_spacing,
        "runs": [{"text": text, "size": size, "color": color, "bold": bold, "italic": italic}],
    }


def add_section_header(slide, x, y, w, title, color=CRIMSON):
    add_rect(slide, x, y, w, 0.045, color)
    add_tb(slide, x, y + 0.12, w, 0.48, [
        p(title, size=20, color=color, bold=True, space_after=0, line_spacing=1.05)
    ])


def add_picture_fit(slide, path: Path, x, y, max_w, max_h, border=False):
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    fw, fh = iw * scale, ih * scale
    fx = x + (max_w - fw) / 2.0
    fy = y + (max_h - fh) / 2.0
    pic = slide.shapes.add_picture(str(path), Inches(fx), Inches(fy), width=Inches(fw), height=Inches(fh))
    if border:
        pic.line.color.rgb = RULE_LIGHT
        pic.line.width = Pt(0.75)
    return fx, fy, fw, fh


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag, spec in [("a:lnT", top), ("a:lnB", bottom), ("a:lnL", left), ("a:lnR", right)]:
        existing = tcPr.find(qn(tag))
        if existing is not None:
            tcPr.remove(existing)
        if spec is None:
            ln = parse_xml(f'<{tag} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="0"><a:noFill/></{tag}>')
        else:
            color_hex, width_pt = spec
            w_emu = int(width_pt * 12700)
            ln = parse_xml(
                f'<{tag} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{w_emu}" cap="flat" cmpd="sng" algn="ctr">'
                f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill>'
                f'</{tag}>'
            )
        tcPr.append(ln)


def add_clean_table(slide, x, y, col_widths, row_heights, rows, header_pt=14.5, body_pt=14.0, right_cols=None):
    right_cols = right_cols or set()
    n_rows, n_cols = len(rows), len(col_widths)
    tbl_shape = slide.shapes.add_table(
        n_rows, n_cols,
        Inches(x), Inches(y),
        Inches(sum(col_widths)), Inches(sum(row_heights)),
    )
    tbl = tbl_shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    for j, cw in enumerate(col_widths):
        tbl.columns[j].width = Inches(cw)
    for i, rh in enumerate(row_heights):
        tbl.rows[i].height = Inches(rh)

    for i, rdata in enumerate(rows):
        is_hdr = (i == 0)
        is_last = (i == n_rows - 1)
        for j, val in enumerate(rdata):
            cell = tbl.cell(i, j)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.10)
            cell.margin_top = Inches(0.05)
            cell.margin_bottom = Inches(0.05)
            cell.fill.solid()
            cell.fill.fore_color.rgb = TINT if is_hdr else WHITE

            top_b = ("B51923", 1.75) if is_hdr else None
            bot_b = ("1F2933", 1.0) if is_hdr else (("1F2933", 1.25) if is_last else ("E4E7EB", 0.75))
            set_cell_borders(cell, top=top_b, bottom=bot_b, left=None, right=None)

            tf = cell.text_frame
            tf.word_wrap = True
            par = tf.paragraphs[0]
            par.alignment = PP_ALIGN.RIGHT if j in right_cols else PP_ALIGN.LEFT
            par.space_before = Pt(0)
            par.space_after = Pt(0)
            r = par.add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(header_pt if is_hdr else body_pt)
            r.font.bold = is_hdr or (j == 0)
            r.font.color.rgb = NAVY if is_hdr else INK


def build():
    prs = Presentation()
    prs.slide_width = PAGE_W
    prs.slide_height = PAGE_H
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = WHITE

    # ── HEADER (official HUST logo + clean academic typography) ──
    # Official logo extracted from hust_red_2026_4x3.pptx (2385x716 transparent PNG)
    add_picture_fit(slide, LOGO_PATH, 0.85, 0.78, 5.55, 1.85)
    add_rect(slide, 6.68, 0.72, 0.03, 2.55, RULE)

    add_tb(slide, 7.05, 0.62, 15.48, 2.85, [
        p("PHƯƠNG PHÁP THỐNG KÊ VÀ DỮ LIỆU Y SINH  ·  2026",
          size=14.5, color=MUTED, bold=True, space_after=8, line_spacing=1.1),
        p("Hiệu quả khử khuẩn của nước hoạt hóa plasma (PAW) trong kiểm soát mầm bệnh thực phẩm",
          size=33, color=CRIMSON, bold=True, space_after=8, line_spacing=1.12),
        p("Phân tích thứ cấp 22 nghiên cứu độc lập trên thực phẩm rắn, huyền phù lỏng và vỏ trứng rửa tại chỗ (2016–2026)",
          size=18, color=INK, bold=False, space_after=10, line_spacing=1.18),
        {
            "align": PP_ALIGN.LEFT, "space_after": 0, "line_spacing": 1.15,
            "runs": [
                {"text": "Sinh viên thực hiện: ", "size": 16, "color": MUTED, "bold": False},
                {"text": "Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537)", "size": 16, "color": NAVY, "bold": True},
                {"text": "    |    Giảng viên hướng dẫn: ", "size": 16, "color": MUTED, "bold": False},
                {"text": "TS. Trần Anh Vũ", "size": 16, "color": NAVY, "bold": True},
            ],
        },
    ], anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, 0.85, 3.62, 21.686, 0.085, CRIMSON)

    # Vertical hairline separating left and right columns
    add_rect(slide, 11.40, 4.10, 0.018, 24.45, RULE_LIGHT)

    # ── LEFT COLUMN (x = 0.85, w = 10.10 in) ──
    lx, lw = 0.85, 10.10

    # 1. Context & Research Question
    add_section_header(slide, lx, 4.10, lw, "1. BỐI CẢNH & CÂU HỎI NGHIÊN CỨU", CRIMSON)
    add_tb(slide, lx, 4.78, lw, 2.75, [
        {
            "space_after": 10, "line_spacing": 1.28,
            "runs": [
                {"text": "Bài toán: ", "size": 16.5, "bold": True, "color": INK},
                {"text": "Hiệu quả khử khuẩn của nước hoạt hóa plasma (PAW) được công bố rất phân tán (từ −0,01 đến > 6,0 log₁₀ CFU). Áp dụng trực tiếp kỳ vọng từ huyền phù lỏng sang thực phẩm rắn có nguy cơ đánh giá quá cao mức độ an toàn sinh học.", "size": 16.5, "color": INK},
            ],
        },
        {
            "space_after": 0, "line_spacing": 1.28,
            "runs": [
                {"text": "Câu hỏi (PECO): ", "size": 16.5, "bold": True, "color": NAVY},
                {"text": "Sử dụng PAW tạo sẵn trên thực phẩm rắn có liên quan đến mức giảm mật độ vi sinh và xác suất đạt ngưỡng ≥ 3,0 log₁₀ thấp hơn so với huyền phù lỏng hoặc rửa vỏ trứng tại chỗ hay không, sau khi kiểm soát pH, thời gian tiếp xúc và giới hạn phát hiện (LOD)?", "size": 16.5, "color": INK},
            ],
        },
    ])

    # 2. Data & Statistical Methods
    add_section_header(slide, lx, 7.82, lw, "2. DỮ LIỆU & PHƯƠNG PHÁP", NAVY)
    add_clean_table(
        slide, lx, 8.50,
        [2.25, 1.35, 6.50],
        [0.48, 0.50, 0.50, 0.50, 0.54],
        [
            ["Bước sàng lọc", "Số bài", "Tiêu chí kiểm toán trực tiếp trên toàn văn PDF"],
            ["1. Thu thập ban đầu", "40", "Truy xuất OpenAlex (2016–2026); 100% đối chiếu DOI gốc."],
            ["2. Loại trừ trực tiếp", "−15", "Phối hợp siêu âm/axit tannic/nano bạc, đệm TRIS pH 7,3, thiếu bảng CFU."],
            ["3. Tách làm nền", "−3", "P03 (mô chuột), P13 (nảy mầm ngày 7), P23 (mâu thuẫn pH 3,10 vs 3,24)."],
            ["4. Bộ dữ liệu sạch", "22", "11 huyền phù/tại chỗ vs 11 thực phẩm rắn; 120 điều kiện PAW đơn thuần."],
        ],
        header_pt=14.0, body_pt=13.5, right_cols={1},
    )
    add_tb(slide, lx, 11.20, lw, 2.00, [
        {
            "space_after": 6, "line_spacing": 1.25,
            "runs": [
                {"text": "• Chống lặp giả: ", "size": 15.5, "bold": True, "color": INK},
                {"text": "Mỗi nghiên cứu đóng góp 1 giá trị đại diện ở cấp suy luận (N = 22 Fisher/Log-Rank; N = 20 Welch/Mann–Whitney); 120 điều kiện dùng riêng phân tích mô tả/nội bài.", "size": 15.5, "color": INK},
            ],
        },
        {
            "space_after": 6, "line_spacing": 1.25,
            "runs": [
                {"text": "• Xử lý kiểm duyệt phải (LOD): ", "size": 15.5, "bold": True, "color": INK},
                {"text": "Bảo toàn P15 (≥ 4,0) và P21 (> 6,0) bằng hồi quy Tobit MLE (N = 16); đối chiếu OLS–HC3 (N = 14) và kiểm tra độ nhạy loại nấm P26.", "size": 15.5, "color": INK},
            ],
        },
        {
            "space_after": 0, "line_spacing": 1.25,
            "runs": [
                {"text": "• Kiểm định ngoài mẫu: ", "size": 15.5, "bold": True, "color": INK},
                {"text": "LOOCV cấp nghiên cứu (RMSE, MAE, R², AUROC, AUPRC, Brier, hiệu chuẩn, FP/FN); bootstrap 10.000 lần (seed = 42).", "size": 15.5, "color": INK},
            ],
        },
    ])

    # Figure 1 (real 300-DPI matplotlib figure)
    add_picture_fit(slide, FIG_DIR / "fig1_study_overview.png", lx, 13.55, lw, 7.28, border=True)
    add_tb(slide, lx, 20.92, lw, 0.72, [
        p("Hình 1. Mức giảm mật độ vi sinh đại diện trên 22 nghiên cứu độc lập (xanh: huyền phù lỏng; xanh lá: vỏ trứng tại chỗ; đỏ: thực phẩm rắn tạo sẵn). Đường nét đứt dọc chỉ ngưỡng 3,0 log₁₀ CFU.",
          size=13.5, color=MUTED, italic=True, line_spacing=1.20, space_after=0)
    ])

    # Summary Table (Section 3 — concise academic summary)
    add_section_header(slide, lx, 21.95, lw, "3. TỔNG HỢP KẾT QUẢ THỐNG KÊ CHÍNH", NAVY)
    add_clean_table(
        slide, lx, 22.63,
        [2.25, 3.65, 2.30, 1.90],
        [0.48, 0.52, 0.52, 0.52, 0.52, 0.52, 0.52, 0.52],
        [
            ["Mục tiêu (N)", "Phép kiểm định / Mô hình", "Ước lượng (KTC 95%)", "Giá trị p / Ghi chú"],
            ["MT1 (N = 20)", "Welch t (Lỏng/TC vs Rắn)", "+2,313 [1,026; 3,601]", "p = 0,0017"],
            ["MT1 (N = 22)", "Fisher tỷ lệ ≥ 3,0 log₁₀", "90,9% vs 18,2%", "p = 0,0019"],
            ["MT2 (N = 16)", "Tobit MLE (pH, thời gian)", "β = −1,998 [−3,328; −0,668]", "p = 0,0032"],
            ["MT2 (N = 14)", "OLS–HC3 (đối chiếu)", "β = −1,720 [−3,353; −0,088]", "p = 0,0407"],
            ["Độ nhạy (n=15)", "Tobit loại bài nấm P26", "β = −2,084 (SE = 0,618)", "p = 0,00075"],
            ["MT3 (N = 14)", "LOOCV R² (Tobit / OLS)", "−0,472 / −0,236", "P11+P26: 58,9% SSE"],
            ["MT3 (N = 16)", "AUROC / Brier (Tobit)", "0,733 / 0,2003", "Nền nhóm: 0,1918"],
        ],
        header_pt=13.5, body_pt=13.2, right_cols={2, 3},
    )
    add_tb(slide, lx, 26.88, lw, 1.45, [
        p("Ghi chú dữ liệu: Biến pH khuyết ở 6/22 nghiên cứu (bao gồm cả 3/3 nghiên cứu giàu protein động vật: thịt gà P02, cá chép P33, tôm P35), do đó nhóm thực phẩm rắn trong mô hình đa biến (N = 16) gồm toàn các nền thực vật. Toàn bộ kết quả tái lập tất định từ biomed_stats_v2.json (seed = 42).",
          size=13.5, color=MUTED, italic=True, line_spacing=1.24, space_after=0)
    ])

    # ── RIGHT COLUMN (x = 11.85, w = 10.686 in) ──
    rx, rw = 11.85, 10.686

    # Clean typographic KPI strip (zero cartoon boxes!)
    add_rect(slide, rx, 4.10, rw, 0.045, CRIMSON)
    add_tb(slide, rx, 4.22, rw, 0.42, [
        p("4. KẾT QUẢ PHÂN TÍCH TRỰC QUAN", size=20, color=CRIMSON, bold=True, space_after=0)
    ])

    kpi_specs = [
        ("+2,31 log₁₀", NAVY, "MT1 · Chênh lệch TB (N = 20)", "Welch p = 0,0017 · d = 1,781"),
        ("−2,00 log₁₀", CRIMSON, "MT2 · Hệ số nền rắn Tobit (N = 16)", "p = 0,0032 · OLS −1,72 (p = 0,0407)"),
        ("R² = −0,472", CRIMSON, "MT3 · LOOCV ngoài mẫu (N = 14)", "AUROC 0,733 [0,417; 1,000]"),
    ]
    kw = rw / 3.0
    for idx, (num, col, lbl, sub) in enumerate(kpi_specs):
        kx = rx + idx * kw
        if idx > 0:
            add_rect(slide, kx, 4.92, 0.018, 1.50, RULE)
        add_tb(slide, kx + (0.20 if idx > 0 else 0.0), 4.82, kw - 0.25, 1.70, [
            p(num, size=34, color=col, bold=True, space_after=3, line_spacing=1.05),
            p(lbl, size=14.0, color=INK, bold=True, space_after=2, line_spacing=1.15),
            p(sub, size=13.0, color=MUTED, bold=False, space_after=0, line_spacing=1.15),
        ], anchor=MSO_ANCHOR.MIDDLE)
    add_rect(slide, rx, 6.62, rw, 0.018, RULE)

    # Figure 2 (real 300-DPI: two-group comparison + P02 paired)
    add_picture_fit(slide, FIG_DIR / "fig2_two_group_comparisons.png", rx, 6.88, rw, 4.89, border=True)
    add_tb(slide, rx, 11.86, rw, 0.72, [
        p("Hình 2. (A) Phân bố mức giảm log₁₀ ở cấp nghiên cứu không kiểm duyệt (N = 20, Welch p = 0,0017; Mann–Whitney p = 0,0049). (B) Ghép cặp nội bài P02 trên thịt gà (18/18 cặp E. coli > S. aureus, Wilcoxon p = 0,0002).",
          size=13.5, color=MUTED, italic=True, line_spacing=1.20, space_after=0)
    ])

    # Figure 3 (real 300-DPI: Kaplan-Meier LOD + Tobit multivariable)
    add_picture_fit(slide, FIG_DIR / "fig7_censored_tobit_and_multivar.png", rx, 12.88, rw, 4.84, border=True)
    add_tb(slide, rx, 17.81, rw, 0.72, [
        p("Hình 3. (A) Đường cong xác suất vượt ngưỡng bảo toàn hai cận dưới LOD P15 và P21 (N = 22, Log-Rank p = 0,0001; Peto–Prentice p = 0,0014). (B) Hồi quy Tobit đa biến hiệu chỉnh pH và thời gian tiếp xúc (N = 16, β = −1,998, p = 0,0032).",
          size=13.5, color=MUTED, italic=True, line_spacing=1.20, space_after=0)
    ])

    # Figure 4 (real 300-DPI: LOOCV prediction & calibration)
    add_picture_fit(slide, FIG_DIR / "fig8_calibration_risk_v2.png", rx, 18.88, rw, 5.89, border=True)
    add_tb(slide, rx, 24.87, rw, 0.88, [
        p("Hình 4. Kiểm định chéo LOOCV: (A) Dự báo vs quan sát của Tobit (N = 14 không kiểm duyệt; riêng P11 và P26 chiếm 58,9% tổng SSE Tobit và 47,1% OLS). (B) Đường cong hiệu chuẩn xác suất đạt ≥ 3,0 log₁₀ kèm KTC 95% Wilson (Brier = 0,2003 vs mô hình nền phân nhóm 0,1918).",
          size=13.5, color=MUTED, italic=True, line_spacing=1.20, space_after=0)
    ])

    # Quiet key callout strip (left crimson bar, zero heavy box)
    add_rect(slide, rx, 26.25, 0.08, 1.90, CRIMSON)
    add_tb(slide, rx + 0.25, 26.20, rw - 0.25, 2.00, [
        p("ĐIỂM NGHẼN AN TOÀN THỰC PHẨM (FP / FN)", size=14.5, color=CRIMSON, bold=True, space_after=6),
        {
            "space_after": 6, "line_spacing": 1.24,
            "runs": [
                {"text": "• Nhóm protein động vật yếu nhất: ", "size": 15.0, "bold": True, "color": INK},
                {"text": "Thịt gà (P02), cá chép (P33) và tôm thẻ (P35) đạt trung bình chỉ 0,886 log₁₀ (0/3 đạt ngưỡng ≥ 3,0 log₁₀).", "size": 15.0, "color": INK},
            ],
        },
        {
            "space_after": 0, "line_spacing": 1.24,
            "runs": [
                {"text": "• Rủi ro phân loại: ", "size": 15.0, "bold": True, "color": INK},
                {"text": "Ngưỡng 0,50 cho FP = 1 (P11, dự báo 86,2% dù thực tế 0,80) và bỏ sót cả 2/2 ca thực phẩm rắn đạt ngưỡng (P28, P30; độ nhạy tầng rắn = 0,000).", "size": 15.0, "color": INK},
            ],
        },
    ], anchor=MSO_ANCHOR.MIDDLE)

    # ── BOTTOM CONCLUSION BAND ──
    add_rect(slide, 0.85, 28.92, 21.686, 2.75, TINT)
    add_rect(slide, 0.85, 28.92, 21.686, 0.06, CRIMSON)
    add_tb(slide, 1.25, 29.18, 13.70, 2.28, [
        p("5. KẾT LUẬN & KHUYẾN NGHỊ", size=19, color=CRIMSON, bold=True, space_after=8),
        {
            "space_after": 7, "line_spacing": 1.26,
            "runs": [
                {"text": "• Kết luận chính: ", "size": 15.8, "bold": True, "color": INK},
                {"text": "Hiệu lực khử khuẩn của PAW sụt giảm rõ rệt trên thực phẩm rắn xử lý bằng PAW tạo sẵn so với huyền phù/vỏ trứng tại chỗ, ngay cả sau khi kiểm soát pH và thời gian tiếp xúc (β = −1,998, p = 0,0032).", "size": 15.8, "color": INK},
            ],
        },
        {
            "space_after": 0, "line_spacing": 1.26,
            "runs": [
                {"text": "• Ứng dụng & Hướng tiếp theo: ", "size": 15.8, "bold": True, "color": INK},
                {"text": "Mô hình hiện tại chưa đủ tin cậy để dự báo ca mới và không thay thế kiểm nghiệm vi sinh trực tiếp. Cần thực nghiệm đối đầu PAW tại chỗ vs tạo sẵn và đo đầy đủ ORP/RONS trên thực phẩm động vật.", "size": 15.8, "color": INK},
            ],
        },
    ], anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, 15.32, 29.28, 0.018, 2.02, RULE)
    add_tb(slide, 15.68, 29.18, 6.45, 2.28, [
        p("GIỚI HẠN & MINH BẠCH", size=15.5, color=NAVY, bold=True, space_after=8),
        p("• Cỡ mẫu liên nghiên cứu nhỏ (N = 22); thiếu biến pH ở cả 3/3 bài thực phẩm động vật.", size=14.0, color=MUTED, space_after=6, line_spacing=1.24),
        p("• Thiếu dữ liệu ORP/RONS (45%–86%) nên cơ chế phản ứng cạnh tranh trên bề mặt hữu cơ là giả thuyết giải thích từ y văn.", size=14.0, color=MUTED, space_after=6, line_spacing=1.24),
        p("• Đã công bố toàn bộ mã nguồn, nhật ký AI và sổ tuyên bố khoa học (Claim Register).", size=14.0, color=MUTED, space_after=0, line_spacing=1.24),
    ], anchor=MSO_ANCHOR.MIDDLE)

    # ── FOOTER ──
    add_rect(slide, 0.85, 32.02, 21.686, 0.018, RULE)
    add_tb(slide, 0.85, 32.12, 14.50, 0.45, [
        p("Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537)  ·  GVHD: TS. Trần Anh Vũ  ·  Đại học Bách khoa Hà Nội (2026)",
          size=13.5, color=MUTED, bold=False, space_after=0)
    ], anchor=MSO_ANCHOR.MIDDLE)
    add_tb(slide, 15.50, 32.12, 7.036, 0.45, [
        p("Gói tái lập: v1.0.0  ·  Python 3.12  ·  seed = 42",
          size=13.5, color=MUTED, bold=False, align=PP_ALIGN.RIGHT, space_after=0)
    ], anchor=MSO_ANCHOR.MIDDLE)

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Saved A1 academic poster: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build()
