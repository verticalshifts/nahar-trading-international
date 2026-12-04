#!/usr/bin/env python3
"""Prepare catalogue photos supplied by The Golden Fibre Trade Centre Ltd. (GFTCL).

Nahar has GFTCL's permission to use these photos (user confirmed 2026-12-04);
the site credits GFTCL under the catalogue.

Usage:
  1. download the originals (URLs below) into a folder, named <name>.webp
  2. python3 source/catalogue_images.py <download-folder>
     -> writes assets/img/catalogue/<name>.webp, 800 x 600

Products on a white background are trimmed and centred with even padding, so every
product sits at a similar scale. Full-frame photos are centre-cropped to 4:3.
Needs Pillow, NumPy and OpenCV.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

BASE = "https://gftcl.com/wp-content/uploads/"
SOURCES = {  # name: (path under BASE, full-frame photo?)
    "b-twill": ("2025/04/4-Standard-B-Twill.webp", False),
    "l-twill": ("2025/04/7-Standard-L-Twill.webp", False),
    "heavy-cees": ("2025/04/6-Standard-Heavy-Cees.webp", False),
    "light-cees": ("2025/04/8-Standard-Light-Cees.webp", False),
    "dw-fb": ("2025/04/9-Standard-DW-FB.webp", False),
    "binola": ("2025/11/5-Standard-Binola.webp", False),
    "sugar-twill": ("2025/11/10-Sugar-Twill.webp", False),
    "cut-b-twill": ("2025/04/1-Cut-Size-B-Twill.webp", False),
    "cut-binola": ("2025/04/2-Cut-Size-Binola.webp", False),
    "cut-dw-fb": ("2025/04/3-Cut-Size-DW-FB.webp", False),
    "coffee-bag": ("2025/11/jute-coffee-bags.jpeg-1.webp", False),
    "rice-bag": ("2025/11/Jute-gunny-bags.jpeg.webp", False),
    "potato-bag": ("2025/11/Potato-Bag.webp", False),
    "sand-bag": ("2025/11/Sand-Bag.webp", False),
    "hessian-cloth": ("2025/04/Hessian-Cloth-60-10-oz-40.webp", True),
    "hessian-bag": ("2025/12/Jute-Hessian-Bag.webp", False),
    "cotton-pack": ("2025/12/Hessian-Cotton-Packs.webp", True),
    "wool-pack": ("2025/12/Hessian-Cloth-Wool-Pack.webp", False),
    "hessian-sand-bag": ("2025/12/Hessian-Sand-Bag.webp", False),
    "jute-yarn": ("2025/11/Jute-Yarn-Count-24-lbs-1-to-3-ply.webp", False),
    "bangla-tossa": ("2025/12/Bangla-Tossa.webp", False),
    "bangla-white": ("2025/12/Bangla-White.webp", True),
    "meshta": ("2025/12/Meshta.webp", True),
    "tossa-cutting": ("2025/12/Bangla-Tossa-Cutting.webp", False),
    "white-cutting": ("2025/12/Bangla-White-Cutting.webp", True),
    "meshta-cutting": ("2025/12/Meshta-Cutting.webp", True),
    "cut-to-length": ("2025/12/Cut-to-length.webp", False),
    "sliver-cut": ("2025/12/Carded_Sliver-Cut.webp", False),
    "sliver-uncut": ("2025/12/Carded_Sliver-uncut-.webp", False),
    "sliver-rolls": ("2025/12/Carded_Sliver-Rolls.webp", False),
}
W, H = 800, 600
OUT = Path(__file__).resolve().parent.parent / "assets" / "img" / "catalogue"


def on_white(im):
    """Trim the white margin, then centre on a white 4:3 canvas with even padding."""
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    mask = (cv2.GaussianBlur(gray, (5, 5), 0) < 242).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    ys, xs = np.where(mask > 0)
    if len(xs) == 0:
        return full_frame(im)
    crop = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    ch, cw = crop.shape[:2]
    pad = 0.09
    scale = min(W * (1 - 2 * pad) / cw, H * (1 - 2 * pad) / ch)
    crop = cv2.resize(crop, (max(1, round(cw * scale)), max(1, round(ch * scale))), interpolation=cv2.INTER_AREA)
    canvas = np.full((H, W, 3), 255, np.uint8)
    y0, x0 = (H - crop.shape[0]) // 2, (W - crop.shape[1]) // 2
    canvas[y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]] = crop
    return canvas


def full_frame(im):
    h, w = im.shape[:2]
    if w / h > W / H:
        nw = round(h * W / H); x0 = (w - nw) // 2; im = im[:, x0:x0 + nw]
    else:
        nh = round(w * H / W); y0 = (h - nh) // 2; im = im[y0:y0 + nh]
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)


def main(src_dir):
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (_, frame) in SOURCES.items():
        im = cv2.imread(str(Path(src_dir) / f"{name}.webp"), cv2.IMREAD_COLOR)
        if im is None:
            raise SystemExit(f"missing or unreadable: {name}.webp")
        out = full_frame(im) if frame else on_white(im)
        cv2.imwrite(str(OUT / f"{name}.webp"), out, [cv2.IMWRITE_WEBP_QUALITY, 80])
    print(f"wrote {len(SOURCES)} images to {OUT}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
