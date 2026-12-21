"""Programmatic layout audit & high-fidelity wireframe/composite renderer for PPTX slides using Pillow + Lato/Arial/TNR TTF."""

from __future__ import annotations

import io
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
SCRATCH_DIR = Path(tempfile.gettempdir()) / "paw_pptx_audit"
LOCAL_FONT_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts"

FONT_REG = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
TNR_REG = Path(r"C:\Windows\Fonts\times.ttf")
TNR_BOLD = Path(r"C:\Windows\Fonts\timesbd.ttf")
LATO_REG = LOCAL_FONT_DIR / "Lato-Regular.ttf"
LATO_BOLD = LOCAL_FONT_DIR / "Lato-Bold.ttf"
LATO_ITAL = LOCAL_FONT_DIR / "Lato-Italic.ttf"
LATO_BI = LOCAL_FONT_DIR / "Lato-BoldItalic.ttf"

EMU_PER_IN = 914400
DPI = 120  # 120 px/inch -> 1200x900 for 4:3 (10x7.5 in)


def get_font(pt_size: float, bold: bool = False, italic: bool = False, font_name: str = "Lato") -> ImageFont.FreeTypeFont:
    """Load installed Lato, Times New Roman, or Arial TTF at exact pixel size for DPI."""
    if font_name == "Lato" and LATO_REG.exists():
        if bold and italic and LATO_BI.exists():
            path = LATO_BI
        elif bold and LATO_BOLD.exists():
            path = LATO_BOLD
        elif italic and LATO_ITAL.exists():
            path = LATO_ITAL
        else:
            path = LATO_REG
    elif font_name == "Times New Roman" and TNR_REG.exists():
        path = TNR_BOLD if (bold and TNR_BOLD.exists()) else TNR_REG
    else:
        path = FONT_BOLD if (bold and FONT_BOLD.exists()) else FONT_REG
    px = max(7, int(round(pt_size * DPI / 72.0)))
    return ImageFont.truetype(str(path), px)


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_px: int, draw: ImageDraw.ImageDraw) -> list[str]:
    """Word-wrap text identically to box width."""
    lines: list[str] = []
    for raw_line in text.splitlines() or [""]:
        words = raw_line.split(" ")
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip() if cur else w
            bbox = draw.textbbox((0, 0), cand, font=font)
            if bbox[2] - bbox[0] <= max_px or not cur:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def find_target_pptx() -> Path:
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    p_rep = ROOT / "reports" / "presentation_HUST_final_Lato.pptx"
    if p_rep.exists():
        return p_rep
    p_chuan = ROOT / "output" / "presentation_HUST_chuan_Lato.pptx"
    if p_chuan.exists():
        return p_chuan
    return ROOT / "output" / "presentation.pptx"


