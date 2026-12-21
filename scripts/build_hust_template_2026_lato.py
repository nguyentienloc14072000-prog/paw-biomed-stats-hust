"""Build 23-slide Swiss-Minimal IMRaD PPTX directly on the official 2026 HUST Red 4:3 template (100% Lato)."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path
from typing import Iterable

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
from pptx.util import Inches, Pt

# Input / Output Paths (repo-relative for full clean-machine portability)
ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = ROOT / "reports" / "templates" / "hust_red_2026_4x3.pptx"
OUT_PPTX = ROOT / "reports" / "presentation_HUST_final_Lato.pptx"
FIG_DIR = ROOT / "reports" / "figures" if (ROOT / "reports" / "figures").exists() else (ROOT / "output" / "figures")

FONT_NAME = "Lato"

# Official 2026 HUST Red 4:3 Palette + Swiss-Minimal Neutrals (ZERO pink/pastel boxes)
CRIMSON = RGBColor(0xC0, 0x20, 0x34)
CRIMSON_DARK = RGBColor(0x96, 0x16, 0x26)
GOLD = RGBColor(0xE5, 0x9C, 0x0A)
GOLD_BRIGHT = RGBColor(0xFB, 0xBF, 0x24)
ROSE_PALE = RGBColor(0xFD, 0xE8, 0xEA)
NAVY = RGBColor(0x1F, 0x4E, 0x78)
AMBER = RGBColor(0xB4, 0x53, 0x09)
INK = RGBColor(0x11, 0x18, 0x27)
BODY = RGBColor(0x37, 0x41, 0x51)
MUTED = RGBColor(0x6B, 0x72, 0x80)
HAIRLINE = RGBColor(0xE5, 0xE7, 0xEB)
TBL_HDR_BG = RGBColor(0xF3, 0xF4, 0xF6)
ROW_STRIPE = RGBColor(0xFA, 0xFA, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


# Verified 23 Vietnamese Speaker Notes (aligned 1-to-1 with paper_standard_v3.md)
SPEAKER_NOTES: list[tuple[int, str]] = [
    (1, "Kính thưa thầy/cô và các bạn, hôm nay em xin trình bày báo cáo tổng hợp thứ cấp về hiệu quả khử khuẩn của nước hoạt hóa plasma, viết tắt là PAW, trên bề mặt thực phẩm rắn so với môi trường lỏng, được phân tích từ 22 nghiên cứu thực nghiệm độc lập giai đoạn 2016 đến 2026."),
    (2, "Bài trình bày của em đi theo đúng cấu trúc năm phần chuẩn của một bài báo nghiên cứu khoa học gồm Giới thiệu, Đối tượng và Phương pháp, Kết quả, Thảo luận và Kết luận nhằm trả lời rành mạch ba mục tiêu đề ra."),
    (3, "Mở đầu bằng phần một lớn là Giới thiệu, gồm bối cảnh công nghệ PAW, nghịch lý thực nghiệm và ba mục tiêu kiểm định."),
    (4, "Trước hết, nước hoạt hóa plasma được tạo ra bằng cách phóng điện plasma lạnh tiếp xúc với nước sạch, làm giảm pH xuống khoảng 2 đến 3,5 và sinh ra các gốc oxy và nitơ hoạt tính như H2O2, ozone, nitrit và nitrat. Hiệu quả diệt khuẩn được đo theo thang logarit cơ số 10, trong đó mốc giảm từ 3 log trở lên tức là tiêu diệt ít nhất 99,9 phần trăm vi khuẩn được coi là đạt yêu cầu thực tiễn."),
    (5, "Vấn đề đặt ra là cùng một công nghệ PAW nhưng trong ống nghiệm lỏng hay rửa vỏ trứng tại chỗ có thể diệt 3 đến trên 6 log, còn khi mang nước PAW tạo sẵn đi ngâm rửa thịt cá hay rau củ thì hiệu quả thường tụt xuống quanh 0 đến 1,6 log. Đồng thời, các tổng hợp dữ liệu sơ sài dễ mắc ba lỗi thống kê là lặp giả nhiều dòng từ một bài, xử lý sai các ca đạt ngưỡng phát hiện LOD và thiếu kiểm soát đồng thời pH với thời gian."),
    (6, "Vì vậy đề tài tập trung giải quyết đúng ba mục tiêu: thứ nhất là đo chênh lệch thực chất giữa nhóm lỏng hoặc tại chỗ với thực phẩm rắn; thứ hai là kiểm chứng liệu nền rắn còn làm giảm hiệu lực khi giữ cố định pH và thời gian hay không; thứ ba là giải thích cơ chế vận hành ngay trong từng thực nghiệm hoàn chỉnh."),
    (7, "Tiếp theo, phần hai trình bày Đối tượng và Phương pháp nghiên cứu, từ bước sàng lọc tài liệu đến kiến trúc kiểm định hai tầng."),
    (8, "Từ 40 công bố toàn văn Open Access tìm qua OpenAlex, em tiến hành loại trừ 15 bài dùng phối hợp siêu âm, chất phủ hay dung dịch đệm nhân tạo, tách riêng 3 bài làm nền tham khảo hóa học, và chốt lại đúng 22 nghiên cứu độc lập sạch với 120 điều kiện PAW đơn thuần."),
    (9, "Kho dữ liệu cuối cùng chia cân bằng thành 11 bài thuộc nhóm huyền phù lỏng hoặc rửa tại chỗ và 11 bài thuộc nhóm thực phẩm rắn dùng PAW tạo sẵn. Để chống lặp giả ở tầng toàn kho, mỗi bài báo chỉ đóng góp một giá trị đại diện chuẩn, kết hợp với đầy đủ biến đầu ra, biến giải thích và biến thiết kế nội bài."),
    (10, "Quy trình phân tích chạy theo hai tầng rõ ràng: tầng nghiên cứu độc lập lần lượt thực hiện thống kê mô tả độ chuẩn, kiểm định hai nhóm có tính tới dữ liệu bị chặn ngưỡng phát hiện LOD, và chạy hồi quy kiểm duyệt Tobit MLE kèm kiểm chứng rút từng bài LOSO; tầng hai đi sâu vào ghép cặp và phân tích phương sai trong các bài có thiết kế đầy đủ."),
    (11, "Phần ba là Kết quả nghiên cứu, trả lời lần lượt từng mục tiêu một, hai và ba bằng số liệu và biểu đồ thực nghiệm."),
    (12, "Nhìn tổng quan trên 22 nghiên cứu, tập chính 20 bài có giá trị liên tục đạt trung vị 2,745 log, trung bình 2,555 và chưa vi phạm phân phối chuẩn với p bằng 0,400. Tuy nhiên trên Hình 1 có thể thấy ngay 9 trên 11 bài thực phẩm rắn màu đỏ nằm hoàn toàn dưới đường nét đứt 3,0 log."),
    (13, "Trả lời Mục tiêu 1, nhóm huyền phù và tại chỗ đạt trung bình 3,828 log, cao hơn nhóm thực phẩm rắn tới 2,313 log với p bằng 0,0017 theo kiểm định Welch và kích thước hiệu ứng rất lớn d bằng 1,78. Chênh lệch này vẫn giữ vững khi tách 3 tầng theo Kruskal–Wallis hay khi đưa cả hai bài chạm ngưỡng phát hiện LOD vào phân tích sống còn Log-Rank với p bằng 0,0001."),
    (14, "Khi xét theo tỷ lệ đạt mốc diệt 99,9 phần trăm trên cả 22 nghiên cứu, nhóm lỏng hoặc tại chỗ đạt 90,9 phần trăm trong khi thực phẩm rắn chỉ đạt 18,2 phần trăm với p Fisher bằng 0,0019. Đáng chú ý là chỉ hai bài bề mặt trơn gây nhiễm nhân tạo gồm dâu tây và xà lách đạt mốc này, còn toàn bộ 9 bài thịt cá và rau củ tự nhiên đều không đạt."),
    (15, "Trả lời Mục tiêu 2, khi đưa pH và thời gian tiếp xúc vào hồi quy kiểm duyệt Gaussian Tobit trên 16 nghiên cứu đầy đủ dữ liệu, nền thực phẩm rắn vẫn làm giảm hiệu lực diệt khuẩn 1,998 log với p bằng 0,0032. Kết quả này giữ ổn định liên tục qua cả 16 vòng kiểm tra rút từng nghiên cứu, đồng thời chứng minh mô hình OLS thông thường nếu bỏ qua dữ liệu LOD sẽ ước lượng thấp đi chênh lệch thực."),
    (16, "Trả lời Mục tiêu 3, phân tích sâu nội bài làm rõ cơ chế: ở vỏ trứng rửa tại chỗ, kéo dài thời gian tăng mạnh hiệu quả diệt Salmonella, và bố trí hai đầu phun giúp chống lại sự pha loãng khi tăng thể tích nước lên một lít nhờ duy trì nồng độ H2O2. Trên thịt gà, PAW tạo sẵn cho thấy E. coli nhạy hơn S. aureus trên toàn bộ 18 cặp thí nghiệm và mô hình hồi quy năm biến giải thích được 90,8 phần trăm phương sai."),
    (17, "Chuyển sang phần bốn Thảo luận để lý giải nguyên nhân hóa sinh phía sau các con số và kiểm chứng độ bền vững của kết luận."),
    (18, "Sự phân hóa rõ rệt thành ba tầng cho thấy protein, axit amin và lớp màng sinh học tự nhiên trên thịt cá hay rau củ tiêu thụ nhanh chóng các gốc oxy hóa trong nước PAW tạo sẵn. Ngược lại, rửa tại chỗ ngay tại vùng phóng điện cung cấp liên tục các gốc hoạt tính đời sống ngắn nên giữ được hiệu lực diệt khuẩn cao."),
    (19, "Trên phương diện phương pháp luận, việc giữ mỗi bài một đại diện giúp loại trừ lặp giả, còn mô hình Tobit tránh được sai lệch cắt cụt khi bỏ các nghiên cứu đạt trần phát hiện. Bảng tổng hợp bên trái cho thấy toàn bộ kết luận vẫn giữ vững qua cả 6 kịch bản độ nhạy, kể cả khi loại bản thảo preprint hay chỉ xét nhóm đối chứng nước sạch."),
    (20, "Nghiên cứu vẫn có bốn giới hạn chính là sự đồng biến giữa nền rắn và chế độ tạo sẵn, sự khác nhau về loại đối chứng, thiếu dữ liệu RONS đồng bộ ở một số bài và sự có mặt của một bài preprint. Từ đó, nhóm đề xuất ưu tiên thử nghiệm phóng điện tại chỗ hai đầu phun, phối hợp vật lý nhẹ và chuẩn hóa báo cáo đối chứng nước."),
    (21, "Cuối cùng là phần năm Kết luận, tổng hợp ngắn gọn ba thông điệp định lượng quan trọng nhất."),
    (22, "Tổng kết lại: theo Mục tiêu 1, nhóm lỏng và tại chỗ vượt thực phẩm rắn 2,313 log và đạt mốc diệt 99,9 phần trăm áp đảo 90,9 phần trăm so với 18,2 phần trăm; theo Mục tiêu 2, ngay cả khi giữ cố định pH và thời gian, nền thực phẩm rắn vẫn làm giảm gần 2 log; theo Mục tiêu 3, hai đầu phun và hàm lượng H2O2 cùng đặc tính mô là chìa khóa tối ưu hóa quy trình."),
    (23, "Trên đây là toàn bộ nội dung báo cáo của em. Em xin trân trọng cảm ơn thầy cô và các bạn đã lắng nghe, rất mong nhận được góp ý và câu hỏi trao đổi."),
]


def set_theme_fonts_to_lato(prs: Presentation) -> None:
    """Rewrite theme1.xml majorFont and minorFont Latin/EA/CS typefaces to Lato."""
    master = prs.slide_masters[0]
    theme_part = None
    for rel in master.part.rels.values():
        if "theme" in rel.reltype:
            theme_part = rel.target_part
            break
    if theme_part is None:
        return
    root = parse_xml(theme_part.blob)
    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    for tag in ("majorFont", "minorFont"):
        font_node = root.find(f".//a:{tag}", ns)
        if font_node is None:
            continue
        for child_tag in ("latin", "ea", "cs"):
            el = font_node.find(f"a:{child_tag}", ns)
            if el is not None:
                el.set("typeface", FONT_NAME)
                if "panose" in el.attrib:
                    del el.attrib["panose"]
    theme_part._blob = __import__("lxml.etree").etree.tostring(
        root, xml_declaration=True, encoding="UTF-8", standalone=True
    )


def enforce_run_lato(run, size_pt: float, color: RGBColor, bold: bool = False, italic: bool = False) -> None:
    """Explicitly apply Lato font across python-pptx and DrawingML a:latin/a:ea/a:cs."""
    run.font.name = FONT_NAME
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = parse_xml(f'<{tag} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{FONT_NAME}"/>')
            rPr.append(el)
        else:
            el.set("typeface", FONT_NAME)


def clear_placeholders(slide) -> None:
    """Remove all inherited template placeholders so no empty prompt boxes remain."""
    for ph in list(slide.placeholders):
        parent = ph._element.getparent()
        if parent is not None:
            parent.remove(ph._element)


def add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: RGBColor | None = None,
    line_color: RGBColor | None = None,
    line_pt: float = 1.0,
):
    """Add crisp flat rectangle (zero shadows, zero rounded corners)."""
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if line_color is not None:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    return sh


def add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    paragraphs: Iterable[dict],
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
    margin_lr: float = 0.04,
    margin_tb: float = 0.02,
):
    """Add textbox with rich run tuples [(text, size, color, bold, italic), ...] per paragraph."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)

    for idx, pspec in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = pspec.get("align", PP_ALIGN.LEFT)
        if "space_before" in pspec:
            p.space_before = Pt(pspec["space_before"])
        if "space_after" in pspec:
            p.space_after = Pt(pspec["space_after"])
        if "line_spacing" in pspec:
            p.line_spacing = pspec["line_spacing"]
        for rspec in pspec["runs"]:
            text, sz, col, is_b, is_i = rspec
            r = p.add_run()
            r.text = text
            enforce_run_lato(r, sz, col, bold=is_b, italic=is_i)
    return tb


