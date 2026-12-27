#!/usr/bin/env python3
"""
Hematology Deck Studio v5.0 — Hybrid XML + 180-DPI Pixel QA & PPTEval Linter
=============================================================================
Combines deterministic PPTX XML geometry/typography auditing with 180-DPI
rendered-PNG pixel-level verification (whitespace breathing room, edge
clipping, blank/corrupt slide detection) and automated PPTEval 3-axis scoring
(Content / Design / Coherence).

Usage:
  python3 scripts/v5_pixel_qa.py <deck.pptx> [previews_dir] [--json-out report.json]
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from PIL import Image

UNPARSED_MD_RE = re.compile(r"(\*\*[^*\n]+\*\*|(?<!\*)\*[A-Za-z][A-Za-z0-9\-]{1,18}\*(?!\*))")


def emu_to_in(emu: int) -> float:
    return emu / 914400.0


def count_visible_chars(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def analyze_slide_png(png_path: str) -> dict:
    """Pixel-level audit on a rendered 180-DPI slide PNG (pure Pillow, fast)."""
    img = Image.open(png_path).convert("RGB")
    # Downsample to 480x270 for fast, noise-resistant spatial statistics
    small = img.resize((480, 270), Image.Resampling.BILINEAR)
    w, h = small.size
    px = small.load()

    # Estimate dominant background color from 4 corner insets (avoiding 1px frame)
    samples = [
        px[6, 6],
        px[w - 7, 6],
        px[6, h - 7],
        px[w - 7, h - 7],
        px[w // 2, h - 7],
    ]
    # Pick median-luminance corner sample as dominant canvas background
    samples.sort(key=lambda c: c[0] + c[1] + c[2])
    bg = samples[len(samples) // 2]

    def dist(c1, c2) -> int:
        return abs(c1[0] - c2[0]) + abs(c1[1] - c2[1]) + abs(c1[2] - c2[2])

    # Whitespace / breathing-room ratio: pixels close to canvas bg or pure card white
    is_dark_theme = (bg[0] + bg[1] + bg[2]) / 3 < 90
    total = w * h
    bg_like = 0
    pure_bg = 0
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            d_bg = dist(c, bg)
            if d_bg <= 24:
                pure_bg += 1
                bg_like += 1
            elif not is_dark_theme and c[0] >= 242 and c[1] >= 242 and c[2] >= 242:
                # Luminous white card interiors also count as clean breathing room
                bg_like += 1
            elif is_dark_theme and c[0] <= 38 and c[1] <= 55 and c[2] <= 80:
                bg_like += 1

    whitespace_pct = round(100.0 * bg_like / total, 1)
    uniform_pct = round(100.0 * pure_bg / total, 1)

    # Edge-clipping check on full-res image: inspect right-most 5px strip in body band
    fw, fh = img.size
    fpx = img.load()
    y_start, y_end = int(fh * 0.14), int(fh * 0.90)
    right_strip_hits = 0
    right_strip_total = max(1, (y_end - y_start) * 4)
    for y in range(y_start, y_end):
        for x in range(fw - 4, fw):
            if dist(fpx[x, y], bg) > 95:
                right_strip_hits += 1
    right_edge_pct = round(100.0 * right_strip_hits / right_strip_total, 1)

    return {
        "png": os.path.basename(png_path),
        "size": f"{fw}x{fh}",
        "is_dark_theme": is_dark_theme,
        "whitespace_pct": whitespace_pct,
        "uniform_pct": uniform_pct,
        "right_edge_ink_pct": right_edge_pct,
        "is_blank": uniform_pct >= 98.5,
    }


def find_slide_pngs(previews_dir: str | None) -> dict[int, str]:
    if not previews_dir or not os.path.isdir(previews_dir):
        return {}
    mapping = {}
    for path in sorted(glob.glob(os.path.join(previews_dir, "*.png"))):
        m = re.search(r"(\d+)(?=\.png$)", os.path.basename(path))
        if m:
            mapping[int(m.group(1))] = path
    return mapping


def audit_deck(pptx_path: str, previews_dir: str | None = None) -> dict:
    prs = Presentation(pptx_path)
    sw = emu_to_in(prs.slide_width)
    sh = emu_to_in(prs.slide_height)

    png_map = find_slide_pngs(previews_dir)

    p0_issues: list[str] = []
    p1_issues: list[str] = []
    p2_notes: list[str] = []
    slide_reports: list[dict] = []

    total_native_charts = 0
    total_native_tables = 0
    total_images = 0
    total_chars_all = 0
    whitespace_values: list[float] = []

    for idx, slide in enumerate(prs.slides, 1):
        slide_chars = 0
        non_bg_images = 0
        native_charts = 0
        native_tables = 0
        vector_shapes = 0
        s_p0 = 0
        s_p1 = 0

        for shape in slide.shapes:
            x = emu_to_in(shape.left)
            y = emu_to_in(shape.top)
            w = emu_to_in(shape.width)
            h = emu_to_in(shape.height)

            # 1. Bounds check (P0)
            if x < -0.08 or y < -0.08 or (x + w) > sw + 0.08 or (y + h) > sh + 0.08:
                msg = (
                    f"S{idx:02d} P0 [Bounds]: shape '{shape.name}' "
                    f"({x:.2f},{y:.2f},{w:.2f}x{h:.2f}) exceeds {sw:.2f}x{sh:.2f}in"
                )
                p0_issues.append(msg)
                s_p0 += 1

            # 2. Default shadow check (P0)
            xml = shape._element.xml
            if 'effectRef idx="' in xml and 'effectRef idx="0"' not in xml:
                msg = f"S{idx:02d} P0 [DefaultShadow]: shape '{shape.name}' has non-zero effectRef"
                p0_issues.append(msg)
                s_p0 += 1

            # 3. Visual element classification
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                if not (w >= sw * 0.92 and h >= sh * 0.92):
                    non_bg_images += 1
                    total_images += 1
            elif shape.has_chart:
                native_charts += 1
                total_native_charts += 1
            elif shape.has_table:
                native_tables += 1
                total_native_tables += 1
            elif shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
                vector_shapes += 1

            # 4. Text extraction & unparsed markdown check (P0)
            if shape.has_text_frame:
                txt = shape.text_frame.text
                slide_chars += count_visible_chars(txt)
                m = UNPARSED_MD_RE.search(txt)
                if m:
                    msg = f"S{idx:02d} P0 [UnparsedMD]: found literal '{m.group(0)}' in '{shape.name}'"
                    p0_issues.append(msg)
                    s_p0 += 1
            elif shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        txt = cell.text
                        slide_chars += count_visible_chars(txt)
                        m = UNPARSED_MD_RE.search(txt)
                        if m:
                            msg = f"S{idx:02d} P0 [UnparsedMD]: found literal '{m.group(0)}' in table"
                            p0_issues.append(msg)
                            s_p0 += 1

        total_chars_all += slide_chars

        # 5. Speaker notes traceability check (P0 for slides > 1)
        notes_text = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes_text = slide.notes_slide.notes_text_frame.text.strip()
        if idx > 1 and not any(k in notes_text for k in ("数据溯源", "来源", "Source", "PMID", "NCT", "Table", "Fig")):
            p0_issues.append(f"S{idx:02d} P0 [NoTraceability]: speaker notes lack source citation")
            s_p0 += 1

        # 6. Visual coverage check (P1)
        has_visual = (non_bg_images > 0) or (native_charts > 0) or (native_tables > 0) or (vector_shapes >= 4)
        if not has_visual:
            p1_issues.append(f"S{idx:02d} P1 [NoVisual]: text-only slide with no figure/chart/diagram")
            s_p1 += 1

        # 7. Word budget / density check
        if slide_chars > 650:
            p1_issues.append(f"S{idx:02d} P1 [HighDensity]: {slide_chars} chars (exceeds 650-char ceiling)")
            s_p1 += 1
        elif slide_chars > 320 and idx > 1:
            p2_notes.append(f"S{idx:02d} P2 [WordBudget]: {slide_chars} chars (target <=260 for optimal breathing room)")

        # 8. Optional 180-DPI Pixel Audit
        pixel_info = None
        if idx in png_map:
            pixel_info = analyze_slide_png(png_map[idx])
            whitespace_values.append(pixel_info["whitespace_pct"])
            if pixel_info["is_blank"]:
                p0_issues.append(f"S{idx:02d} P0 [BlankRender]: {pixel_info['png']} is >=98.5% uniform")
                s_p0 += 1
            if pixel_info["whitespace_pct"] < 22.0 and idx > 1:
                p1_issues.append(
                    f"S{idx:02d} P1 [LowWhitespace]: {pixel_info['whitespace_pct']}% breathing room (<22%)"
                )
                s_p1 += 1
            if pixel_info["right_edge_ink_pct"] > 35.0 and idx > 1:
                p2_notes.append(
                    f"S{idx:02d} P2 [RightEdgeContact]: {pixel_info['right_edge_ink_pct']}% ink at right 4px edge (verify full-bleed intent)"
                )

        slide_reports.append(
            {
                "slide": idx,
                "chars": slide_chars,
                "images": non_bg_images,
                "native_charts": native_charts,
                "native_tables": native_tables,
                "vector_shapes": vector_shapes,
                "has_notes": bool(notes_text),
                "p0": s_p0,
                "p1": s_p1,
                "pixel": pixel_info,
            }
        )

    n_slides = max(1, len(prs.slides))
    avg_chars = round(total_chars_all / n_slides, 1)
    avg_ws = round(sum(whitespace_values) / len(whitespace_values), 1) if whitespace_values else None

    # Automated PPTEval 3-Axis Score (1.0 - 5.0)
    content_score = 5.0
    content_score -= min(2.0, 0.5 * sum(1 for x in p0_issues if "NoTraceability" in x or "UnparsedMD" in x))
    content_score -= min(1.0, 0.15 * sum(1 for x in p1_issues if "HighDensity" in x))

    design_score = 5.0
    design_score -= min(2.5, 0.6 * sum(1 for x in p0_issues if "Bounds" in x or "DefaultShadow" in x or "BlankRender" in x))
    design_score -= min(1.2, 0.25 * sum(1 for x in p1_issues if "NoVisual" in x or "LowWhitespace" in x))

    coherence_score = 5.0
    if avg_chars > 480:
        coherence_score -= 0.4
    if avg_ws is not None and avg_ws < 35.0:
        coherence_score -= 0.4
    if len(p0_issues) > 0:
        coherence_score -= 0.5

    ppteval = {
        "content": round(max(1.0, content_score), 2),
        "design": round(max(1.0, design_score), 2),
        "coherence": round(max(1.0, coherence_score), 2),
        "overall": round(
            max(1.0, (max(1.0, content_score) + max(1.0, design_score) + max(1.0, coherence_score)) / 3.0),
            2,
        ),
    }

    return {
        "deck": os.path.basename(pptx_path),
        "slides": len(prs.slides),
        "dimensions_in": f"{sw:.2f}x{sh:.2f}",
        "avg_chars_per_slide": avg_chars,
        "avg_whitespace_pct": avg_ws,
        "visual_inventory": {
            "non_bg_images": total_images,
            "native_charts": total_native_charts,
            "native_tables": total_native_tables,
        },
        "pixel_audited_slides": len(whitespace_values),
        "p0_count": len(p0_issues),
        "p1_count": len(p1_issues),
        "p2_count": len(p2_notes),
        "status": "PASS" if len(p0_issues) == 0 else "FAIL",
        "ppteval": ppteval,
        "p0_issues": p0_issues,
        "p1_issues": p1_issues,
        "p2_notes": p2_notes,
        "per_slide": slide_reports,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Hematology Deck Studio v5.0 — Hybrid XML + 180-DPI Pixel QA Linter"
    )
    parser.add_argument("pptx", help="Path to .pptx deck")
    parser.add_argument("previews_dir", nargs="?", default=None, help="Optional directory of slide-*.png previews")
    parser.add_argument("--json-out", default=None, help="Optional path to save full JSON QA report")
    args = parser.parse_args()

    if not os.path.exists(args.pptx):
        print(f"ERROR: PPTX not found: {args.pptx}", file=sys.stderr)
        return 1

    report = audit_deck(args.pptx, args.previews_dir)

    print(f"=== Hematology Deck Studio v5.0 Hybrid QA: {report['deck']} ===")
    print(
        f"Slides: {report['slides']} | Size: {report['dimensions_in']} in | "
        f"Avg Chars/Slide: {report['avg_chars_per_slide']} | "
        f"Pixel-Audited: {report['pixel_audited_slides']}/{report['slides']}"
        + (f" | Avg Whitespace: {report['avg_whitespace_pct']}%" if report["avg_whitespace_pct"] is not None else "")
    )
    inv = report["visual_inventory"]
    print(
        f"Visual Inventory: {inv['non_bg_images']} images, "
        f"{inv['native_charts']} native charts, {inv['native_tables']} native tables"
    )
    pe = report["ppteval"]
    print(
        f"PPTEval 3-Axis Score: Content={pe['content']}/5.0 | "
        f"Design={pe['design']}/5.0 | Coherence={pe['coherence']}/5.0 | "
        f"Overall={pe['overall']}/5.0"
    )
    print(
        f"QA Verdict: {report['status']} "
        f"(P0={report['p0_count']}, P1={report['p1_count']}, P2={report['p2_count']})"
    )

    if report["p0_issues"]:
        print("\n--- P0 Blockers (Must Fix) ---")
        for item in report["p0_issues"]:
            print("  [P0]", item)
    if report["p1_issues"]:
        print("\n--- P1 Warnings (Recommended Fix) ---")
        for item in report["p1_issues"]:
            print("  [P1]", item)
    if report["p2_notes"]:
        print(f"\n--- P2 Advisories ({len(report['p2_notes'])} items, showing first 10) ---")
        for item in report["p2_notes"][:10]:
            print("  [P2]", item)

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"\nJSON report saved to: {args.json_out}")

    return 0 if report["p0_count"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
