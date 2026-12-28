#!/usr/bin/env python3
"""
Hematology Deck Studio — v7.0 Nature-Reviews Editorial & Graphical-Abstract Kit
================================================================================
Reusable primitives for the v7.0 Hybrid Graphical-Abstract Architecture:
  - Deep Editorial Navy (#0B1F3A) covers, chapter dividers, focal spotlights & takeaways
  - Soft Mist (#F4F6FA) canvas with 300-DPI ambient-shadow elevated cards
  - Sculptural ring gauges, balance scales, horizontal progress bars, quadrant grids,
    process flows, and native PowerPoint tables with true superscripts.
"""
from __future__ import annotations

import math
import os
import re
from typing import Sequence
from PIL import Image, ImageDraw, ImageFilter
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml

import v5_pptx_core as pc
import v5_visual_engine as ve

# ---------------------------------------------------------------------------
# v7.0 Editorial Palette (PPTX RGBColor + Pillow RGB tuples)
# ---------------------------------------------------------------------------
NAVY_DEEP   = RGBColor(11, 31, 58)      # #0B1F3A
NAVY_CARD   = RGBColor(18, 42, 76)      # #122A4C
NAVY_BORDER = RGBColor(40, 82, 134)     # #285286
MIST_BG     = RGBColor(244, 246, 250)   # #F4F6FA
WHITE       = RGBColor(255, 255, 255)
TEAL        = RGBColor(0, 151, 167)     # #0097A7
TEAL_DARK   = RGBColor(0, 116, 134)     # #007486
TEAL_BRIGHT = RGBColor(38, 208, 206)    # #26D0CE
CORAL       = RGBColor(232, 111, 51)    # #E86F33
AMBER_GLOW  = RGBColor(255, 168, 92)    # #FFA85C
INK         = RGBColor(18, 32, 52)      # #122034
MUTED       = RGBColor(96, 112, 134)    # #607086
SLATE_LIGHT = RGBColor(188, 206, 228)   # #BCCEE4
BORDER_SOFT = RGBColor(218, 226, 238)   # #DAE2EE

RGB_NAVY        = (11, 31, 58)
RGB_NAVY_CARD   = (16, 38, 70)
RGB_MIST        = (244, 246, 250)
RGB_WHITE       = (255, 255, 255)
RGB_TEAL        = (0, 151, 167)
RGB_TEAL_DARK   = (0, 116, 134)
RGB_CYAN        = (38, 208, 206)
RGB_CORAL       = (232, 111, 51)
RGB_AMBER       = (245, 158, 11)
RGB_AMBER_GLOW  = (255, 168, 92)
RGB_INK         = (18, 32, 52)
RGB_MUTED       = (96, 112, 134)
RGB_SLATE       = (108, 126, 148)
RGB_SLATE_LIGHT = (184, 204, 226)
RGB_RING_LIGHT  = (226, 235, 244)
RGB_RING_DARK   = (32, 66, 108)


# ---------------------------------------------------------------------------
# Pillow 300-DPI Graphical-Abstract Primitives
# ---------------------------------------------------------------------------
def draw_soft_card(
    img: Image.Image,
    box: tuple[int, int, int, int],
    radius: int = 24,
    fill: tuple[int, int, int, int] = (255, 255, 255, 255),
    shadow_alpha: int = 22,
    border: tuple[int, int, int] | None = None,
    border_width: int = 2,
) -> None:
    """Draw an Apple-Keynote-grade elevated card with soft ambient drop shadow."""
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [x0, y0 + 10, x1, y1 + 14], radius=radius, fill=(11, 31, 58, shadow_alpha)
    )
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    dr = ImageDraw.Draw(img)
    dr.rounded_rectangle(
        box, radius=radius, fill=fill, outline=border, width=border_width if border else 0
    )


