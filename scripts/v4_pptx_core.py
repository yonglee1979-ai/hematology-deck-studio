"""
Hematology Deck Studio v4.0 — Reusable Native PPTX Core Engine.
Zero-shadow DrawingML shapes, crisp CJK Heiti SC binding, native **bold** and *italic*
(gene-symbol) inline parsing, clean tables, and standardized v4.0 headers/footers.
"""
import os
import re
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement

# Unified v4.0 Luminous Editorial Biotech Palette
C_WHITE = RGBColor(255, 255, 255)
C_NAVY = RGBColor(13, 45, 82)
C_NAVY_SOFT = RGBColor(235, 242, 249)
C_TEAL = RGBColor(0, 168, 190)
C_TEAL_DARK = RGBColor(0, 122, 146)
C_TEAL_SOFT = RGBColor(230, 248, 251)
C_ORANGE = RGBColor(244, 126, 62)
C_ORANGE_DARK = RGBColor(214, 86, 30)
C_ORANGE_SOFT = RGBColor(255, 242, 234)
C_RED = RGBColor(205, 48, 48)
C_RED_SOFT = RGBColor(254, 238, 238)
C_TEXT = RGBColor(28, 40, 56)
C_MUTED = RGBColor(96, 114, 134)
C_HAIRLINE = RGBColor(224, 234, 243)
C_BG_CARD = RGBColor(248, 251, 254)

FONT_CN = "Heiti SC"


def kill_all_shadow(shape):
    shape.shadow.inherit = False
    style = shape._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}style")
    if style is not None:
        eff = style.find("{http://schemas.openxmlformats.org/drawingml/2006/main}effectRef")
        if eff is not None:
            eff.set("idx", "0")
    spPr = shape._element.spPr
    effectLst = spPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}effectLst")
    if effectLst is None:
        effectLst = OxmlElement("a:effectLst")
        spPr.append(effectLst)


def apply_cjk_font(run, font_name=FONT_CN, size=12.0, bold=False, color=C_TEXT, italic=False):
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{tag[2:]}")
        if el is None:
            el = OxmlElement(tag)
            rPr.append(el)
        el.set("typeface", font_name)


def add_tb(slide, l, t, w, h, text, size=12.0, bold=False, color=C_TEXT,
           align=PP_ALIGN.LEFT, ls=1.22, sa=3):
    """Supports both **bold** and *italic* (e.g. gene symbols *NPM1*, *FLT3-ITD*)."""
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = ls
        p.space_after = Pt(sa)
        parts = re.split(r"(\*\*.*?\*\*|\*[^*]+?\*)", line)
        for part in parts:
            if not part:
                continue
            r = p.add_run()
            if part.startswith("**") and part.endswith("**"):
                r.text = part[2:-2]
                apply_cjk_font(r, FONT_CN, size, True, color, False)
            elif part.startswith("*") and part.endswith("*") and len(part) > 2:
                r.text = part[1:-1]
                apply_cjk_font(r, FONT_CN, size, bold, color, True)
            else:
                r.text = part
                apply_cjk_font(r, FONT_CN, size, bold, color, False)
    return tb


def add_clean_card(slide, l, t, w, h, fill=C_WHITE, border=C_HAIRLINE, radius=0.08,
                   accent_left=None, accent_top=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border:
        sh.line.color.rgb = border
        sh.line.width = Pt(0.85)
    else:
        sh.line.fill.background()
    kill_all_shadow(sh)
    if accent_left:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t + 0.08), Inches(0.065), Inches(h - 0.16))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_left
        bar.line.fill.background()
        kill_all_shadow(bar)
    if accent_top:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l + 0.10), Inches(t), Inches(w - 0.20), Inches(0.055))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_top
        bar.line.fill.background()
        kill_all_shadow(bar)
    return sh


def add_icon(slide, icons_dir, name, l, t, size=0.40):
    p = os.path.join(icons_dir, f"{name}.png")
    if os.path.exists(p):
        slide.shapes.add_picture(p, Inches(l), Inches(t), width=Inches(size), height=Inches(size))


def add_insight_bar(slide, icons_dir, text, icon_name="star_coral", y=6.42):
    add_clean_card(slide, 0.55, y, 12.23, 0.52, fill=C_BG_CARD, border=C_HAIRLINE, radius=0.22, accent_left=C_TEAL)
    add_icon(slide, icons_dir, icon_name, 0.72, y + 0.09, 0.34)
    add_tb(slide, 1.16, y + 0.12, 11.45, 0.30, text, size=10.3, color=C_NAVY, ls=1.15)


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def add_table(slide, l, t, w, h, headers, rows, col_widths, font_size=8.8):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(l), Inches(t), Inches(w), Inches(h))
    tbl = tbl_shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)
    for ci, htxt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.margin_left = cell.margin_right = Inches(0.07)
        cell.margin_top = cell.margin_bottom = Inches(0.05)
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = htxt
        apply_cjk_font(r, FONT_CN, font_size + 0.5, True, C_WHITE)
    for ri, rdata in enumerate(rows):
        bg = C_WHITE if ri % 2 == 0 else C_BG_CARD
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.margin_left = cell.margin_right = Inches(0.07)
            cell.margin_top = cell.margin_bottom = Inches(0.04)
            tf = cell.text_frame
            tf.word_wrap = True
            for li, ln in enumerate(str(val).split("\n")):
                p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                p.alignment = PP_ALIGN.LEFT
                p.line_spacing = 1.12
                r = p.add_run()
                r.text = ln
                apply_cjk_font(r, FONT_CN, font_size, bold=(ci == 0), color=C_NAVY if ci == 0 else C_TEXT)
    return tbl_shape