def p_simple(
    text: str,
    size: float = 12.0,
    color: RGBColor = BODY,
    bold: bool = False,
    italic: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    space_before: float = 0.0,
    space_after: float = 4.0,
    line_spacing: float = 1.22,
) -> dict:
    return {
        "align": align,
        "space_before": space_before,
        "space_after": space_after,
        "line_spacing": line_spacing,
        "runs": [(text, size, color, bold, italic)],
    }


def add_picture_fit(slide, img_source: Path | bytes, x: float, y: float, max_w: float, max_h: float, center_in_box: bool = True):
    """Insert image preserving exact pixel aspect ratio within (max_w, max_h)."""
    if isinstance(img_source, Path):
        blob = img_source.read_bytes()
    else:
        blob = img_source
    with Image.open(io.BytesIO(blob)) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    w = iw * scale
    h = ih * scale
    px = x + (max_w - w) / 2.0 if center_in_box else x
    py = y + (max_h - h) / 2.0 if center_in_box else y
    return slide.shapes.add_picture(io.BytesIO(blob), Inches(px), Inches(py), Inches(w), Inches(h))


def set_cell_border(cell, top=None, bottom=None, left=None, right=None) -> None:
    """Configure minimal 3-line academic table borders on DrawingML tcPr."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)

    def _make_ln(tag: str, spec):
        if spec is None:
            return parse_xml(f'<{tag} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:noFill/></{tag}>')
        hex_col, pt_w = spec
        emu_w = int(round(pt_w * 12700))
        return parse_xml(
            f'<{tag} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{emu_w}">'
            f'<a:solidFill><a:srgbClr val="{hex_col}"/></a:solidFill>'
            f'</{tag}>'
        )

    tcPr.append(_make_ln("a:lnL", left))
    tcPr.append(_make_ln("a:lnR", right))
    tcPr.append(_make_ln("a:lnT", top))
    tcPr.append(_make_ln("a:lnB", bottom))


def add_academic_table(
    slide,
    x: float,
    y: float,
    col_widths: list[float],
    row_heights: list[float],
    rows: list[list[str]],
    hdr_pt: float = 11.0,
    body_pt: float = 10.5,
    right_cols: set[int] | None = None,
    bold_last_col0: bool = False,
):
    """Add minimalist 3-horizontal-line academic table (cool-gray header, zero pink)."""
    right_cols = right_cols or set()
    n_r = len(rows)
    n_c = len(col_widths)
    tbl_shape = slide.shapes.add_table(n_r, n_c, Inches(x), Inches(y), Inches(sum(col_widths)), Inches(sum(row_heights)))
    tbl = tbl_shape.table
    tbl.first_row = False
    tbl.horz_banding = False

    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = Inches(w)

    for ri, row_vals in enumerate(rows):
        tbl.rows[ri].height = Inches(row_heights[ri])
        is_hdr = ri == 0
        is_last = ri == n_r - 1
        for ci, val in enumerate(row_vals):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            cell.fill.solid()
            cell.fill.fore_color.rgb = TBL_HDR_BG if is_hdr else (ROW_STRIPE if ri % 2 == 0 else WHITE)

            top_b = ("C02034", 1.75) if is_hdr else None
            bot_b = ("111827", 1.25) if is_hdr else (("111827", 1.5) if is_last else ("E5E7EB", 0.75))
            set_cell_border(cell, top=top_b, bottom=bot_b, left=None, right=None)

            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if (ci in right_cols and not is_hdr) else PP_ALIGN.LEFT
            p.line_spacing = 1.15
            r = p.add_run()
            r.text = val
            is_b = is_hdr or (bold_last_col0 and is_last and ci == 0)
            col = INK if is_hdr else (INK if (bold_last_col0 and is_last and ci == 0) else BODY)
            enforce_run_lato(r, hdr_pt if is_hdr else body_pt, col, bold=is_b, italic=False)
    return tbl_shape


def add_content_chrome(
    prs: Presentation,
    sec_title: str,
    breadcrumb: str,
    assertion: str,
    slide_num: int,
    total: int = 23,
):
    """Create content slide on official Layout 3 (1_Section Header / image5.png) with standardized HUST chrome."""
    slide = prs.slides.add_slide(prs.slide_layouts[3])
    clear_placeholders(slide)

    # Inside top crimson banner (y = 0.00..0.696 in)
    add_textbox(
        slide,
        0.38,
        0.10,
        7.35,
        0.50,
        [p_simple(sec_title, size=16.5, color=WHITE, bold=True, space_after=0.0, line_spacing=1.05)],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide,
        7.78,
        0.10,
        1.84,
        0.50,
        [p_simple(breadcrumb.upper(), size=9.5, color=ROSE_PALE, bold=True, align=PP_ALIGN.RIGHT, space_after=0.0, line_spacing=1.05)],
        anchor=MSO_ANCHOR.MIDDLE,
    )

    # Assertion Lead Band below top gold bar (y = 0.890 in)
    add_rect(slide, 0.40, 1.00, 0.055, 0.42, fill=CRIMSON)
    add_textbox(
        slide,
        0.54,
        0.96,
        9.06,
        0.50,
        [p_simple(assertion, size=13.5, color=INK, bold=True, space_after=0.0, line_spacing=1.15)],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_rect(slide, 0.40, 1.54, 9.20, 0.012, fill=HAIRLINE)

    # Footer below bottom red hairline (y = 7.054 in), clear of left HUST emblem (x <= 2.842 in)
    add_textbox(
        slide,
        3.15,
        7.12,
        5.15,
        0.28,
        [p_simple("Nghiên cứu thực chứng về hiệu quả khử khuẩn của PAW  |  Học phần Phương pháp Thống kê", size=8.5, color=MUTED, align=PP_ALIGN.CENTER, space_after=0.0)],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide,
        8.45,
        7.12,
        1.17,
        0.28,
        [p_simple(f"{slide_num:02d} / {total}", size=9.5, color=CRIMSON, bold=True, align=PP_ALIGN.RIGHT, space_after=0.0)],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    return slide


def add_section_divider(prs: Presentation, sec_num: str, title: str, subs: list[str], slide_num: int):
    """Build official Section Divider on Layout 1 (1_Title Slide / image3.png) inside solid crimson circle."""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    clear_placeholders(slide)

    # Clean solid crimson safe zone in image3.png: x=2.55..7.10, y=2.00..5.65
    add_textbox(slide, 2.55, 2.04, 4.55, 0.28, [p_simple(f"PHẦN {sec_num}", size=12.5, color=GOLD_BRIGHT, bold=True, align=PP_ALIGN.CENTER, space_after=0.0)], anchor=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, 2.55, 2.34, 4.55, 0.72, [p_simple(sec_num, size=48.0, color=WHITE, bold=True, align=PP_ALIGN.CENTER, space_after=0.0, line_spacing=1.0)], anchor=MSO_ANCHOR.MIDDLE)
    add_rect(slide, 4.28, 3.16, 1.10, 0.04, fill=GOLD_BRIGHT)
    add_textbox(slide, 2.50, 3.32, 4.65, 0.68, [p_simple(title, size=21.0, color=WHITE, bold=True, align=PP_ALIGN.CENTER, space_after=0.0, line_spacing=1.15)], anchor=MSO_ANCHOR.MIDDLE)

    sub_pars = [p_simple(sub, size=11.0, color=ROSE_PALE, bold=False, align=PP_ALIGN.CENTER, space_after=4.0, line_spacing=1.22) for sub in subs]
    add_textbox(slide, 2.48, 4.08, 4.70, 1.50, sub_pars, anchor=MSO_ANCHOR.TOP)

    add_textbox(
        slide,
        8.45,
        7.05,
        1.17,
        0.30,
        [p_simple(f"{slide_num:02d} / 23", size=9.5, color=ROSE_PALE, bold=True, align=PP_ALIGN.RIGHT, space_after=0.0)],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    return slide


def build_deck() -> None:
    with zipfile.ZipFile(TEMPLATE_PATH) as zf:
        hust_logo_blob = zf.read("ppt/media/image13.png")

    prs = Presentation(str(TEMPLATE_PATH))
    orig_count = len(prs.slides)
    set_theme_fonts_to_lato(prs)

    built_slides = []

    # ── SLIDE 1: Cover (Layout 2 — white left/center, red dotted ring on right) ──
    s1 = prs.slides.add_slide(prs.slide_layouts[2])
    clear_placeholders(s1)
    add_picture_fit(s1, hust_logo_blob, 0.48, 0.40, 2.30, 0.70, center_in_box=False)

    add_textbox(
        s1,
        0.48,
        1.90,
        7.45,
        2.50,
        [
            p_simple("ĐẠI HỌC BÁCH KHOA HÀ NỘI  ·  2026", size=12.0, color=CRIMSON, bold=True, space_after=6.0),
            p_simple("Phương pháp thống kê và dữ liệu y sinh", size=14.0, color=INK, bold=True, space_after=12.0),
            p_simple(
                "PAW cho hiệu quả khử khuẩn thấp hơn\ntrên thực phẩm rắn so với môi trường lỏng",
                size=22.5,
                color=INK,
                bold=True,
                space_after=10.0,
                line_spacing=1.15,
            ),
            p_simple(
                "Phân tích thứ cấp 22 nghiên cứu thực nghiệm (2016–2026): kiểm duyệt LOD, hồi quy hiệu chỉnh và hiệu chuẩn LOOCV",
                size=13.5,
                color=BODY,
                bold=False,
                space_after=0.0,
                line_spacing=1.24,
            ),
        ],
    )
    add_rect(s1, 0.48, 4.64, 0.06, 0.96, fill=CRIMSON)
    add_textbox(
        s1,
        0.64,
        4.60,
        7.25,
        1.05,
        [
            {
                "align": PP_ALIGN.LEFT,
                "space_after": 4.0,
                "line_spacing": 1.18,
                "runs": [
                    ("Sinh viên thực hiện: ", 12.5, INK, True, False),
                    ("Phạm Trường Giang (202414495), Nguyễn Tiến Lộc (202414537)", 12.5, BODY, False, False),
                ],
            },
            {
                "align": PP_ALIGN.LEFT,
                "space_after": 4.0,
                "line_spacing": 1.18,
                "runs": [
                    ("Giảng viên hướng dẫn: ", 12.5, INK, True, False),
                    ("TS. Trần Anh Vũ", 12.5, BODY, False, False),
                ],
            },
            {
                "align": PP_ALIGN.LEFT,
                "space_after": 0.0,
                "line_spacing": 1.18,
                "runs": [
                    ("Hà Nội, ", 12.5, INK, True, False),
                    ("2026", 12.5, CRIMSON, True, False),
                ],
            },
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    built_slides.append(s1)

    # ── SLIDE 2: TOC / Lộ trình 5 phần chuẩn IMRaD ──
    s2 = add_content_chrome(
        prs,
        "Ba mục tiêu nghiên cứu xuyên suốt năm phần báo cáo",
        "Tổng quan",
        "Lộ trình 5 phần chuẩn hóa bám sát sổ tay dự án y sinh (23 slide).",
        2,
    )
    toc_rows = [
        ("01", "Giới thiệu", "An toàn sinh học, ba khoảng trống dữ liệu và khung PECO (MT1–MT3).", "Slide 03–06"),
        ("02", "Đối tượng & Phương pháp", "Kiểm toán FAIR, dữ liệu khuyết pH, kiểm duyệt LOD và SAP có lực kiểm định.", "Slide 07–10"),
        ("03", "Kết quả nghiên cứu", "So sánh nhóm (MT1), Tobit/HC3 hiệu chỉnh (MT2) và hiệu chuẩn LOOCV (MT3).", "Slide 11–16"),
        ("04", "Thảo luận", "Phân tầng nền mẫu, rủi ro FP/FN, giới hạn nghiên cứu và tái lập 7 thư mục.", "Slide 17–20"),
        ("05", "Kết luận & Khuyến nghị", "Tổng kết ba phát hiện gắn sổ Claim và đề xuất kiểm nghiệm trực tiếp.", "Slide 21–23"),
    ]
    ry = 1.76
    for idx, (num, sec, desc, rng) in enumerate(toc_rows):
        add_textbox(s2, 0.40, ry, 0.68, 0.78, [p_simple(num, size=22.0, color=CRIMSON, bold=True, space_after=0.0)], anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s2, 1.12, ry, 2.48, 0.78, [p_simple(sec, size=14.5, color=INK, bold=True, space_after=0.0, line_spacing=1.15)], anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s2, 3.66, ry, 4.80, 0.78, [p_simple(desc, size=13.5, color=BODY, space_after=0.0, line_spacing=1.22)], anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s2, 8.52, ry, 1.08, 0.78, [p_simple(rng, size=12.5, color=CRIMSON, bold=True, align=PP_ALIGN.RIGHT, space_after=0.0)], anchor=MSO_ANCHOR.MIDDLE)
        if idx < 4:
            add_rect(s2, 0.40, ry + 0.86, 9.20, 0.01, fill=HAIRLINE)
        ry += 0.98
    built_slides.append(s2)

    # ── SLIDE 3: Section 01 Divider ──
    built_slides.append(
        add_section_divider(
            prs,
            "01",
            "GIỚI THIỆU",
            [
                "1.1. Kiểm soát vi sinh và an toàn sinh học bằng PAW",
                "1.2. Ba khoảng trống nghiên cứu",
                "1.3. Khung PECO, mục tiêu và giả thuyết thống kê",
            ],
            3,
        )
    )

    # ── SLIDE 4: 1.1 Bối cảnh y sinh ──
    s4 = add_content_chrome(
        prs,
        "Hiệu quả khử khuẩn PAW cần được đánh giá theo nền mẫu",
        "01 · Giới thiệu",
        "1.1. Bối cảnh kiểm soát vi sinh y sinh: tác nhân mục tiêu, cơ chế RONS và ngưỡng 3 log₁₀.",
        4,
    )
    add_textbox(
        s4,
        0.40,
        1.78,
        5.45,
        4.65,
        [
            p_simple("Kiểm soát vi sinh y sinh", size=15.0, color=INK, bold=True, space_after=6.0),
            p_simple("Trọng tâm E. coli · Salmonella · S. aureus (20 bài vi khuẩn + P33 TVC cá + P26 nấm A. flavus; độ nhạy loại P26 giữ nguyên kết luận).", size=13.5, color=BODY, space_after=14.0, line_spacing=1.24),
            p_simple("Hoạt tính kháng khuẩn của PAW", size=15.0, color=INK, bold=True, space_after=6.0),
            p_simple("Các dạng oxy–nitơ hoạt tính (RONS) và pH thấp bất hoạt vi khuẩn qua hai chế độ: tại chỗ (in-situ) và tạo sẵn (off-site).", size=14.0, color=BODY, space_after=18.0, line_spacing=1.28),
            p_simple("Nguyên tắc suy diễn an toàn", size=15.0, color=CRIMSON, bold=True, space_after=6.0),
            p_simple("Mức giảm CFU chưa thay thế chứng minh giảm nguy cơ bệnh; kết luận an toàn lô hàng vẫn cần kiểm nghiệm trực tiếp.", size=14.0, color=BODY, space_after=0.0, line_spacing=1.28),
        ],
    )
    add_rect(s4, 6.08, 1.78, 0.012, 4.70, fill=HAIRLINE)
    add_textbox(
        s4,
        6.32,
        1.78,
        3.28,
        1.85,
        [
            p_simple("≥ 3,0 log₁₀", size=32.0, color=CRIMSON, bold=True, space_after=6.0, line_spacing=1.05),
            p_simple("Tương ứng giảm ≥ 99,9% CFU", size=15.0, color=INK, bold=True, space_after=6.0),
            p_simple("Ngưỡng đánh giá hiệu lực thống nhất trong nghiên cứu.", size=13.5, color=BODY, space_after=0.0, line_spacing=1.22),
        ],
    )
    scale_rows = [
        ("1 log₁₀", "Giảm 90% CFU (còn 1/10)", INK),
        ("2 log₁₀", "Giảm 99% CFU (còn 1/100)", INK),
        ("6 log₁₀", "Giảm 99,9999% (cận LOD)", NAVY),
    ]
    sy = 3.86
    for lbl, txt, col in scale_rows:
        add_rect(s4, 6.32, sy - 0.06, 3.28, 0.01, fill=HAIRLINE)
        add_textbox(s4, 6.32, sy, 1.05, 0.56, [p_simple(lbl, size=15.0, color=col, bold=True, space_after=0.0)], anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s4, 7.40, sy, 2.20, 0.56, [p_simple(txt, size=13.5, color=BODY, space_after=0.0, line_spacing=1.18)], anchor=MSO_ANCHOR.MIDDLE)
        sy += 0.72
    built_slides.append(s4)

    # ── SLIDE 5: 1.2 Nghịch lý thực nghiệm & 3 Khoảng trống ──
    s5 = add_content_chrome(
        prs,
        "Ba khoảng trống hạn chế khả năng suy rộng hiệu quả PAW",
        "01 · Giới thiệu",
        "1.2. Đối lập giữa huyền phù lỏng/tại chỗ (3–6 log₁₀) và thực phẩm rắn (−0,01–1,60 log₁₀).",
        5,
    )
    add_textbox(
        s5,
        0.40,
        1.68,
        4.40,
        1.42,
        [
            p_simple("3,0 – >6,0 log₁₀", size=28.0, color=NAVY, bold=True, space_after=4.0, line_spacing=1.05),
            p_simple("Huyền phù lỏng hoặc rửa tại chỗ [1, 4, 7, 12]", size=13.5, color=INK, bold=True, space_after=0.0),
        ],
    )
    add_rect(s5, 4.96, 1.72, 0.015, 1.26, fill=HAIRLINE)
    add_textbox(
        s5,
        5.18,
        1.68,
        4.42,
        1.42,
        [
            p_simple("−0,01 – 1,60 log₁₀", size=28.0, color=CRIMSON, bold=True, space_after=4.0, line_spacing=1.05),
            p_simple("Thực phẩm rắn dùng PAW tạo sẵn [2, 5, 19]", size=13.5, color=INK, bold=True, space_after=0.0),
        ],
    )
    gaps = [
        ("01 · Đơn vị phân tích & LOD", "Gộp nhiều điều kiện trong một bài gây lặp giả; hai nghiên cứu đạt trần chỉ ghi nhận cận dưới (≥ 4,0; > 6,0)."),
        ("02 · Dữ liệu khuyết & FAIR", "6/22 nghiên cứu thiếu pH (3/3 đạm động vật); thiếu chuẩn hóa từ điển biến và truy xuất nguồn mở."),
        ("03 · Dự báo ngoài mẫu", "Hệ số hồi quy có ý nghĩa chưa bảo đảm dự báo chính xác; cần kiểm tra hiệu chuẩn và rủi ro FP/FN."),
    ]
    gy = 3.24
    for title_g, desc_g in gaps:
        add_rect(s5, 0.40, gy, 9.20, 0.012, fill=HAIRLINE)
        add_textbox(s5, 0.40, gy + 0.14, 3.15, 0.96, [p_simple(title_g, size=15.0, color=CRIMSON, bold=True, space_after=0.0, line_spacing=1.18)], anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s5, 3.68, gy + 0.14, 5.92, 0.96, [p_simple(desc_g, size=14.0, color=BODY, space_after=0.0, line_spacing=1.24)], anchor=MSO_ANCHOR.MIDDLE)
        gy += 1.18
    built_slides.append(s5)

    # ── SLIDE 6: 1.3 PECO, Mục tiêu & Giả thuyết ──
    s6 = add_content_chrome(
        prs,
        "Ba mục tiêu phân biệt chênh lệch nhóm với khả năng dự báo",
        "01 · Giới thiệu",
        "1.3. Thiết kế khung PECO cho nghiên cứu thứ cấp, ba mục tiêu kiểm định và cặp giả thuyết hai phía.",
        6,
    )
    add_academic_table(
        s6,
        0.40,
        1.74,
        [0.85, 3.25],
        [0.44, 0.72, 0.72, 0.72, 0.82],
        [
            ["PECO", "Định nghĩa phạm vi phân tích"],
            ["P", "22 nghiên cứu PAW đơn thuần (vi khuẩn + P33 TVC + P26 nấm)"],
            ["E", "Thực phẩm rắn xử lý bằng PAW tạo sẵn"],
            ["C", "Huyền phù lỏng hoặc rửa tại chỗ"],
            ["O", "Mức giảm log₁₀ CFU & đạt ngưỡng ≥ 3,0 log₁₀"],
        ],
        hdr_pt=13.0,
        body_pt=12.5,
        bold_last_col0=False,
    )
    mts_6 = [
        ("MT1 · So sánh hai nhóm", "Chênh lệch mức giảm log₁₀, ngưỡng ≥ 3,0 log₁₀, bảo toàn LOD và kiểm tra độ nhạy loại P26."),
        ("MT2 · Hiệu chỉnh đa biến & Nội bài", "Hệ số nền rắn qua Tobit MLE (N = 16) vs OLS-HC3 (N = 14) + yếu tố nội bài (P02, P05, P10)."),
        ("MT3 · Dự báo LOOCV & Rủi ro", "Đánh giá LOOCV ngoài mẫu, hiệu chuẩn xác suất và sai số dương tính/âm tính giả (FP/FN)."),
    ]
    my6 = 1.74
    for m_hdr, m_desc in mts_6:
        add_rect(s6, 4.78, my6 + 0.04, 0.055, 0.92, fill=CRIMSON)
        add_textbox(
            s6,
            4.94,
            my6,
            4.66,
            1.02,
            [
                p_simple(m_hdr, size=14.5, color=INK, bold=True, space_after=3.0),
                p_simple(m_desc, size=13.5, color=BODY, space_after=0.0, line_spacing=1.22),
            ],
            anchor=MSO_ANCHOR.MIDDLE,
        )
        my6 += 1.18
    add_rect(s6, 0.40, 5.56, 9.20, 0.025, fill=CRIMSON)
    add_textbox(
        s6,
        0.40,
        5.70,
        9.20,
        0.92,
        [
            {
                "align": PP_ALIGN.LEFT,
                "space_after": 0.0,
                "line_spacing": 1.25,
                "runs": [
                    ("Giả thuyết thống kê (α = 0,05 hai phía):  ", 14.0, CRIMSON, True, False),
                    ("H₀: θ = 0   so với   Hₐ: θ ≠ 0   (θ có thể là Δμ, Δπ hoặc β_rắn)", 14.0, INK, True, False),
                ],
            }
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    built_slides.append(s6)

    # ── SLIDE 7: Section 02 Divider ──
    built_slides.append(
        add_section_divider(
            prs,
            "02",
            "ĐỐI TƯỢNG VÀ PHƯƠNG PHÁP",
            [
                "2.1. Sàng lọc nghiên cứu, kiểm toán FAIR và dữ liệu khuyết",
                "2.2. Từ điển dữ liệu, phân nhóm và kiểm duyệt phải",
                "2.3. Kế hoạch phân tích thống kê (SAP) và đánh giá dự báo",
            ],
            7,
        )
    )

    # ── SLIDE 8: 2.1 Sàng lọc, FAIR & Missingness ──
    s8 = add_content_chrome(
        prs,
        "Cả ba nghiên cứu về đạm động vật đều thiếu biến pH",
        "02 · Phương pháp",
        "2.1. Sàng lọc 40 công bố OpenAlex còn 22 bài sạch, kiểm toán FAIR và dữ liệu khuyết pH.",
        8,
    )
    funnel = [
        ("40 PDF", "OpenAlex 2016–2026", False),
        ("−15 bài", "Loại phối hợp / ngoài chuẩn", False),
        ("−3 bài", "Chỉ làm nền hóa học", False),
        ("22 bài", "120 điều kiện sạch", True),
    ]
    fx = 0.40
    for idx, (big, sub, is_final) in enumerate(funnel):
        add_rect(s8, fx, 1.70, 2.02, 1.05, fill=CRIMSON if is_final else ROW_STRIPE, line_color=None if is_final else HAIRLINE, line_pt=1.0)
        add_textbox(
            s8,
            fx + 0.06,
            1.76,
            1.90,
            0.94,
            [
                p_simple(big, size=22.0, color=WHITE if is_final else (INK if idx == 0 else MUTED), bold=True, align=PP_ALIGN.CENTER, space_after=3.0),
                p_simple(sub, size=11.5, color=ROSE_PALE if is_final else BODY, bold=is_final, align=PP_ALIGN.CENTER, space_after=0.0, line_spacing=1.12),
            ],
            anchor=MSO_ANCHOR.MIDDLE,
        )
        if idx < 3:
            add_textbox(s8, fx + 2.02, 2.00, 0.37, 0.44, [p_simple("→", size=16.0, color=CRIMSON if idx == 2 else MUTED, bold=True, align=PP_ALIGN.CENTER, space_after=0.0)], anchor=MSO_ANCHOR.MIDDLE)
        fx += 2.39

    add_rect(s8, 0.40, 3.00, 9.20, 0.012, fill=HAIRLINE)
    add_rect(s8, 0.40, 3.22, 0.055, 3.25, fill=NAVY)
    add_textbox(
        s8,
        0.56,
        3.18,
        4.15,
        3.35,
        [
            p_simple("Kiểm toán chuẩn FAIR (22 bài)", size=15.0, color=NAVY, bold=True, space_after=10.0),
            p_simple("• Findable: Gắn mã định danh và 22/22 DOI thực tế.", size=13.5, color=BODY, space_after=8.0, line_spacing=1.24),
            p_simple("• Accessible: Nguồn mở OpenAlex và kho lưu trữ.", size=13.5, color=BODY, space_after=8.0, line_spacing=1.24),
            p_simple("• Interoperable: Định dạng CSV UTF-8, JSON chuẩn hóa.", size=13.5, color=BODY, space_after=8.0, line_spacing=1.24),
            p_simple("• Reusable: Từ điển biến đầy đủ và seed = 42.", size=13.5, color=BODY, space_after=0.0, line_spacing=1.24),
        ],
    )
    add_rect(s8, 4.98, 3.22, 0.055, 3.25, fill=CRIMSON)
    add_textbox(
        s8,
        5.14,
        3.18,
        4.46,
        3.35,
        [
            p_simple("Kiểm toán dữ liệu khuyết: pH thiếu 6/22", size=15.0, color=CRIMSON, bold=True, space_after=10.0),
            p_simple("• Nhóm đạm động vật (thịt, cá, tôm): 3/3 thiếu pH.", size=13.5, color=INK, bold=True, space_after=8.0, line_spacing=1.24),
            p_simple("• Lỏng/Tại chỗ (2/11) vs Rắn/Tạo sẵn (4/11): Fisher p = 0,6351.", size=13.5, color=BODY, space_after=8.0, line_spacing=1.24),
            p_simple("• Chưa đủ cơ sở bác bỏ MCAR; cơ chế MAR và MNAR chưa phân tách được.", size=13.5, color=BODY, space_after=0.0, line_spacing=1.24),
        ],
    )
    built_slides.append(s8)

    # ── SLIDE 9: 2.2 Từ điển dữ liệu & kiểm duyệt phải ──
    s9 = add_content_chrome(
        prs,
        "Hai nghiên cứu chỉ xác định được cận dưới mức giảm",
        "02 · Phương pháp",
        "2.2. Kho dữ liệu hai tầng theo DATA_DICTIONARY.md và cơ chế bảo toàn kiểm duyệt LOD.",
        9,
    )
    add_academic_table(
        s9,
        0.40,
        1.72,
        [2.20, 1.80, 5.20],
        [0.44, 0.56, 0.56],
        [
            ["Cấp dữ liệu", "Kích thước", "Đơn vị phân tích và vai trò"],
            ["Cấp nghiên cứu", "22 × 14", "1 đại diện chuẩn mỗi bài; loại lặp giả cho kiểm định chính"],
            ["Cấp điều kiện", "120 × 43", "Toàn bộ điều kiện sạch; phân tích nội bài và kiểm tra gộp thô"],
        ],
        hdr_pt=13.0,
        body_pt=13.0,
        right_cols={1},
    )
    add_rect(s9, 0.40, 3.66, 4.42, 0.045, fill=NAVY)
    add_textbox(
        s9,
        0.40,
        3.80,
        4.42,
        2.75,
        [
            p_simple("Hai nhóm so sánh cân bằng (11 vs 11)", size=15.0, color=NAVY, bold=True, space_after=10.0),
            p_simple("• Nhóm 1 (11 bài): 9 huyền phù lỏng + 2 rửa vỏ trứng tại chỗ [1, 3, 4, 6–12, 14].", size=13.5, color=BODY, space_after=8.0, line_spacing=1.24),
            p_simple("• Nhóm 2 (11 bài): 3 đạm động vật + 8 thực vật dùng PAW tạo sẵn [2, 5, 13, 15–22].", size=13.5, color=BODY, space_after=0.0, line_spacing=1.24),
        ],
    )
    add_rect(s9, 5.18, 3.66, 4.42, 0.045, fill=CRIMSON)
    add_textbox(
        s9,
        5.18,
        3.80,
        4.42,
        2.75,
        [
            p_simple("Kiểm duyệt phải do giới hạn phát hiện", size=15.0, color=CRIMSON, bold=True, space_after=10.0),
            p_simple("• P15 ≥ 4,0 log₁₀ và P21 > 6,0 log₁₀ chỉ ghi nhận cận dưới (δ = 0).", size=13.5, color=INK, bold=True, space_after=8.0, line_spacing=1.24),
            p_simple("• Không gán ND = 0 và không xóa bỏ; bảo toàn trong Tobit MLE, Log-Rank và phân loại ≥ 3,0 log₁₀.", size=13.5, color=BODY, space_after=0.0, line_spacing=1.24),
        ],
    )
    built_slides.append(s9)

    # ── SLIDE 10: 2.3 Statistical Analysis Plan (SAP) ──
    s10 = add_content_chrome(
        prs,
        "Kế hoạch phân tích gắn từng mục tiêu với kiểm định và power",
        "02 · Phương pháp",
        "2.3. Kế hoạch phân tích chuẩn hóa (tách kiểm định chính & độ nhạy): α = 0,05 hai phía, KTC 95%, seed = 42.",
        10,
    )
    add_academic_table(
        s10,
        0.40,
        1.80,
        [2.25, 4.85, 2.10],
        [0.48, 0.82, 0.82, 0.82, 0.82],
        [
            ["Mục tiêu", "Phương pháp thống kê & Kiểm định giả định", "Power ước tính"],
            ["MT1 · Trung bình (N=20)", "Welch t, Mann–Whitney, Cohen's d, bootstrap 10.000; Shapiro & Levene", "94,7% (Welch)"],
            ["MT1 · Tỷ lệ đạt (N=22)", "Fisher exact, KTC Wilson, Newcombe RD, Log-Rank / Peto–Prentice LOD", "93,6% (Fisher MC)"],
            ["MT2 · Hiệu chỉnh (N=16)", "Tobit MLE (N=16) vs OLS-HC3 (N=14) hiệu chỉnh pH, thời gian; LOSO 16 vòng", "83,8% (Wald cục bộ)"],
            ["MT3 · Dự báo (N=14/16)", "LOOCV cấp bài: RMSE/R², AUROC/AUPRC, Brier, calibration, lỗi FP/FN", "Đánh giá ngoài mẫu"],
        ],
        hdr_pt=13.5,
        body_pt=13.0,
        right_cols={2},
    )
    add_rect(s10, 0.40, 5.78, 9.20, 0.025, fill=CRIMSON)
    add_textbox(
        s10,
        0.40,
        5.90,
        9.20,
        0.85,
        [
            p_simple(
                "Tách biệt hoàn toàn suy luận cấp bài (mỗi bài 1 đại diện độc lập) với tổng hợp cấp điều kiện (120 dòng) và kiểm tra nhạy cảm sai số (random_seed = 42).",
                size=13.5,
                color=INK,
                bold=True,
                space_after=0.0,
                line_spacing=1.24,
            )
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    built_slides.append(s10)

    # ── SLIDE 11: Section 03 Divider ──
    built_slides.append(
        add_section_divider(
            prs,
            "03",
            "KẾT QUẢ NGHIÊN CỨU",
            [
                "3.1. Phân bố hiệu quả và tỷ lệ đạt ngưỡng (N = 22)",
                "3.2. So sánh hai nhóm và lực kiểm định — MT1",
                "3.3. Hồi quy đa biến có kiểm duyệt pH & thời gian — MT2",
                "3.4. Dự báo ngoài mẫu, hiệu chuẩn và rủi ro FP/FN — MT3",
            ],
            11,
        )
    )

    # ── SLIDE 12: 3.1 Tổng quan N=22 (Fig 1 left + KPIs & Wilson table right) ──
    s12 = add_content_chrome(
        prs,
        "Chín trong 11 bài thực phẩm rắn dưới mốc 3,0 log₁₀",
        "03 · Kết quả",
        "3.1. Phân bố 22 nghiên cứu độc lập và khoảng tin cậy Wilson cho tỷ lệ đạt ngưỡng ≥ 3,0 log₁₀.",
        12,
    )
    add_picture_fit(s12, FIG_DIR / "fig1_study_overview.png", 0.40, 1.72, 5.55, 4.90, center_in_box=True)
    add_textbox(
        s12,
        6.12,
        1.72,
        3.48,
        2.55,
        [
            p_simple("2,555 ± 1,730 log₁₀", size=22.0, color=INK, bold=True, space_after=4.0),
            p_simple("20 bài không bị chặn: Trung vị 2,745 (IQR 2,498)", size=13.0, color=CRIMSON, bold=True, space_after=8.0, line_spacing=1.20),
            p_simple("Shapiro–Wilk p = 0,400 · Levene p = 0,563. Khi gộp 2 cận LOD (N = 22), trung vị đạt 3,065 log₁₀.", size=13.0, color=BODY, space_after=0.0, line_spacing=1.24),
        ],
    )
    add_academic_table(
        s12,
        6.12,
        4.42,
        [1.28, 0.78, 1.42],
        [0.44, 0.64, 0.64],
        [
            ["Nhóm (N=22)", "Đạt mốc", "KTC 95% Wilson"],
            ["Lỏng / Tại chỗ", "90,9%", "[62,3%; 98,4%]"],
            ["Rắn / Tạo sẵn", "18,2%", "[5,1%; 47,7%]"],
        ],
        hdr_pt=12.0,
        body_pt=12.0,
        right_cols={1, 2},
    )
    built_slides.append(s12)

    # ── SLIDE 13: 3.2 (MT1) So sánh 2 nhóm ──
    s13 = add_content_chrome(
        prs,
        "Nhóm lỏng/tại chỗ có mức giảm trung bình cao hơn 2,313 log₁₀",
        "03 · Kết quả",
        "3.2. Kết quả MT1: Chênh lệch trung bình 2,313 log₁₀ (Welch p = 0,0017; lực kiểm định 94,7%).",
        13,
    )
    add_picture_fit(s13, FIG_DIR / "fig2_two_group_comparisons.png", 0.40, 1.64, 6.85, 3.14, center_in_box=False)
    add_textbox(
        s13,
        7.38,
        1.64,
        2.22,
        3.14,
        [
            p_simple("CHÊNH LỆCH TB", size=11.0, color=CRIMSON, bold=True, space_after=4.0),
            p_simple("+2,313 log₁₀", size=23.0, color=CRIMSON, bold=True, space_after=6.0, line_spacing=1.05),
            p_simple("3,828 vs 1,514 log₁₀\n(N = 20: 9 vs 11 bài)", size=13.0, color=INK, bold=True, space_after=8.0, line_spacing=1.20),
            p_simple("Welch p = 0,0017\nPower = 94,7%", size=13.0, color=NAVY, bold=True, space_after=0.0, line_spacing=1.22),
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_academic_table(
        s13,
        0.40,
        4.94,
        [2.75, 2.45, 4.00],
        [0.42, 0.44, 0.44, 0.44],
        [
            ["Chỉ số MT1", "Ước lượng", "KTC 95% / Kiểm định"],
            ["Chênh lệch TB (N = 20)", "+2,313 log₁₀", "Welch [1,026; 3,601] · Boot [1,159; 3,414]"],
            ["Kích thước hiệu ứng d", "1,781", "t không TT [0,710; 2,817] · Power gộp 96,3%"],
            ["Phi tham số & LOD", "U = 87,0 · χ² = 14,9", "MW p = 0,0049 · Log-Rank N=22 p = 0,0001"],
        ],
        hdr_pt=12.5,
        body_pt=12.5,
    )
    built_slides.append(s13)

    # ── SLIDE 14: 3.2 (MT1 tiếp) Tỷ lệ đạt mốc >= 3,0 log10 ──
    s14 = add_content_chrome(
        prs,
        "Tỷ lệ đạt 3,0 log₁₀ chênh lệch 72,7 điểm phần trăm",
        "03 · Kết quả",
        "3.2. Kết quả MT1 (tiếp): Khác biệt tỷ lệ đạt ngưỡng (Fisher p = 0,0019) bền vững qua kiểm tra P14.",
        14,
    )
    add_picture_fit(s14, FIG_DIR / "fig6_threshold_3log_rates.png", 0.40, 1.64, 6.75, 3.15, center_in_box=False)
    add_textbox(
        s14,
        7.30,
        1.64,
        2.30,
        3.15,
        [
            p_simple("90,9% vs 18,2%", size=21.0, color=CRIMSON, bold=True, space_after=6.0, line_spacing=1.08),
            p_simple("RD = +72,7 điểm %", size=14.5, color=INK, bold=True, space_after=6.0),
            p_simple("Fisher p = 0,0019\nPower MC = 93,6%", size=13.5, color=NAVY, bold=True, space_after=6.0, line_spacing=1.22),
            p_simple("Hình 3: Cấp bài N=22 (A) và cấp điều kiện N=117 (B).", size=11.5, color=MUTED, italic=True, space_after=0.0, line_spacing=1.18),
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_academic_table(
        s14,
        0.40,
        4.94,
        [2.50, 2.00, 4.70],
        [0.42, 0.44, 0.44, 0.44],
        [
            ["Nhóm / Độ nhạy (N=22)", "Tỷ lệ đạt", "KTC 95% / Kiểm định"],
            ["Lỏng / Tại chỗ (10/11)", "90,9%", "Wilson [62,3%; 98,4%]"],
            ["Rắn tạo sẵn (2/11)", "18,2%", "Wilson [5,1%; 47,7%] · Newcombe RD [31,6; 87,8]"],
            ["Độ nhạy P14 tính là thất bại", "9/11 vs 2/11", "Fisher p = 0,0089 (khác biệt vẫn có ý nghĩa)"],
        ],
        hdr_pt=12.5,
        body_pt=12.5,
        right_cols={1},
    )
    built_slides.append(s14)

    # ── SLIDE 15: 3.3 (MT2) Hồi quy Tobit MLE & OLS ──
    s15 = add_content_chrome(
        prs,
        "Nhóm thực phẩm rắn có hiệu lực thấp hơn sau hiệu chỉnh",
        "03 · Kết quả",
        "3.3. Kết quả MT2: Hệ số nhóm rắn âm trong Tobit (N = 16) và OLS-HC3 (N = 14) khi giữ pH, thời gian.",
        15,
    )
    add_picture_fit(s15, FIG_DIR / "fig7_censored_tobit_and_multivar.png", 0.40, 1.64, 6.80, 3.12, center_in_box=False)
    add_textbox(
        s15,
        7.34,
        1.64,
        2.26,
        3.12,
        [
            p_simple("TOBIT β_RẮN (N = 16)", size=11.0, color=CRIMSON, bold=True, space_after=4.0),
            p_simple("−1,998 log₁₀", size=23.0, color=CRIMSON, bold=True, space_after=6.0, line_spacing=1.05),
            p_simple("Wald p = 0,0032\nPower cục bộ = 83,8%", size=13.5, color=INK, bold=True, space_after=8.0, line_spacing=1.22),
            p_simple("pH: p = 0,3762 (Power 14,3%; chưa đủ lực kết luận).", size=12.5, color=BODY, space_after=0.0, line_spacing=1.20),
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_academic_table(
        s15,
        0.40,
        4.94,
        [2.40, 1.45, 4.15, 1.20],
        [0.42, 0.44, 0.44, 0.44],
        [
            ["Mô hình MT2", "β (nền rắn)", "KTC 95% Wald/HC3 & Bootstrap", "Giá trị p"],
            ["Tobit MLE (N = 16)", "−1,998 log₁₀", "Wald [−3,328; −0,668] · Boot [−3,441; −0,612]", "0,0032"],
            ["OLS–HC3 (N = 14)", "−1,720 log₁₀", "HC3 [−3,353; −0,088] · Boot [−3,177; −0,175]", "0,0407"],
            ["LOSO 16 vòng (Tobit)", "[−2,331; −1,787]", "Bỏ vỏ trứng [4]: β = −1,949 (p = 0,0081)", "≤ 0,0148"],
        ],
        hdr_pt=12.5,
        body_pt=12.0,
        right_cols={1, 3},
    )
    built_slides.append(s15)

    # ── SLIDE 16: 3.4 (MT3) Hiệu chuẩn & Rủi ro dự báo LOOCV ──
    s16 = add_content_chrome(
        prs,
        "Mô hình dự báo còn nhiều sai số trên thực phẩm rắn",
        "03 · Kết quả",
        "3.4. Kết quả MT3: LOOCV ngoài mẫu (R² âm, hiệu chuẩn kém hơn baseline phân tầng và sót ca đạt tầng rắn).",
        16,
    )
    add_picture_fit(s16, FIG_DIR / "fig8_calibration_risk_v2.png", 0.40, 1.66, 5.78, 3.22, center_in_box=False)
    add_textbox(
        s16,
        6.34,
        1.66,
        3.26,
        3.22,
        [
            p_simple("LOOCV NGOÀI MẪU (KTC 95%)", size=11.0, color=CRIMSON, bold=True, space_after=3.0),
            p_simple("R² = −0,472 [−2,891; 0,416]", size=18.5, color=CRIMSON, bold=True, space_after=3.0, line_spacing=1.06),
            p_simple("OLS LOOCV R² = −0,236 · P11+P26 = 58,9% SSE", size=11.8, color=INK, bold=True, space_after=5.0),
            p_simple("AUROC 0,733 [0,417; 1,000] (N = 16)", size=12.5, color=NAVY, bold=True, space_after=3.0),
            p_simple("AUPRC 0,781 [0,547; 1,000] · F1 0,842 [0,632; 1,000]", size=11.2, color=NAVY, bold=True, space_after=4.0),
            p_simple("Brier 0,200 [0,082; 0,339] vs nền 0,192", size=12.2, color=INK, bold=True, space_after=4.0),
            p_simple("Hiệu chuẩn: Chặn 0,610 · Góc 0,593", size=12.0, color=BODY, bold=True, space_after=0.0),
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_academic_table(
        s16,
        0.40,
        5.04,
        [1.70, 2.00, 2.30, 3.20],
        [0.42, 0.44, 0.44],
        [
            ["Ngưỡng xác suất", "Dương tính giả (FP)", "Âm tính giả (FN)", "Hiệu năng tầng thực phẩm rắn (n = 7)"],
            ["0,50", "1 (P11)", "2 (P28, P30)", "TP = 0, TN = 5, FN = 2 · Sens chung 0,80 [0,49; 0,94]"],
            ["0,70", "1 (P11)", "5 (P05, P08, P10, P28, P30)", "TP = 0, FN = 2 · Sens chung 0,50 [0,24; 0,76]"],
        ],
        hdr_pt=12.0,
        body_pt=11.5,
    )
    add_textbox(
        s16,
        0.40,
        6.42,
        9.20,
        0.42,
        [p_simple("Cảnh báo phân tầng: Tại cả hai ngưỡng 0,50 và 0,70, mô hình bỏ sót 2/2 ca thực phẩm rắn đạt ngưỡng (TP = 0).", size=13.0, color=CRIMSON, bold=True, space_after=0.0)],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    built_slides.append(s16)

    # ── SLIDE 17: Section 04 Divider ──
    built_slides.append(
        add_section_divider(
            prs,
            "04",
            "THẢO LUẬN",
            [
                "4.1. Phân tầng hiệu lực, ghép cặp nội bài và thiên kiến tổng hợp",
                "4.2. Rủi ro an toàn sinh học (FP/FN), công bằng và đạo đức CDSS",
                "4.3. Giới hạn dữ liệu, khả năng tái lập và kho lưu trữ 7 thư mục",
            ],
            17,
        )
    )

    # ── SLIDE 18: 4.1 Phân tầng, ghép cặp nội bài & Spearman ──
    s18 = add_content_chrome(
        prs,
        "Cách gộp dữ liệu làm thay đổi hiệu lực ước lượng",
        "04 · Thảo luận",
        "4.1. Phân biệt ước lượng cấp bài với gộp thô điều kiện, bằng chứng nội bài P02/P05/P10 và Spearman.",
        18,
    )
    add_textbox(s18, 0.40, 1.66, 9.20, 0.34, [p_simple("Thực phẩm giàu đạm động vật (log₁₀ CFU/g): chênh lệch theo đơn vị tổng hợp", size=14.0, color=INK, bold=True, space_after=0.0)])
    tier_kpis = [
        ("0,886 log₁₀", "Đại diện cấp bài (3 bài)", NAVY),
        ("0,908 log₁₀", "Trung bình đều bài (38 ĐK)", INK),
        ("0,297 log₁₀", "Gộp thô (P02 chiếm 36/38 ĐK)", CRIMSON),
    ]
    tx = 0.40
    for idx, (num, lbl, col) in enumerate(tier_kpis):
        add_textbox(
            s18,
            tx,
            2.04,
            2.86,
            1.02,
            [
                p_simple(num, size=24.0, color=col, bold=True, space_after=4.0, line_spacing=1.05),
                p_simple(lbl, size=13.5, color=BODY, bold=True, space_after=0.0),
            ],
        )
        if idx < 2:
            add_rect(s18, tx + 3.00, 2.08, 0.012, 0.90, fill=HAIRLINE)
        tx += 3.17

    add_rect(s18, 0.40, 3.18, 9.20, 0.012, fill=HAIRLINE)
    add_picture_fit(s18, FIG_DIR / "fig2b_p02_paired.png", 0.40, 3.34, 3.85, 3.36, center_in_box=True)
    add_textbox(
        s18,
        4.48,
        3.36,
        5.12,
        3.32,
        [
            p_simple("Bằng chứng nội bài & Kiểm tra thiên kiến", size=15.0, color=INK, bold=True, space_after=10.0),
            p_simple("• Thịt gà P02 [2]: E. coli giảm mạnh hơn S. aureus ở 18/18 cặp (Wilcoxon p = 0,0002).", size=13.5, color=BODY, space_after=10.0, line_spacing=1.24),
            p_simple("• Vỏ trứng tại chỗ P05/P10 [4, 7]: Thời gian 30–120 s (F = 244,6) và tương tác 2 đầu phun × thể tích (F(3, 14) = 27,8; p < 0,0001).", size=13.5, color=BODY, space_after=10.0, line_spacing=1.24),
            p_simple("• Spearman thăm dò (N = 22): Năm công bố ρ = −0,072 (p = 0,747); số điều kiện ρ = 0,335 (p = 0,130).", size=13.5, color=NAVY, bold=True, space_after=0.0, line_spacing=1.24),
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    built_slides.append(s18)

    # ── SLIDE 19: 4.2 An toàn sinh học, nhạy cảm P14 & Đạo đức CDSS ──
    s19 = add_content_chrome(
        prs,
        "Sai số dự báo đặt ra rủi ro an toàn sinh học",
        "04 · Thảo luận",
        "4.2. Hậu quả phân loại FP/FN tại ngưỡng 0,50, độ nhạy P14 và yêu cầu giám sát con người.",
        19,
    )
    add_academic_table(
        s19,
        0.40,
        1.78,
        [2.45, 2.45, 4.30],
        [0.46, 0.78, 0.78],
        [
            ["Sai số tại ngưỡng 0,50", "Nghiên cứu bị lệch", "Hệ quả quyết định an toàn sinh học"],
            ["FP = 1 (Dương tính giả)", "P11 [8] (Xác suất dự báo 86,2% vs 0,80)", "Đánh giá nhầm ca chưa đạt thành an toàn → nguy cơ xuất lô lỗi"],
            ["FN = 2 (Âm tính giả)", "P28 [16], P30 [18] (3,13 & 3,46)", "Bỏ sót toàn bộ ca đạt ở nhóm thực phẩm rắn (tầng rắn TP = 0)"],
        ],
        hdr_pt=13.0,
        body_pt=13.0,
    )
    add_rect(s19, 0.40, 4.02, 9.20, 0.012, fill=HAIRLINE)
    add_rect(s19, 0.40, 4.24, 0.055, 1.00, fill=CRIMSON)
    add_textbox(
        s19,
        0.56,
        4.20,
        9.04,
        1.08,
        [
            p_simple("Độ nhạy khi phân loại P14 (≈ 3,00 log₁₀) là thất bại:", size=14.5, color=CRIMSON, bold=True, space_after=4.0),
            p_simple("AUROC giảm từ 0,733 xuống 0,651 · Brier tăng từ 0,2003 lên 0,2379 — hiệu năng nhạy với ranh giới nhãn.", size=14.0, color=INK, bold=True, space_after=0.0),
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_rect(s19, 0.40, 5.48, 9.20, 0.025, fill=NAVY)
    add_textbox(
        s19,
        0.40,
        5.62,
        9.20,
        1.05,
        [
            p_simple("Nguyên tắc đạo đức & triển khai CDSS:", size=14.5, color=NAVY, bold=True, space_after=4.0),
            p_simple("• Chỉ dùng hỗ trợ ra quyết định có giám sát con người (Human-in-the-loop); bắt buộc kiểm nghiệm vi sinh trực tiếp trước khi phê duyệt lô hàng.", size=13.5, color=BODY, space_after=0.0, line_spacing=1.24),
        ],
    )
    built_slides.append(s19)

    # ── SLIDE 20: 4.3 Giới hạn & Khả năng tái lập (7 thư mục) ──
    s20 = add_content_chrome(
        prs,
        "Dữ liệu hạn chế khái quát hóa; kho mã nguồn bảo đảm tái lập",
        "04 · Thảo luận",
        "4.3. Bốn giới hạn suy diễn thống kê và kiến trúc lưu trữ kiểm chứng theo sổ tay môn học.",
        20,
    )
    limits = [
        ("1. Cỡ mẫu nhỏ: ", "22 nghiên cứu toàn kho; chỉ 16 bài đủ pH và thời gian cho hồi quy đa biến."),
        ("2. Khuyết dữ liệu lệch tầng: ", "6/22 bài thiếu pH, gồm 3/3 nghiên cứu đạm động vật."),
        ("3. Đồng biến nền – chế độ: ", "Thực phẩm rắn chủ yếu dùng PAW tạo sẵn; vỏ trứng dùng tại chỗ."),
        ("4. Đối chứng không đồng nhất: ", "Kết hợp nước/PBS và mẫu chưa rửa, đã kiểm chứng độ nhạy theo tập con."),
    ]
    lim_pars = [p_simple("Giới hạn dữ liệu", size=15.5, color=INK, bold=True, space_after=12.0)]
    for head_l, body_l in limits:
        lim_pars.append(
            {
                "align": PP_ALIGN.LEFT,
                "space_after": 12.0,
                "line_spacing": 1.24,
                "runs": [(head_l, 13.5, CRIMSON, True, False), (body_l, 13.5, BODY, False, False)],
            }
        )
    add_textbox(s20, 0.40, 1.74, 4.35, 4.95, lim_pars)
    add_rect(s20, 4.94, 1.78, 0.015, 4.80, fill=HAIRLINE)

    add_textbox(
        s20,
        5.14,
        1.74,
        4.46,
        4.95,
        [
            p_simple("Kho lưu trữ 7 thư mục & Tái lập", size=15.5, color=NAVY, bold=True, space_after=12.0),
            p_simple("docs/ · data/ · notebooks/ · prompts/ · claims/ · reports/ · releases/", size=13.5, color=CRIMSON, bold=True, space_after=14.0, line_spacing=1.24),
            p_simple("• docs/01–08: Hoàn thiện đủ 8 biểu mẫu chuẩn hóa & AI_USAGE_DECLARATION.md.", size=13.5, color=BODY, space_after=10.0, line_spacing=1.24),
            p_simple("• claims/CLAIM_REGISTER.md: 20 tuyên bố (CLM-01–CLM-20) gắn nguồn & KTC 95%.", size=13.5, color=BODY, space_after=10.0, line_spacing=1.24),
            p_simple("• Tái lập tính toán: 3 notebook thực thi sạch với random_seed = 42 và biomed_stats_v2.json.", size=13.5, color=BODY, space_after=0.0, line_spacing=1.24),
        ],
    )
    built_slides.append(s20)

    # ── SLIDE 21: Section 05 Divider ──
    built_slides.append(
        add_section_divider(
            prs,
            "05",
            "KẾT LUẬN",
            [
                "5.1. Ba kết luận định lượng về hiệu lực, hồi quy và dự báo ngoài mẫu",
                "Khuyến nghị chuẩn hóa dữ liệu, thẩm định độc lập và kiểm nghiệm trực tiếp",
            ],
            21,
        )
    )

    # ── SLIDE 22: 5.1 Kết luận & Khuyến nghị (gắn mã Claim) ──
    s22 = add_content_chrome(
        prs,
        "Hiệu lực khác biệt rõ, khả năng dự báo ngoài mẫu còn hạn chế",
        "05 · Kết luận",
        "5.1. Tổng kết ba mục tiêu nghiên cứu gắn sổ đăng ký tuyên bố và khuyến nghị hành động.",
        22,
    )
    concl_rows = [
        ("MT1 · +2,313 log₁₀", "Nhóm Lỏng/Tại chỗ vượt thực phẩm rắn cả về trung bình (p = 0,0017; Power 94,7%) và tỷ lệ đạt 3 log (90,9% vs 18,2%; CLM-05–08).", INK, CRIMSON),
        ("MT2 · β = −1,998", "Sau hiệu chỉnh pH và thời gian, hệ số nhóm rắn vẫn âm trong Tobit (p = 0,0032) và OLS-HC3 (p = 0,0407; CLM-09–12).", CRIMSON, CRIMSON),
        ("MT3 · R² = −0,472", "Dự báo ngoài mẫu LOOCV kém hơn baseline nền mẫu (Brier 0,2003 vs 0,1918), bỏ sót cả 2 ca đạt tầng rắn (CLM-13–17).", NAVY, NAVY),
    ]
    cy22 = 1.76
    for idx, (hero, desc, hcol, bcol) in enumerate(concl_rows):
        add_rect(s22, 0.40, cy22 + 0.04, 0.06, 0.96, fill=bcol)
        add_textbox(s22, 0.56, cy22, 2.55, 1.04, [p_simple(hero, size=20.0, color=hcol, bold=True, space_after=0.0)], anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s22, 3.20, cy22, 6.40, 1.04, [p_simple(desc, size=14.0, color=BODY, space_after=0.0, line_spacing=1.24)], anchor=MSO_ANCHOR.MIDDLE)
        if idx < 2:
            add_rect(s22, 0.40, cy22 + 1.12, 9.20, 0.01, fill=HAIRLINE)
        cy22 += 1.22

    add_rect(s22, 0.40, 5.44, 9.20, 0.025, fill=CRIMSON)
    add_textbox(
        s22,
        0.40,
        5.58,
        9.20,
        1.10,
        [
            p_simple("Khuyến nghị: Chuẩn hóa dữ liệu RONS/pH, phát triển thử nghiệm PAW tại chỗ, thẩm định độc lập và duy trì kiểm nghiệm vi sinh trực tiếp.", size=14.0, color=INK, bold=True, space_after=6.0, line_spacing=1.22),
            p_simple("Đối chiếu bằng chứng đầy đủ: Sổ đăng ký tuyên bố CLM-01–CLM-20 (claims/CLAIM_REGISTER.md).", size=13.0, color=CRIMSON, bold=True, space_after=0.0),
        ],
    )
    built_slides.append(s22)

    # ── SLIDE 23: Thank You & Q&A on Layout 12 (1_Content with Caption / image9.png) ──
    s23 = prs.slides.add_slide(prs.slide_layouts[12])
    clear_placeholders(s23)
    add_textbox(
        s23,
        4.15,
        1.72,
        5.35,
        1.00,
        [
            p_simple("ĐẠI HỌC BÁCH KHOA HÀ NỘI  ·  HỎI & ĐÁP", size=11.5, color=CRIMSON, bold=True, space_after=8.0),
            p_simple("TRÂN TRỌNG CẢM ƠN!", size=30.0, color=INK, bold=True, space_after=0.0, line_spacing=1.08),
        ],
    )
    add_rect(s23, 4.15, 2.84, 1.35, 0.045, fill=GOLD)
    add_textbox(
        s23,
        4.15,
        3.04,
        5.35,
        0.96,
        [
            p_simple("Kính mong nhận được câu hỏi và ý kiến đóng góp của thầy/cô và các bạn.", size=15.0, color=BODY, space_after=0.0, line_spacing=1.30),
        ],
    )

    add_rect(s23, 4.15, 4.54, 0.055, 1.24, fill=CRIMSON)
    add_textbox(
        s23,
        4.32,
        4.50,
        5.18,
        1.32,
        [
            p_simple("Phương pháp thống kê và dữ liệu y sinh", size=13.0, color=INK, bold=True, space_after=6.0),
            p_simple("22 nghiên cứu · 120 điều kiện PAW · 2016–2026", size=13.0, color=BODY, space_after=6.0),
            p_simple("Kho lưu trữ chuẩn hóa · releases/v1.0.0", size=13.0, color=CRIMSON, bold=True, space_after=0.0),
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        s23,
        8.45,
        7.12,
        1.17,
        0.28,
        [p_simple("23 / 23", size=9.5, color=CRIMSON, bold=True, align=PP_ALIGN.RIGHT, space_after=0.0)],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    built_slides.append(s23)

    # Attach all 23 upgraded Vietnamese Speaker Notes
    notes_map = {
        1: "Kính thưa thầy cô và các bạn, khi một nghiên cứu ghi nhận hiệu quả khử khuẩn cao trong môi trường lỏng, liệu kết quả ấy có dự báo được hiệu quả trên thực phẩm rắn hay không? Để trả lời câu hỏi này, em thực hiện phân tích thứ cấp trên 22 nghiên cứu thực nghiệm về nước hoạt hóa plasma. Bài báo cáo tập trung vào ba vấn đề gồm mức độ khác biệt giữa hai nhóm, ảnh hưởng của các biến đồng thời và khả năng dự báo khi đánh giá trên dữ liệu ngoài mẫu.",
        2: "Báo cáo gồm năm phần theo đúng cấu trúc nghiên cứu và sổ tay môn học. Phần 1 đặt bài toán an toàn sinh học và ba mục tiêu theo khung PECO. Phần 2 trình bày kiểm toán FAIR, dữ liệu khuyết và kế hoạch phân tích. Phần 3 báo cáo kết quả ba mục tiêu. Phần 4 thảo luận phân tầng, rủi ro FP/FN, giới hạn và tái lập 7 thư mục, và Phần 5 tổng kết.",
        3: "Em xin bắt đầu Phần 1 gồm bối cảnh kiểm soát vi sinh, ba khoảng trống dữ liệu và mô hình nghiên cứu theo khung PECO.",
        4: "Trong kiểm soát vi sinh thực phẩm, các vi khuẩn như E. coli, Salmonella và S. aureus có ý nghĩa trực tiếp đối với an toàn sinh học. Hiệu quả khử khuẩn thường được biểu diễn bằng mức giảm logarit của số đơn vị hình thành khuẩn lạc. Mức giảm 3 log tương ứng với việc giảm 99,9% so với đối chứng. Trong nghiên cứu này, em sử dụng mức đó làm ngưỡng phân tích thống nhất. Việc kết luận một sản phẩm an toàn vẫn cần căn cứ vào kiểm nghiệm vi sinh và tiêu chuẩn áp dụng cho từng loại thực phẩm.",
        5: "Khi tổng hợp các nghiên cứu, em nhận thấy ba vấn đề cần giải quyết. Thứ nhất, một bài có thể cung cấp hàng chục điều kiện thực nghiệm, khiến việc gộp trực tiếp làm sai lệch trọng số và cỡ mẫu, đồng thời có 2 bài bị kiểm duyệt ngưỡng phát hiện. Thứ hai, dữ liệu pH còn thiếu và cách báo cáo chưa đồng nhất, ảnh hưởng đến khả năng tái sử dụng theo chuẩn FAIR. Thứ ba, một mô hình có hệ số hồi quy có ý nghĩa thống kê vẫn có thể dự báo thiếu chính xác, nên hiệu chuẩn ngoài mẫu và rủi ro FP/FN phải được đánh giá riêng.",
        6: "Em lựa chọn khung PECO vì đây là phân tích thứ cấp trên các nghiên cứu có đặc điểm nền mẫu và chế độ xử lý khác nhau. Mục tiêu thứ nhất đánh giá chênh lệch trung bình và chênh lệch tỷ lệ đạt ngưỡng. Mục tiêu thứ hai kiểm tra hệ số nhóm sau hiệu chỉnh pH và thời gian. Với từng tham số, giả thuyết không đặt giá trị bằng không và giả thuyết đối sử dụng kiểm định hai phía. Mục tiêu thứ ba đánh giá khả năng dự báo, mức hiệu chuẩn và sai số phân loại bằng kiểm định chéo.",
        7: "Tiếp theo, Phần 2 trình bày quy trình sàng lọc từ 40 bài còn 22 bài, kiểm toán FAIR và dữ liệu khuyết, cấu trúc dữ liệu hai tầng và kế hoạch phân tích thống kê.",
        8: "Từ 40 công bố thu thập qua OpenAlex, em giữ lại 22 nghiên cứu cho phân tích định lượng. Khi kiểm toán dữ liệu, em ghi nhận sáu bài thiếu pH, trong đó có cả ba nghiên cứu về thực phẩm giàu đạm động vật. So sánh tỷ lệ thiếu giữa hai nhóm chính (2/11 so với 4/11) bằng Fisher cho giá trị p bằng 0,6351. Kết quả này chưa đủ để xác nhận dữ liệu khuyết hoàn toàn ngẫu nhiên. Với thông tin hiện có, cơ chế MAR và MNAR cũng chưa thể phân biệt, nên khả năng sai lệch chọn mẫu cần được xem xét khi diễn giải hồi quy.",
        9: "Kho dữ liệu gồm hai bảng có chức năng khác nhau theo DATA_DICTIONARY.md. Bảng cấp bài chứa 22 quan sát và 14 biến, phục vụ so sánh độc lập giữa các nghiên cứu. Bảng cấp điều kiện chứa 120 dòng và 43 biến, dùng để phân tích sự biến thiên bên trong từng bài. Riêng P15 và P21 chỉ báo cáo cận dưới của mức giảm do giới hạn phát hiện. Giá trị thực có thể lớn hơn cận đã công bố, nên em giữ thông tin kiểm duyệt phải trong mô hình Tobit và phân loại đạt ngưỡng.",
        10: "Kế hoạch phân tích sử dụng mức ý nghĩa hai phía 5% và khoảng tin cậy 95%. Với MT1, em dùng Welch cho mức giảm liên tục và Fisher cho tỷ lệ đạt ngưỡng. MT2 sử dụng Tobit để giữ thông tin kiểm duyệt, đồng thời đối chiếu bằng OLS với sai số chuẩn HC3. MT3 thực hiện kiểm định chéo bỏ từng nghiên cứu, sau đó đánh giá khả năng phân biệt, hiệu chuẩn và sai số quyết định. Ba giá trị power được ước tính tại hiệu ứng quan sát tương ứng với Welch, mô phỏng Fisher và kiểm định Wald cục bộ.",
        11: "Sau khi chốt phương pháp, em xin chuyển sang Phần 3 để trình bày các kết quả định lượng cho từng mục tiêu nghiên cứu.",
        12: "Trước khi thực hiện kiểm định, em xem xét phân bố dữ liệu ở cấp bài. Trong 20 nghiên cứu có mức giảm định lượng, giá trị trung bình là 2,555 log và trung vị là 2,745 log. Khi xét tiêu chí đạt từ 3 log trở lên, cả hai bài bị kiểm duyệt đều đủ thông tin để phân loại, đưa cỡ mẫu lên 22. Nhóm lỏng và xử lý tại chỗ có 10/11 bài đạt ngưỡng, trong khi nhóm thực phẩm rắn chỉ có 2/11 bài. Khoảng tin cậy Wilson cho thấy độ bất định còn tương đối lớn do mỗi nhóm chỉ gồm 11 nghiên cứu.",
        13: "Trên 20 nghiên cứu có kết quả định lượng, nhóm lỏng và xử lý tại chỗ đạt trung bình 3,828 log, còn nhóm thực phẩm rắn đạt 1,514 log. Chênh lệch tính từ số liệu chưa làm tròn là 2,313 log. Khoảng tin cậy Welch và bootstrap đều nằm phía trên không, cho thấy hướng chênh lệch nhất quán. Cohen's d đạt 1,781, phản ánh hiệu ứng chuẩn hóa lớn trong mẫu nghiên cứu, và lực kiểm định Welch đạt 94,7%. Tuy nhiên, khoảng tin cậy của kích thước hiệu ứng còn rộng nên giá trị tổng thể vẫn có độ bất định đáng kể.",
        14: "Khi chuyển sang tiêu chí đạt mức giảm ít nhất 3 log, chúng ta sử dụng được cả 22 nghiên cứu, kể cả hai bài bị kiểm duyệt phải. Nhóm lỏng và tại chỗ có 10/11 bài đạt ngưỡng, trong khi nhóm thực phẩm rắn chỉ có 2/11 bài. Chênh lệch tuyệt đối là 72,7 điểm phần trăm (KTC Newcombe [31,6; 87,8]). Kiểm định Fisher cho p bằng 0,0019, với lực kiểm định mô phỏng đạt 93,6%. Ngay cả khi phân loại lại nghiên cứu P14 nằm sát ngưỡng thành thất bại, sự khác biệt vẫn có ý nghĩa thống kê (p = 0,0089).",
        15: "Sau khi hiệu chỉnh pH và thời gian tiếp xúc, mô hình Tobit trên 16 nghiên cứu ghi nhận hệ số nhóm thực phẩm rắn là âm 1,998 log. Khoảng tin cậy Wald nằm hoàn toàn dưới không. Phân tích OLS với sai số chuẩn vững HC3 cũng cho hệ số cùng chiều (−1,720; p = 0,0407). Qua 16 vòng rút từng nghiên cứu, hệ số Tobit dao động từ âm 2,331 đến âm 1,787. Riêng biến pH có lực kiểm định cục bộ chỉ 14,3%, vì vậy dữ liệu hiện tại chưa đủ để loại trừ một mối liên hệ có ý nghĩa thực tiễn.",
        16: "Khi lần lượt giữ lại từng nghiên cứu để đánh giá dự báo, R² trên 14 quan sát định lượng giảm xuống âm 0,472. Với 16 nghiên cứu có nhãn đạt ngưỡng, AUROC đạt 0,733 nhưng khoảng tin cậy rất rộng. Điểm Brier (0,2003) còn cao hơn mô hình chỉ sử dụng nhóm nền mẫu (0,1918). Hệ số góc hiệu chuẩn 0,593 gợi ý xác suất dự báo có xu hướng phân tán quá cực đoan. Đáng chú ý, tại ngưỡng 0,50, mô hình bỏ sót cả hai nghiên cứu thực phẩm rắn thực sự đạt mốc (TP = 0, FN = 2). Khi nâng ngưỡng lên 0,70, tổng số âm tính giả tăng lên năm.",
        17: "Các kết quả vừa trình bày đặt ra ba vấn đề thảo luận gồm ảnh hưởng của cách tổng hợp dữ liệu, hậu quả sai số trong an toàn sinh học và tính tái lập của dự án.",
        18: "Ở nhóm thực phẩm giàu đạm động vật, hiệu lực đại diện cấp bài là 0,886 log và trung bình có trọng số đều giữa các bài là 0,908 log. Khi gộp thô từng điều kiện, giá trị giảm xuống 0,297 vì P02 chiếm tới 36/38 điều kiện. Trong P02, cả 18 cặp đều ghi nhận mức giảm của E. coli cao hơn S. aureus (p = 0,0002). P05 và P10 bổ sung bằng chứng về tác động của thời gian và cấu hình phun tại chỗ. Kiểm định Spearman thăm dò chưa phát hiện liên hệ rõ với năm công bố hoặc số điều kiện.",
        19: "Trong nghiên cứu này, nhãn dương tính biểu thị kết quả đạt ngưỡng 3 log. Vì vậy, dương tính giả (P11) có thể dẫn đến đánh giá quá cao hiệu lực khử khuẩn, trong khi hai âm tính giả (P28, P30) đều thuộc nhóm thực phẩm rắn. Khi đổi nhãn P14 thành thất bại, AUROC giảm còn 0,651 và Brier tăng lên 0,2379. Nếu phát triển thành hệ thống hỗ trợ quyết định, mô hình cần có người giám sát, được thẩm định trên dữ liệu độc lập và không thay thế kiểm nghiệm vi sinh trực tiếp.",
        20: "Giới hạn lớn nhất là chỉ có 16 nghiên cứu đủ biến cho mô hình đa biến, trong khi cả ba bài thuộc nhóm đạm động vật đều thiếu pH. Nền mẫu và chế độ xử lý cũng thường đi cùng nhau, khiến việc diễn giải nhân quả gặp khó khăn. Để hỗ trợ tái lập, kho nghiên cứu được tổ chức theo bảy thư mục chuẩn (docs, data, notebooks, prompts, claims, reports, releases), với tám tài liệu hướng dẫn, sổ đăng ký 20 tuyên bố và bản khai sử dụng AI cùng seed 42.",
        21: "Từ các phân tích trên, Phần 5 tổng hợp ba kết luận định lượng theo đúng ba mục tiêu nghiên cứu cùng các khuyến nghị ứng dụng.",
        22: "Nghiên cứu rút ra ba kết luận chính. Thứ nhất, nhóm huyền phù và xử lý tại chỗ có mức giảm trung bình cao hơn 2,313 log, với chênh lệch tỷ lệ đạt ngưỡng là 72,7 điểm phần trăm. Thứ hai, sau hiệu chỉnh pH và thời gian, hệ số nhóm thực phẩm rắn vẫn âm 1,998 log. Thứ ba, đánh giá chéo cho thấy mô hình còn hạn chế trong dự báo những nghiên cứu mới và bỏ sót nhóm rắn. Em đề xuất chuẩn hóa dữ liệu RONS/pH, ưu tiên PAW tại chỗ, thẩm định độc lập và duy trì kiểm nghiệm trực tiếp.",
        23: "Em xin chân thành cảm ơn thầy cô và các bạn đã theo dõi bài trình bày. Nghiên cứu sử dụng dữ liệu từ 22 công bố với 120 điều kiện thực nghiệm, toàn bộ mã nguồn, sổ Claim và kết quả được đóng gói trong kho releases/v1.0.0. Em rất mong nhận được góp ý về cách xử lý dữ liệu khuyết, kiểm duyệt ngưỡng phát hiện và khả năng khái quát hóa của mô hình. Em xin phép chuyển sang phần hỏi đáp.",
    }
    for idx, slide in enumerate(built_slides, start=1):
        ns = slide.notes_slide
        tf = ns.notes_text_frame
        tf.clear()
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = notes_map[idx]
        enforce_run_lato(r, 12.0, INK)

    # Remove the 13 original sample slides AFTER adding all 23 new slides (zero duplicate ZIP entry collision!)
    sldIdLst = prs.slides._sldIdLst
    for i in range(orig_count - 1, -1, -1):
        sldId = sldIdLst[i]
        rId = sldId.get(qn("r:id"))
        prs.part.drop_rel(rId)
        sldIdLst.remove(sldId)

    REPORTS_PPTX = OUT_PPTX.parent.parent / "reports" / "presentation_HUST_final_Lato.pptx"
    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    REPORTS_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    prs.save(str(REPORTS_PPTX))
    print(f"Saved {OUT_PPTX} and {REPORTS_PPTX} ({REPORTS_PPTX.stat().st_size:,} bytes) with {len(prs.slides)} slides.")


if __name__ == "__main__":
    build_deck()