def draw_ring_gauge(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    r: int,
    thickness: int,
    pct: float,
    fg_col: tuple[int, int, int],
    bg_col: tuple[int, int, int],
    val_str: str,
    label: str,
    sub: str = "",
    txt_col: tuple[int, int, int] = RGB_NAVY,
    muted_col: tuple[int, int, int] = RGB_MUTED,
    val_size: int = 46,
    lbl_size: int = 21,
) -> None:
    """Crisp circular progress ring gauge for sculptural data impact."""
    bbox = [cx - r, cy - r, cx + r, cy + r]
    draw.arc(bbox, start=0, end=360, fill=bg_col, width=thickness)
    sweep = int(360 * min(100.0, max(0.0, pct)) / 100.0)
    if sweep > 0:
        draw.arc(bbox, start=-90, end=-90 + sweep, fill=fg_col, width=thickness)
    ve.draw_rich_text(draw, (cx, cy - int(val_size * 0.58)), val_str, size=val_size, bold=True, fill=fg_col, anchor_center=True)
    ve.draw_rich_text(draw, (cx, cy + int(lbl_size * 1.05)), label, size=lbl_size, bold=True, fill=txt_col, anchor_center=True)
    if sub:
        ve.draw_rich_text(draw, (cx, cy + r + 22), sub, size=20, bold=False, fill=muted_col, anchor_center=True)


def make_chapter_divider_bg(
    out_path: str,
    accent_rgb: tuple[int, int, int] = RGB_CYAN,
    secondary_rgb: tuple[int, int, int] = RGB_CORAL,
) -> str:
    """Generate a 1920x1080 Deep Editorial Navy architectural backdrop with ambient glow."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (*RGB_NAVY, 255))

    # Subtle ambient radial glow on the right side
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r in range(520, 40, -24):
        alpha = int(16 * (1.0 - r / 540.0))
        gd.ellipse([1420 - r, 520 - r, 1420 + r, 520 + r], fill=(*accent_rgb, alpha))
    for r in range(340, 30, -24):
        alpha = int(12 * (1.0 - r / 360.0))
        gd.ellipse([1640 - r, 240 - r, 1640 + r, 240 + r], fill=(*secondary_rgb, alpha))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(42)))

    # Architectural subtle concentric rings & molecular lattice lines on the right
    dr = ImageDraw.Draw(img)
    for r in (190, 300, 410, 520):
        dr.ellipse([1420 - r, 520 - r, 1420 + r, 520 + r], outline=(38, 76, 124, 90), width=2)
    # Minimal dot nodes on outer rings
    nodes = []
    for deg, rad in [(20, 300), (75, 410), (145, 300), (210, 410), (290, 300), (330, 190)]:
        ang = math.radians(deg)
        nx, ny = int(1420 + rad * math.cos(ang)), int(520 + rad * math.sin(ang))
        nodes.append((nx, ny))
    for i in range(len(nodes)):
        x1, y1 = nodes[i]
        x2, y2 = nodes[(i + 1) % len(nodes)]
        dr.line([(x1, y1), (x2, y2)], fill=(*accent_rgb, 65), width=2)
    for idx, (nx, ny) in enumerate(nodes):
        c = accent_rgb if idx % 2 == 0 else secondary_rgb
        dr.ellipse([nx - 9, ny - 9, nx + 9, ny + 9], fill=(*c, 220))
        dr.ellipse([nx - 17, ny - 17, nx + 17, ny + 17], outline=(*c, 90), width=2)

    # Subtle bottom-left grid dots
    for gx in range(90, 560, 48):
        for gy in range(860, 1020, 48):
            dr.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=(42, 82, 132, 90))

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path, "PNG")
    return out_path


def composite_dark_cover_art(art_path: str, out_path: str) -> str:
    """Blend left edge of native dark-navy 3D cover art smoothly into solid #0B1F3A."""
    art = Image.open(art_path).convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    grad = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(1120):
        alpha = int(255 * max(0.0, min(1.0, 1.0 - (x - 420) / 700.0))) if x > 420 else 255
        gd.line([(x, 0), (x, 1080)], fill=(11, 31, 58, alpha))
    blended = Image.alpha_composite(art, grad).convert("RGB")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    blended.save(out_path, "PNG")
    return out_path