def main() -> None:
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    pptx_path = find_target_pptx()
    prs = Presentation(str(pptx_path))
    slide_w_in = prs.slide_width / EMU_PER_IN
    slide_h_in = prs.slide_height / EMU_PER_IN
    cw = int(round(slide_w_in * DPI))
    ch = int(round(slide_h_in * DPI))

    dummy = Image.new("RGB", (cw, ch), (255, 255, 255))
    draw_d = ImageDraw.Draw(dummy)
    warnings: list[str] = []

    for s_idx, slide in enumerate(prs.slides, start=1):
        boxes = []
        img = Image.new("RGB", (cw, ch), (255, 255, 255))

        # Always composite slide layout background image if present
        blips = slide.slide_layout._element.xpath(".//a:blip")
        if blips:
            rId = blips[0].get(qn("r:embed"))
            if rId and rId in slide.slide_layout.part.rels:
                bg_im = Image.open(io.BytesIO(slide.slide_layout.part.rels[rId].target_part.blob)).convert("RGB")
                bg_im = bg_im.resize((cw, ch), Image.Resampling.LANCZOS)
                img.paste(bg_im, (0, 0))
        draw = ImageDraw.Draw(img)

        for sh_i, sh in enumerate(slide.shapes):
            x0 = int(round(sh.left / EMU_PER_IN * DPI))
            y0 = int(round(sh.top / EMU_PER_IN * DPI))
            x1 = int(round((sh.left + sh.width) / EMU_PER_IN * DPI))
            y1 = int(round((sh.top + sh.height) / EMU_PER_IN * DPI))
            if x1 > cw + 2 or y1 > ch + 2 or x0 < -2 or y0 < -2:
                warnings.append(f"Slide {s_idx} shape {sh_i}: out of slide bounds ({x0},{y0})-({x1},{y1})")

            # Overlap check ignores thin rules/accent bars (<= 10px in either dimension)
            w_px = x1 - x0
            h_px = y1 - y0
            if sh.shape_type in (1, 13, 17, 19) and min(w_px, h_px) > 10:
                # Ignore full-width container cards that intentionally sit behind textboxes on step cards
                if not (sh.shape_type == 1 and sh.fill.type is not None):
                    boxes.append((sh_i, x0, y0, x1, y1))

            if sh.shape_type == 1:  # AutoShape rectangle / accent bar
                fill_col = None
                line_col = None
                srgb_els = sh._element.xpath("./p:spPr/a:solidFill/a:srgbClr")
                if srgb_els:
                    hx = srgb_els[0].get("val", "FFFFFF")
                    fill_col = tuple(int(hx[k : k + 2], 16) for k in (0, 2, 4))
                ln_els = sh._element.xpath("./p:spPr/a:ln/a:solidFill/a:srgbClr")
                if ln_els:
                    hx = ln_els[0].get("val", "E5E7EB")
                    line_col = tuple(int(hx[k : k + 2], 16) for k in (0, 2, 4))
                if fill_col is not None or line_col is not None:
                    draw.rectangle([x0, y0, max(x0 + 1, x1), max(y0 + 1, y1)], fill=fill_col, outline=line_col, width=1)

            if sh.has_text_frame and sh.text_frame.text.strip():
                tf = sh.text_frame
                ml = int(round((tf.margin_left / EMU_PER_IN) * DPI)) if tf.margin_left is not None else 4
                mr = int(round((tf.margin_right / EMU_PER_IN) * DPI)) if tf.margin_right is not None else 4
                mt = int(round((tf.margin_top / EMU_PER_IN) * DPI)) if tf.margin_top is not None else 2
                avail_w = max(20, (x1 - x0) - ml - mr)

                rendered_lines: list[tuple[str, ImageFont.FreeTypeFont, tuple[int, int, int], PP_ALIGN, int, int]] = []
                total_h = 0
                for pi, p in enumerate(tf.paragraphs):
                    txt = p.text
                    if not txt:
                        continue
                    run = p.runs[0] if p.runs else None
                    pt_sz = run.font.size.pt if (run and run.font.size) else 12.0
                    is_b = bool(run and run.font.bold)
                    is_i = bool(run and run.font.italic)
                    fname = (run.font.name or "Lato") if run else "Lato"
                    fnt = get_font(pt_sz, is_b, is_i, fname)
                    lsp = p.line_spacing if isinstance(p.line_spacing, (int, float)) else 1.22
                    line_h = int(round((pt_sz * DPI / 72.0) * lsp))
                    sp_before = int(round((p.space_before.pt if p.space_before else 0) * DPI / 72.0))
                    sp_after = int(round((p.space_after.pt if p.space_after else 0) * DPI / 72.0))
                    txt_col = (55, 65, 81)
                    if run is not None:
                        try:
                            if run.font.color.rgb is not None:
                                rgb = run.font.color.rgb
                                txt_col = (rgb[0], rgb[1], rgb[2])
                        except Exception:
                            pass
                    wrapped = wrap_text(txt, fnt, avail_w, draw_d)
                    align = p.alignment or PP_ALIGN.LEFT
                    total_h += sp_before
                    for wi, wl in enumerate(wrapped):
                        extra_after = sp_after if wi == len(wrapped) - 1 else 0
                        rendered_lines.append((wl, fnt, txt_col, align, line_h, sp_before if wi == 0 else 0))
                        total_h += line_h + extra_after

                if total_h > (y1 - y0) + 6:
                    warnings.append(f"Slide {s_idx} textbox {sh_i}: height {total_h}px > box {y1 - y0}px -> '{tf.text[:45]!r}'")

                if tf.vertical_anchor == MSO_ANCHOR.MIDDLE and total_h < (y1 - y0):
                    cur_y = y0 + max(mt, ((y1 - y0) - total_h) // 2)
                elif tf.vertical_anchor == MSO_ANCHOR.BOTTOM and total_h < (y1 - y0):
                    cur_y = y1 - total_h - mt
                else:
                    cur_y = y0 + mt

                for pi, p in enumerate(tf.paragraphs):
                    txt = p.text
                    if not txt:
                        continue
                    run = p.runs[0] if p.runs else None
                    pt_sz = run.font.size.pt if (run and run.font.size) else 12.0
                    is_b = bool(run and run.font.bold)
                    is_i = bool(run and run.font.italic)
                    fname = (run.font.name or "Lato") if run else "Lato"
                    fnt = get_font(pt_sz, is_b, is_i, fname)
                    lsp = p.line_spacing if isinstance(p.line_spacing, (int, float)) else 1.22
                    line_h = int(round((pt_sz * DPI / 72.0) * lsp))
                    sp_before = int(round((p.space_before.pt if p.space_before else 0) * DPI / 72.0))
                    sp_after = int(round((p.space_after.pt if p.space_after else 0) * DPI / 72.0))
                    txt_col = (55, 65, 81)
                    if run is not None:
                        try:
                            if run.font.color.rgb is not None:
                                rgb = run.font.color.rgb
                                txt_col = (rgb[0], rgb[1], rgb[2])
                        except Exception:
                            pass
                    cur_y += sp_before
                    wrapped = wrap_text(txt, fnt, avail_w, draw_d)
                    align = p.alignment or PP_ALIGN.LEFT
                    for wl in wrapped:
                        bb = draw_d.textbbox((0, 0), wl, font=fnt)
                        tw = bb[2] - bb[0]
                        if align == PP_ALIGN.CENTER:
                            tx = x0 + ml + max(0, (avail_w - tw) // 2)
                        elif align == PP_ALIGN.RIGHT:
                            tx = x1 - mr - tw
                        else:
                            tx = x0 + ml
                        draw.text((tx, cur_y), wl, fill=txt_col, font=fnt)
                        cur_y += line_h
                    cur_y += sp_after

            elif sh.has_table:
                tbl = sh.table
                n_r = len(tbl.rows)
                n_c = len(tbl.columns)
                col_xs = [x0]
                cx = x0
                for c in tbl.columns:
                    cx += int(round(c.width / EMU_PER_IN * DPI))
                    col_xs.append(cx)
                row_ys = [y0]
                ry = y0
                for r in tbl.rows:
                    ry += int(round(r.height / EMU_PER_IN * DPI))
                    row_ys.append(ry)

                for ri in range(n_r):
                    ry0, ry1 = row_ys[ri], row_ys[ri + 1]
                    rh_px = ry1 - ry0
                    for ci in range(n_c):
                        cell = tbl.cell(ri, ci)
                        cx0, cx1 = col_xs[ci], col_xs[ci + 1]
                        fill_c = (243, 244, 246) if ri == 0 else ((250, 250, 251) if ri % 2 == 0 else (255, 255, 255))
                        draw.rectangle([cx0, ry0, cx1, ry1], fill=fill_c)
                        if ri == 0:
                            draw.line([cx0, ry0, cx1, ry0], fill=(192, 32, 52), width=2)
                            draw.line([cx0, ry1, cx1, ry1], fill=(17, 24, 39), width=2)
                        elif ri == n_r - 1:
                            draw.line([cx0, ry1, cx1, ry1], fill=(17, 24, 39), width=2)
                        else:
                            draw.line([cx0, ry1, cx1, ry1], fill=(229, 231, 235), width=1)

                        p = cell.text_frame.paragraphs[0]
                        run = p.runs[0] if p.runs else None
                        pt_sz = run.font.size.pt if (run and run.font.size) else 10.5
                        fname = (run.font.name or "Lato") if run else "Lato"
                        fnt = get_font(pt_sz, bool(run and run.font.bold), False, fname)
                        cell_avail = max(16, (cx1 - cx0) - 18)
                        wrapped = wrap_text(cell.text, fnt, cell_avail, draw_d)
                        line_h = int(round((pt_sz * DPI / 72.0) * 1.15))
                        tot_h = len(wrapped) * line_h
                        if tot_h > rh_px + 4:
                            warnings.append(f"Slide {s_idx} table ({ri},{ci}): {tot_h}px > row {rh_px}px -> '{cell.text[:35]}'")
                        ty = ry0 + max(2, (rh_px - tot_h) // 2)
                        txt_col = (17, 24, 39) if ri == 0 else (55, 65, 81)
                        align = p.alignment or PP_ALIGN.LEFT
                        for wl in wrapped:
                            bb = draw_d.textbbox((0, 0), wl, font=fnt)
                            tw = bb[2] - bb[0]
                            if align == PP_ALIGN.RIGHT:
                                tx = cx1 - 9 - tw
                            else:
                                tx = cx0 + 9
                            draw.text((tx, ty), wl, fill=txt_col, font=fnt)
                            ty += line_h

            elif sh.shape_type == 13:  # Picture
                pic_im = Image.open(io.BytesIO(sh.image.blob)).convert("RGBA")
                pic_im = pic_im.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.Resampling.LANCZOS)
                img.paste(pic_im, (x0, y0), pic_im)

        # Overlap check among non-background content boxes
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                id1, ax0, ay0, ax1, ay1 = boxes[i]
                id2, bx0, by0, bx1, by1 = boxes[j]
                if max(ax0, bx0) + 4 < min(ax1, bx1) and max(ay0, by0) + 4 < min(ay1, by1):
                    warnings.append(f"Slide {s_idx}: overlap between shapes {id1} and {id2}")

        img.save(SCRATCH_DIR / f"hust2026_slide_{s_idx:02d}.png")

    print(f"Audited {pptx_path} ({len(prs.slides)} slides), warnings={len(warnings)}")
    for w in warnings:
        print("WARN:", w)


if __name__ == "__main__":
    main()
