"""
Hematology Deck Studio v5.0 — Multi-Theme Native PPTX Core Engine.

Upgrades over v4.0:
- 4 built-in medical themes (`luminous-white`, `ash-keynote-dark`, `nejm-editorial-ivory`, `pharma-brand-custom`)
- Big-Number KPI Callout helper (`add_kpi_callout`) to enforce NotebookLM-grade breathing room
- Native DrawingML editable flowchart primitives (`add_flow_node`, `add_flow_connector`)
- Native editable python-pptx Bar Chart helper (`add_native_bar_chart`) for live Excel-backed editing
- Full **bold** and *italic* (gene symbol) inline parsing + zero-shadow DrawingML enforcement
"""
import os
import re
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.chart.data import CategoryChartData
from pptx.oxml.xmlchemy import OxmlElement

FONT_CN = "Heiti SC"

THEMES = {
    "luminous-white": {
        "bg": RGBColor(255, 255, 255),
        "primary": RGBColor(13, 45, 82),
        "primary_soft": RGBColor(235, 242, 249),
        "accent": RGBColor(0, 168, 190),
        "accent_dark": RGBColor(0, 122, 146),
        "accent_soft": RGBColor(230, 248, 251),
        "warm": RGBColor(244, 126, 62),
        "warm_dark": RGBColor(214, 86, 30),
        "warm_soft": RGBColor(255, 242, 234),
        "alert": RGBColor(205, 48, 48),
        "alert_soft": RGBColor(254, 238, 238),
        "text": RGBColor(28, 40, 56),
        "muted": RGBColor(96, 114, 134),
        "hairline": RGBColor(224, 234, 243),
        "card_bg": RGBColor(248, 251, 254),
        "card_surface": RGBColor(255, 255, 255),
        "on_primary": RGBColor(255, 255, 255),
    },
    "ash-keynote-dark": {
        "bg": RGBColor(10, 22, 40),
        "primary": RGBColor(228, 242, 255),
        "primary_soft": RGBColor(22, 42, 72),
        "accent": RGBColor(0, 212, 228),
        "accent_dark": RGBColor(72, 230, 242),
        "accent_soft": RGBColor(16, 52, 74),
        "warm": RGBColor(255, 164, 72),
        "warm_dark": RGBColor(255, 196, 118),
        "warm_soft": RGBColor(58, 38, 24),
        "alert": RGBColor(255, 102, 102),
        "alert_soft": RGBColor(68, 24, 30),
        "text": RGBColor(226, 235, 246),
        "muted": RGBColor(148, 172, 198),
        "hairline": RGBColor(38, 64, 98),
        "card_bg": RGBColor(16, 33, 58),
        "card_surface": RGBColor(20, 40, 68),
        "on_primary": RGBColor(10, 22, 40),
    },
    "nejm-editorial-ivory": {
        "bg": RGBColor(252, 250, 245),
        "primary": RGBColor(24, 42, 68),
        "primary_soft": RGBColor(238, 235, 226),
        "accent": RGBColor(148, 32, 48),
        "accent_dark": RGBColor(116, 22, 36),
        "accent_soft": RGBColor(248, 236, 238),
        "warm": RGBColor(186, 122, 34),
        "warm_dark": RGBColor(146, 92, 20),
        "warm_soft": RGBColor(252, 244, 228),
        "alert": RGBColor(180, 35, 35),
        "alert_soft": RGBColor(252, 236, 236),
        "text": RGBColor(36, 36, 38),
        "muted": RGBColor(108, 104, 98),
        "hairline": RGBColor(224, 218, 206),
        "card_bg": RGBColor(246, 242, 234),
        "card_surface": RGBColor(255, 254, 250),
        "on_primary": RGBColor(255, 255, 255),
    },
    "pharma-brand-custom": {
        "bg": RGBColor(255, 255, 255),
        "primary": RGBColor(18, 52, 98),
        "primary_soft": RGBColor(236, 242, 252),
        "accent": RGBColor(0, 146, 134),
        "accent_dark": RGBColor(0, 108, 98),
        "accent_soft": RGBColor(228, 246, 244),
        "warm": RGBColor(232, 118, 42),
        "warm_dark": RGBColor(196, 86, 20),
        "warm_soft": RGBColor(254, 242, 232),
        "alert": RGBColor(200, 44, 44),
        "alert_soft": RGBColor(254, 238, 238),
        "text": RGBColor(30, 38, 50),
        "muted": RGBColor(98, 112, 128),
        "hairline": RGBColor(222, 232, 242),
        "card_bg": RGBColor(247, 250, 253),
        "card_surface": RGBColor(255, 255, 255),
        "on_primary": RGBColor(255, 255, 255),
    },
}


