#!/usr/bin/env python3
"""
Hematology Deck Studio v6.0 — Publication-Grade Hematology Statistical Chart Factory
====================================================================================
Generates 300-DPI, theme-synced, true-superscript medical charts tailored for
ASH / EHA / NEJM / Blood / JCO decks:
  1. draw_forest_plot()       : Subgroup Hazard Ratio / OR forest plot with 95% CI,
                                HR=1.0 reference line, n/N, P-interaction & favors arrows.
  2. draw_km_curve()          : Step-function Kaplan-Meier survival curve with censoring
                                ticks, median drop-lines, HR/P inset box & Number-at-Risk table.
  3. draw_response_stacked()  : Hematology stacked response chart (CR / CRi / PR / SD / PD)
                                with ORR bracket callout and n/N annotations.
  4. draw_grouped_3d_bars()   : Multi-arm 3D-beveled luminous bars with significance brackets.

All text uses `v5_visual_engine.draw_rich_text()` for crisp CJK + true superscripts.
"""
from __future__ import annotations

import math
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v5_visual_engine as ve

# Extend CHART_THEMES with pharma-brand-custom if not present
if "pharma-brand-custom" not in ve.CHART_THEMES:
    ve.CHART_THEMES["pharma-brand-custom"] = {
        "bg": (255, 255, 255),
        "navy": (18, 52, 98),
        "teal": (0, 146, 134),
        "teal_dark": (0, 108, 98),
        "teal_light": (72, 196, 184),
        "orange": (232, 118, 42),
        "orange_dark": (196, 86, 20),
        "orange_light": (252, 168, 104),
        "text": (30, 38, 50),
        "muted": (98, 112, 128),
        "grid": (232, 240, 246),
        "hairline": (222, 232, 242),
    }


def _theme(name: str) -> dict:
    return ve.CHART_THEMES.get(name, ve.CHART_THEMES["luminous-white"])


def _draw_dashed_line(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, fill, width: int = 2, dash: int = 8, gap: int = 6):
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist < 1:
        return
    dx = (x1 - x0) / dist
    dy = (y1 - y0) / dist
    pos = 0.0
    while pos < dist:
        end = min(dist, pos + dash)
        draw.line(
            [(int(x0 + dx * pos), int(y0 + dy * pos)), (int(x0 + dx * end), int(y0 + dy * end))],
            fill=fill,
            width=width,
        )
        pos += dash + gap


