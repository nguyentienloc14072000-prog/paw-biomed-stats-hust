"""Generate 23 Swiss-Minimal HUST academic SVG slides (100% Lato) + Speaker Notes for ppt-master."""

from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

PROJ_DIR = Path(r"D:\PPTK\projects\paw_hust_lato_ppt169_20261208")
SVG_DIR = PROJ_DIR / "svg_output"
NOTES_PATH = PROJ_DIR / "notes" / "total.md"

FONT = "Lato"
W, H = 1280, 720

# Strict Swiss-Minimal HUST Palette (zero tacky pink/pastel cards)
WHITE = "#FFFFFF"
CRIMSON = "#A91D2D"
CRIMSON_DARK = "#851421"
NAVY = "#1F4E78"
AMBER = "#B45309"
INK = "#111827"
BODY = "#374151"
MUTED = "#6B7280"
HAIRLINE = "#E5E7EB"
TBL_HDR_BG = "#F3F4F6"
SUBTLE_BG = "#F9FAFB"


def esc(txt: str) -> str:
    """XML-escape text content while keeping raw Unicode intact."""
    return escape(txt, {"'": "&apos;", '"': "&quot;"})


def wrap_lines(text: str, max_w: float, font_sz: float, bold: bool = False) -> list[str]:
    """Conservative word-wrapper matching calibrated Vietnamese Lato metrics."""
    # Calibrated Lato rates (~10.8 Latin/100px at 18px, bold ~7% wider, diacritics headroom)
    base_rate_at_18 = 9.0 if bold else 9.8
    chars_per_100px = base_rate_at_18 * (18.0 / font_sz)
    max_chars = max(8, int(math.floor((max_w * 0.94) / 100.0 * chars_per_100px)))
    lines: list[str] = []
    for raw in text.split("\n"):
        words = raw.split(" ")
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip() if cur else w
            if len(cand) <= max_chars or not cur:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def svg_text_block(
    x: int,
    y: int,
    max_w: int,
    text: str,
    font_sz: float,
    fill: str = BODY,
    weight: str = "normal",
    style: str = "normal",
    line_mult: float = 1.42,
    anchor: str = "start",
    lead_bold: str | None = None,
    lead_fill: str | None = None,
) -> tuple[str, int]:
    """Build single editable <text> with positioned <tspan> lines; returns (svg_str, next_y)."""
    dy = int(round(font_sz * line_mult))
    full_text = f"{lead_bold}: {text}" if lead_bold else text
    lines = wrap_lines(full_text, max_w, font_sz, bold=(weight == "bold" or lead_bold is not None))
    parts: list[str] = []
    anchor_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
    parts.append(
        f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{font_sz}" '
        f'font-weight="{weight}" font-style="{style}" fill="{fill}"{anchor_attr}>'
    )
    prefix = f"{lead_bold}: " if lead_bold else ""
    for li, ln in enumerate(lines):
        tspan_dy = 0 if li == 0 else dy
        if li == 0 and lead_bold and ln.startswith(prefix):
            rest = ln[len(prefix) :]
            lf = lead_fill or INK
            parts.append(
                f'<tspan x="{x}" dy="{tspan_dy}" font-weight="bold" fill="{lf}">{esc(prefix)}</tspan>'
                f'<tspan font-weight="normal" fill="{fill}">{esc(rest)}</tspan>'
            )
        elif li == 0 and lead_bold:
            parts.append(f'<tspan x="{x}" dy="0">{esc(ln)}</tspan>')
        elif li == 0:
            parts.append(f'<tspan x="{x}" dy="0">{esc(ln)}</tspan>')
        else:
            parts.append(f'<tspan x="{x}" dy="{tspan_dy}">{esc(ln)}</tspan>')
    parts.append("</text>")
    next_y = y + (len(lines) - 1) * dy + int(round(font_sz * 0.45))
    return "\n  ".join(parts), next_y


def chrome_header(eyebrow: str, title: str, title_sz: float = 25.5) -> str:
    """Consistent flat Swiss-Minimal header band across content slides (y=36..136)."""
    t_lines = wrap_lines(title, 1152, title_sz, bold=True)
    t_parts = [
        f'<text x="64" y="88" font-family="{FONT}" font-size="{title_sz}" font-weight="bold" fill="{INK}">'
    ]
    for idx, ln in enumerate(t_lines[:2]):
        t_parts.append(f'<tspan x="64" dy="{0 if idx == 0 else 34}">{esc(ln)}</tspan>')
    t_parts.append("</text>")
    title_svg = "\n  ".join(t_parts)
    rule_y = 140 if len(t_lines) > 1 else 120
    return (
        f'<g id="page-header" data-pptx-role="header" data-pptx-bounds="64 34 1152 {rule_y - 30}">\n'
        f'  <text x="64" y="50" font-family="{FONT}" font-size="13" font-weight="bold" '
        f'letter-spacing="1.4" fill="{CRIMSON}">{esc(eyebrow.upper())}</text>\n'
        f'  {title_svg}\n'
        f'  <line x1="64" y1="{rule_y}" x2="1216" y2="{rule_y}" stroke="{HAIRLINE}" stroke-width="1.5"/>\n'
        f'</g>'
    )


def chrome_footer(slide_num: int, total: int = 23) -> str:
    """Clean minimalist footer band (y=666..702)."""
    return (
        f'<g id="page-footer" data-pptx-role="footer" data-pptx-bounds="64 666 1152 36">\n'
        f'  <line x1="64" y1="668" x2="1216" y2="668" stroke="{HAIRLINE}" stroke-width="1"/>\n'
        f'  <text x="64" y="694" font-family="{FONT}" font-size="12.5" fill="{MUTED}">'
        f'Đại học Bách khoa Hà Nội (HUST)  |  Học phần Phương pháp Thống kê</text>\n'
        f'  <text x="1216" y="694" font-family="{FONT}" font-size="12.5" font-weight="bold" '
        f'text-anchor="end" fill="{CRIMSON}">{slide_num:02d} / {total}</text>\n'
        f'</g>'
    )