def draw_horizontal_bar_panel(
    out_path: str,
    title: str,
    subtitle: str,
    items: Sequence[tuple[str, float, str, tuple[int, int, int]]],
    max_val: float = 100.0,
    size: tuple[int, int] = (1460, 1040),
    footnote: str = "",
) -> str:
    """300-DPI clean sculptural horizontal bar panel on an elevated soft-shadow card."""
    w, h = size
    img = Image.new("RGBA", (w, h), (*RGB_MIST, 255))
    draw_soft_card(img, (24, 24, w - 24, h - 24), radius=30, fill=(255, 255, 255, 255), shadow_alpha=20)
    dr = ImageDraw.Draw(img)

    ve.draw_rich_text(dr, (68, 60), title, size=34, bold=True, fill=RGB_NAVY)
    ve.draw_rich_text(dr, (68, 112), subtitle, size=22, bold=False, fill=RGB_MUTED)
    dr.line([(68, 160), (w - 68, 160)], fill=(230, 236, 244), width=2)

    n = len(items)
    avail_h = h - 270
    row_h = min(145, avail_h // max(1, n))
    bar_x0 = 68
    bar_x1 = w - 210
    bar_w_max = bar_x1 - bar_x0

    for idx, (lbl, val, val_txt, col) in enumerate(items):
        ry = 190 + idx * row_h
        ve.draw_rich_text(dr, (bar_x0, ry), lbl, size=24, bold=True, fill=RGB_INK)
        track_y0, track_y1 = ry + 42, ry + 78
        dr.rounded_rectangle([bar_x0, track_y0, bar_x1, track_y1], radius=18, fill=(236, 241, 247))
        bw = max(28, int(bar_w_max * min(1.0, max(0.0, val / max_val))))
        dr.rounded_rectangle([bar_x0, track_y0, bar_x0 + bw, track_y1], radius=18, fill=col)
        ve.draw_rich_text(dr, (bar_x1 + 22, track_y0 + 2), val_txt, size=28, bold=True, fill=col)

    if footnote:
        ve.draw_rich_text(dr, (68, h - 78), footnote, size=20, bold=False, fill=RGB_MUTED)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path, "PNG", dpi=(300, 300))
    return out_path


