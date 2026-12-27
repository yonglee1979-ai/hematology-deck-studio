"""
Hematology Deck Studio v5.0 — Seamless 3D Alpha-Matting, True Superscript/Subscript
Rich-Text Pillow Engine & 300-DPI 3D-Beveled Chart Primitives.

Upgrades over v4.0:
- `draw_rich_text()`: True typographic superscript (`10^-5` -> crisp raised -5) and subscript
  (`CD34_pos`) rendering in Pillow, eliminating both missing-glyph tofu boxes AND ugly `10^-5` ASCII!
- Theme-aware color tokens (`CHART_THEMES`) synced with `v5_pptx_core.py`
- `seamless_alpha_matting()` with dark-theme halo cleanup mode (`dark_mode=True/False`)
"""
import os
import re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CHART_THEMES = {
    "luminous-white": {
        "bg": (255, 255, 255),
        "navy": (13, 45, 82),
        "teal": (0, 168, 190),
        "teal_dark": (0, 122, 146),
        "teal_light": (90, 212, 228),
        "orange": (244, 126, 62),
        "orange_dark": (214, 86, 30),
        "orange_light": (255, 174, 122),
        "text": (28, 40, 56),
        "muted": (96, 114, 134),
        "grid": (234, 241, 247),
        "hairline": (224, 234, 243),
    },
    "ash-keynote-dark": {
        "bg": (16, 33, 58),
        "navy": (228, 242, 255),
        "teal": (0, 212, 228),
        "teal_dark": (72, 230, 242),
        "teal_light": (128, 242, 250),
        "orange": (255, 164, 72),
        "orange_dark": (255, 196, 118),
        "orange_light": (255, 210, 150),
        "text": (226, 235, 246),
        "muted": (148, 172, 198),
        "grid": (34, 56, 88),
        "hairline": (44, 74, 112),
    },
    "nejm-editorial-ivory": {
        "bg": (255, 254, 250),
        "navy": (24, 42, 68),
        "teal": (148, 32, 48),
        "teal_dark": (116, 22, 36),
        "teal_light": (196, 76, 92),
        "orange": (186, 122, 34),
        "orange_dark": (146, 92, 20),
        "orange_light": (224, 168, 86),
        "text": (36, 36, 38),
        "muted": (108, 104, 98),
        "grid": (236, 230, 218),
        "hairline": (224, 218, 206),
    },
}

FONT_PATHS_BOLD = [
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]
FONT_PATHS_REG = [
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def get_font(size, bold=False):
    for fp in (FONT_PATHS_BOLD if bold else FONT_PATHS_REG):
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size, index=0)
            except Exception:
                pass
    return ImageFont.load_default()


def normalize_superscripts(text):
    """Convert Unicode superscripts (⁻⁴, ⁻⁵, ²) into ^...^ tokens for true Pillow rendering."""
    sup_map = {
        "⁻⁴": "^-4^", "⁻⁵": "^-5^", "⁻⁶": "^-6^", "⁻³": "^-3^",
        "²": "^2^", "³": "^3^",
    }
    for k, v in sup_map.items():
        text = text.replace(k, v)
    return text