def wrap_svg(role: str, body: str, bg: str = WHITE) -> str:
    """Assemble root canonical SVG page."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'lang="vi" font-family="{FONT}" data-pptx-page-role="{role}">\n'
        f'<rect id="bg" data-pptx-role="background" x="0" y="0" width="{W}" height="{H}" fill="{bg}"/>\n'
        f'{body}\n'
        f'</svg>\n'
    )


def build_section_slide(sec_num: str, title: str, subs: list[str], slide_num: int) -> str:
    """Architectural HUST crimson section-divider slide."""
    body_parts = [
        f'<rect id="sec-band" data-pptx-role="decoration" x="0" y="0" width="220" height="{H}" fill="{CRIMSON_DARK}"/>',
        f'<g id="sec-number" data-pptx-bounds="20 190 180 180">',
        f'  <text x="110" y="298" font-family="{FONT}" font-size="96" font-weight="bold" text-anchor="middle" fill="{WHITE}">{esc(sec_num)}</text>',
        f'</g>',
        f'<g id="sec-content" data-pptx-bounds="276 190 930 340">',
        f'  <text x="276" y="218" font-family="{FONT}" font-size="14" font-weight="bold" letter-spacing="2" fill="#FDE8EA">PHẦN {esc(sec_num)}</text>',
    ]
    t_svg, next_y = svg_text_block(276, 272, 910, title, 40, fill=WHITE, weight="bold", line_mult=1.22)
    body_parts.append(f'  {t_svg}')
    rule_y = next_y + 10
    body_parts.append(f'  <line x1="276" y1="{rule_y}" x2="420" y2="{rule_y}" stroke="{WHITE}" stroke-width="3"/>')
    sy = rule_y + 42
    for sub in subs:
        s_svg, sy_next = svg_text_block(276, sy, 900, sub, 20, fill="#FDE8EA", weight="normal", line_mult=1.35)
        body_parts.append(f'  {s_svg}')
        sy = sy_next + 12
    body_parts.append("</g>")
    body_parts.append(
        f'<g id="sec-footer" data-pptx-role="footer" data-pptx-bounds="276 668 940 32">\n'
        f'  <text x="276" y="692" font-family="{FONT}" font-size="12.5" fill="#F9D0D4">Đại học Bách khoa Hà Nội (HUST)  |  Báo cáo Nghiên cứu PAW</text>\n'
        f'  <text x="1216" y="692" font-family="{FONT}" font-size="12.5" font-weight="bold" text-anchor="end" fill="{WHITE}">{slide_num:02d} / 23</text>\n'
        f'</g>'
    )
    return wrap_svg("section", "\n".join(body_parts), bg=CRIMSON)


def build_svg_table(
    gid: str,
    x: int,
    y: int,
    col_widths: list[int],
    rows: list[list[str]],
    font_sz: float = 15,
    hdr_sz: float = 15,
    row_pad_y: int = 12,
    right_align_cols: set[int] | None = None,
) -> tuple[str, int]:
    """Render minimalist 3-horizontal-line Swiss academic table (cool-gray header, zero pink)."""
    total_w = sum(col_widths)
    right_cols = right_align_cols or set()
    cur_y = y
    row_heights: list[int] = []
    row_wrapped: list[list[list[str]]] = []

    for ri, row in enumerate(rows):
        is_hdr = ri == 0
        fsz = hdr_sz if is_hdr else font_sz
        max_lines = 1
        cell_lines: list[list[str]] = []
        for ci, val in enumerate(row):
            ls = wrap_lines(val, col_widths[ci] - 20, fsz, bold=is_hdr)
            cell_lines.append(ls)
            max_lines = max(max_lines, len(ls))
        line_h = int(round(fsz * 1.32))
        rh = max(36, max_lines * line_h + 2 * row_pad_y)
        row_heights.append(rh)
        row_wrapped.append(cell_lines)

    total_h = sum(row_heights)
    out = [f'<g id="{gid}" data-pptx-bounds="{x} {y} {total_w} {total_h}">']
    for ri, (row, rh, cell_lines) in enumerate(zip(rows, row_heights, row_wrapped)):
        is_hdr = ri == 0
        is_last = ri == len(rows) - 1
        fsz = hdr_sz if is_hdr else font_sz
        line_h = int(round(fsz * 1.32))
        if is_hdr:
            out.append(f'  <rect x="{x}" y="{cur_y}" width="{total_w}" height="{rh}" fill="{TBL_HDR_BG}"/>')
            out.append(f'  <line x1="{x}" y1="{cur_y}" x2="{x + total_w}" y2="{cur_y}" stroke="{CRIMSON}" stroke-width="2.5"/>')
            out.append(f'  <line x1="{x}" y1="{cur_y + rh}" x2="{x + total_w}" y2="{cur_y + rh}" stroke="{INK}" stroke-width="1.5"/>')
        elif is_last:
            out.append(f'  <line x1="{x}" y1="{cur_y + rh}" x2="{x + total_w}" y2="{cur_y + rh}" stroke="{INK}" stroke-width="2"/>')
        else:
            out.append(f'  <line x1="{x}" y1="{cur_y + rh}" x2="{x + total_w}" y2="{cur_y + rh}" stroke="{HAIRLINE}" stroke-width="1"/>')

        cx = x
        for ci, (cw, ls) in enumerate(zip(col_widths, cell_lines)):
            block_h = len(ls) * line_h
            ty = cur_y + int((rh - block_h) / 2 + fsz * 0.85)
            is_right = ci in right_cols and not is_hdr
            tx = cx + cw - 12 if is_right else cx + 10
            anch = ' text-anchor="end"' if is_right else ""
            fw = "bold" if is_hdr else ("bold" if ci == 0 and ri == len(rows) - 1 and "Kho" in ls[0] else "normal")
            col = INK if is_hdr else BODY
            out.append(
                f'  <text x="{tx}" y="{ty}" font-family="{FONT}" font-size="{fsz}" font-weight="{fw}" fill="{col}"{anch}>'
            )
            for li, ln in enumerate(ls):
                out.append(f'    <tspan x="{tx}" dy="{0 if li == 0 else line_h}">{esc(ln)}</tspan>')
            out.append("  </text>")
            cx += cw
        cur_y += rh
    out.append("</g>")
    return "\n".join(out), cur_y


def build_all_slides() -> dict[str, str]:
    slides: dict[str, str] = {}

    # 1. Cover (Swiss-Minimal HUST)
    slides["01_cover.svg"] = wrap_svg(
        "cover",
        f'''<rect id="right-band" data-pptx-role="decoration" x="1220" y="0" width="60" height="720" fill="{CRIMSON}"/>
<g id="cover-brand" data-pptx-role="logo" data-pptx-bounds="64 46 280 84">
  <image href="../images/hust_logo.png" x="64" y="46" width="280" height="84" preserveAspectRatio="xMidYMid meet"/>
</g>
<g id="cover-title" data-pptx-bounds="64 176 1060 280">
  <text x="64" y="198" font-family="{FONT}" font-size="14" font-weight="bold" letter-spacing="1.8" fill="{CRIMSON}">BÁO CÁO NGHIÊN CỨU  •  PHƯƠNG PHÁP THỐNG KÊ</text>
  <text x="64" y="256" font-family="{FONT}" font-size="38" font-weight="bold" fill="{INK}">
    <tspan x="64" dy="0">Hiệu quả khử khuẩn của nước hoạt hóa plasma (PAW)</tspan>
    <tspan x="64" dy="48">trên thực phẩm rắn so với môi trường lỏng</tspan>
  </text>
  <text x="64" y="366" font-family="{FONT}" font-size="21" fill="{BODY}">
    <tspan x="64" dy="0">Phân tích thứ cấp từ 22 nghiên cứu thực nghiệm độc lập (2016–2026)</tspan>
    <tspan x="64" dy="30">và mô hình hồi quy kiểm duyệt ngưỡng phát hiện (Tobit MLE)</tspan>
  </text>
</g>
<g id="cover-meta" data-pptx-bounds="64 494 820 144">
  <line x1="64" y1="496" x2="64" y2="626" stroke="{CRIMSON}" stroke-width="4"/>
  <text x="86" y="520" font-family="{FONT}" font-size="17" fill="{BODY}">
    <tspan x="86" dy="0"><tspan font-weight="bold" fill="{INK}">Sinh viên thực hiện:</tspan> [Điền Họ và tên — MSSV — Lớp]</tspan>
    <tspan x="86" dy="32"><tspan font-weight="bold" fill="{INK}">Giảng viên hướng dẫn:</tspan> [Điền Học vị, Họ tên Giảng viên]</tspan>
    <tspan x="86" dy="32"><tspan font-weight="bold" fill="{INK}">Đơn vị:</tspan> Đại học Bách khoa Hà Nội (HUST)  |  Hà Nội, 2026</tspan>
  </text>
</g>''',
    )

    # 2. TOC / Lộ trình 5 phần chuẩn bài báo
    toc_rows = [
        ("01", "Giới thiệu", "Bối cảnh PAW, nghịch lý ống nghiệm vs thực phẩm rắn, 3 lỗ hổng thống kê và 3 mục tiêu (MT1–MT3)."),
        ("02", "Đối tượng &amp; Phương pháp", "Sàng lọc 40 → 22 nghiên cứu (11 vs 11), hệ biến Y–X và kiến trúc kiểm định thống kê 2 tầng."),
        ("03", "Kết quả nghiên cứu", "Bức tranh phân bố, chênh lệch 2,313 log₁₀ (MT1), Tobit −1,998 log₁₀ (MT2) và cơ chế nội bài (MT3)."),
        ("04", "Thảo luận", "Lý giải sự phân hóa trên thực phẩm rắn, ý nghĩa chống cắt cụt LOD và 6 kịch bản độ nhạy."),
        ("05", "Kết luận &amp; Khuyến nghị", "Ba kết luận định lượng trả lời MT1–MT3 cùng định hướng thực nghiệm PAW tại chỗ."),
    ]
    toc_svg = [chrome_header("Cấu trúc bài báo nghiên cứu", "Lộ trình 5 phần chuẩn IMRaD bám sát 3 mục tiêu nghiên cứu.")]
    ry = 166
    for idx, (num, sec, desc) in enumerate(toc_rows):
        gid = f"toc-row-{idx+1}"
        toc_svg.append(f'<g id="{gid}" data-pptx-bounds="64 {ry} 1152 84">')
        toc_svg.append(f'  <text x="64" y="{ry+42}" font-family="{FONT}" font-size="30" font-weight="bold" fill="{CRIMSON}">{num}</text>')
        toc_svg.append(f'  <text x="148" y="{ry+36}" font-family="{FONT}" font-size="20" font-weight="bold" fill="{INK}">{sec}</text>')
        d_svg, _ = svg_text_block(448, ry + 32, 760, desc, 16.5, fill=BODY, line_mult=1.36)
        toc_svg.append(f'  {d_svg}')
        if idx < 4:
            toc_svg.append(f'  <line x1="64" y1="{ry+80}" x2="1216" y2="{ry+80}" stroke="{HAIRLINE}" stroke-width="1"/>')
        toc_svg.append("</g>")
        ry += 96
    toc_svg.append(chrome_footer(2))
    slides["02_toc.svg"] = wrap_svg("toc", "\n".join(toc_svg))

    # 3. Section 01: Giới thiệu
    slides["03_sec01_intro.svg"] = build_section_slide(
        "01",
        "GIỚI THIỆU",
        [
            "1.1. Bối cảnh và cơ chế khử khuẩn của nước hoạt hóa plasma (PAW)",
            "1.2. Thực trạng mâu thuẫn và khoảng trống nghiên cứu",
            "1.3. Ba mục tiêu và giả thuyết kiểm định (MT1–MT3)",
        ],
        3,
    )

    # 4. Slide 4 — 1.1 Bối cảnh & Cơ chế PAW
    slides["04_1_1_paw_mechanism.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("1.1 • Bối cảnh & cơ chế khử khuẩn", "PAW diệt khuẩn bằng gốc RONS và độ axit, đo theo thang log₁₀ CFU."),
            # Left: Flat SVG Flow Schematic (NO pink cards, crisp structural borders)
            f'''<g id="mech-diagram" data-pptx-bounds="64 166 710 470">
  <text x="64" y="190" font-family="{FONT}" font-size="20" font-weight="bold" fill="{INK}">Cơ chế hình thành và hai chế độ sử dụng PAW</text>
  <rect x="64" y="218" width="224" height="88" fill="{SUBTLE_BG}" stroke="{HAIRLINE}" stroke-width="1.5"/>
  <text x="176" y="254" font-family="{FONT}" font-size="16" font-weight="bold" text-anchor="middle" fill="{INK}">Nước sạch + Plasma</text>
  <text x="176" y="280" font-family="{FONT}" font-size="14" text-anchor="middle" fill="{BODY}">Jet / DBD / Hồ quang trượt</text>

  <line x1="294" y1="262" x2="336" y2="262" stroke="{CRIMSON}" stroke-width="2.5"/>
  <polygon points="332,255 346,262 332,269" fill="{CRIMSON}"/>

  <rect x="350" y="218" width="416" height="88" fill="{SUBTLE_BG}" stroke="{CRIMSON}" stroke-width="1.5"/>
  <text x="558" y="254" font-family="{FONT}" font-size="17" font-weight="bold" text-anchor="middle" fill="{CRIMSON}">PAW: pH 2,0–3,5 + RONS + ORP cao</text>
  <text x="558" y="282" font-family="{FONT}" font-size="14.5" text-anchor="middle" fill="{BODY}">H₂O₂, O₃, NO₂⁻, NO₃⁻, ONOOH — không dư clo</text>

  <line x1="450" y1="312" x2="320" y2="366" stroke="{NAVY}" stroke-width="2"/>
  <line x1="650" y1="312" x2="650" y2="366" stroke="{CRIMSON}" stroke-width="2"/>

  <line x1="64" y1="376" x2="394" y2="376" stroke="{NAVY}" stroke-width="4"/>
  <text x="64" y="408" font-family="{FONT}" font-size="18" font-weight="bold" fill="{NAVY}">Chế độ Tại chỗ (In-situ)</text>
  <text x="64" y="438" font-family="{FONT}" font-size="16" fill="{BODY}">
    <tspan x="64" dy="0">Vừa bật máy phóng điện vừa rửa mẫu;</tspan>
    <tspan x="64" dy="25">gốc sống siêu ngắn được bổ sung liên tục.</tspan>
  </text>

  <line x1="436" y1="376" x2="766" y2="376" stroke="{CRIMSON}" stroke-width="4"/>
  <text x="436" y="408" font-family="{FONT}" font-size="18" font-weight="bold" fill="{CRIMSON}">Chế độ Tạo sẵn (Off-site)</text>
  <text x="436" y="438" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="436" dy="0">Tạo bình PAW trước rồi ngâm rửa;</tspan>
    <tspan x="436" dy="25">dễ mất gốc ngắn hạn khi gặp đạm, mỡ.</tspan>
  </text>

  <line x1="64" y1="530" x2="766" y2="530" stroke="{HAIRLINE}" stroke-width="1"/>
  <text x="64" y="564" font-family="{FONT}" font-size="16" fill="{BODY}">
    <tspan x="64" dy="0"><tspan font-weight="bold" fill="{INK}">Ý nghĩa công nghệ:</tspan> PAW thân thiện môi trường, tự phân rã sau xử lý,</tspan>
    <tspan x="64" dy="25">nhưng hoạt tính phụ thuộc mạnh vào phương thức cấp gốc oxy hóa.</tspan>
  </text>
</g>''',
            # Right: Clean typographic log10 scale
            f'''<g id="log-scale" data-pptx-bounds="826 166 390 470">
  <line x1="802" y1="168" x2="802" y2="626" stroke="{HAIRLINE}" stroke-width="1"/>
  <text x="826" y="190" font-family="{FONT}" font-size="20" font-weight="bold" fill="{INK}">Thang đo diệt khuẩn log₁₀ CFU</text>
  <text x="826" y="220" font-family="{FONT}" font-size="15.5" fill="{MUTED}">Mật độ ban đầu thường đạt 10⁶ tế bào</text>

  <text x="826" y="276" font-family="{FONT}" font-size="26" font-weight="bold" fill="{INK}">1 log₁₀</text>
  <text x="954" y="276" font-family="{FONT}" font-size="17" fill="{BODY}">Diệt 90% vi khuẩn (còn 1/10)</text>
  <line x1="826" y1="296" x2="1216" y2="296" stroke="{HAIRLINE}" stroke-width="1"/>

  <text x="826" y="346" font-family="{FONT}" font-size="26" font-weight="bold" fill="{INK}">2 log₁₀</text>
  <text x="954" y="346" font-family="{FONT}" font-size="17" fill="{BODY}">Diệt 99% vi khuẩn (còn 1/100)</text>
  <line x1="826" y1="366" x2="1216" y2="366" stroke="{HAIRLINE}" stroke-width="1"/>

  <text x="826" y="418" font-family="{FONT}" font-size="25" font-weight="bold" fill="{CRIMSON}">≥ 3 log₁₀</text>
  <text x="942" y="418" font-family="{FONT}" font-size="16" font-weight="bold" fill="{CRIMSON}">Diệt ≥ 99,9% (mốc đạt chuẩn)</text>
  <line x1="826" y1="438" x2="1216" y2="438" stroke="{HAIRLINE}" stroke-width="1"/>

  <text x="826" y="490" font-family="{FONT}" font-size="26" font-weight="bold" fill="{NAVY}">6 log₁₀</text>
  <text x="954" y="490" font-family="{FONT}" font-size="17" fill="{BODY}">Diệt 99,9999% (sạch gần hết)</text>
  <line x1="826" y1="510" x2="1216" y2="510" stroke="{HAIRLINE}" stroke-width="1"/>

  <line x1="826" y1="538" x2="826" y2="612" stroke="{CRIMSON}" stroke-width="3.5"/>
  <text x="844" y="562" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="844" dy="0">Khi vi khuẩn giảm dưới ngưỡng đếm,</tspan>
    <tspan x="844" dy="24">bài báo chỉ ghi nhận cận dưới (≥ 4 hoặc &gt; 6).</tspan>
  </text>
</g>''',
            chrome_footer(4),
        ]),
    )

    # 5. Slide 5 — 1.2 Thực trạng mâu thuẫn & 3 Khoảng trống
    slides["05_1_2_paradox_gaps.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("1.2 • Nghịch lý thực nghiệm & khoảng trống", "Hiệu quả ống nghiệm đạt 3–6 log₁₀ nhưng thực phẩm rắn tụt còn 0–1,6 log₁₀."),
            # Top open KPI contrast
            f'''<g id="paradox-kpi" data-pptx-bounds="64 162 1152 178">
  <text x="64" y="226" font-family="{FONT}" font-size="52" font-weight="bold" fill="{NAVY}">3,0 – &gt;6,0 log₁₀</text>
  <text x="64" y="264" font-family="{FONT}" font-size="18" font-weight="bold" fill="{INK}">Trong ống nghiệm lỏng hoặc rửa vỏ trứng tại chỗ [1, 4, 7, 12]</text>
  <text x="64" y="294" font-family="{FONT}" font-size="16" fill="{BODY}">Vi khuẩn tiếp xúc trực tiếp với PAW trong môi trường sạch, ít chất cản trở.</text>

  <line x1="636" y1="168" x2="636" y2="322" stroke="{HAIRLINE}" stroke-width="1.5"/>

  <text x="676" y="226" font-family="{FONT}" font-size="50" font-weight="bold" fill="{CRIMSON}">−0,01 – 1,60 log₁₀</text>
  <text x="676" y="264" font-family="{FONT}" font-size="17" font-weight="bold" fill="{INK}">Trên thực phẩm rắn dùng PAW tạo sẵn [2, 5, 19]</text>
  <text x="676" y="294" font-family="{FONT}" font-size="16" fill="{BODY}">Thịt gà, cá chép, rau bina, giá, khoai tây có đạm, mỡ.</text>

  <line x1="64" y1="336" x2="1216" y2="336" stroke="{HAIRLINE}" stroke-width="1"/>
</g>''',
            # Bottom 3 left-accent columns for the 3 statistical gaps
            f'''<g id="stats-gaps" data-pptx-bounds="64 360 1152 280">
  <text x="64" y="388" font-family="{FONT}" font-size="19" font-weight="bold" fill="{INK}">Ba lỗ hổng phương pháp trong các tổng hợp số liệu thông thường:</text>

  <line x1="64" y1="422" x2="64" y2="612" stroke="{CRIMSON}" stroke-width="3.5"/>
  <text x="84" y="446" font-family="{FONT}" font-size="18" font-weight="bold" fill="{INK}">1. Sai lệch lặp giả</text>
  <text x="84" y="478" font-family="{FONT}" font-size="16.5" fill="{BODY}">
    <tspan x="84" dy="0">Một bài báo công bố tới 27–36 dòng</tspan>
    <tspan x="84" dy="26">thử nghiệm trên cùng lô mẫu. Gộp chung</tspan>
    <tspan x="84" dy="26">tất cả làm phồng cỡ mẫu và sai giá trị p.</tspan>
  </text>

  <line x1="454" y1="422" x2="454" y2="612" stroke="{CRIMSON}" stroke-width="3.5"/>
  <text x="474" y="446" font-family="{FONT}" font-size="18" font-weight="bold" fill="{INK}">2. Cắt cụt ngưỡng phát hiện</text>
  <text x="474" y="478" font-family="{FONT}" font-size="16.5" fill="{BODY}">
    <tspan x="474" dy="0">Bỏ hẳn ca diệt hoàn toàn (≥ 4 hay &gt; 6 log)</tspan>
    <tspan x="474" dy="26">hoặc coi là số đo chính xác đều làm lệch</tspan>
    <tspan x="474" dy="26">ước lượng và mất lực kiểm định.</tspan>
  </text>

  <line x1="844" y1="422" x2="844" y2="612" stroke="{CRIMSON}" stroke-width="3.5"/>
  <text x="864" y="446" font-family="{FONT}" font-size="18" font-weight="bold" fill="{INK}">3. Thiếu kiểm soát đa biến</text>
  <text x="864" y="478" font-family="{FONT}" font-size="16.5" fill="{BODY}">
    <tspan x="864" dy="0">Chưa tách được suy giảm hiệu lực là do</tspan>
    <tspan x="864" dy="26">chính nền thực phẩm rắn hay chỉ do</tspan>
    <tspan x="864" dy="26">chênh lệch pH và thời gian giữa các bài.</tspan>
  </text>
</g>''',
            chrome_footer(5),
        ]),
    )

    # 6. Slide 6 — 1.3 Ba Mục tiêu & Giả thuyết
    mt_rows = [
        ("MT1", "So sánh tầng nền mẫu", "Lượng hóa chênh lệch mức giảm log₁₀ và tỷ lệ đạt ≥ 3,0 log₁₀ giữa nhóm Lỏng/Tại chỗ và Thực phẩm rắn, kể cả khi giữ 2 bài bị chặn LOD.", "H₁: Nhóm huyền phù lỏng và rửa tại chỗ đạt hiệu quả cao hơn có ý nghĩa."),
        ("MT2", "Kiểm soát đồng thời pH &amp; thời gian", "Kiểm chứng nền thực phẩm rắn có còn làm giảm hiệu lực khi giữ cố định pH và thời gian trong mô hình hồi quy Tobit MLE cấp bài hay không.", "H₂: Hệ số nền thực phẩm rắn vẫn âm và giữ vững qua kiểm định LOSO."),
        ("MT3", "Giải thích cơ chế vận hành nội bài", "Đánh giá vai trò thời gian rửa, số đầu phun, thể tích nước, nồng độ H₂O₂, loại mô và chủng vi khuẩn trên các thiết kế hoàn chỉnh.", "H₃: Thời gian, 2 đầu phun và cấu trúc mô tạo khác biệt rõ ngay trong từng bài."),
    ]
    s6_parts = [chrome_header("1.3 • Mục tiêu & giả thuyết nghiên cứu", "Ba mục tiêu cốt lõi dẫn dắt toàn bộ thiết kế thống kê của đề tài.")]
    y6 = 166
    for idx, (tag, title, obj, hyp) in enumerate(mt_rows):
        s6_parts.append(f'<g id="mt-row-{idx+1}" data-pptx-bounds="64 {y6} 1152 146">')
        s6_parts.append(f'  <line x1="64" y1="{y6+8}" x2="64" y2="{y6+128}" stroke="{CRIMSON}" stroke-width="4"/>')
        s6_parts.append(f'  <text x="86" y="{y6+40}" font-family="{FONT}" font-size="24" font-weight="bold" fill="{CRIMSON}">{tag}</text>')
        s6_parts.append(f'  <text x="86" y="{y6+70}" font-family="{FONT}" font-size="18" font-weight="bold" fill="{INK}">{title}</text>')
        obj_svg, _ = svg_text_block(396, y6 + 34, 430, obj, 16, fill=BODY, line_mult=1.38)
        hyp_svg, _ = svg_text_block(856, y6 + 34, 356, hyp, 16, fill=INK, weight="bold", line_mult=1.38)
        s6_parts.append(f'  {obj_svg}')
        s6_parts.append(f'  {hyp_svg}')
        if idx < 2:
            s6_parts.append(f'  <line x1="64" y1="{y6+142}" x2="1216" y2="{y6+142}" stroke="{HAIRLINE}" stroke-width="1"/>')
        s6_parts.append("</g>")
        y6 += 162
    s6_parts.append(chrome_footer(6))
    slides["06_1_3_objectives.svg"] = wrap_svg("content", "\n".join(s6_parts))

    # 7. Section 02: Đối tượng và Phương pháp nghiên cứu
    slides["07_sec02_methods.svg"] = build_section_slide(
        "02",
        "ĐỐI TƯỢNG VÀ PHƯƠNG PHÁP NGHIÊN CỨU",
        [
            "2.1. Nguồn dữ liệu OpenAlex và quy trình sàng lọc 40 → 22 bài",
            "2.2. Thiết kế 2 nhóm so sánh cân bằng và hệ thống biến số",
            "2.3. Kiến trúc phân tích thống kê 2 tầng",
        ],
        7,
    )

    # 8. Slide 8 — 2.1 Sàng lọc 40 -> 22
    tbl1_svg, _ = build_svg_table(
        "tbl-screening",
        64,
        326,
        [270, 126, 756],
        [
            ["Bước sàng lọc", "Số bài", "Tiêu chí áp dụng trực tiếp trên toàn văn PDF"],
            ["1. Thu thập ban đầu", "40 bài", "Truy xuất OpenAlex Open Access (26 PAW tổng quát; 14 bài thực phẩm rắn)."],
            ["2. Loại trừ trực tiếp", "−15 bài", "Dùng nhánh phối hợp hóa/lý, đệm TRIS pH 7,3, nông học không vi sinh, trùng hoặc thiếu bảng CFU."],
            ["3. Giữ làm nền tham khảo", "−3 bài", "Chỉ có cận chung mô động vật, chỉ số nảy mầm hạt ngày 7 hoặc mâu thuẫn pH nội bộ."],
            ["4. Kho định lượng cuối cùng", "22 bài", "120 điều kiện PAW đơn thuần; cân bằng 11 vs 11 bài; 16 bài đủ cả pH và thời gian."],
        ],
        font_sz=15.5,
        hdr_sz=15.5,
        row_pad_y=11,
        right_align_cols={1},
    )
    slides["08_2_1_screening.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("2.1 • Nguồn dữ liệu & sàng lọc", "Sàng lọc 40 công bố OpenAlex (2016–2026) còn 22 nghiên cứu độc lập sạch."),
            # Horizontal minimalist funnel
            f'''<g id="funnel-flow" data-pptx-bounds="64 158 1152 140">
  <rect x="64" y="166" width="244" height="114" fill="{SUBTLE_BG}" stroke="{HAIRLINE}" stroke-width="1.5"/>
  <text x="186" y="214" font-family="{FONT}" font-size="34" font-weight="bold" text-anchor="middle" fill="{INK}">40 PDF</text>
  <text x="186" y="248" font-family="{FONT}" font-size="15" text-anchor="middle" fill="{BODY}">OpenAlex (2016–2026)</text>

  <line x1="316" y1="223" x2="352" y2="223" stroke="{MUTED}" stroke-width="2"/>
  <polygon points="348,217 360,223 348,229" fill="{MUTED}"/>

  <rect x="366" y="166" width="244" height="114" fill="{SUBTLE_BG}" stroke="{HAIRLINE}" stroke-width="1.5"/>
  <text x="488" y="214" font-family="{FONT}" font-size="34" font-weight="bold" text-anchor="middle" fill="{MUTED}">−15 bài</text>
  <text x="488" y="248" font-family="{FONT}" font-size="15" text-anchor="middle" fill="{BODY}">Ngoài phạm vi / phối hợp</text>

  <line x1="618" y1="223" x2="654" y2="223" stroke="{MUTED}" stroke-width="2"/>
  <polygon points="650,217 662,223 650,229" fill="{MUTED}"/>

  <rect x="668" y="166" width="244" height="114" fill="{SUBTLE_BG}" stroke="{HAIRLINE}" stroke-width="1.5"/>
  <text x="790" y="214" font-family="{FONT}" font-size="34" font-weight="bold" text-anchor="middle" fill="{MUTED}">−3 bài</text>
  <text x="790" y="248" font-family="{FONT}" font-size="15" text-anchor="middle" fill="{BODY}">Chỉ dùng làm nền hóa học</text>

  <line x1="920" y1="223" x2="956" y2="223" stroke="{CRIMSON}" stroke-width="2.5"/>
  <polygon points="952,217 964,223 952,229" fill="{CRIMSON}"/>

  <rect x="970" y="166" width="246" height="114" fill="{CRIMSON}"/>
  <text x="1093" y="214" font-family="{FONT}" font-size="34" font-weight="bold" text-anchor="middle" fill="{WHITE}">22 bài</text>
  <text x="1093" y="248" font-family="{FONT}" font-size="15" font-weight="bold" text-anchor="middle" fill="#FDE8EA">120 điều kiện PAW sạch</text>
</g>''',
            tbl1_svg,
            chrome_footer(8),
        ]),
    )

    # 9. Slide 9 — 2.2 Nhóm so sánh & Biến số
    slides["09_2_2_groups_vars.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("2.2 • Thiết kế nhóm & hệ biến số", "Thiết kế cân bằng 11 so với 11 nghiên cứu cùng hệ biến Y – X – Nội bài."),
            # Top 2 open columns (NO filled card boxes!)
            f'''<g id="two-groups" data-pptx-bounds="64 164 1152 248">
  <line x1="64" y1="168" x2="612" y2="168" stroke="{NAVY}" stroke-width="4"/>
  <text x="64" y="204" font-family="{FONT}" font-size="20" font-weight="bold" fill="{NAVY}">Nhóm 1: Huyền phù lỏng / Rửa tại chỗ (n = 11)</text>
  <text x="64" y="240" font-family="{FONT}" font-size="16.5" fill="{BODY}">
    <tspan x="64" dy="0">• 9 bài vi khuẩn tự do trong nước sạch [1, 3, 6, 8–12, 14].</tspan>
    <tspan x="64" dy="29">• 2 bài rửa vỏ trứng ngay trong bồn phóng điện [4, 7].</tspan>
    <tspan x="64" dy="29">• Gồm 2 bài đạt trần phát hiện LOD (≥ 4,0 [10] và &gt; 6,0 [12]).</tspan>
  </text>

  <line x1="668" y1="168" x2="1216" y2="168" stroke="{CRIMSON}" stroke-width="4"/>
  <text x="668" y="204" font-family="{FONT}" font-size="20" font-weight="bold" fill="{CRIMSON}">Nhóm 2: Thực phẩm rắn tạo sẵn (n = 11)</text>
  <text x="668" y="240" font-family="{FONT}" font-size="16" fill="{BODY}">
    <tspan x="668" dy="0">• 3 bài giàu đạm: thịt gà [2], cá chép [19], tôm [20].</tspan>
    <tspan x="668" dy="29">• 6 bài nông sản tự nhiên: rau, giá, mầm, khoai [5, 13–22].</tspan>
    <tspan x="668" dy="29">• 2 bài bề mặt trơn gây nhiễm: dâu [16], xà lách [18].</tspan>
  </text>

  <line x1="64" y1="398" x2="1216" y2="398" stroke="{HAIRLINE}" stroke-width="1"/>
</g>''',
            # Bottom variable rows
            f'''<g id="variables-grid" data-pptx-bounds="64 422 1152 224">
  <text x="64" y="450" font-family="{FONT}" font-size="19" font-weight="bold" fill="{INK}">Hệ thống biến số &amp; Nguyên tắc chống lặp giả (1 đại diện / bài)</text>

  <line x1="64" y1="478" x2="64" y2="626" stroke="{NAVY}" stroke-width="3.5"/>
  <text x="82" y="502" font-family="{FONT}" font-size="17" font-weight="bold" fill="{INK}">Biến đầu ra (Y)</text>
  <text x="82" y="532" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="82" dy="0">Mức giảm log₁₀ CFU/mL hoặc g;</tspan>
    <tspan x="82" dy="24">cờ đạt mốc ≥ 3,0 log₁₀;</tspan>
    <tspan x="82" dy="24">cờ bị chặn phải LOD (δ = 0).</tspan>
  </text>

  <line x1="454" y1="478" x2="454" y2="626" stroke="{CRIMSON}" stroke-width="3.5"/>
  <text x="472" y="502" font-family="{FONT}" font-size="17" font-weight="bold" fill="{INK}">Biến giải thích cấp bài (X)</text>
  <text x="472" y="532" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="472" dy="0">Phân nhóm nền/chế độ xử lý;</tspan>
    <tspan x="472" dy="24">độ axit PAW (pH), thời gian (phút);</tspan>
    <tspan x="472" dy="24">tách đối chứng nước vs chưa rửa.</tspan>
  </text>

  <line x1="844" y1="478" x2="844" y2="626" stroke="{MUTED}" stroke-width="3.5"/>
  <text x="862" y="502" font-family="{FONT}" font-size="17" font-weight="bold" fill="{INK}">Biến thiết kế nội bài</text>
  <text x="862" y="532" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="862" dy="0">H₂O₂, NO₂⁻, NO₃⁻, O₃, ORP (mV);</tspan>
    <tspan x="862" dy="24">số đầu phun, thể tích nước;</tspan>
    <tspan x="862" dy="24">độ dày mô &amp; chủng vi khuẩn.</tspan>
  </text>
</g>''',
            chrome_footer(9),
        ]),
    )

    # 10. Slide 10 — 2.3 Quy trình phân tích thống kê
    steps_pipe = [
        ("BƯỚC 1", "Mô tả &amp; Độ chuẩn", "Mean, SD, Trung vị, IQR; kiểm định Shapiro–Wilk và Levene trên tập N=20.", "Nền thống kê"),
        ("BƯỚC 2", "So sánh &amp; Dữ liệu LOD", "Welch t, Mann–Whitney, Kruskal–Wallis; Log-Rank, Peto–Prentice và Fisher ≥ 3 log₁₀.", "Trả lời MT1"),
        ("BƯỚC 3", "Hồi quy Tobit &amp; OLS", "Tobit MLE (N=16) vs OLS bỏ LOD (N=14) giữ cố định pH, thời gian + LOSO 16 vòng.", "Trả lời MT2"),
        ("BƯỚC 4", "Phân tích nội bài", "Ghép cặp Wilcoxon, ANOVA 1–2 chiều và hồi quy hóa lý trong bài hoàn chỉnh.", "Trả lời MT3"),
    ]
    s10_parts = [chrome_header("2.3 • Kiến trúc phân tích thống kê", "Quy trình kiểm định 2 tầng gắn trực tiếp với ba mục tiêu nghiên cứu (α = 0,05).")]
    s10_parts.append('<g id="pipeline-steps" data-pptx-bounds="64 176 1152 290">')
    sx = 64
    for i, (st_lbl, st_title, st_desc, st_goal) in enumerate(steps_pipe):
        col_top = CRIMSON if i >= 1 else INK
        s10_parts.append(f'  <rect x="{sx}" y="180" width="260" height="270" fill="{SUBTLE_BG}" stroke="{HAIRLINE}" stroke-width="1.5"/>')
        s10_parts.append(f'  <rect x="{sx}" y="180" width="260" height="6" fill="{col_top}"/>')
        s10_parts.append(f'  <text x="{sx+18}" y="216" font-family="{FONT}" font-size="13" font-weight="bold" letter-spacing="1.2" fill="{CRIMSON}">{st_lbl} • {st_goal.upper()}</text>')
        s10_parts.append(f'  <text x="{sx+18}" y="250" font-family="{FONT}" font-size="19" font-weight="bold" fill="{INK}">{st_title}</text>')
        d_svg, _ = svg_text_block(sx + 18, 286, 224, st_desc, 15.5, fill=BODY, line_mult=1.40)
        s10_parts.append(f'  {d_svg}')
        if i < 3:
            ax = sx + 264
            s10_parts.append(f'  <line x1="{ax}" y1="315" x2="{ax+22}" y2="315" stroke="{CRIMSON}" stroke-width="2"/>')
            s10_parts.append(f'  <polygon points="{ax+18},309 {ax+28},315 {ax+18},321" fill="{CRIMSON}"/>')
        sx += 296
    s10_parts.append("</g>")
    s10_parts.append(
        f'''<g id="pipeline-note" data-pptx-bounds="64 494 1152 140">
  <line x1="64" y1="504" x2="64" y2="612" stroke="{CRIMSON}" stroke-width="4"/>
  <text x="86" y="530" font-family="{FONT}" font-size="18" font-weight="bold" fill="{INK}">Tại sao phải tách hai tầng cấp bài (Tầng 1) và nội bài (Tầng 2)?</text>
  <text x="86" y="564" font-family="{FONT}" font-size="16.5" fill="{BODY}">
    <tspan x="86" dy="0">• Tầng 1 mỗi bài báo chỉ góp đúng 1 quan sát độc lập → tránh bài có 27–36 dòng chi phối kết quả chung.</tspan>
    <tspan x="86" dy="28">• Tầng 2 chạy riêng trên từng bài thiết kế yếu tố đầy đủ (thịt gà [2], vỏ trứng [4, 7]) để làm rõ cơ chế lý–hóa.</tspan>
  </text>
</g>'''
    )
    s10_parts.append(chrome_footer(10))
    slides["10_2_3_stats_pipeline.svg"] = wrap_svg("content", "\n".join(s10_parts))

    # 11. Section 03: Kết quả nghiên cứu
    slides["11_sec03_results.svg"] = build_section_slide(
        "03",
        "KẾT QUẢ NGHIÊN CỨU",
        [
            "3.1. Phân bố hiệu quả khử khuẩn trên 22 nghiên cứu độc lập",
            "3.2. So sánh 2 nhóm và tỷ lệ đạt mốc ≥ 3,0 log₁₀ (Mục tiêu 1)",
            "3.3. Hồi quy đa biến giữ cố định pH và thời gian (Mục tiêu 2)",
            "3.4. Yếu tố vận hành và cấu trúc mô nội bài (Mục tiêu 3)",
        ],
        11,
    )

    # 12. Slide 12 — 3.1 Tổng quan N=22
    slides["12_3_1_overview.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("3.1 • Bức tranh mô tả toàn kho", "Trên 22 nghiên cứu độc lập, 9/11 bài thực phẩm rắn nằm dưới mốc 3,0 log₁₀."),
            f'''<g id="fig1-zone" data-pptx-bounds="64 156 720 492">
  <image href="../images/fig1_study_overview.png" x="64" y="156" width="710" height="492" preserveAspectRatio="xMidYMid meet"/>
</g>''',
            f'''<g id="kpi-overview" data-pptx-bounds="804 164 412 476">
  <text x="804" y="214" font-family="{FONT}" font-size="42" font-weight="bold" fill="{INK}">2,745 log₁₀</text>
  <text x="804" y="246" font-family="{FONT}" font-size="15.5" font-weight="bold" fill="{CRIMSON}">Trung vị toàn kho không bị chặn (N = 20)</text>
  <text x="804" y="274" font-family="{FONT}" font-size="15" fill="{BODY}">
    <tspan x="804" dy="0">Trung bình 2,555 ± 1,730 (IQR = 2,498;</tspan>
    <tspan x="804" dy="22">biên độ từ −0,01 đến 6,00 log₁₀ CFU).</tspan>
  </text>
  <line x1="804" y1="312" x2="1216" y2="312" stroke="{HAIRLINE}" stroke-width="1"/>

  <text x="804" y="362" font-family="{FONT}" font-size="38" font-weight="bold" fill="{NAVY}">p = 0,400</text>
  <text x="804" y="394" font-family="{FONT}" font-size="15.5" font-weight="bold" fill="{INK}">Kiểm định chuẩn Shapiro–Wilk (Levene 0,563)</text>
  <text x="804" y="422" font-family="{FONT}" font-size="15" fill="{BODY}">
    <tspan x="804" dy="0">Chưa vi phạm chuẩn; khi gộp 2 bài LOD</tspan>
    <tspan x="804" dy="22">(N = 22), trung vị đạt 3,065 log₁₀.</tspan>
  </text>
  <line x1="804" y1="460" x2="1216" y2="460" stroke="{HAIRLINE}" stroke-width="1"/>

  <text x="804" y="510" font-family="{FONT}" font-size="42" font-weight="bold" fill="{CRIMSON}">9 / 11 bài</text>
  <text x="804" y="542" font-family="{FONT}" font-size="15.5" font-weight="bold" fill="{INK}">Thực phẩm rắn nằm dưới mốc 3,0 log₁₀</text>
  <text x="804" y="570" font-family="{FONT}" font-size="15" fill="{BODY}">
    <tspan x="804" dy="0">Nhóm đỏ tụm ở nửa dưới đồ thị với</tspan>
    <tspan x="804" dy="22">trung bình chỉ 1,514 ± 1,111 log₁₀ CFU/g.</tspan>
  </text>
</g>''',
            chrome_footer(12),
        ]),
    )

    # 13. Slide 13 — 3.2 (MT1) So sánh 2 nhóm
    tbl_mt1, _ = build_svg_table(
        "tbl-mt1",
        792,
        292,
        [204, 220],
        [
            ["Phép kiểm định (MT1)", "Kết quả định lượng"],
            ["Welch's t (N = 20)", "t = 3,842, p = 0,0017 (d = 1,78)"],
            ["Mann–Whitney (N = 20)", "U = 87,0, p = 0,0049 (r = 0,76)"],
            ["Log-Rank (N = 22 LOD)", "χ² = 14,90, p = 0,0001"],
            ["Tobit 2 nhóm (N = 22)", "β = −2,687, p = 3,44×10⁻⁶"],
            ["Kruskal–Wallis 3 tầng", "H = 8,168, p = 0,0168 (N=20)"],
        ],
        font_sz=14.5,
        hdr_sz=14.5,
        row_pad_y=9,
    )
    slides["13_3_2a_two_groups.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("3.2 • Kết quả mục tiêu 1", "Huyền phù và rửa tại chỗ vượt thực phẩm rắn 2,313 log₁₀ (p = 0,0017)."),
            f'''<g id="fig2-zone" data-pptx-bounds="64 164 700 472">
  <image href="../images/fig2_two_group_comparisons.png" x="64" y="182" width="700" height="320" preserveAspectRatio="xMidYMid meet"/>
  <text x="64" y="544" font-family="{FONT}" font-size="14.5" font-style="italic" fill="{MUTED}">
    <tspan x="64" dy="0">Hình 2. (A) Phân bố 2 nhóm ở cấp nghiên cứu độc lập (N = 20); (B) Xu hướng đồng nhất trong</tspan>
    <tspan x="64" dy="22">thực nghiệm thịt gà [2]: E. coli luôn nhạy cảm hơn S. aureus trên cả 18 cặp thí nghiệm.</tspan>
  </text>
</g>''',
            f'''<g id="mt1-hero" data-pptx-bounds="792 164 424 114">
  <text x="792" y="216" font-family="{FONT}" font-size="48" font-weight="bold" fill="{CRIMSON}">+2,313 log₁₀</text>
  <text x="792" y="250" font-family="{FONT}" font-size="16" font-weight="bold" fill="{INK}">Chênh lệch trung bình (3,828 vs 1,514 log₁₀)</text>
</g>''',
            tbl_mt1,
            chrome_footer(13),
        ]),
    )

    # 14. Slide 14 — 3.2 (MT1) Tỷ lệ đạt mốc 3 log
    slides["14_3_2b_threshold.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("3.2 • Kết quả mục tiêu 1 (tiếp)", "Tỷ lệ đạt mốc diệt ≥ 99,9% (3,0 log₁₀) chênh lệch 90,9% so với 18,2%."),
            f'''<g id="fig6-zone" data-pptx-bounds="64 164 684 472">
  <image href="../images/fig6_threshold_3log_rates.png" x="64" y="186" width="684" height="318" preserveAspectRatio="xMidYMid meet"/>
  <text x="64" y="544" font-family="{FONT}" font-size="14.5" font-style="italic" fill="{MUTED}">
    <tspan x="64" dy="0">Hình 3. (A) Tỷ lệ đạt ngưỡng khử nhiễm tốt ≥ 3,0 log₁₀ ở cấp nghiên cứu độc lập (N = 22);</tspan>
    <tspan x="64" dy="22">(B) Thống kê thăm dò cấp điều kiện (N = 117) cho thấy xu hướng phân hóa tương tự.</tspan>
  </text>
</g>''',
            f'''<g id="threshold-right" data-pptx-bounds="780 164 436 476">
  <text x="780" y="220" font-family="{FONT}" font-size="52" font-weight="bold" fill="{NAVY}">90,9%</text>
  <text x="780" y="250" font-family="{FONT}" font-size="15.5" font-weight="bold" fill="{INK}">Lỏng / Tại chỗ (10 / 11 bài)</text>

  <text x="1008" y="220" font-family="{FONT}" font-size="52" font-weight="bold" fill="{CRIMSON}">18,2%</text>
  <text x="1008" y="250" font-family="{FONT}" font-size="15.5" font-weight="bold" fill="{INK}">Rắn tạo sẵn (2 / 11)</text>

  <line x1="780" y1="274" x2="1216" y2="274" stroke="{HAIRLINE}" stroke-width="1"/>
  <text x="780" y="310" font-family="{FONT}" font-size="17" font-weight="bold" fill="{INK}">Fisher&apos;s Exact p = 0,0019  |  V = 0,730</text>
  <text x="780" y="340" font-family="{FONT}" font-size="15" fill="{BODY}">χ² = 11,73 (p = 0,0006); kỳ vọng min = 5,00.</text>

  <line x1="780" y1="382" x2="780" y2="574" stroke="{CRIMSON}" stroke-width="3.5"/>
  <text x="798" y="406" font-family="{FONT}" font-size="17" font-weight="bold" fill="{CRIMSON}">Giải mã 2 ngoại lệ hiếm hoi ở nhóm rắn</text>
  <text x="798" y="440" font-family="{FONT}" font-size="15" fill="{BODY}">
    <tspan x="798" dy="0">• Chỉ dâu tây (3,13 [16]) và xà lách (3,46 [18])</tspan>
    <tspan x="798" dy="24">đạt mốc: bề mặt trơn, cấy thuần + pH ≤ 2,8.</tspan>
    <tspan x="798" dy="28">• 0 / 9 bài thực phẩm rắn còn lại (thịt, cá,</tspan>
    <tspan x="798" dy="24">tôm, rau củ tự nhiên) chạm ngưỡng 3,0 log₁₀.</tspan>
  </text>
</g>''',
            chrome_footer(14),
        ]),
    )

    # 15. Slide 15 — 3.3 (MT2) Hồi quy Tobit & OLS
    tbl_mt2, _ = build_svg_table(
        "tbl-mt2",
        782,
        294,
        [208, 114, 112],
        [
            ["Mô hình cấp bài", "β (nền rắn)", "Giá trị p"],
            ["Tobit MLE (N = 16)", "−1,998", "0,0032"],
            ["Tobit bỏ bài [4] (N=15)", "−1,949", "0,0081"],
            ["OLS bỏ LOD (N = 14)", "−1,720", "0,0485"],
            ["OLS vững HC3", "−1,720", "0,0407"],
            ["LOSO Tobit (16 vòng)", "[−2,33; −1,79]", "≤ 0,0148"],
        ],
        font_sz=14.5,
        hdr_sz=14.5,
        row_pad_y=9,
        right_align_cols={1, 2},
    )
    slides["15_3_3_regression.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("3.3 • Kết quả mục tiêu 2", "Giữ cố định pH và thời gian, nền thực phẩm rắn vẫn giảm −1,998 log₁₀."),
            f'''<g id="fig7-zone" data-pptx-bounds="64 164 690 472">
  <image href="../images/fig7_censored_tobit_and_multivar.png" x="64" y="184" width="690" height="314" preserveAspectRatio="xMidYMid meet"/>
  <text x="64" y="540" font-family="{FONT}" font-size="14.5" font-style="italic" fill="{MUTED}">
    <tspan x="64" dy="0">Hình 4. (A) Đường cong vượt ngưỡng Kaplan–Meier bảo toàn 2 bài chạm trần LOD;</tspan>
    <tspan x="64" dy="22">(B) Hồi quy Tobit đa biến (N = 16, 7 rắn) cho thấy hai xu hướng song song cách ~2,0 log₁₀.</tspan>
  </text>
</g>''',
            f'''<g id="mt2-hero" data-pptx-bounds="782 164 434 118">
  <text x="782" y="216" font-family="{FONT}" font-size="48" font-weight="bold" fill="{CRIMSON}">−1,998 log₁₀</text>
  <text x="782" y="250" font-family="{FONT}" font-size="15.5" font-weight="bold" fill="{INK}">Tobit MLE (N = 16): LR χ²(3) = 11,01, p = 0,0117</text>
</g>''',
            tbl_mt2,
            chrome_footer(15),
        ]),
    )

    # 16. Slide 16 — 3.4 (MT3) Nội bài
    slides["16_3_4_within_study.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("3.4 • Kết quả mục tiêu 3", "Phóng điện tại chỗ 2 đầu phun và cấu trúc mô quyết định hiệu quả nội bài."),
            f'''<g id="fig3-zone" data-pptx-bounds="64 164 690 472">
  <image href="../images/fig3_multigroup_anova.png" x="64" y="186" width="690" height="314" preserveAspectRatio="xMidYMid meet"/>
  <text x="64" y="542" font-family="{FONT}" font-size="14.5" font-style="italic" fill="{MUTED}">
    <tspan x="64" dy="0">Hình 5. (A) Thời gian phóng điện tăng mạnh hiệu quả rửa vỏ trứng [4]; (B) Hai đầu phun</tspan>
    <tspan x="64" dy="22">chống sụt hiệu lực khi tăng thể tích nước lên 1000 mL [7] (tương tác p = 3,74 × 10⁻⁶).</tspan>
  </text>
</g>''',
            f'''<g id="mt3-details" data-pptx-bounds="782 164 434 476">
  <line x1="782" y1="176" x2="782" y2="394" stroke="{NAVY}" stroke-width="3.5"/>
  <text x="800" y="198" font-family="{FONT}" font-size="18.5" font-weight="bold" fill="{NAVY}">1. Rửa vỏ trứng tại chỗ [4, 7]</text>
  <text x="800" y="230" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="800" dy="0">• Thời gian (30–120 s) [4]: F(3, 20) = 244,61,</tspan>
    <tspan x="800" dy="24">p = 6,32 × 10⁻¹⁶ (n=3 vẫn đạt p = 5,06 × 10⁻⁷).</tspan>
    <tspan x="800" dy="28">• Đầu phun × Thể tích [7]: F(3, 14) = 27,78,</tspan>
    <tspan x="800" dy="24">p = 3,74 × 10⁻⁶; 1 đầu phun tụt về 0,037 log₁₀ ở 1 L.</tspan>
    <tspan x="800" dy="28">• Động lực 2 đầu phun (R² = 0,846): H₂O₂</tspan>
    <tspan x="800" dy="24">(p = 0,0029) và thời gian (p &lt; 0,0001).</tspan>
  </text>

  <line x1="782" y1="422" x2="782" y2="612" stroke="{CRIMSON}" stroke-width="3.5"/>
  <text x="800" y="446" font-family="{FONT}" font-size="18.5" font-weight="bold" fill="{CRIMSON}">2. Cấu trúc mô &amp; chủng trên thịt gà [2]</text>
  <text x="800" y="478" font-family="{FONT}" font-size="15" fill="{BODY}">
    <tspan x="800" dy="0">• E. coli &gt; S. aureus ở 18/18 cặp (+0,071;</tspan>
    <tspan x="800" dy="22">Wilcoxon p = 0,00019).</tspan>
    <tspan x="800" dy="26">• Da thô &gt; Cơ gà (+0,181; p = 7,63 × 10⁻⁶).</tspan>
    <tspan x="800" dy="26">• OLS trực giao 36 ô: R² = 0,908, VIF = 1,000.</tspan>
  </text>
</g>''',
            chrome_footer(16),
        ]),
    )

    # 17. Section 04: Thảo luận
    slides["17_sec04_discussion.svg"] = build_section_slide(
        "04",
        "THẢO LUẬN",
        [
            "4.1. Bản chất sự phân hóa hiệu lực trên thực phẩm rắn",
            "4.2. Ý nghĩa phương pháp luận thống kê & Kiểm định độ nhạy",
            "4.3. Hạn chế nghiên cứu và khuyến nghị ứng dụng thực tế",
        ],
        17,
    )

    # 18. Slide 18 — 4.1 Cơ chế phân tầng thực phẩm rắn
    slides["18_4_1_mechanism.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("4.1 • Bản chất sự phân hóa hiệu lực", "Thực phẩm giàu đạm và vi sinh tự nhiên tiêu thụ RONS nhanh hơn bề mặt trơn."),
            f'''<g id="tier-compare" data-pptx-bounds="64 176 1152 456">
  <line x1="64" y1="184" x2="424" y2="184" stroke="{CRIMSON}" stroke-width="5"/>
  <text x="64" y="218" font-family="{FONT}" font-size="14" font-weight="bold" fill="{CRIMSON}">TẦNG THẤP • RẮN TỰ NHIÊN / GIÀU ĐẠM</text>
  <text x="64" y="276" font-family="{FONT}" font-size="40" font-weight="bold" fill="{CRIMSON}">−0,01 – 2,49</text>
  <text x="64" y="308" font-family="{FONT}" font-size="16" font-weight="bold" fill="{INK}">log₁₀ CFU/g (9 nghiên cứu [2, 5, 13, 15, 17, 19–22])</text>
  <text x="64" y="346" font-family="{FONT}" font-size="16" fill="{BODY}">
    <tspan x="64" dy="0">Thịt gà, cá chép, tôm, rau mầm, giá đỗ:</tspan>
    <tspan x="64" dy="26">axit amin, protein và màng sinh học tự nhiên</tspan>
    <tspan x="64" dy="26">trung hòa nhanh gốc RONS của PAW tạo sẵn</tspan>
    <tspan x="64" dy="26">trước khi thấm vào khe nhám vi mô.</tspan>
  </text>

  <line x1="444" y1="184" x2="444" y2="592" stroke="{HAIRLINE}" stroke-width="1"/>

  <line x1="464" y1="184" x2="824" y2="184" stroke="{AMBER}" stroke-width="5"/>
  <text x="464" y="218" font-family="{FONT}" font-size="14" font-weight="bold" fill="{AMBER}">TẦNG TRUNG • NÔNG SẢN TRƠN GÂY NHIỄM</text>
  <text x="464" y="276" font-family="{FONT}" font-size="40" font-weight="bold" fill="{AMBER}">3,13 – 3,46</text>
  <text x="464" y="308" font-family="{FONT}" font-size="16" font-weight="bold" fill="{INK}">log₁₀ CFU/g (2 nghiên cứu [16, 18])</text>
  <text x="464" y="346" font-family="{FONT}" font-size="16" fill="{BODY}">
    <tspan x="464" dy="0">Dâu tây và xà lách cấy vi khuẩn thuần:</tspan>
    <tspan x="464" dy="26">PAW tạo sẵn rất axit (pH ≤ 2,8) ngâm</tspan>
    <tspan x="464" dy="26">10–15 phút vẫn đạt trên 3 log₁₀ do vi khuẩn</tspan>
    <tspan x="464" dy="26">nằm nông trên lớp biểu bì trơn.</tspan>
  </text>

  <line x1="844" y1="184" x2="844" y2="592" stroke="{HAIRLINE}" stroke-width="1"/>

  <line x1="864" y1="184" x2="1216" y2="184" stroke="{NAVY}" stroke-width="5"/>
  <text x="864" y="218" font-family="{FONT}" font-size="14" font-weight="bold" fill="{NAVY}">TẦNG CAO • RỬA TẠI CHỖ &amp; HUYỀN PHÙ</text>
  <text x="864" y="276" font-family="{FONT}" font-size="40" font-weight="bold" fill="{NAVY}">3,63 – &gt;6,00</text>
  <text x="864" y="308" font-family="{FONT}" font-size="15.5" font-weight="bold" fill="{INK}">log₁₀ CFU (11 bài [1, 3, 4, 6–12, 14])</text>
  <text x="864" y="346" font-family="{FONT}" font-size="16" fill="{BODY}">
    <tspan x="864" dy="0">Ống nghiệm nước sạch và vỏ trứng đặt tại</tspan>
    <tspan x="864" dy="26">bồn phóng điện: gốc hoạt tính đời sống</tspan>
    <tspan x="864" dy="26">ngắn được cấp mới liên tục nên duy trì</tspan>
    <tspan x="864" dy="26">hiệu lực diệt khuẩn rất cao.</tspan>
  </text>
</g>''',
            chrome_footer(18),
        ]),
    )

    # 19. Slide 19 — 4.2 Ý nghĩa phương pháp & Bảng độ nhạy (Phụ lục A)
    tbl_sens, _ = build_svg_table(
        "tbl-sens",
        64,
        172,
        [274, 240, 210],
        [
            ["Kịch bản độ nhạy (Phụ lục A)", "So sánh 2 nhóm / Hồi quy", "Fisher ≥ 3,0 log₁₀"],
            ["Loại bản thảo preprint [3] (N=19)", "Welch 0,0037 | MW 0,0068", "0,0055 (7/8 vs 2/11)"],
            ["Đổi đại diện ở 4 bài (N=20)", "Welch 0,0027 | MW 0,0049", "0,0045 (7/9 vs 1/11)"],
            ["Đổi mở rộng ở 6 bài (N=20)", "Welch 0,0046 | MW 0,0078", "0,0216 (7/9 vs 2/11)"],
            ["Chỉ đối chứng nước/PBS (7v6)", "Welch 0,0444 | MW 0,0513", "0,1026 (6/7 vs 2/6)"],
            ["Nước/PBS nghiêm ngặt (7v5)", "Welch 0,0292 | MW 0,0480", "0,0720 (6/7 vs 1/5)"],
            ["LOSO toàn kho Tobit & OLS", "Tobit β: [−2,33; −1,79]", "OLS [−2,08; −1,41]"],
        ],
        font_sz=14.5,
        hdr_sz=14.5,
        row_pad_y=12,
    )
    slides["19_4_2_sensitivity.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("4.2 • Ý nghĩa phương pháp luận & độ nhạy", "Kiến trúc 2 tầng và hồi quy Tobit giữ vững kết luận qua 6 kịch bản độ nhạy."),
            tbl_sens,
            f'''<g id="method-takeaways" data-pptx-bounds="816 172 400 444">
  <line x1="816" y1="184" x2="816" y2="378" stroke="{CRIMSON}" stroke-width="3.5"/>
  <text x="836" y="206" font-family="{FONT}" font-size="18.5" font-weight="bold" fill="{INK}">1. Chống lặp giả hiệu quả</text>
  <text x="836" y="238" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="836" dy="0">Mỗi bài báo chỉ giữ 1 quan sát đại diện</tspan>
    <tspan x="836" dy="25">ở Tầng 1, ngăn hai bài lớn (36 ô và 27 ô)</tspan>
    <tspan x="836" dy="25">lấn át phép kiểm định toàn kho.</tspan>
  </text>

  <line x1="816" y1="416" x2="816" y2="600" stroke="{NAVY}" stroke-width="3.5"/>
  <text x="836" y="438" font-family="{FONT}" font-size="18.5" font-weight="bold" fill="{INK}">2. Tránh cắt cụt ngưỡng LOD</text>
  <text x="836" y="470" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="836" dy="0">Bỏ 2 ca đạt trần ≥ 4–6 log₁₀ khiến OLS</tspan>
    <tspan x="836" dy="25">đánh giá thấp hệ số (−1,720 vs −1,998)</tspan>
    <tspan x="836" dy="25">và giảm mạnh ý nghĩa thống kê.</tspan>
  </text>
</g>''',
            chrome_footer(19),
        ]),
    )

    # 20. Slide 20 — 4.3 Hạn chế & Khuyến nghị
    slides["20_4_3_limits_recs.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("4.3 • Hạn chế & khuyến nghị ứng dụng", "Bốn giới hạn của phân tích thứ cấp và 3 định hướng cho thực nghiệm tiếp theo."),
            f'''<g id="limits-col" data-pptx-bounds="64 168 548 470">
  <text x="64" y="196" font-family="{FONT}" font-size="21" font-weight="bold" fill="{INK}">Hạn chế cần lưu ý</text>
  <text x="64" y="240" font-family="{FONT}" font-size="16" fill="{BODY}">
    <tspan x="64" dy="0"><tspan font-weight="bold" fill="{INK}">1. Đồng biến nền – chế độ:</tspan> Hầu hết bài thực phẩm</tspan>
    <tspan x="64" dy="24">rắn dùng PAW tạo sẵn nên chưa tách tuyệt đối hai yếu tố.</tspan>

    <tspan x="64" dy="38"><tspan font-weight="bold" fill="{INK}">2. Khác biệt đối chứng:</tspan> Tập N=22 gồm 2 kiểu đối chứng,</tspan>
    <tspan x="64" dy="24">dù tập con nước/PBS vẫn giữ Welch p = 0,0292–0,0444.</tspan>

    <tspan x="64" dy="38"><tspan font-weight="bold" fill="{INK}">3. Thiếu dữ liệu RONS đồng bộ:</tspan> Nhiều bài thực phẩm rắn</tspan>
    <tspan x="64" dy="24">không công bố đủ nồng độ H₂O₂, O₃, NO₂⁻ bằng số.</tspan>

    <tspan x="64" dy="38"><tspan font-weight="bold" fill="{INK}">4. Một bản thảo tiền công bố:</tspan> Có 1 bài arXiv [3], nhưng</tspan>
    <tspan x="64" dy="24">loại trừ bài này không đổi bất kỳ kết luận định lượng nào.</tspan>
  </text>
</g>''',
            f'''<g id="recs-col" data-pptx-bounds="656 168 560 470">
  <line x1="636" y1="170" x2="636" y2="612" stroke="{HAIRLINE}" stroke-width="1.5"/>
  <text x="662" y="196" font-family="{FONT}" font-size="21" font-weight="bold" fill="{CRIMSON}">Khuyến nghị cho thực nghiệm PAW</text>

  <line x1="662" y1="234" x2="662" y2="332" stroke="{CRIMSON}" stroke-width="4"/>
  <text x="682" y="256" font-family="{FONT}" font-size="17" font-weight="bold" fill="{INK}">1. Ưu tiên phóng điện tại chỗ (2 đầu phun)</text>
  <text x="682" y="286" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="682" dy="0">Với thịt, thủy sản và rau củ tự nhiên, nên cấp gốc hoạt</tspan>
    <tspan x="682" dy="24">tính liên tục tại bồn rửa thay vì ngâm PAW tạo sẵn.</tspan>
  </text>

  <line x1="662" y1="362" x2="662" y2="460" stroke="{CRIMSON}" stroke-width="4"/>
  <text x="682" y="384" font-family="{FONT}" font-size="17" font-weight="bold" fill="{INK}">2. Kết hợp biện pháp hỗ trợ vật lý</text>
  <text x="682" y="414" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="682" dy="0">Phối hợp siêu âm nhẹ hoặc kiểm soát pH ≤ 2,8 giúp đưa</tspan>
    <tspan x="682" dy="24">gốc oxy hóa tiếp cận khe nhám bề mặt tốt hơn.</tspan>
  </text>

  <line x1="662" y1="490" x2="662" y2="588" stroke="{CRIMSON}" stroke-width="4"/>
  <text x="682" y="512" font-family="{FONT}" font-size="17" font-weight="bold" fill="{INK}">3. Chuẩn hóa báo cáo đối chứng nước &amp; RONS</text>
  <text x="682" y="542" font-family="{FONT}" font-size="15.5" fill="{BODY}">
    <tspan x="682" dy="0">Cần tách riêng đối chứng rửa nước vô trùng và công bố</tspan>
    <tspan x="682" dy="24">đủ pH, ORP, H₂O₂, NO₂⁻ để phục vụ tổng hợp sau này.</tspan>
  </text>
</g>''',
            chrome_footer(20),
        ]),
    )

    # 21. Section 05: Kết luận
    slides["21_sec05_conclusion.svg"] = build_section_slide(
        "05",
        "KẾT LUẬN",
        [
            "Chốt lại ba phát hiện định lượng trả lời trọn vẹn MT1, MT2 và MT3.",
        ],
        21,
    )

    # 22. Slide 22 — 3 Kết luận cốt lõi MT1-MT3
    slides["22_conclusion_summary.svg"] = wrap_svg(
        "content",
        "\n".join([
            chrome_header("5 • Tổng kết 3 mục tiêu nghiên cứu", "Ba phát hiện định lượng cốt lõi từ 22 nghiên cứu thực nghiệm PAW."),
            f'''<g id="conclusions-3col" data-pptx-bounds="64 182 1152 440">
  <line x1="64" y1="190" x2="416" y2="190" stroke="{CRIMSON}" stroke-width="5"/>
  <text x="64" y="224" font-family="{FONT}" font-size="15" font-weight="bold" fill="{CRIMSON}">MỤC TIÊU 1 • CHÊNH LỆCH 2 NHÓM</text>
  <text x="64" y="286" font-family="{FONT}" font-size="44" font-weight="bold" fill="{INK}">+2,313 log₁₀</text>
  <text x="64" y="330" font-family="{FONT}" font-size="16.5" fill="{BODY}">
    <tspan x="64" dy="0">Nhóm Lỏng/Tại chỗ (3,828 log₁₀; 90,9% đạt</tspan>
    <tspan x="64" dy="26">mốc 3 log) vượt hẳn thực phẩm rắn tạo sẵn</tspan>
    <tspan x="64" dy="26">(1,514 log₁₀; chỉ 18,2% đạt mốc; Welch</tspan>
    <tspan x="64" dy="26">p = 0,0017; Fisher p = 0,0019).</tspan>
  </text>

  <line x1="440" y1="190" x2="440" y2="570" stroke="{HAIRLINE}" stroke-width="1"/>

  <line x1="464" y1="190" x2="816" y2="190" stroke="{CRIMSON}" stroke-width="5"/>
  <text x="464" y="224" font-family="{FONT}" font-size="15" font-weight="bold" fill="{CRIMSON}">MỤC TIÊU 2 • ĐỘC LẬP VỚI pH &amp; THỜI GIAN</text>
  <text x="464" y="286" font-family="{FONT}" font-size="44" font-weight="bold" fill="{CRIMSON}">−1,998 log₁₀</text>
  <text x="464" y="330" font-family="{FONT}" font-size="16.5" fill="{BODY}">
    <tspan x="464" dy="0">Khi giữ cố định pH và thời gian tiếp xúc,</tspan>
    <tspan x="464" dy="26">hồi quy kiểm duyệt Tobit MLE (N=16) xác nhận</tspan>
    <tspan x="464" dy="26">nền thực phẩm rắn vẫn làm giảm hiệu lực</tspan>
    <tspan x="464" dy="26">(p = 0,0032; ổn định qua 16 vòng LOSO).</tspan>
  </text>

  <line x1="840" y1="190" x2="840" y2="570" stroke="{HAIRLINE}" stroke-width="1"/>

  <line x1="864" y1="190" x2="1216" y2="190" stroke="{NAVY}" stroke-width="5"/>
  <text x="864" y="224" font-family="{FONT}" font-size="15" font-weight="bold" fill="{NAVY}">MỤC TIÊU 3 • CƠ CHẾ NỘI BÀI</text>
  <text x="864" y="286" font-family="{FONT}" font-size="28" font-weight="bold" fill="{NAVY}">F = 27,78 | R² = 0,908</text>
  <text x="864" y="330" font-family="{FONT}" font-size="16" fill="{BODY}">
    <tspan x="864" dy="0">Thời gian rửa, 2 đầu phun bù pha loãng</tspan>
    <tspan x="864" dy="26">(p = 3,74×10⁻⁶), H₂O₂ (p = 0,0029)</tspan>
    <tspan x="864" dy="26">cùng loại mô và chủng vi khuẩn</tspan>
    <tspan x="864" dy="26">quyết định hiệu quả thực tế.</tspan>
  </text>
</g>''',
            chrome_footer(22),
        ]),
    )

    # 23. Closing slide (Clean HUST architectural crimson ending)
    slides["23_thank_you.svg"] = wrap_svg(
        "ending",
        f'''<rect id="end-top-strip" data-pptx-role="decoration" x="0" y="0" width="1280" height="16" fill="{CRIMSON_DARK}"/>
<g id="end-logo" data-pptx-role="logo" data-pptx-bounds="500 84 280 96">
  <rect x="492" y="78" width="296" height="96" rx="4" fill="{WHITE}"/>
  <image href="../images/hust_logo.png" x="506" y="88" width="268" height="76" preserveAspectRatio="xMidYMid meet"/>
</g>
<g id="end-text" data-pptx-bounds="140 248 1000 280">
  <text x="640" y="296" font-family="{FONT}" font-size="44" font-weight="bold" text-anchor="middle" fill="{WHITE}">TRÂN TRỌNG CẢM ƠN THẦY/CÔ VÀ CÁC BẠN!</text>
  <line x1="560" y1="330" x2="720" y2="330" stroke="{WHITE}" stroke-width="2.5"/>
  <text x="640" y="378" font-family="{FONT}" font-size="24" font-weight="bold" text-anchor="middle" fill="#FDE8EA">PHẦN HỎI ĐÁP &amp; TRAO ĐỔI (Q&amp;A)</text>
  <text x="640" y="438" font-family="{FONT}" font-size="17" text-anchor="middle" fill="#F9D0D4">
    <tspan x="640" dy="0">Học phần Phương pháp Thống kê — Đại học Bách khoa Hà Nội (HUST)</tspan>
    <tspan x="640" dy="28">Báo cáo đầy đủ: d:\\PPTK\\output\\research_paper_v3_chuan.docx</tspan>
  </text>
</g>
<g id="end-footer" data-pptx-role="footer" data-pptx-bounds="1080 668 136 32">
  <text x="1216" y="692" font-family="{FONT}" font-size="12.5" font-weight="bold" text-anchor="end" fill="{WHITE}">23 / 23</text>
</g>''',
        bg=CRIMSON,
    )

    return slides


SPEAKER_NOTES = [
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


def main() -> None:
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Remove stale SVGs if any
    for old in SVG_DIR.glob("*.svg"):
        old.unlink()

    slides = build_all_slides()
    for fname, content in slides.items():
        (SVG_DIR / fname).write_text(content, encoding="utf-8")

    note_blocks = [f"# Slide {num}\n\n{txt}" for num, txt in SPEAKER_NOTES]
    NOTES_PATH.write_text("\n\n---\n\n".join(note_blocks) + "\n", encoding="utf-8")
    print(f"Built {len(slides)} SVGs in {SVG_DIR} and 23 speaker notes in {NOTES_PATH}")


if __name__ == "__main__":
    main()
