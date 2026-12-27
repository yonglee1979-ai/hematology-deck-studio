#!/usr/bin/env python3
"""
Hematology Deck Studio v5.0 — Lossless PDF Figure Extractor
===========================================================
Extracts publication-grade figures (Kaplan-Meier curves, Forest plots,
CONSORT flowcharts, Swimlane/Swimmer plots) directly from NEJM/Lancet/Blood/JCO
PDFs at 360 DPI without redrawing distortion.

Features:
  1. --inspect-page N : renders page N at 150 DPI with a normalized 0.0-1.0
     coordinate grid so you can read exact (x0, y0, x1, y1) crop coordinates.
  2. --crop x0,y0,x1,y1 : crops the exact figure at 360 DPI (PyMuPDF fitz
     primary, automatic pdftoppm fallback).
  3. --whiten (default on) : cleans off-white/gray scan backgrounds to pure
     white (#FFFFFF) for seamless placement on luminous-white slide cards.
  4. --transparent : converts pure white background to alpha=0 for floating
     placement over tinted cards.
  5. --trim (default on) : trims excess white border while keeping clean padding.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont


def render_pdf_page(pdf_path: str, page_1idx: int, dpi: int) -> Image.Image:
    """Render a 1-indexed PDF page to a PIL RGB Image using fitz or pdftoppm."""
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(pdf_path)
        if page_1idx < 1 or page_1idx > len(doc):
            raise ValueError(f"Page {page_1idx} out of range (1..{len(doc)})")
        page = doc[page_1idx - 1]
        zoom = dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        doc.close()
        return img
    except ImportError:
        pass

    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        raise RuntimeError(
            "Neither PyMuPDF (fitz) nor pdftoppm is available to render PDF pages."
        )

    with tempfile.TemporaryDirectory(prefix="v5_pdf_fig_") as tmpdir:
        out_prefix = os.path.join(tmpdir, "page")
        cmd = [
            pdftoppm,
            "-png",
            "-r",
            str(dpi),
            "-f",
            str(page_1idx),
            "-l",
            str(page_1idx),
            pdf_path,
            out_prefix,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"pdftoppm failed: {res.stderr.strip()}")
        pngs = sorted(
            f for f in os.listdir(tmpdir) if f.startswith("page") and f.endswith(".png")
        )
        if not pngs:
            raise RuntimeError(f"pdftoppm produced no output for page {page_1idx}")
        img = Image.open(os.path.join(tmpdir, pngs[0])).convert("RGB")
        return img.copy()


def draw_inspection_grid(img: Image.Image) -> Image.Image:
    """Overlay a normalized 0.0-1.0 coordinate grid on a rendered PDF page."""
    out = img.copy().convert("RGBA")
    overlay = Image.new("RGBA", out.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = out.size

    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", max(14, w // 70))
    except Exception:
        font = ImageFont.load_default()

    for step in range(1, 20):
        frac = step * 0.05
        is_major = step % 2 == 0
        color = (220, 38, 38, 170) if is_major else (59, 130, 246, 90)
        lw = 2 if is_major else 1

        x = int(w * frac)
        y = int(h * frac)
        draw.line([(x, 0), (x, h)], fill=color, width=lw)
        draw.line([(0, y), (w, y)], fill=color, width=lw)

        if is_major:
            label = f"{frac:.1f}"
            draw.rectangle([x + 2, 4, x + 40, 26], fill=(255, 255, 255, 210))
            draw.text((x + 5, 6), label, fill=(185, 28, 28, 255), font=font)
            draw.rectangle([4, y + 2, 42, y + 24], fill=(255, 255, 255, 210))
            draw.text((7, y + 4), label, fill=(185, 28, 28, 255), font=font)

    return Image.alpha_composite(out, overlay).convert("RGB")


def whiten_background(img: Image.Image, threshold: int = 238, sat_tol: int = 16) -> Image.Image:
    """Snap near-white / off-white scan paper pixels to pure white (#FFFFFF)."""
    rgb = img.convert("RGB")
    px = rgb.load()
    w, h = rgb.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r >= threshold and g >= threshold and b >= threshold:
                if max(r, g, b) - min(r, g, b) <= sat_tol:
                    px[x, y] = (255, 255, 255)
    return rgb


def make_white_transparent(img: Image.Image, threshold: int = 245) -> Image.Image:
    """Convert pure white background to alpha=0 with soft edge feathering."""
    rgba = img.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            lum = (r + g + b) // 3
            sat = max(r, g, b) - min(r, g, b)
            if lum >= threshold and sat <= 12:
                px[x, y] = (255, 255, 255, 0)
            elif lum >= threshold - 18 and sat <= 14:
                alpha = int(255 * (threshold - lum) / 18)
                px[x, y] = (r, g, b, max(0, min(255, alpha)))
    return rgba


def trim_margins(img: Image.Image, pad: int = 16, bg_thresh: int = 248) -> Image.Image:
    """Trim uniform white/transparent margins while preserving clean padding."""
    w, h = img.size
    if img.mode == "RGBA":
        alpha = img.getchannel("A")
        bbox = alpha.getbbox()
    else:
        gray = img.convert("L")
        mask = gray.point(lambda p: 255 if p < bg_thresh else 0)
        bbox = mask.getbbox()

    if not bbox:
        return img
    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(w, bbox[2] + pad)
    y1 = min(h, bbox[3] + pad)
    return img.crop((x0, y0, x1, y1))


def extract_figure(
    pdf_path: str,
    page_1idx: int,
    crop_box: tuple[float, float, float, float],
    out_path: str,
    dpi: int = 360,
    whiten: bool = True,
    transparent: bool = False,
    trim: bool = True,
    pad: int = 16,
) -> tuple[int, int]:
    """Extract, clean, trim, and save a PDF figure region."""
    x0, y0, x1, y1 = crop_box
    if not (0.0 <= x0 < x1 <= 1.0 and 0.0 <= y0 < y1 <= 1.0):
        raise ValueError(f"Invalid normalized crop box: {crop_box}")

    page_img = render_pdf_page(pdf_path, page_1idx, dpi=dpi)
    pw, ph = page_img.size
    cropped = page_img.crop((int(pw * x0), int(ph * y0), int(pw * x1), int(ph * y1)))

    if whiten:
        cropped = whiten_background(cropped)
    if transparent:
        cropped = make_white_transparent(cropped)
    if trim:
        cropped = trim_margins(cropped, pad=pad)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    cropped.save(out_path, "PNG", dpi=(dpi, dpi))
    return cropped.size


def parse_crop(raw: str) -> tuple[float, float, float, float]:
    parts = [float(p.strip()) for p in raw.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("Crop must be 4 comma-separated floats: x0,y0,x1,y1")
    return parts[0], parts[1], parts[2], parts[3]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Hematology Deck Studio v5.0 — Lossless 360-DPI PDF Figure Extractor"
    )
    parser.add_argument("pdf", help="Path to source clinical paper PDF")
    parser.add_argument("--page", type=int, required=True, help="1-indexed PDF page number")
    parser.add_argument(
        "--inspect",
        action="store_true",
        help="Render full page at 150 DPI with 0.0-1.0 coordinate grid to locate figure bounds",
    )
    parser.add_argument(
        "--crop",
        type=parse_crop,
        default=None,
        help="Normalized crop box x0,y0,x1,y1 (e.g. 0.06,0.12,0.94,0.52)",
    )
    parser.add_argument("--out", required=True, help="Output PNG path")
    parser.add_argument("--dpi", type=int, default=360, help="Render DPI for crop (default: 360)")
    parser.add_argument(
        "--no-whiten", action="store_true", help="Disable near-white background whitening"
    )
    parser.add_argument(
        "--transparent", action="store_true", help="Make white background transparent (RGBA)"
    )
    parser.add_argument("--no-trim", action="store_true", help="Disable automatic margin trimming")
    parser.add_argument("--pad", type=int, default=16, help="Trim padding in pixels (default: 16)")
    args = parser.parse_args()

    if not os.path.exists(args.pdf):
        print(f"ERROR: PDF not found: {args.pdf}", file=sys.stderr)
        return 1

    if args.inspect:
        page_img = render_pdf_page(args.pdf, args.page, dpi=150)
        grid_img = draw_inspection_grid(page_img)
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        grid_img.save(args.out, "PNG")
        print(f"INSPECT GRID SAVED: {args.out} ({grid_img.size[0]}x{grid_img.size[1]}px)")
        return 0

    crop_box = args.crop if args.crop is not None else (0.0, 0.0, 1.0, 1.0)
    w, h = extract_figure(
        pdf_path=args.pdf,
        page_1idx=args.page,
        crop_box=crop_box,
        out_path=args.out,
        dpi=args.dpi,
        whiten=not args.no_whiten,
        transparent=args.transparent,
        trim=not args.no_trim,
        pad=args.pad,
    )
    print(f"FIGURE EXTRACTED: {args.out} ({w}x{h}px @ {args.dpi} DPI)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