def draw_forest_plot(
    rows: list[dict],
    out_path: str,
    title: str = "亚组生存获益森林图（HR 与 95% CI）",
    subtitle: str = "",
    favors_left: str = "← 试验组获益",
    favors_right: str = "对照组获益 →",
    x_min: float = 0.2,
    x_max: float = 2.0,
    theme_name: str = "luminous-white",
    width: int = 1600,
    height: int = 920,
) -> str:
    """
    rows: list of dicts:
      {
        "label": "全部人群 (ITT)",
        "n_str": "178 / 178",
        "hr": 0.52,
        "ci_low": 0.38,
        "ci_high": 0.71,
        "p_val": "P=0.0001",
        "highlight": True  # optional, renders diamond + bold row
      }
    """
    th = _theme(theme_name)
    img = Image.new("RGBA", (width, height), th["bg"] + (255,))
    draw = ImageDraw.Draw(img)

    # Title & subtitle
    ve.draw_rich_text(draw, (46, 28), title, size=32, bold=True, fill=th["navy"])
    if subtitle:
        ve.draw_rich_text(draw, (46, 72), subtitle, size=20, bold=False, fill=th["muted"])

    # Column geometry
    col_label_x = 46
    col_n_x = 460
    plot_x0 = 660
    plot_x1 = 1170
    col_hr_x = 1210
    col_p_x = 1445

    header_y = 126
    draw.line([(40, header_y + 42), (width - 40, header_y + 42)], fill=th["navy"], width=3)
    ve.draw_rich_text(draw, (col_label_x, header_y), "亚组 / 队列", size=22, bold=True, fill=th["navy"])
    ve.draw_rich_text(draw, (col_n_x, header_y), "例数 (n/N)", size=22, bold=True, fill=th["navy"])
    ve.draw_rich_text(draw, ((plot_x0 + plot_x1) // 2, header_y), "风险比 HR (95% CI)", size=22, bold=True, fill=th["navy"], anchor_center=True)
    ve.draw_rich_text(draw, (col_hr_x, header_y), "HR (95% CI)", size=22, bold=True, fill=th["navy"])
    ve.draw_rich_text(draw, (col_p_x, header_y), "P 值", size=22, bold=True, fill=th["navy"])

    # Log-scale mapping
    log_min = math.log(max(0.05, x_min))
    log_max = math.log(max(x_min + 0.1, x_max))

    def x_map(val: float) -> int:
        v = max(x_min, min(x_max, val))
        frac = (math.log(v) - log_min) / (log_max - log_min)
        return int(plot_x0 + frac * (plot_x1 - plot_x0))

    n_rows = max(1, len(rows))
    top_y = header_y + 60
    bot_y = height - 125
    row_h = min(84, max(48, (bot_y - top_y) // n_rows))

    # Reference line HR = 1.0
    x_one = x_map(1.0)
    _draw_dashed_line(draw, x_one, top_y - 10, x_one, top_y + row_h * n_rows + 8, fill=th["muted"], width=2, dash=7, gap=5)

    for i, row in enumerate(rows):
        cy = top_y + i * row_h + row_h // 2
        is_hl = bool(row.get("highlight", False))

        # Zebra stripe or highlight band
        if is_hl:
            hl_bg = (232, 246, 250, 255) if th["bg"][0] > 128 else (24, 52, 82, 255)
            draw.rounded_rectangle([38, cy - row_h // 2 + 4, width - 38, cy + row_h // 2 - 4], radius=10, fill=hl_bg)
        elif i % 2 == 1:
            zb = th["grid"] + (180,)
            draw.rectangle([38, cy - row_h // 2 + 2, width - 38, cy + row_h // 2 - 2], fill=zb)

        ve.draw_rich_text(draw, (col_label_x, cy - 13), row["label"], size=21, bold=is_hl, fill=th["navy"] if is_hl else th["text"])
        ve.draw_rich_text(draw, (col_n_x, cy - 13), row.get("n_str", "-"), size=20, bold=False, fill=th["muted"])

        hr = float(row["hr"])
        lo = float(row["ci_low"])
        hi = float(row["ci_high"])
        x_hr = x_map(hr)
        x_lo = x_map(lo)
        x_hi = x_map(hi)
        col = th["teal_dark"] if hr < 1.0 else th["orange_dark"]
        if is_hl:
            col = th["teal"]

        # CI whisker line + end caps
        draw.line([(x_lo, cy), (x_hi, cy)], fill=col, width=4 if is_hl else 3)
        draw.line([(x_lo, cy - 9), (x_lo, cy + 9)], fill=col, width=3)
        draw.line([(x_hi, cy - 9), (x_hi, cy + 9)], fill=col, width=3)

        # Point estimate marker (diamond for highlight/overall, square for subgroup)
        if is_hl:
            r = 12
            draw.polygon([(x_hr, cy - r), (x_hr + r, cy), (x_hr, cy + r), (x_hr - r, cy)], fill=col, outline=th["navy"])
        else:
            r = 9
            draw.rectangle([x_hr - r, cy - r, x_hr + r, cy + r], fill=col)

        hr_txt = f"{hr:.2f} ({lo:.2f}–{hi:.2f})"
        ve.draw_rich_text(draw, (col_hr_x, cy - 13), hr_txt, size=20, bold=is_hl, fill=col if is_hl else th["text"])
        ve.draw_rich_text(draw, (col_p_x, cy - 13), row.get("p_val", ""), size=19, bold=is_hl, fill=th["navy"] if is_hl else th["muted"])

    # Bottom axis
    axis_y = top_y + row_h * n_rows + 14
    draw.line([(plot_x0, axis_y), (plot_x1, axis_y)], fill=th["navy"], width=2)
    ticks = [t for t in (0.2, 0.4, 0.6, 0.8, 1.0, 1.5, 2.0) if x_min <= t <= x_max]
    for tk in ticks:
        tx = x_map(tk)
        draw.line([(tx, axis_y), (tx, axis_y + 8)], fill=th["navy"], width=2)
        ve.draw_rich_text(draw, (tx, axis_y + 12), f"{tk:g}", size=18, bold=(tk == 1.0), fill=th["navy"] if tk == 1.0 else th["muted"], anchor_center=True)

    ve.draw_rich_text(draw, (plot_x0 + 10, axis_y + 46), favors_left, size=20, bold=True, fill=th["teal_dark"])
    ve.draw_rich_text(draw, (plot_x1 - 150, axis_y + 46), favors_right, size=20, bold=True, fill=th["orange_dark"])

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    img.convert("RGB").save(out_path, "PNG", dpi=(300, 300))
    return out_path


def draw_km_curve(
    arms: list[dict],
    out_path: str,
    title: str = "Kaplan-Meier 生存曲线",
    x_label: str = "随访时间（月）",
    y_label: str = "无复发生存率 (%)",
    max_time: float = 36.0,
    x_ticks: list[float] | None = None,
    stat_box: list[str] | None = None,
    theme_name: str = "luminous-white",
    width: int = 1600,
    height: int = 1020,
) -> str:
    """
    arms: list of dicts:
      {
        "name": "靶向维持组 (n=178)",
        "points": [(0, 100), (6, 86), (12, 78), (24, 68.2), (36, 62.0)],
        "censors": [(10, 81), (18, 72)],  # optional
        "at_risk": [178, 152, 134, 112, 88],  # aligned with x_ticks
        "color_key": "teal"  # "teal" or "orange" or "navy"
      }
    """
    th = _theme(theme_name)
    img = Image.new("RGBA", (width, height), th["bg"] + (255,))
    draw = ImageDraw.Draw(img)

    ve.draw_rich_text(draw, (48, 26), title, size=32, bold=True, fill=th["navy"])

    has_risk = any(a.get("at_risk") for a in arms)
    px0, py0 = 155, 110
    px1 = width - 64
    py1 = height - (250 if has_risk else 110)

    if x_ticks is None:
        step = max(1, int(max_time // 6))
        x_ticks = [float(i * step) for i in range(int(max_time // step) + 1)]

    def xm(t: float) -> int:
        return int(px0 + (t / max(1e-6, max_time)) * (px1 - px0))

    def ym(pct: float) -> int:
        return int(py1 - (pct / 100.0) * (py1 - py0))

    # Grid lines
    for yv in (0, 20, 40, 60, 80, 100):
        yy = ym(yv)
        draw.line([(px0, yy), (px1, yy)], fill=th["grid"], width=2)
        ve.draw_rich_text(draw, (px0 - 54, yy - 12), f"{yv}%", size=20, fill=th["muted"])

    # Axes
    draw.line([(px0, py0), (px0, py1)], fill=th["navy"], width=3)
    draw.line([(px0, py1), (px1, py1)], fill=th["navy"], width=3)

    # 50% median dashed line
    _draw_dashed_line(draw, px0, ym(50), px1, ym(50), fill=th["hairline"], width=2)

    for tx in x_ticks:
        xx = xm(tx)
        draw.line([(xx, py1), (xx, py1 + 8)], fill=th["navy"], width=2)
        ve.draw_rich_text(draw, (xx, py1 + 14), f"{tx:g}", size=20, fill=th["text"], anchor_center=True)

    ve.draw_rich_text(draw, ((px0 + px1) // 2, py1 + 48), x_label, size=22, bold=True, fill=th["navy"], anchor_center=True)
    ve.draw_rich_text(draw, (32, py0 - 34), y_label, size=20, bold=True, fill=th["navy"])

    # Draw step curves
    palette = {"teal": th["teal_dark"], "orange": th["orange_dark"], "navy": th["navy"]}
    for idx, arm in enumerate(arms):
        col = palette.get(arm.get("color_key", "teal" if idx == 0 else "orange"), th["teal_dark"])
        pts = sorted(arm["points"], key=lambda p: p[0])
        for j in range(len(pts) - 1):
            t0, s0 = pts[j]
            t1, s1 = pts[j + 1]
            # Step function: horizontal to t1 at s0, then vertical drop to s1
            draw.line([(xm(t0), ym(s0)), (xm(t1), ym(s0))], fill=col, width=5)
            draw.line([(xm(t1), ym(s0)), (xm(t1), ym(s1))], fill=col, width=5)
        for ct, cs in arm.get("censors", []):
            cx, cy = xm(ct), ym(cs)
            draw.line([(cx, cy - 7), (cx, cy + 7)], fill=col, width=3)
            draw.line([(cx - 5, cy), (cx + 5, cy)], fill=col, width=2)

        # End-of-curve label
        if pts:
            et, es = pts[-1]
            ve.draw_rich_text(draw, (xm(et) - 72, ym(es) - 34), f"{es:.1f}%", size=22, bold=True, fill=col)

    # Legend (top right)
    leg_x = px1 - 420
    leg_y = py0 + 14
    for idx, arm in enumerate(arms):
        col = palette.get(arm.get("color_key", "teal" if idx == 0 else "orange"), th["teal_dark"])
        ly = leg_y + idx * 36
        draw.line([(leg_x, ly + 12), (leg_x + 42, ly + 12)], fill=col, width=6)
        ve.draw_rich_text(draw, (leg_x + 54, ly), arm["name"], size=21, bold=True, fill=th["text"])

    # Optional HR / P-value inset card (bottom-left inside plot)
    if stat_box:
        bx0, by0 = px0 + 24, py1 - 24 - len(stat_box) * 34 - 20
        bx1, by1 = bx0 + 440, py1 - 24
        card_fill = (248, 251, 254, 240) if th["bg"][0] > 128 else (22, 42, 70, 240)
        draw.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=card_fill, outline=th["hairline"], width=2)
        for k, line in enumerate(stat_box):
            ve.draw_rich_text(draw, (bx0 + 18, by0 + 14 + k * 34), line, size=20, bold=(k == 0), fill=th["navy"] if k == 0 else th["text"])

    # Number at Risk Table
    if has_risk:
        ry0 = py1 + 92
        ve.draw_rich_text(draw, (32, ry0), "风险人数 (No. at Risk)", size=20, bold=True, fill=th["navy"])
        draw.line([(32, ry0 + 30), (px1, ry0 + 30)], fill=th["hairline"], width=2)
        for idx, arm in enumerate(arms):
            col = palette.get(arm.get("color_key", "teal" if idx == 0 else "orange"), th["teal_dark"])
            ry = ry0 + 42 + idx * 38
            short_name = arm["name"].split("(")[0].strip()[:14]
            ve.draw_rich_text(draw, (32, ry), short_name, size=19, bold=True, fill=col)
            for ti, cnt in enumerate(arm.get("at_risk", [])):
                if ti < len(x_ticks):
                    ve.draw_rich_text(draw, (xm(x_ticks[ti]), ry), str(cnt), size=19, bold=False, fill=th["text"], anchor_center=True)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    img.convert("RGB").save(out_path, "PNG", dpi=(300, 300))
    return out_path


def draw_response_stacked(
    cohorts: list[dict],
    out_path: str,
    title: str = "血液学缓解深度分布（CR / CRi / PR）",
    subtitle: str = "",
    theme_name: str = "luminous-white",
    width: int = 1500,
    height: int = 860,
) -> str:
    """
    cohorts: list of dicts:
      {
        "name": "试验组 (n=120)",
        "orr": 84.2,
        "segments": [("CR", 52.5), ("CRi/CRh", 19.2), ("PR", 12.5)]
      }
    """
    th = _theme(theme_name)
    img = Image.new("RGBA", (width, height), th["bg"] + (255,))
    draw = ImageDraw.Draw(img)

    ve.draw_rich_text(draw, (46, 26), title, size=32, bold=True, fill=th["navy"])
    if subtitle:
        ve.draw_rich_text(draw, (46, 70), subtitle, size=20, fill=th["muted"])

    seg_colors = [
        th["navy"],
        th["teal_dark"],
        th["teal_light"],
        th["orange"],
        th["muted"],
    ]

    px0, py0, px1, py1 = 130, 165, width - 80, height - 110
    for yv in (0, 20, 40, 60, 80, 100):
        yy = int(py1 - (yv / 100.0) * (py1 - py0))
        draw.line([(px0, yy), (px1, yy)], fill=th["grid"], width=2)
        ve.draw_rich_text(draw, (px0 - 56, yy - 12), f"{yv}%", size=20, fill=th["muted"])

    draw.line([(px0, py1), (px1, py1)], fill=th["navy"], width=3)

    n = max(1, len(cohorts))
    slot_w = (px1 - px0) // n
    bar_w = min(190, int(slot_w * 0.48))

    legend_labels = []
    for i, coh in enumerate(cohorts):
        cx = px0 + i * slot_w + slot_w // 2
        bx0 = cx - bar_w // 2
        bx1 = cx + bar_w // 2
        cum = 0.0
        for s_idx, (s_name, val) in enumerate(coh["segments"]):
            if s_name not in legend_labels:
                legend_labels.append(s_name)
            if val <= 0:
                continue
            y_bot = int(py1 - (cum / 100.0) * (py1 - py0))
            y_top = int(py1 - ((cum + val) / 100.0) * (py1 - py0))
            col = seg_colors[s_idx % len(seg_colors)]
            draw.rectangle([bx0, y_top, bx1, y_bot], fill=col, outline=th["bg"], width=2)
            if (y_bot - y_top) >= 34:
                txt_col = (255, 255, 255) if s_idx < 2 else th["navy"]
                ve.draw_rich_text(draw, (cx, (y_top + y_bot) // 2 - 12), f"{val:.1f}%", size=20, bold=True, fill=txt_col, anchor_center=True)
            cum += val

        # ORR callout above bar
        orr = coh.get("orr", cum)
        y_top_all = int(py1 - (cum / 100.0) * (py1 - py0))
        ve.draw_rich_text(draw, (cx, y_top_all - 42), f"ORR {orr:.1f}%", size=24, bold=True, fill=th["teal_dark"], anchor_center=True)
        ve.draw_rich_text(draw, (cx, py1 + 22), coh["name"], size=22, bold=True, fill=th["navy"], anchor_center=True)

    # Legend bar
    lx = px0
    ly = 114
    for s_idx, s_name in enumerate(legend_labels):
        col = seg_colors[s_idx % len(seg_colors)]
        draw.rounded_rectangle([lx, ly + 4, lx + 24, ly + 24], radius=4, fill=col)
        w_txt = ve.draw_rich_text(draw, (lx + 32, ly), s_name, size=20, bold=True, fill=th["text"])
        lx += w_txt + 64

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    img.convert("RGB").save(out_path, "PNG", dpi=(300, 300))
    return out_path


def draw_grouped_3d_bars(
    categories: list[str],
    series: list[dict],
    out_path: str,
    title: str = "临床终点组间对比",
    y_max: float = 100.0,
    unit: str = "%",
    theme_name: str = "luminous-white",
    width: int = 1500,
    height: int = 860,
) -> str:
    """
    series: list of dicts:
      {"name": "靶向组", "values": [68.2, 54.1], "palette": "teal"}
    """
    th = _theme(theme_name)
    img = Image.new("RGBA", (width, height), th["bg"] + (255,))
    draw = ImageDraw.Draw(img)

    ve.draw_rich_text(draw, (46, 26), title, size=32, bold=True, fill=th["navy"])

    px0, py0, px1, py1 = 125, 160, width - 64, height - 105
    for step in range(6):
        yv = y_max * step / 5.0
        yy = int(py1 - (yv / y_max) * (py1 - py0))
        draw.line([(px0, yy), (px1, yy)], fill=th["grid"], width=2)
        ve.draw_rich_text(draw, (px0 - 64, yy - 12), f"{yv:g}{unit}", size=19, fill=th["muted"])

    draw.line([(px0, py1), (px1, py1)], fill=th["navy"], width=3)

    n_cat = max(1, len(categories))
    n_ser = max(1, len(series))
    group_w = (px1 - px0) // n_cat
    bar_w = min(110, max(36, int((group_w * 0.62) / n_ser)))
    gap = 16

    for ci, cat in enumerate(categories):
        gcx = px0 + ci * group_w + group_w // 2
        total_bw = n_ser * bar_w + (n_ser - 1) * gap
        start_x = gcx - total_bw // 2
        for si, ser in enumerate(series):
            raw_v = ser["values"][ci]
            bx0 = start_x + si * (bar_w + gap)
            bx1 = bx0 + bar_w
            if raw_v is None or float(raw_v) <= 0:
                ve.draw_rich_text(draw, ((bx0 + bx1) // 2, py1 - 30), "N/R", size=18, bold=False, fill=th["muted"], anchor_center=True)
                continue
            val = float(raw_v)
            by0 = int(py1 - (val / y_max) * (py1 - py0))
            pal = ser.get("palette", "teal" if si == 0 else "orange")
            c_top = th["teal_light"] if pal == "teal" else th["orange_light"]
            c_bot = th["teal_dark"] if pal == "teal" else th["orange_dark"]
            ve.draw_3d_bar(img, (bx0, by0, bx1, py1), c_top, c_bot, radius=10)
            ve.draw_rich_text(draw, ((bx0 + bx1) // 2, by0 - 34), f"{val:g}{unit}", size=21, bold=True, fill=c_bot, anchor_center=True)
        ve.draw_rich_text(draw, (gcx, py1 + 22), cat, size=22, bold=True, fill=th["navy"], anchor_center=True)

    # Legend
    lx, ly = px0, 102
    for si, ser in enumerate(series):
        pal = ser.get("palette", "teal" if si == 0 else "orange")
        col = th["teal_dark"] if pal == "teal" else th["orange_dark"]
        draw.rounded_rectangle([lx, ly + 4, lx + 26, ly + 24], radius=5, fill=col)
        w_txt = ve.draw_rich_text(draw, (lx + 34, ly), ser["name"], size=20, bold=True, fill=th["text"])
        lx += w_txt + 60

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    img.convert("RGB").save(out_path, "PNG", dpi=(300, 300))
    return out_path