def get_theme(name="luminous-white", overrides=None):
    t = dict(THEMES.get(name, THEMES["luminous-white"]))
    if overrides:
        t.update(overrides)
    return t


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


def apply_cjk_font(run, font_name=FONT_CN, size=12.0, bold=False, color=None, italic=False):
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{tag[2:]}")
        if el is None:
            el = OxmlElement(tag)
            rPr.append(el)
        el.set("typeface", font_name)


def add_tb(slide, l, t, w, h, text, size=12.0, bold=False, color=None,
           align=PP_ALIGN.LEFT, ls=1.22, sa=3, theme=None):
    """Supports **bold**, *italic* (gene symbols), and ^superscript^ inline markup."""
    th = theme or THEMES["luminous-white"]
    col = color or th["text"]
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = ls
        p.space_after = Pt(sa)
        parts = re.split(r"(\*\*.*?\*\*|\*[^*]+?\*|\^[^^]+?\^)", line)
        for part in parts:
            if not part:
                continue
            if part.startswith("**") and part.endswith("**"):
                inner = part[2:-2]
                for sub in re.split(r"(\*[^*]+?\*|\^[^^]+?\^)", inner):
                    if not sub:
                        continue
                    r = p.add_run()
                    if sub.startswith("*") and sub.endswith("*") and len(sub) > 2:
                        r.text = sub[1:-1]
                        apply_cjk_font(r, FONT_CN, size, True, col, True)
                    elif sub.startswith("^") and sub.endswith("^") and len(sub) > 2:
                        r.text = sub[1:-1]
                        apply_cjk_font(r, FONT_CN, max(7.0, size * 0.72), True, col, False)
                        r._r.get_or_add_rPr().set("baseline", "30000")
                    else:
                        r.text = sub
                        apply_cjk_font(r, FONT_CN, size, True, col, False)
            else:
                r = p.add_run()
                if part.startswith("*") and part.endswith("*") and len(part) > 2:
                    r.text = part[1:-1]
                    apply_cjk_font(r, FONT_CN, size, bold, col, True)
                elif part.startswith("^") and part.endswith("^") and len(part) > 2:
                    r.text = part[1:-1]
                    apply_cjk_font(r, FONT_CN, max(7.0, size * 0.72), bold, col, False)
                    r._r.get_or_add_rPr().set("baseline", "30000")
                else:
                    r.text = part
                    apply_cjk_font(r, FONT_CN, size, bold, col, False)
    return tb


def add_clean_card(slide, l, t, w, h, fill=None, border=None, radius=0.08,
                   accent_left=None, accent_top=None, theme=None):
    th = theme or THEMES["luminous-white"]
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill or th["card_surface"]
    if border is not None:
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