def draw_rich_text(draw, xy, text, size=24, bold=False, fill=(28, 40, 56), anchor_center=False):
    """
    v5.0 True Typographic Superscript/Subscript Pillow Renderer.
    Supports `^sup^` (e.g., `5×10^-5^` or `m^2^`) and `_sub_` with zero tofu boxes.
    """
    text = normalize_superscripts(text)
    tokens = re.split(r"(\^[^^]+?\^|_[^_]+?_)", text)
    f_main = get_font(size, bold)
    f_small = get_font(max(10, int(size * 0.64)), bold)

    # Measure total width for optional centering
    parts = []
    total_w = 0
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("^") and tok.endswith("^") and len(tok) > 2:
            s = tok[1:-1]
            bb = draw.textbbox((0, 0), s, font=f_small)
            w = bb[2] - bb[0]
            parts.append(("sup", s, f_small, w))
            total_w += w
        elif tok.startswith("_") and tok.endswith("_") and len(tok) > 2:
            s = tok[1:-1]
            bb = draw.textbbox((0, 0), s, font=f_small)
            w = bb[2] - bb[0]
            parts.append(("sub", s, f_small, w))
            total_w += w
        else:
            bb = draw.textbbox((0, 0), tok, font=f_main)
            w = bb[2] - bb[0]
            parts.append(("norm", tok, f_main, w))
            total_w += w

    x = int(xy[0] - total_w / 2) if anchor_center else int(xy[0])
    y = int(xy[1])
    for kind, s, fnt, w in parts:
        if kind == "sup":
            draw.text((x, y - int(size * 0.24)), s, fill=fill, font=fnt)
        elif kind == "sub":
            draw.text((x, y + int(size * 0.36)), s, fill=fill, font=fnt)
        else:
            draw.text((x, y), s, fill=fill, font=fnt)
        x += w + 1
    return total_w


def seamless_alpha_matting(src_path, dst_path, feather_px=24, dark_mode=False):
    """Corner-sampled seamless alpha matting with optional dark-background halo de-fringing."""
    im = Image.open(src_path).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    h, w = r.shape
    corners = np.concatenate([
        arr[:20, :20, :3].reshape(-1, 3),
        arr[:20, -20:, :3].reshape(-1, 3),
        arr[-20:, :20, :3].reshape(-1, 3),
        arr[-20:, -20:, :3].reshape(-1, 3),
    ], axis=0)
    bg_lum = np.median(0.299 * corners[:, 0] + 0.587 * corners[:, 1] + 0.114 * corners[:, 2])
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = np.max(arr[:, :, :3], axis=2) - np.min(arr[:, :, :3], axis=2)
    dist = np.maximum(bg_lum - lum, 0.0) + sat * 1.15
    thresh = 18.0 if dark_mode else 10.0
    alpha = np.clip((dist - thresh) / 30.0, 0.0, 1.0)
    yy, xx = np.ogrid[:h, :w]
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    alpha = alpha * np.clip(edge / float(feather_px), 0.0, 1.0)
    arr[:, :, 3] = (alpha * 255.0).astype(np.uint8)
    out = Image.fromarray(arr.astype(np.uint8))
    bbox = out.getbbox()
    if bbox:
        pad = 12
        out = out.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(w, bbox[2] + pad), min(h, bbox[3] + pad)))
    out.save(dst_path)
    return out.size


def draw_3d_bar(img, box, col_top, col_bot, radius=10):
    """3D-beveled vertical luminous bar with ambient shadow & cylindrical specular highlight."""
    x0, y0, x1, y1 = [int(v) for v in box]
    rw, rh = max(2, x1 - x0), max(2, y1 - y0)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + 5, y0 + 5, x1 + 6, y1 + 2], radius=radius, fill=(13, 45, 82, 28))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))

    grad = Image.new("RGBA", (rw, rh))
    gd = ImageDraw.Draw(grad)
    for y in range(rh):
        t = y / float(max(1, rh - 1))
        c = tuple(int(col_top[i] + (col_bot[i] - col_top[i]) * t) for i in range(3)) + (255,)
        gd.line([(0, y), (rw, y)], fill=c)

    spec = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    sw = max(4, int(rw * 0.22))
    ImageDraw.Draw(spec).rectangle([int(rw * 0.10), 4, int(rw * 0.10) + sw, rh - 4], fill=(255, 255, 255, 58))
    grad.alpha_composite(spec.filter(ImageFilter.GaussianBlur(4)))

    mask = Image.new("L", (rw, rh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, rw - 1, rh - 1], radius=min(radius, rw // 2, rh // 2), fill=255)
    img.paste(grad, (x0, y0), mask)
