#!/usr/bin/env python3
"""Make the site's logo assets from source/brand/logo-original.png (supplied 2026-12-07).

Masters (source/brand/, transparent PNG): logo-full.png (stacked: emblem, wordmark,
tagline), logo-horizontal.png (emblem left + wordmark right), logo-mark.png (emblem).
Web assets (assets/img/brand/): logo-header.webp, logo-footer.webp, logo-mark-sm.webp,
  favicon-32.png, favicon-180.png (apple-touch-icon), favicon.svg (wraps the 64px PNG)
  ../og-image.jpg      1200x630 share card with the full logo
Background (#F7F7F7) is removed by flood-filling from the edges, so light areas
inside the artwork (the globe's white sea) stay opaque.
Needs NumPy, OpenCV and Pillow.
"""
import base64
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / "source/brand/logo-original.png"
OUT = ROOT / "assets/img/brand"
OUT.mkdir(parents=True, exist_ok=True)

im = cv2.imread(str(SRC))
h, w = im.shape[:2]
bg = np.array([247, 247, 247])
dist = np.abs(im.astype(int) - bg).max(axis=2)
# background = edge-connected pixels close to the bg colour
near = (dist < 14).astype(np.uint8)
mask = np.zeros((h + 2, w + 2), np.uint8)
filled = near.copy()
for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
    cv2.floodFill(filled, mask, seed, 2)
bgmask = filled == 2
# soft edge: alpha ramps with distance from bg colour on the boundary
alpha = np.where(bgmask, np.clip((dist - 3) / 11.0, 0, 1), 1.0)
alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), 0.6)
alpha[~cv2.dilate((~bgmask).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)] = 0
# un-premultiply the light background out of edge pixels
a3 = np.clip(alpha, 1e-3, 1)[..., None]
rgb = np.clip((im.astype(np.float32) - bg * (1 - a3)) / a3, 0, 255)
rgb = np.where(alpha[..., None] > 0.999, im, rgb)
rgba = np.dstack([rgb[..., ::-1], alpha * 255]).astype(np.uint8)
full = Image.fromarray(rgba, "RGBA")


def crop(box, pad=6):
    x0, y0, x1, y1 = box
    return full.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))


def trim(img):
    return img.crop(img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())


logo_full = trim(full)
emblem = trim(crop((234, 96, 1254, 556)))
wordmark = trim(crop((124, 576, 1412, 810)))
tagline = trim(crop((344, 830, 1196, 889)))
n_letter = trim(crop((500, 96, 960, 492), pad=0))

MASTER = ROOT / "source/brand"
logo_full.save(MASTER / "logo-full.png", optimize=True)
emblem.save(MASTER / "logo-mark.png", optimize=True)

# horizontal lockup: emblem height H, wordmark 52% of H, vertically centred, gap 6% of H
H = 300
em = emblem.resize((round(emblem.width * H / emblem.height), H), Image.LANCZOS)
wh = round(H * 0.56)
wm = wordmark.resize((round(wordmark.width * wh / wordmark.height), wh), Image.LANCZOS)
gap = round(H * 0.08)
hz = Image.new("RGBA", (em.width + gap + wm.width, H), (0, 0, 0, 0))
hz.paste(em, (0, 0), em)
hz.paste(wm, (em.width + gap, (H - wh) // 2 + round(H * 0.04)), wm)
hz.save(MASTER / "logo-horizontal.png", optimize=True)


def icon(size, bg_col):
    canvas = Image.new("RGBA", (size, size), bg_col)
    s = round(size * 0.86)
    n = n_letter.copy(); n.thumbnail((s, s), Image.LANCZOS)
    canvas.paste(n, ((size - n.width) // 2, (size - n.height) // 2), n)
    return canvas


icon(32, (0, 0, 0, 0)).save(OUT / "favicon-32.png")
icon(180, (255, 255, 255, 255)).convert("RGB").save(OUT / "favicon-180.png")
icon(64, (0, 0, 0, 0)).save(OUT / "favicon-64.png")
b64 = base64.b64encode((OUT / "favicon-64.png").read_bytes()).decode()
(ROOT / "assets/img/favicon.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 64 64">'
    f'<image width="64" height="64" xlink:href="data:image/png;base64,{b64}"/></svg>\n')

# share card
og = Image.new("RGB", (1200, 630), (247, 245, 239))
lf = logo_full.copy(); lf.thumbnail((900, 520), Image.LANCZOS)
og.paste(lf, ((1200 - lf.width) // 2, (630 - lf.height) // 2), lf)
og.save(ROOT / "assets/img/og-image.jpg", quality=88)


# web sizes (2x the CSS display size), WebP with alpha
for name, src_img, width in [("logo-header", hz, 640), ("logo-footer", logo_full, 520), ("logo-mark-sm", emblem, 400)]:
    im2 = src_img.resize((width, round(src_img.height * width / src_img.width)), Image.LANCZOS)
    im2.save(OUT / f"{name}.webp", quality=90, method=6)
    print(name, im2.size, (OUT / f"{name}.webp").stat().st_size // 1024, "KB")