def add_kpi_callout(slide, l, t, w, h, big_val, label, sub="", accent=None, theme=None):
    """v5.0 Big-Number Callout Card for NotebookLM-grade breathing room & instant 3s scan."""
    th = theme or THEMES["luminous-white"]
    ac = accent or th["accent_dark"]
    add_clean_card(slide, l, t, w, h, fill=th["card_surface"], border=th["hairline"], radius=0.10, accent_top=ac, theme=th)
    val_sz = 24.0 if len(str(big_val)) > 8 else 27.0
    lbl_sz = 9.4 if len(str(label)) > 11 else 10.4
    add_tb(slide, l + 0.14, t + 0.14, w - 0.28, 0.54, big_val, size=val_sz, bold=True, color=ac, align=PP_ALIGN.CENTER, ls=1.05, theme=th)
    add_tb(slide, l + 0.12, t + 0.74, w - 0.24, 0.34, label, size=lbl_sz, bold=True, color=th["primary"], align=PP_ALIGN.CENTER, ls=1.10, theme=th)
    if sub:
        add_tb(slide, l + 0.12, t + 1.14, w - 0.24, h - 1.22, sub, size=8.6, color=th["muted"], align=PP_ALIGN.CENTER, ls=1.18, theme=th)


def add_flow_node(slide, l, t, w, h, title, sub="", fill=None, border=None, title_color=None, pill=False, theme=None):
    """v5.0 Native DrawingML editable clinical pathway / schema node."""
    th = theme or THEMES["luminous-white"]
    r = 0.48 if pill else 0.12
    sh = add_clean_card(slide, l, t, w, h, fill=fill or th["card_surface"], border=border or th["primary"], radius=r, theme=th)
    tc = title_color or th["primary"]
    if sub:
        add_tb(slide, l + 0.10, t + 0.08, w - 0.20, h * 0.48, title, size=10.6, bold=True, color=tc, align=PP_ALIGN.CENTER, theme=th)
        add_tb(slide, l + 0.10, t + h * 0.50, w - 0.20, h * 0.44, sub, size=9.0, color=th["text"], align=PP_ALIGN.CENTER, theme=th)
    else:
        add_tb(slide, l + 0.10, t + (h - 0.28) / 2.0, w - 0.20, 0.30, title, size=10.6, bold=True, color=tc, align=PP_ALIGN.CENTER, theme=th)
    return sh


def add_flow_connector(slide, x1, y1, x2, y2, color=None, width_pt=1.8, arrow_end=True, theme=None):
    """v5.0 Native DrawingML straight connector with crisp arrowhead."""
    th = theme or THEMES["luminous-white"]
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color or th["primary"]
    conn.line.width = Pt(width_pt)
    if arrow_end:
        ln = conn._element.spPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}ln")
        if ln is not None:
            tail = OxmlElement("a:tailEnd")
            tail.set("type", "triangle")
            tail.set("w", "med")
            tail.set("len", "med")
            ln.append(tail)
    kill_all_shadow(conn)
    return conn


def add_native_bar_chart(slide, l, t, w, h, categories, series_list, title="", theme=None):
    """
    v5.0 Native Excel-backed editable Clustered Column Chart in PowerPoint.
    series_list: list of (series_name, values_list, RGBColor_or_None)
    """
    th = theme or THEMES["luminous-white"]
    chart_data = CategoryChartData()
    chart_data.categories = categories
    for s_name, vals, _ in series_list:
        chart_data.add_series(s_name, vals)
    graphic = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(l), Inches(t), Inches(w), Inches(h), chart_data)
    chart = graphic.chart
    chart.has_legend = len(series_list) > 1
    if chart.has_legend:
        chart.legend.position = XL_LEGEND_POSITION.TOP
        chart.legend.include_in_layout = False
        chart.legend.font.name = FONT_CN
        chart.legend.font.size = Pt(9.5)
    if title:
        chart.has_title = True
        chart.chart_title.text_frame.text = title
        for p in chart.chart_title.text_frame.paragraphs:
            for r in p.runs:
                apply_cjk_font(r, FONT_CN, 12.0, True, th["primary"])
    default_cols = [th["accent"], th["warm"], th["primary"]]
    for idx, (_, _, col) in enumerate(series_list):
        ser = chart.series[idx]
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = col or default_cols[idx % len(default_cols)]
        ser.has_data_labels = True
        dl = ser.data_labels
        dl.font.name = FONT_CN
        dl.font.size = Pt(9.0)
        dl.font.bold = True
        dl.font.color.rgb = th["text"]
    return graphic


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text
