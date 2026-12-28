#!/usr/bin/env python3
"""
Hematology Deck Studio v6.0 — Declarative Evidence-as-Code Deck Compiler
========================================================================
Compiles a structured `deck_spec.json` + single-source-of-truth `evidence.json`
into a fully native, editable 16:9 PPTX across all 4 medical themes and all
7 scientific layout primitives:
  - hero-3d-kpi
  - big-number-kpi
  - 3d-split-stack
  - chart-plus-3d
  - pdf-fig-callout
  - full-table-badge
  - native-flow-schema

Key Anti-Hallucination & Engineering Guarantees:
  1. `{{E01.value}}` interpolation binds slide text directly to `evidence.json`.
  2. Automatic `【数据溯源】` Speaker Notes assembly from bound evidence IDs.
  3. Built-in support for inline chart generation via `v6_med_charts.py` when
     a slide specifies `"chart_spec"`.
  4. Zero default shadows (`effectRef idx="0"`), consistent section header pills,
     running footers, and strict bounds safety.

Usage:
  python3 scripts/v6_deck_compiler.py <deck_spec.json> --out <deck.pptx> [--evidence <evidence.json>]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v5_pptx_core as pc
import v6_med_charts as mc

INTERP_RE = re.compile(r"\{\{([A-Za-z0-9_\-]+)(?:\.([A-Za-z0-9_\-]+))?\}\}")


def load_evidence_map(path: str | None) -> dict[str, dict]:
    if not path or not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("evidence", data) if isinstance(data, dict) else data
    out = {}
    if isinstance(items, list):
        for item in items:
            if isinstance(item, dict) and "id" in item:
                out[item["id"]] = item
    elif isinstance(items, dict):
        out = items
    return out


def resolve_text(val: str, ev_map: dict[str, dict]) -> str:
    if not isinstance(val, str):
        return val

    def _repl(m: re.Match) -> str:
        eid = m.group(1)
        field = m.group(2) or "value"
        if eid in ev_map and field in ev_map[eid]:
            return str(ev_map[eid][field])
        return m.group(0)

    return INTERP_RE.sub(_repl, val)


def resolve_obj(obj, ev_map: dict[str, dict]):
    if isinstance(obj, str):
        return resolve_text(obj, ev_map)
    if isinstance(obj, list):
        return [resolve_obj(x, ev_map) for x in obj]
    if isinstance(obj, dict):
        return {k: resolve_obj(v, ev_map) for k, v in obj.items()}
    return obj


def _add_chrome(slide, slide_num: int, total_slides: int, section: str, title: str, subtitle: str, footer_src: str, th: dict):
    """Consistent v6.0 scientific header + section pill + bottom hairline & page badge."""
    # Top accent hairline
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.0), Inches(0.0), Inches(13.333), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = th["accent"]
    bar.line.fill.background()
    pc.kill_all_shadow(bar)

    # Section pill
    if section:
        pill = pc.add_clean_card(slide, 0.55, 0.24, 2.35, 0.32, fill=th["accent_soft"], border=None, radius=0.45, theme=th)
        pc.add_tb(slide, 0.62, 0.28, 2.20, 0.24, section, size=9.5, bold=True, color=th["accent_dark"], align=PP_ALIGN.CENTER, theme=th)

    # Action title (auto-scale font size for longer titles to prevent 2-line collision with subtitle)
    title_x = 3.05 if section else 0.55
    title_w = 9.75 if section else 12.20
    t_size = 16.5 if len(title) > 30 else (18.0 if len(title) > 24 else 20.0)
    pc.add_tb(slide, title_x, 0.22, title_w, 0.48, title, size=t_size, bold=True, color=th["primary"], ls=1.08, theme=th)
    if subtitle:
        pc.add_tb(slide, 0.55, 0.76, 12.20, 0.30, subtitle, size=11.0, color=th["muted"], theme=th)

    # Header divider
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.10), Inches(12.23), Inches(0.015))
    div.fill.solid()
    div.fill.fore_color.rgb = th["hairline"]
    div.line.fill.background()
    pc.kill_all_shadow(div)

    # Footer
    pc.add_tb(slide, 0.55, 7.12, 11.2, 0.26, footer_src, size=8.5, color=th["muted"], theme=th)
    pc.add_tb(slide, 12.10, 7.10, 0.70, 0.28, f"{slide_num:02d}/{total_slides:02d}", size=9.0, bold=True, color=th["accent_dark"], align=PP_ALIGN.RIGHT, theme=th)


def _place_image_contain(slide, img_path: str, l: float, t: float, w: float, h: float):
    if not img_path or not os.path.exists(img_path):
        return None
    from PIL import Image
    with Image.open(img_path) as im:
        iw, ih = im.size
    box_ratio = w / max(1e-6, h)
    img_ratio = iw / max(1e-6, ih)
    if img_ratio > box_ratio:
        fw = w
        fh = w / img_ratio
        fl = l
        ft = t + (h - fh) / 2.0
    else:
        fh = h
        fw = h * img_ratio
        fl = l + (w - fw) / 2.0
        ft = t
    return slide.shapes.add_picture(img_path, Inches(fl), Inches(ft), width=Inches(fw), height=Inches(fh))


def _maybe_render_chart(s_spec: dict, theme_name: str, chart_dir: str, idx: int) -> str | None:
    cs = s_spec.get("chart_spec")
    if not cs:
        return s_spec.get("chart_image")
    os.makedirs(chart_dir, exist_ok=True)
    out_png = os.path.join(chart_dir, f"slide_{idx:02d}_{cs.get('type', 'chart')}.png")
    ctype = cs.get("type")
    if ctype == "forest":
        return mc.draw_forest_plot(
            rows=cs["rows"],
            out_path=out_png,
            title=cs.get("title", ""),
            subtitle=cs.get("subtitle", ""),
            favors_left=cs.get("favors_left", "← 试验组获益"),
            favors_right=cs.get("favors_right", "对照组获益 →"),
            x_min=cs.get("x_min", 0.2),
            x_max=cs.get("x_max", 2.0),
            theme_name=theme_name,
        )
    if ctype == "km":
        return mc.draw_km_curve(
            arms=cs["arms"],
            out_path=out_png,
            title=cs.get("title", ""),
            x_label=cs.get("x_label", "随访时间（月）"),
            y_label=cs.get("y_label", "生存率 (%)"),
            max_time=cs.get("max_time", 36.0),
            x_ticks=cs.get("x_ticks"),
            stat_box=cs.get("stat_box"),
            theme_name=theme_name,
        )
    if ctype == "response_stacked":
        return mc.draw_response_stacked(
            cohorts=cs["cohorts"],
            out_path=out_png,
            title=cs.get("title", ""),
            subtitle=cs.get("subtitle", ""),
            theme_name=theme_name,
        )
    if ctype == "grouped_3d_bars":
        return mc.draw_grouped_3d_bars(
            categories=cs["categories"],
            series=cs["series"],
            out_path=out_png,
            title=cs.get("title", ""),
            y_max=cs.get("y_max", 100.0),
            unit=cs.get("unit", "%"),
            theme_name=theme_name,
        )
    return None


def _build_notes(s_spec: dict, ev_map: dict[str, dict]) -> str:
    parts = []
    if s_spec.get("speaker_notes"):
        parts.append(s_spec["speaker_notes"])
    ev_ids = s_spec.get("evidence_ids", [])
    anchors = []
    for eid in ev_ids:
        if eid in ev_map:
            e = ev_map[eid]
            anchors.append(
                f"[{eid}] {e.get('metric','')}: {e.get('value','')} "
                f"({e.get('population','')}; {e.get('source_anchor','')})"
            )
    if anchors:
        parts.append("【数据溯源】\n" + "\n".join(anchors))
    elif s_spec.get("source_note"):
        parts.append(f"【数据溯源】{s_spec['source_note']}")
    return "\n\n".join(parts)


def compile_deck(spec_path: str, out_path: str, evidence_path: str | None = None) -> str:
    with open(spec_path, "r", encoding="utf-8") as f:
        raw_spec = json.load(f)

    if evidence_path:
        ev_path = evidence_path
    else:
        ev_path = raw_spec.get("evidence_file")
        if ev_path and not os.path.isabs(ev_path):
            ev_path = os.path.join(os.path.dirname(os.path.abspath(spec_path)), ev_path)
    ev_map = load_evidence_map(ev_path)
    spec = resolve_obj(raw_spec, ev_map)

    theme_name = spec.get("theme", "luminous-white")
    th = pc.get_theme(theme_name)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slides_cfg = spec.get("slides", [])
    total = len(slides_cfg)
    chart_dir = os.path.join(os.path.dirname(os.path.abspath(out_path)), "_v6_compiled_charts")

    for idx, s in enumerate(slides_cfg, 1):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = th["bg"]

        layout = s.get("layout", "3d-split-stack")
        title = s.get("title", "")
        subtitle = s.get("subtitle", "")
        section = s.get("section", "")
        footer_src = s.get("footer", spec.get("default_footer", ""))

        if layout == "hero-3d-kpi":
            # Left editorial title block + 3 KPI pills + right 3D hero visual
            bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.0), Inches(0.0), Inches(0.14), Inches(7.5))
            bar.fill.solid()
            bar.fill.fore_color.rgb = th["accent"]
            bar.line.fill.background()
            pc.kill_all_shadow(bar)

            if section:
                pc.add_clean_card(slide, 0.72, 0.72, 3.2, 0.36, fill=th["accent_soft"], radius=0.45, theme=th)
                pc.add_tb(slide, 0.80, 0.77, 3.04, 0.26, section, size=10.5, bold=True, color=th["accent_dark"], align=PP_ALIGN.CENTER, theme=th)

            pc.add_tb(slide, 0.72, 1.32, 7.1, 1.65, f"**{title}**", size=30.0, bold=True, color=th["primary"], ls=1.18, theme=th)
            if subtitle:
                pc.add_tb(slide, 0.72, 3.10, 6.9, 0.90, subtitle, size=14.0, color=th["muted"], ls=1.28, theme=th)

            kpis = s.get("kpis", [])[:3]
            for ki, k in enumerate(kpis):
                pc.add_kpi_callout(
                    slide, 0.72 + ki * 2.38, 4.35, 2.22, 1.85,
                    k["value"], k["label"], k.get("sub", ""),
                    accent=th["accent_dark"] if ki % 2 == 0 else th["warm_dark"], theme=th,
                )

            if s.get("hero_image"):
                _place_image_contain(slide, s["hero_image"], 8.05, 0.85, 4.85, 5.85)
            else:
                # Fallback clean geometric medical emblem if no 3D PNG supplied
                pc.add_clean_card(slide, 8.20, 1.15, 4.55, 5.05, fill=th["card_bg"], border=th["hairline"], radius=0.14, accent_top=th["accent"], theme=th)
                pc.add_tb(slide, 8.45, 3.20, 4.05, 0.90, "**3D 视觉资产位**\n（可绑定 work/assets/library_3d/）", size=14.0, color=th["muted"], align=PP_ALIGN.CENTER, theme=th)

            pc.add_tb(slide, 0.72, 6.82, 11.8, 0.34, footer_src, size=9.5, color=th["muted"], theme=th)

        elif layout == "big-number-kpi":
            _add_chrome(slide, idx, total, section, title, subtitle, footer_src, th)
            kpis = s.get("kpis", [])[:4]
            n_k = max(1, len(kpis))
            gap = 0.28
            kw = (12.23 - gap * (n_k - 1)) / n_k
            for ki, k in enumerate(kpis):
                pc.add_kpi_callout(
                    slide, 0.55 + ki * (kw + gap), 1.38, kw, 2.25,
                    k["value"], k["label"], k.get("sub", ""),
                    accent=th["accent_dark"] if ki % 2 == 0 else th["warm_dark"], theme=th,
                )
            takeaways = s.get("cards", [])[:2]
            if takeaways:
                cw = (12.23 - 0.30 * (len(takeaways) - 1)) / len(takeaways)
                for ci, c in enumerate(takeaways):
                    lx = 0.55 + ci * (cw + 0.30)
                    pc.add_clean_card(slide, lx, 3.95, cw, 2.85, fill=th["card_surface"], border=th["hairline"], accent_left=th["accent"] if ci == 0 else th["warm"], theme=th)
                    pc.add_tb(slide, lx + 0.24, 4.12, cw - 0.40, 0.38, f"**{c['title']}**", size=13.5, bold=True, color=th["primary"], theme=th)
                    pc.add_tb(slide, lx + 0.24, 4.56, cw - 0.40, 2.10, c["body"], size=11.5, color=th["text"], ls=1.32, theme=th)

        elif layout == "chart-plus-3d":
            _add_chrome(slide, idx, total, section, title, subtitle, footer_src, th)
            chart_png = _maybe_render_chart(s, theme_name, chart_dir, idx)
            pc.add_clean_card(slide, 0.55, 1.32, 7.95, 5.55, fill=th["card_surface"], border=th["hairline"], radius=0.06, theme=th)
            if chart_png:
                _place_image_contain(slide, chart_png, 0.68, 1.44, 7.70, 5.30)
            elif s.get("native_chart"):
                nc = s["native_chart"]
                series_list = [(sr["name"], sr["values"], None) for sr in nc["series"]]
                pc.add_native_bar_chart(slide, 0.72, 1.48, 7.60, 5.20, nc["categories"], series_list, title=nc.get("title", ""), theme=th)

            # Right column: top 3D visual or KPI + bottom clinical insight cards
            y_cur = 1.32
            if s.get("side_image"):
                _place_image_contain(slide, s["side_image"], 8.75, 1.32, 4.00, 2.25)
                y_cur = 3.72
            elif s.get("kpi"):
                k = s["kpi"]
                pc.add_kpi_callout(slide, 8.75, 1.32, 4.03, 1.85, k["value"], k["label"], k.get("sub", ""), theme=th)
                y_cur = 3.35

            cards = s.get("cards", [])[:2]
            rem_h = 6.87 - y_cur
            ch = (rem_h - 0.18 * max(0, len(cards) - 1)) / max(1, len(cards))
            for ci, c in enumerate(cards):
                cy = y_cur + ci * (ch + 0.18)
                pc.add_clean_card(slide, 8.75, cy, 4.03, ch, fill=th["card_surface"], border=th["hairline"], accent_left=th["accent"] if ci == 0 else th["warm"], theme=th)
                pc.add_tb(slide, 8.98, cy + 0.14, 3.65, 0.34, f"**{c['title']}**", size=12.5, bold=True, color=th["primary"], theme=th)
                pc.add_tb(slide, 8.98, cy + 0.50, 3.65, ch - 0.60, c["body"], size=10.8, color=th["text"], ls=1.26, theme=th)

        elif layout == "pdf-fig-callout":
            _add_chrome(slide, idx, total, section, title, subtitle, footer_src, th)
            pc.add_clean_card(slide, 0.55, 1.32, 8.35, 5.55, fill=th["card_surface"], border=th["hairline"], radius=0.05, theme=th)
            _place_image_contain(slide, s.get("pdf_fig_image", ""), 0.68, 1.44, 8.10, 5.30)
            callouts = s.get("cards", [])[:3]
            ch = (5.55 - 0.20 * max(0, len(callouts) - 1)) / max(1, len(callouts))
            for ci, c in enumerate(callouts):
                cy = 1.32 + ci * (ch + 0.20)
                pc.add_clean_card(slide, 9.12, cy, 3.66, ch, fill=th["card_surface"], border=th["hairline"], accent_left=th["accent"] if ci % 2 == 0 else th["warm"], theme=th)
                pc.add_tb(slide, 9.34, cy + 0.12, 3.30, 0.32, f"**{c['title']}**", size=12.0, bold=True, color=th["primary"], theme=th)
                pc.add_tb(slide, 9.34, cy + 0.46, 3.30, ch - 0.56, c["body"], size=10.5, color=th["text"], ls=1.24, theme=th)

        elif layout == "native-flow-schema":
            _add_chrome(slide, idx, total, section, title, subtitle, footer_src, th)
            nodes = s.get("nodes", [])
            n_nodes = max(1, len(nodes))
            nw = min(2.65, (12.23 - 0.42 * (n_nodes - 1)) / n_nodes)
            step_x = nw + 0.42
            start_x = 0.55 + (12.23 - (nw * n_nodes + 0.42 * (n_nodes - 1))) / 2.0
            ny, nh = 1.75, 1.45
            for ni, nd in enumerate(nodes):
                nx = start_x + ni * step_x
                pc.add_flow_node(
                    slide, nx, ny, nw, nh, nd["title"], nd.get("sub", ""),
                    fill=th["accent_soft"] if nd.get("highlight") else th["card_surface"],
                    border=th["accent_dark"] if nd.get("highlight") else th["primary"],
                    pill=bool(nd.get("pill", False)), theme=th,
                )
                if ni < n_nodes - 1:
                    pc.add_flow_connector(slide, nx + nw + 0.04, ny + nh / 2.0, nx + step_x - 0.04, ny + nh / 2.0, color=th["accent_dark"], theme=th)

            # Bottom clinical guidance cards
            cards = s.get("cards", [])[:3]
            if cards:
                cw = (12.23 - 0.25 * (len(cards) - 1)) / len(cards)
                for ci, c in enumerate(cards):
                    cx = 0.55 + ci * (cw + 0.25)
                    pc.add_clean_card(slide, cx, 3.72, cw, 3.10, fill=th["card_surface"], border=th["hairline"], accent_top=th["accent"] if ci % 2 == 0 else th["warm"], theme=th)
                    pc.add_tb(slide, cx + 0.20, 3.92, cw - 0.40, 0.36, f"**{c['title']}**", size=12.5, bold=True, color=th["primary"], theme=th)
                    pc.add_tb(slide, cx + 0.20, 4.34, cw - 0.40, 2.34, c["body"], size=10.8, color=th["text"], ls=1.28, theme=th)

        elif layout == "full-table-badge":
            _add_chrome(slide, idx, total, section, title, subtitle, footer_src, th)
            tbl_cfg = s.get("table", {})
            headers = tbl_cfg.get("headers", [])
            rows_data = tbl_cfg.get("rows", [])
            if headers:
                n_r = len(rows_data) + 1
                n_c = len(headers)
                tbl_h = min(5.35, 0.56 + 0.54 * len(rows_data))
                tshape = slide.shapes.add_table(n_r, n_c, Inches(0.55), Inches(1.36), Inches(12.23), Inches(tbl_h))
                tbl = tshape.table
                for ci, htxt in enumerate(headers):
                    cell = tbl.cell(0, ci)
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = th["primary"]
                    p = cell.text_frame.paragraphs[0]
                    p.alignment = PP_ALIGN.CENTER
                    r = p.add_run()
                    r.text = htxt
                    pc.apply_cjk_font(r, pc.FONT_CN, 11.0, True, th["on_primary"])
                for ri, rvals in enumerate(rows_data):
                    for ci, val in enumerate(rvals):
                        cell = tbl.cell(ri + 1, ci)
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = th["card_surface"] if ri % 2 == 0 else th["card_bg"]
                        p = cell.text_frame.paragraphs[0]
                        p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
                        for part in re.split(r"(\^[^^]+?\^)", str(val)):
                            if not part:
                                continue
                            r = p.add_run()
                            if part.startswith("^") and part.endswith("^") and len(part) > 2:
                                r.text = part[1:-1]
                                pc.apply_cjk_font(r, pc.FONT_CN, 7.5, ci == 0, th["text"])
                                r._r.get_or_add_rPr().set("baseline", "30000")
                            else:
                                r.text = part
                                pc.apply_cjk_font(r, pc.FONT_CN, 10.2, ci == 0, th["text"])

        else:
            # Default: 3d-split-stack
            _add_chrome(slide, idx, total, section, title, subtitle, footer_src, th)
            if s.get("side_image"):
                _place_image_contain(slide, s["side_image"], 0.55, 1.38, 4.85, 5.40)
            else:
                pc.add_clean_card(slide, 0.55, 1.38, 4.85, 5.40, fill=th["card_bg"], border=th["hairline"], accent_top=th["accent"], theme=th)
                pc.add_tb(slide, 0.80, 3.60, 4.35, 0.90, f"**{s.get('visual_placeholder', '3D 玻璃拟态视觉位')}**", size=14.0, color=th["muted"], align=PP_ALIGN.CENTER, theme=th)

            cards = s.get("cards", [])[:3]
            ch = (5.40 - 0.22 * max(0, len(cards) - 1)) / max(1, len(cards))
            for ci, c in enumerate(cards):
                cy = 1.38 + ci * (ch + 0.22)
                pc.add_clean_card(slide, 5.72, cy, 7.06, ch, fill=th["card_surface"], border=th["hairline"], accent_left=th["accent"] if ci % 2 == 0 else th["warm"], theme=th)
                pc.add_tb(slide, 5.98, cy + 0.14, 6.60, 0.36, f"**{c['title']}**", size=13.0, bold=True, color=th["primary"], theme=th)
                pc.add_tb(slide, 5.98, cy + 0.54, 6.60, ch - 0.66, c["body"], size=11.0, color=th["text"], ls=1.28, theme=th)

        notes = _build_notes(s, ev_map)
        if notes:
            pc.add_notes(slide, notes)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    prs.save(out_path)
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Hematology Deck Studio v6.0 — Declarative Deck Compiler")
    parser.add_argument("spec", help="Path to deck_spec.json")
    parser.add_argument("--out", required=True, help="Output .pptx path")
    parser.add_argument("--evidence", default=None, help="Optional evidence.json path")
    args = parser.parse_args()
    out = compile_deck(args.spec, args.out, args.evidence)
    print(f"COMPILED v6.0 DECK: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
