#!/usr/bin/env python3
"""
Hematology Deck Studio v4.0 — Automated Programmatic Geometry, Glyph,
Shadow, Markdown, Visual-Coverage & Traceability Linter.

Inspired by siril9/presentation-skill, PPTAgent (PPTEval), and mblode/agent-skills.
Run BEFORE LibreOffice 180-DPI visual inspection to catch structural defects in <1s.

Usage:
    python3 scripts/v4_geometry_audit.py output_decks/YourDeck.pptx
"""
import re
import sys
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

EMU_PER_INCH = 914400.0
SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.500
TRACE_TAGS = ("【数据溯源】", "【总参考文献与数据溯源】")
RISKY_SUPERSCRIPTS = ("⁻⁴", "⁻⁵", "⁻⁶")


def check_shadow(shape):
    el = shape._element
    style = el.find("{http://schemas.openxmlformats.org/presentationml/2006/main}style")
    if style is not None:
        eff = style.find("{http://schemas.openxmlformats.org/drawingml/2006/main}effectRef")
        if eff is not None and eff.get("idx", "0") != "0":
            return True
    return False


def audit_pptx(pptx_path):
    prs = Presentation(pptx_path)
    p0_issues = []
    p1_issues = []
    advisories = []

    for idx, slide in enumerate(prs.slides, start=1):
        pic_count = 0
        non_bg_pics = 0
        total_chars = 0

        # 1. Speaker Notes Traceability Gate
        notes_text = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes_text = slide.notes_slide.notes_text_frame.text.strip()
        if not any(tag in notes_text for tag in TRACE_TAGS):
            p1_issues.append(f"P{idx:02d}: Speaker Notes missing traceability tag ({'/'.join(TRACE_TAGS)})")

        # 2. Shapes, Bounds, Shadows, Markdown & Visual Coverage
        for sh in slide.shapes:
            l = sh.left / EMU_PER_INCH
            t = sh.top / EMU_PER_INCH
            w = sh.width / EMU_PER_INCH
            h = sh.height / EMU_PER_INCH

            # Bounds check (allow tiny 0.08" tolerance for decorative edge bands)
            if l < -0.08 or t < -0.08 or (l + w) > (SLIDE_W_IN + 0.08) or (t + h) > (SLIDE_H_IN + 0.08):
                p1_issues.append(
                    f"P{idx:02d}: Shape '{sh.name}' out of slide bounds "
                    f"(L={l:.2f}, T={t:.2f}, R={l+w:.2f}, B={t+h:.2f})"
                )

            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                pic_count += 1
                # Exclude full-bleed master background image
                if not (w > 12.8 and h > 7.0):
                    non_bg_pics += 1
            elif sh.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
                if check_shadow(sh):
                    p1_issues.append(f"P{idx:02d}: AutoShape '{sh.name}' retains default PPT shadow (effectRef != 0)")

            # Text checks
            if sh.has_text_frame:
                txt = sh.text_frame.text
                total_chars += len(txt.strip())
                if "**" in txt:
                    p0_issues.append(f"P{idx:02d}: Unparsed markdown bold '**' found in text: {txt[:50]!r}")
                if re.search(r"(?<!\*)\*[A-Za-z0-9_、/\-\s]{2,30}\*(?!\*)", txt):
                    p1_issues.append(f"P{idx:02d}: Unparsed markdown italic '*...*' found in text: {txt[:50]!r}")
                for sup in RISKY_SUPERSCRIPTS:
                    if sup in txt:
                        advisories.append(f"P{idx:02d}: Unicode superscript {sup!r} in native text — verify 180-DPI render")

            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        ct = cell.text_frame.text
                        total_chars += len(ct.strip())
                        if "**" in ct:
                            p0_issues.append(f"P{idx:02d}: Unparsed '**' inside table cell: {ct[:40]!r}")

        if non_bg_pics == 0:
            p1_issues.append(f"P{idx:02d}: Zero non-background visual assets (violates v4.0 100% 3D visual coverage)")

        if total_chars > 650:
            advisories.append(f"P{idx:02d}: High text density ({total_chars} chars) — check visual breathing room")

    print(f"=== Hematology Deck Studio v4.0 Geometry & QA Audit ===")
    print(f"File: {pptx_path} | Total Slides: {len(prs.slides)}")
    print(f"P0 (Fatal): {len(p0_issues)} | P1 (Blocking): {len(p1_issues)} | Advisories: {len(advisories)}")
    for m in p0_issues:
        print(f"  [P0] {m}")
    for m in p1_issues:
        print(f"  [P1] {m}")
    for m in advisories:
        print(f"  [INFO] {m}")

    verdict = "PASS" if (len(p0_issues) == 0 and len(p1_issues) == 0) else "FAIL"
    print(f"VERDICT: {verdict}")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/v4_geometry_audit.py <deck.pptx>")
        sys.exit(2)
    sys.exit(audit_pptx(sys.argv[1]))
