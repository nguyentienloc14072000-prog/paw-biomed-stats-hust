"""Generate a 13-slide Assertion-Evidence PowerPoint deck (output/presentation.pptx) matching expanded 22-study stats."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

ROOT = Path(r"d:\PPTK")
FIG_DIR = ROOT / "output" / "figures"
OUT_PPTX = ROOT / "output" / "presentation.pptx"
TOTAL_SLIDES = 13

NAVY = RGBColor(0x16, 0x3A, 0x5F)
DARK = RGBColor(0x1E, 0x1E, 0x1E)
MUTED = RGBColor(0x55, 0x55, 0x55)
LINE_GRAY = RGBColor(0xCC, 0xCC, 0xCC)


def set_cell_border_bottom_top(cell, top_pt: float | None = None, bottom_pt: float | None = None) -> None:
    """Apply clean horizontal rules on PPTX table cell (no vertical borders, no background fill)."""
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
            srgb.set("val", "222222")
            solid.append(srgb)
            ln.append(solid)
        else:
            ln.append(OxmlElement("a:noFill"))
        tcPr.append(ln)
    noFill = OxmlElement("a:noFill")
    for tag in ("a:solidFill", "a:gradFill", "a:noFill"):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
    tcPr.insert(0, noFill)


def add_minimal_table(slide, left, top, width, height, data: list[list[str]], col_widths: list[float], font_sz: float = 11.5) -> None:
    """Create a minimalist 3-horizontal-line academic table on a slide."""
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    tbl = shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    for r_i, row in enumerate(data):
        is_hdr = r_i == 0
        is_last = r_i == rows - 1
        top_w = 1.5 if is_hdr else None
        bot_w = 1.0 if is_hdr else (1.5 if is_last else None)
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_border_bottom_top(cell, top_pt=top_w, bottom_pt=bot_w)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = val
            p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.RIGHT
            run = p.runs[0]
            run.font.name = "Arial"
            run.font.size = Pt(font_sz)
            run.font.bold = is_hdr
            run.font.color.rgb = NAVY if is_hdr else DARK


def add_assertion_slide(
    prs: Presentation,
    slide_num: int,
    assertion: str,
    bullets: list[str],
    fig_path: Path | None = None,
    table_spec: dict | None = None,
    bullet_sz: float = 13.5,
):
    """Build one clean Assertion-Evidence slide."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    tb_title = slide.shapes.add_textbox(Inches(0.55), Inches(0.30), Inches(12.23), Inches(1.05))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = assertion
    r_t.font.name = "Arial"
    r_t.font.size = Pt(20.5)
    r_t.font.bold = True
    r_t.font.color.rgb = NAVY

    rule = slide.shapes.add_connector(1, Inches(0.55), Inches(1.42), Inches(12.78), Inches(1.42))
    rule.line.color.rgb = LINE_GRAY
    rule.line.width = Pt(1)

    if fig_path is not None and fig_path.exists():
        # Preserve figure aspect ratio inside left evidence zone (max width 8.35", max height 5.25")
        from PIL import Image
        with Image.open(fig_path) as im:
            iw, ih = im.size
        max_w, max_h = 8.35, 5.25
        scale = min(max_w / iw, max_h / ih)
        pic_w = iw * scale
        pic_h = ih * scale
        pic_top = 1.60 + max(0.0, (max_h - pic_h) * 0.25)
        slide.shapes.add_picture(str(fig_path), Inches(0.50), Inches(pic_top), width=Inches(pic_w), height=Inches(pic_h))
        tb_b = slide.shapes.add_textbox(Inches(9.05), Inches(1.68), Inches(3.75), Inches(5.15))
    elif table_spec is not None:
        add_minimal_table(
            slide,
            Inches(0.55),
            Inches(1.65),
            Inches(sum(table_spec["col_widths"])),
            Inches(table_spec.get("height", 4.6)),
            table_spec["data"],
            table_spec["col_widths"],
            font_sz=table_spec.get("font_sz", 11.0),
        )
        left_b = 0.55 + sum(table_spec["col_widths"]) + 0.25
        tb_b = slide.shapes.add_textbox(Inches(left_b), Inches(1.68), Inches(12.78 - left_b), Inches(5.15))
    else:
        tb_b = slide.shapes.add_textbox(Inches(0.70), Inches(1.80), Inches(11.9), Inches(4.9))

    tf_b = tb_b.text_frame
    tf_b.word_wrap = True
    for idx, btxt in enumerate(bullets[:4]):
        p = tf_b.paragraphs[0] if idx == 0 else tf_b.add_paragraph()
        p.space_before = Pt(0 if idx == 0 else 11)
        p.space_after = Pt(4)
        p.line_spacing = 1.18
        r = p.add_run()
        r.text = f"▪  {btxt}"
        r.font.name = "Arial"
        r.font.size = Pt(bullet_sz)
        r.font.color.rgb = DARK

    tb_f = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(12.23), Inches(0.30))
    tf_f = tb_f.text_frame
    p_f = tf_f.paragraphs[0]
    p_f.alignment = PP_ALIGN.RIGHT
    rf = p_f.add_run()
    rf.text = f"Phương pháp Thống kê — Phân tích thứ cấp & Kiểm duyệt PAW  |  Slide {slide_num}/{TOTAL_SLIDES}"
    rf.font.name = "Arial"
    rf.font.size = Pt(10)
    rf.font.color.rgb = MUTED
    return slide


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Title Slide
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    tb1 = s1.shapes.add_textbox(Inches(0.9), Inches(1.65), Inches(11.5), Inches(2.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    r1 = tf1.paragraphs[0].add_run()
    r1.text = "Đánh giá Định lượng Các Yếu tố Lý hóa & Vận hành Quyết định Hiệu quả Bất hoạt Vi sinh vật của Nước Hoạt hóa Plasma (PAW)"
    r1.font.name = "Arial"
    r1.font.size = Pt(27)
    r1.font.bold = True
    r1.font.color.rgb = NAVY

    tb2 = s1.shapes.add_textbox(Inches(0.9), Inches(4.35), Inches(11.5), Inches(1.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    r2 = tf2.paragraphs[0].add_run()
    r2.text = "Phân tích thứ cấp & Hồi quy kiểm duyệt từ 22 nghiên cứu độc lập sạch (120 điều kiện PAW đơn thuần; N = 20 không bị chặn LOD)"
    r2.font.name = "Arial"
    r2.font.size = Pt(17.5)
    r2.font.color.rgb = DARK
    p3 = tf2.add_paragraph()
    p3.space_before = Pt(14)
    r3 = p3.add_run()
    r3.text = "Học phần: Phương pháp Thống kê  |  Quy trình kiểm toán & phản biện đa tác tử (Antigravity × Codex)"
    r3.font.name = "Arial"
    r3.font.size = Pt(13)
    r3.font.color.rgb = MUTED

    # Slide 2: Expanded Screening Funnel
    add_assertion_slide(
        prs, 2,
        "Mở rộng kho bài nâng tập thực phẩm rắn từ 3 lên 11 nghiên cứu, đạt 22 bài độc lập sạch.",
        [
            "40 PDF Open Access (2016–2026): 15 DROP ngoài phạm vi/TRIS, 3 KEEP làm nền (P03, P13, P23).",
            "22 KEEP định lượng (14 đợt 1 + 8 rắn mới): cân bằng 11 huyền phù/tại chỗ vs 11 rắn off-site.",
            "Hồi quy đa biến cấp bài mở khóa với 16 nghiên cứu đủ pH + thời gian (gồm 7 cụm rắn).",
        ],
        table_spec={
            "height": 4.4,
            "col_widths": [3.85, 1.25, 2.95],
            "font_sz": 11.2,
            "data": [
                ["Bước sàng lọc & mở rộng", "Số bài", "Tiêu chí & Kết quả kiểm toán"],
                ["Thu thập OpenAlex OA (2 đợt)", "40", "26 bài tổng quát + 14 bài thực phẩm rắn"],
                ["Sau sàng lọc & Phản biện ngược", "22", "15 DROP; 3 KEEP nền (P03, P13, P23)"],
                ["Tập liên tục không bị chặn LOD", "20", "Loại P15 (≥4), P21 (>6) khỏi điểm trung bình"],
                ["Đủ pH + thời gian (hồi quy cấp bài)", "16", "9 huyền phù/tại chỗ (+P08) + 7 thực phẩm rắn"],
            ],
        },
    )

    # Slide 3: Statistical Architecture
    add_assertion_slide(
        prs, 3,
        "Kiến trúc 2 tầng kết hợp Log-Rank và Gaussian Tobit MLE xử lý lặp giả và dữ liệu bị chặn.",
        [
            "Tầng 1 giữ N=20 làm chính; dùng N=22 cho Log-Rank, Peto–Prentice và Tobit MLE.",
            "Truy xuất Y đủ 120/120, X 118/120 (2 dòng lưu trữ P01 không bảng X, tách khỏi N=117).",
            "LOSO toàn kho chạy độc lập cho cả Tobit (16 vòng) và OLS (14 vòng).",
        ],
        table_spec={
            "height": 4.7,
            "col_widths": [2.55, 2.20, 3.30],
            "font_sz": 10.8,
            "data": [
                ["Phương pháp", "Cỡ mẫu / Đơn vị", "Kiểm định triển khai"],
                ["Mô tả & Chuẩn", "N=20 chính; N=22 (120 ĐK)", "Mean, SD, Median, IQR, Shapiro–Wilk"],
                ["2 nhóm & Bị chặn", "N=20; N=22; P02/P10 ghép", "Welch, MW U, Paired t, Log-Rank, Peto (hoán vị)"],
                ["≥ 3 nhóm & Tương tác", "N=20/22; P05 (4 mốc); P10 (24)", "Kruskal–Wallis, Summary & Blocked 2-Way ANOVA"],
                ["Hồi quy kiểm duyệt", "N=16 Tobit; N=14 OLS; nội bài", "Gaussian Tobit MLE, OLS + HC3 + LOSO toàn kho"],
                ["Bảng chéo phân loại", "N=22; N=20; N=117 & 68 (thăm dò)", "Fisher's Exact & Pearson χ² (min kỳ vọng 5,00)"],
            ],
        },
    )

    # Slide 4: Fig 1 Overview
    add_assertion_slide(
        prs, 4,
        "Trung vị hiệu lực toàn kho đạt 2,745 log₁₀ (N=20), phân tầng rõ theo nền mẫu và chế độ.",
        [
            "Tập chính N=20 (không bị chặn LOD): Mean = 2,555 ± 1,730; Median = 2,745 (IQR = 2,498; Shapiro p = 0,400).",
            "Gộp cận dưới LOD N=22: Mean = 2,778 ± 1,822; Median = 3,065 (Shapiro p = 0,286).",
            "Huyền phù lỏng (n=7): 3,874 ± 1,730; Vỏ trứng tại chỗ (n=2): 3,630–3,700 log₁₀.",
            "Thực phẩm rắn off-site (n=11): 1,514 ± 1,111 log₁₀ (biên độ -0,010 đến 3,460).",
        ],
        fig_path=FIG_DIR / "fig1_study_overview.png",
    )

    # Slide 5: Fig 2 Two-Group
    add_assertion_slide(
        prs, 5,
        "Tầng ghép huyền phù/tại chỗ cao hơn 2,313 log₁₀ so với thực phẩm rắn off-site (p = 0,0049).",
        [
            "Huyền phù/Tại chỗ (n=9): 3,828 ± 1,501 vs Thực phẩm rắn (n=11): 1,514 ± 1,111 log₁₀.",
            "Welch t = 3,842 (p = 0,0017), Mann–Whitney U = 87,0 (p = 0,0049), d = 1,78, r = 0,76.",
            "Bền vững khi loại P04 (MW p = 0,0068), đổi 4–6 đại diện (MW p ≤ 0,0078); nước/PBS 7v5 MW p = 0,0480 (7v6 Welch p = 0,0444).",
        ],
        fig_path=FIG_DIR / "fig2_two_group_comparisons.png",
    )

    # Slide 6: Paired Comparisons
    add_assertion_slide(
        prs, 6,
        "Trên mô gà (P02), E. coli giảm nhiều hơn S. aureus ở 18/18 khối L₉; 2 đầu phun vượt trội ở P10.",
        [
            "P02 (18 khối L₉): khác biệt loài và nền mô (da thô vs cơ) đồng nhất ở mọi cặp.",
            "P10 (12 cặp): 2 đầu phun duy trì hiệu lực khử khuẩn khi tăng thể tích nước.",
            "Giới hạn: so sánh Gram chỉ áp dụng cho hai chủng thử nghiệm trên mô gà ở P02.",
        ],
        table_spec={
            "height": 3.8,
            "col_widths": [2.95, 1.65, 1.65, 1.85],
            "font_sz": 11.2,
            "data": [
                ["Cặp đối chiếu theo khối", "Mean A vs B", "Chênh lệch ± SD", "Paired t / Wilcoxon p"],
                ["P02: E. coli vs S. aureus (k=18)", "0,280 vs 0,209", "+0,071 ± 0,040", "t = 7,47 / p = 0,00019"],
                ["P02: Da thô vs Cơ gà (k=18)", "0,335 vs 0,154", "+0,181 ± 0,066", "t = 11,67 / p = 7,63×10⁻⁶"],
                ["P10: 2 đầu phun vs 1 đầu phun (k=12)", "2,986 vs 1,468", "+1,518 ± 1,471", "t = 3,57 / p = 0,0049"],
            ],
        },
    )

    # Slide 7: Multi-group ANOVA & Kruskal-Wallis
    add_assertion_slide(
        prs, 7,
        "Kruskal–Wallis 3 tầng đạt ý nghĩa (p = 0,0168); tương tác đầu phun × thể tích P10 rất mạnh.",
        [
            "Mở rộng giúp KW 3 tầng đạt ý nghĩa: N=20 H = 8,17 (p = 0,0168); N=22 H = 10,16 (p = 0,0062).",
            "P10 Balanced 2-Way: tương tác jets × volume F(3,14) = 27,78 (p = 3,74×10⁻⁶); 2 jets p = 0,667.",
            "P05: F(3,20) = 244,6 (n=6, p = 6,32×10⁻¹⁶); bảo thủ n=3 đạt F(3,8) = 122,3 (60 vs 90s p = 0,137).",
        ],
        fig_path=FIG_DIR / "fig3_multigroup_anova.png",
    )

    # Slide 8: P02 Orthogonal OLS
    add_assertion_slide(
        prs, 8,
        "Mô hình OLS trực giao P02 (36 ô sạch) giải thích 90,8% phương sai với VIF = 1,000.",
        [
            "R² = 0,908, R²_adj = 0,892, F = 58,89 (p = 1,33×10⁻¹⁴); mọi VIF = 1,000.",
            "Chưa ghi nhận vi phạm chuẩn phần dư (Shapiro p = 0,166) hay phương sai (BP p = 0,610).",
            "Clustered-SE 18 khối: Da thô (+0,181), Độ dày (+0,079/mm), E. coli (+0,071), Nhiệt độ (+0,0026/°C).",
        ],
        fig_path=FIG_DIR / "fig4_p02_regression_diagnostics.png",
    )

    # Slide 9: Chemistry Correlations
    add_assertion_slide(
        prs, 9,
        "Trong thiết kế nội bài P10 và P05, H₂O₂, thời gian tiếp xúc và ORP liên hệ chặt với hiệu lực.",
        [
            "P10 (2 đầu phun, k=15): tương quan thuận H₂O₂ (r = 0,652), thời gian (r = 0,620), O₃ (r = 0,605).",
            "OLS nội bài P10 (df=11): R² = 0,846 (H₂O₂ β = +0,069, p_HC3 = 0,0029; Thời gian p_HC3 < 0,0001).",
            "P05 (k=8): ORP và hiệu quả giảm song song sau 24h (r = 0,720, p = 0,044; OLS VIF_ORP = 5,33).",
        ],
        fig_path=FIG_DIR / "fig5_chemistry_correlations.png",
    )

    # Slide 10: Fig 7 Censored Survival & Tobit MLE Multivariable Regression
    add_assertion_slide(
        prs, 10,
        "Log-Rank (p = 0,0001) và Tobit MLE đa biến (N=16, p = 0,0117) ước lượng mức giảm thấp hơn ở tầng rắn off-site.",
        [
            "Bị chặn phải N=22: Log-Rank p = 0,0001; Peto–Prentice p = 0,0014; Tobit 2-nhóm p = 3,44×10⁻⁶.",
            "Gaussian Tobit đa biến (N=16, 7 rắn): β_rắn = -1,998 (Wald p = 0,0032; LR p = 0,0117).",
            "OLS bỏ P15, P21 (N=14) giảm xuống β = -1,720 (p = 0,0485); LOSO Tobit 16 vòng đều Wald p ≤ 0,0148.",
        ],
        fig_path=FIG_DIR / "fig7_censored_tobit_and_multivar.png",
    )

    # Slide 11: Fig 6 Threshold Rates
    add_assertion_slide(
        prs, 11,
        "90,9% bài huyền phù/tại chỗ đạt ≥ 3 log₁₀ so với 18,2% ở thực phẩm rắn (Fisher p = 0,0019).",
        [
            "Cấp bài N=22: 10/11 vs 2/11 (kỳ vọng nhỏ nhất = 5,00; Fisher p = 0,0019; χ² p = 0,0006).",
            "Chỉ 2 ca nông sản trơn gây nhiễm pH ≤ 2,8 (P28=3,13; P30=3,46) đạt ≥ 3 log (0/9 bài rắn còn lại).",
            "Thăm dò 68 ĐK loại pH chuyển P05 (chưa hiệu chỉnh cụm): 20/20 đạt ≥ 3 log đều ở pH < 3,5.",
        ],
        fig_path=FIG_DIR / "fig6_threshold_3log_rates.png",
    )

    # Slide 12: Sensitivity Matrix
    add_assertion_slide(
        prs, 12,
        "Kết luận phân hóa giữ vững qua các kịch bản độ nhạy, loại P04 và kiểm chứng LOSO toàn kho.",
        [
            "Ước lượng giữ nguyên chiều khi loại P04, thay cận LOD hoặc đổi đại diện.",
            "Hai biến thể nước/PBS (7v6 và 7v5) đều duy trì Welch p < 0,05.",
        ],
        table_spec={
            "height": 4.9,
            "col_widths": [3.50, 2.30, 2.25],
            "font_sz": 9.8,
            "data": [
                ["Kịch bản độ nhạy", "2 nhóm / Hồi quy", "Fisher ≥3 log₁₀"],
                ["Chính không bị chặn (N=20)", "Welch 0,0017 | MW 0,0049", "0,0055 (8/9 vs 2/11)"],
                ["Loại preprint P04 (N=19)", "Welch 0,0037 | MW 0,0068", "0,0055 (7/8 vs 2/11)"],
                ["Đổi 4 ĐD (P02/P10/P28 APC/P30)", "Welch 0,0027 | MW 0,0049", "0,0045 (7/9 vs 1/11)"],
                ["Đổi 6 ĐD (+P08/P28 30m/P38)", "Welch 0,0046 | MW 0,0078", "0,0216 (7/9 vs 2/11)"],
                ["Nước/PBS gồm P28 (7v6): 3,350 vs 1,578", "Welch 0,0444 | MW 0,0513", "0,1026 (6/7 vs 2/6)"],
                ["Nước/PBS bỏ P28 (7v5): 3,350 vs 1,268", "Welch 0,0292 | MW 0,0480", "0,0720 (6/7 vs 1/5)"],
                ["Tobit N=16 & LOSO 16/14 vòng", "β=-1,998 (0,0032); [-2,33;-1,79]", "N=22: 0,0019 (10/11 vs 2/11)"],
            ],
        },
    )

    # Slide 13: Scoped Synthesis & Recommendations
    add_assertion_slide(
        prs, 13,
        "PAW tạo sẵn chỉ đạt >3 log₁₀ ở 2 ca nông sản trơn pH ≤ 2,8; nhóm giàu đạm/tự nhiên đều <2,5 log₁₀.",
        [
            "Kết luận dựa trên bằng chứng quan sát của kho N=22; chưa tách nhân quả thuần giữa nền và chế độ.",
            "Hai ca pH ≤ 2,8 (P28, P30) là điểm tham chiếu gây nhiễm, chưa phải ngưỡng vận hành phổ quát.",
            "Gợi ý thực nghiệm: thử nghiệm phóng điện tại chỗ và đo đồng bộ hóa lý cho nền giàu đạm/tự nhiên.",
        ],
        table_spec={
            "height": 4.5,
            "col_widths": [2.45, 2.25, 3.35],
            "font_sz": 10.6,
            "data": [
                ["Tầng bằng chứng (N=22)", "Hiệu lực quan sát", "Diễn giải phạm vi & Giả thuyết"],
                ["Huyền phù không bị chặn (n=7)", "Mean 3,87 log₁₀ (0,80–6,00)", "Hiệu lực cao trong môi trường ít cản hữu cơ"],
                ["Huyền phù bị chặn LOD (n=2)", "P15 ≥ 4,0; P21 > 6,0 log₁₀", "Đạt giới hạn phát hiện; đưa vào Log-Rank & Tobit"],
                ["Vỏ trứng tại chỗ (n=2)", "P05: 3,63 | P10: 3,70 log₁₀", "Cấp RONS liên tục; 2 jets giảm cản thể tích (P10)"],
                ["Rắn tạo sẵn (n=2 trơn vs n=9 khác)", "3,13–3,46 vs -0,01–2,49 log₁₀", "Giả thuyết ưu tiên tại chỗ/phối hợp cho nền phức tạp"],
            ],
        },
    )

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    saved_path = OUT_PPTX
    try:
        prs.save(str(saved_path))
    except PermissionError:
        saved_path = OUT_PPTX.with_stem("presentation_v2")
        prs.save(str(saved_path))
        print(f"[WARN] {OUT_PPTX} is locked; saved upgraded deck to {saved_path}")

    chk = Presentation(str(saved_path))
    assert len(chk.slides) == TOTAL_SLIDES, f"Expected {TOTAL_SLIDES} slides, got {len(chk.slides)}"
    print(f"Saved {saved_path} ({saved_path.stat().st_size // 1024} KB, {len(chk.slides)} slides)")


if __name__ == "__main__":
    main()
