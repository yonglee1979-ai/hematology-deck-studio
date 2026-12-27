"""
Hematology Deck Studio v4.0 — Seamless 3D Alpha-Matting & 3D-Beveled Chart Primitives.
Eliminates gray bounding boxes on 3D illustrations and renders 300-DPI dimensional charts
with specular highlights and zero missing-glyph tofu boxes.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WHITE = (255, 255, 255)
NAVY = (13, 45, 82)
TEAL = (0, 168, 190)
TEAL_DARK = (0, 122, 146)
ORANGE = (244, 126, 62)
MUTED = (96, 114, 134)
HAIRLINE = (224, 234, 243)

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


def sanitize_chart_text(text):
    """Prevent macOS CJK font missing-glyph tofu boxes for rare Unicode superscripts."""
    repl = {
        "⁻⁴": "^-4", "⁻⁵": "^-5", "⁻⁶": "^-6",
        "×": "x", "≤": "<=", "≥": ">=",
    }
    for k, v in repl.items():
        text = text.replace(k, v)
    return text


def seamless_alpha_matting(src_path, dst_path, feather_px=24):
    """Corner-sampled seamless alpha matting with saturation preservation & edge feathering."""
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
    alpha = np.clip((dist - 10.0) / 30.0, 0.0, 1.0)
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
    """3D-beveled vertical luminous bar with ambient shadow & vertical cylindrical specular highlight."""
    x0, y0, x1, y1 = [int(v) for v in box]
    rw, rh = max(2, x1 - x0), max(2, y1 - y0)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0 + 5, y0 + 5, x1 + 6, y1 + 2], radius=radius, fill=(13, 45, 82, 28))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(sh)

    grad = Image.new("RGBA", (rw, rh))
    gd = ImageDraw.Draw(grad)
    for y in range(rh):
        t = y / float(max(1, rh - 1))
        c = tuple(int(col_top[i] + (col_bot[i] - col_top[i]) * t) for i in range(3)) + (255,)
        gd.line([(0, y), (rw, y)], fill=c)

    spec = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    spd = ImageDraw.Draw(spec)
    sw = max(4, int(rw * 0.22))
    spd.rectangle([int(rw * 0.10), 4, int(rw * 0.10) + sw, rh - 4], fill=(255, 255, 255, 58))
    spec = spec.filter(ImageFilter.GaussianBlur(4))
    grad.alpha_composite(spec)

    mask = Image.new("L", (rw, rh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, rw - 1, rh - 1], radius=min(radius, rw // 2, rh // 2), fill=255)
    img.paste(grad, (x0, y0), mask)