# ---------------------------------------------------------------------------
# Native Editable PPTX Chrome Helpers
# ---------------------------------------------------------------------------
def init_v7_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_mist_slide(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = MIST_BG
    return slide


def add_navy_slide(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY_DEEP
    return slide


def add_editorial_header(slide, tag: str, title: str, page_str: str, accent=TEAL):
    mark = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(0.32), Inches(0.08), Inches(0.68))
    mark.fill.solid()
    mark.fill.fore_color.rgb = accent
    mark.line.fill.background()
    pc.kill_all_shadow(mark)

    pc.add_tb(slide, 0.76, 0.28, 6.2, 0.24, tag, size=9.8, bold=True, color=accent)
    # Auto-scale title gently if > 29 chars
    tsize = 21.5 if len(title) <= 28 else (19.5 if len(title) <= 34 else 18.0)
    pc.add_tb(slide, 0.76, 0.54, 11.2, 0.46, title, size=tsize, bold=True, color=NAVY_DEEP, ls=1.05)

    pc.add_clean_card(slide, 12.12, 0.36, 0.68, 0.30, fill=WHITE, border=BORDER_SOFT, radius=0.45)
    pc.add_tb(slide, 12.12, 0.40, 0.68, 0.22, page_str, size=9.0, bold=True, color=NAVY_DEEP, align=PP_ALIGN.CENTER)


def add_takeaway_strip(slide, label: str, text: str, footer_src: str, badge_color=TEAL):
    pc.add_clean_card(slide, 0.55, 6.32, 12.23, 0.68, fill=NAVY_DEEP, border=None, radius=0.14)
    pc.add_clean_card(slide, 0.72, 6.46, 1.56, 0.40, fill=badge_color, border=None, radius=0.42)
    pc.add_tb(slide, 0.72, 6.53, 1.56, 0.26, label, size=9.6, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    pc.add_tb(slide, 2.44, 6.47, 10.14, 0.40, text, size=11.6, bold=True, color=WHITE, ls=1.15)
    pc.add_tb(slide, 0.55, 7.11, 12.23, 0.24, footer_src, size=8.2, color=MUTED)


def add_dark_chapter_slide(
    prs: Presentation,
    chapter_num: str,
    en_tag: str,
    title: str,
    subtitle: str,
    preview_pills: Sequence[tuple[str, str]],
    page_str: str,
    footer_src: str,
    bg_path: str,
    notes_text: str,
    accent=TEAL_BRIGHT,
):
    """Deep Editorial Navy (#0B1F3A) chapter divider to break visual fatigue every 4–6 slides."""
    slide = add_navy_slide(prs)
    if bg_path and os.path.exists(bg_path):
        slide.shapes.add_picture(bg_path, Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.0), Inches(0.0), Inches(0.12), Inches(7.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()
    pc.kill_all_shadow(bar)

    # Top chapter pill + page indicator
    pc.add_clean_card(slide, 0.80, 0.78, 4.20, 0.36, fill=NAVY_CARD, border=NAVY_BORDER, radius=0.45)
    pc.add_tb(slide, 0.80, 0.84, 4.20, 0.24, en_tag, size=9.4, bold=True, color=accent, align=PP_ALIGN.CENTER)

    pc.add_clean_card(slide, 12.05, 0.76, 0.72, 0.32, fill=NAVY_CARD, border=NAVY_BORDER, radius=0.45)
    pc.add_tb(slide, 12.05, 0.81, 0.72, 0.22, page_str, size=9.0, bold=True, color=SLATE_LIGHT, align=PP_ALIGN.CENTER)

    # Giant ghosted section numeral
    pc.add_tb(slide, 0.76, 1.38, 3.0, 1.15, chapter_num, size=64.0, bold=True, color=accent, ls=1.0)
    pc.add_tb(slide, 0.80, 2.58, 9.8, 1.35, title, size=33.0, bold=True, color=WHITE, ls=1.20)
    pc.add_tb(slide, 0.80, 4.02, 8.8, 0.54, subtitle, size=13.5, color=SLATE_LIGHT, ls=1.30)

    # 3 floating preview cards along bottom
    n = len(preview_pills)
    card_w = 3.62 if n == 3 else 5.55
    gap = 0.28
    for i, (k_lbl, k_desc) in enumerate(preview_pills):
        cx = 0.80 + i * (card_w + gap)
        pc.add_clean_card(slide, cx, 5.02, card_w, 1.36, fill=NAVY_CARD, border=NAVY_BORDER, radius=0.14)
        pc.add_tb(slide, cx + 0.22, 5.20, card_w - 0.44, 0.34, k_lbl, size=12.0, bold=True, color=accent)
        pc.add_tb(slide, cx + 0.22, 5.58, card_w - 0.44, 0.64, k_desc, size=10.6, color=WHITE, ls=1.25)

    pc.add_tb(slide, 0.80, 6.90, 11.8, 0.26, footer_src, size=8.6, color=SLATE_LIGHT)
    pc.add_notes(slide, notes_text)
    return slide


def _set_cell_border(cell, color_hex: str = "DAE2EE", sz: str = "6350"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(qn(f"a:{edge}"))
        if old is not None:
            tcPr.remove(old)
        ln = parse_xml(
            f'<a:{edge} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{sz}" cap="flat" cmpd="sng" algn="ctr">'
            f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill></a:{edge}>'
        )
        tcPr.append(ln)


def _write_rich_cell(cell, text: str, font_size: float, bold: bool, color: RGBColor, align=PP_ALIGN.LEFT):
    """Write cell text supporting native ^superscript^ and *italic* runs."""
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.10)
    cell.margin_right = Inches(0.10)
    cell.margin_top = Inches(0.05)
    cell.margin_bottom = Inches(0.05)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_before = Pt(0)
    p.space_after = Pt(0)

    tokens = re.split(r"(\^[^^]+\^|\*[^*]+\*)", text)
    for tok in tokens:
        if not tok:
            continue
        run = p.add_run()
        run.font.name = "Heiti SC"
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = color
        if tok.startswith("^") and tok.endswith("^"):
            run.text = tok[1:-1]
            run.font._element.set("baseline", "30000")
            run.font.size = Pt(max(7.5, font_size * 0.78))
        elif tok.startswith("*") and tok.endswith("*"):
            run.text = tok[1:-1]
            run.font.italic = True
        else:
            run.text = tok


def add_styled_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[float],
    header_size: float = 10.5,
    body_size: float = 9.8,
    highlight_row: int | None = None,
):
    """Native editable v7.0 medical table with Deep Navy header, mist zebra stripes, and ^sup^ support."""
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    # Header row
    for ci, htxt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY_DEEP
        _set_cell_border(cell, "1B3A62", "6350")
        _write_rich_cell(cell, htxt, header_size, True, WHITE, align=PP_ALIGN.LEFT)

    # Body rows
    for ri, row in enumerate(rows):
        is_hl = highlight_row is not None and ri == highlight_row
        bg = RGBColor(232, 246, 248) if is_hl else (WHITE if ri % 2 == 0 else RGBColor(246, 249, 253))
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            _set_cell_border(cell, "DCE4F0", "6350")
            is_first = ci == 0
            col = TEAL_DARK if (is_hl and is_first) else (NAVY_DEEP if is_first else INK)
            _write_rich_cell(cell, val, body_size, is_first or is_hl, col, align=PP_ALIGN.LEFT)
    return shape
