#!/usr/bin/env python3
"""Build the product catalogue block in index.html.

Edit CATALOGUE below, then run:   python3 source/build_catalogue.py
The script rewrites everything between <!-- catalogue:start --> and
<!-- catalogue:end --> in index.html. No dependencies.

Content rules for this catalogue (agreed 2026-12-04):
- The product range follows the standard Bangladesh jute trade, with
  gftcl.com (The Golden Fibre Trade Centre Ltd.) used as a *reference*
  for which qualities exist. Nothing is copied from it: no photos, no
  wording, no claims about supply capacity, certificates or MOQ.
- Numbers appear only for standard trade specifications. Everything else
  is "to order" and confirmed in the quotation.
- Photos are Nahar's own (assets/img/products). Categories without a
  photo get a drawn illustration, never a stand-in photo.
"""
import html
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
IMG = "assets/img/products/"

# ---------------------------------------------------------------------------
# media: (file, alt, css for absolute placement inside the 4:3 tile)
# items: id (anchor, "p-…"), name, desc, specs [(label, value)],
#        variants [label] (each becomes its own enquiry line: "<name> – <label>"),
#        thumb (image file) for items photographed by Nahar.
# ---------------------------------------------------------------------------
CATALOGUE = [
    {
        "id": "sacking", "tab": "Sacking", "title": "Sacking bags & cloth",
        "intro": "Heavy, tightly woven jute sacks for grain, sugar, coffee, cocoa, cotton seed and other agricultural "
                 "commodities, in standard trade qualities or cut to your size.",
        "media": [("striped-sacking.webp", "Folded jute sacking cloth with three blue stripes",
                   "left:50%;top:52%;height:84%")],
        "items": [
            {"id": "p-sacking", "name": "Sacking cloth", "thumb": "striped-sacking.webp",
             "desc": "Heavy twill-woven jute cloth, plain or with the classic blue stripes, by the roll or bale for making up sacks."},
            {"id": "p-b-twill", "name": "Standard B. Twill bag",
             "desc": "The classic three-stripe sack for heavy bulk commodities such as grain, coffee, cocoa and cashew.",
             "specs": [("Capacity", "90 kg"), ("Size", "44″ × 26.5″"), ("Weight", "2.25 lb"), ("Porter × shot", "6 × 8")]},
            {"id": "p-l-twill", "name": "Standard L. Twill bag",
             "desc": "A lighter twill sack for grain and general produce."},
            {"id": "p-cees", "name": "Standard Cees bags",
             "desc": "Plain sacking bags for bulk agricultural goods, in heavy and light weights.",
             "variants": ["Heavy Cees", "Light Cees"]},
            {"id": "p-dw-fb", "name": "Standard DW Flour Bag",
             "desc": "A double-warp sack, traditionally used for flour and other fine goods."},
            {"id": "p-binola", "name": "Standard Binola bag",
             "desc": "The traditional sack for cotton seed (binola)."},
            {"id": "p-sugar-twill", "name": "Sugar Twill bag",
             "desc": "A twill sack made for packing sugar."},
            {"id": "p-cut-size", "name": "Cut-size bags",
             "desc": "Standard qualities made up in a smaller bag size.",
             "variants": ["B. Twill", "Binola", "DW Flour Bag"]},
            {"id": "p-coffee-bag", "name": "Coffee bags",
             "desc": "Breathable sacks for green coffee beans, in the 60 kg export class.",
             "specs": [("Capacity", "60 kg")]},
            {"id": "p-produce-bags", "name": "Rice, potato & sand bags",
             "desc": "Everyday sacks for rice and potatoes, and sand bags for flood defence and building sites.",
             "variants": ["Rice bag", "Potato bag", "Sand bag"]},
        ],
    },
    {
        "id": "hessian", "tab": "Hessian", "title": "Hessian cloth & bags",
        "intro": "Lighter plain-weave jute fabric for wrapping, packing, lining, upholstery and covering: by the roll "
                 "or bale, cut into ribbon, dyed, or made up into bags and packs.",
        "media": [("hessian-ribbon.webp", "Roll of natural hessian ribbon", "left:34%;top:52%;height:72%"),
                  ("dyed-hessian-roll.webp", "Roll of royal blue dyed hessian", "left:70%;top:48%;height:64%")],
        "items": [
            {"id": "p-hessian-cloth", "name": "Hessian cloth",
             "desc": "Plain-weave jute cloth by width and weight. Weight is ounces per yard on a 40″ width basis, unless "
                     "marked /45″.",
             "variants": ["40″ · 9 oz", "40″ · 10 oz", "44″ · 6.5 oz", "45″ · 6.5 oz", "45″ · 7 oz", "45″ · 7.5 oz",
                          "45″ · 9 oz/45″", "45″ · 10 oz", "45″ · 11 oz/45″", "48″ · 7 oz", "54″ · 9 oz",
                          "54″ · 10 oz", "60″ · 9 oz", "60″ · 10 oz", "72″ · 9 oz"]},
            {"id": "p-hessian-ribbon", "name": "Hessian ribbon rolls", "thumb": "hessian-ribbon.webp",
             "desc": "Natural hessian cut into neat rolls for gift and floral wrap, tree wrap, events and crafts.",
             "specs": [("Width & length", "to order")]},
            {"id": "p-dyed-hessian", "name": "Dyed hessian rolls", "thumb": "dyed-hessian-roll.webp",
             "desc": "The same strong hessian in solid colours for décor, display and packaging. Shown in royal blue.",
             "specs": [("Colour", "on request")]},
            {"id": "p-hessian-bags", "name": "Hessian bags",
             "desc": "Made-up hessian bags for lighter goods, retail packing and promotion."},
            {"id": "p-packs", "name": "Cotton & wool packs",
             "desc": "Large hessian packs that wrap and protect baled cotton or wool in transit.",
             "variants": ["Cotton pack", "Wool pack"]},
            {"id": "p-hessian-sand-bags", "name": "Hessian sand bags",
             "desc": "For flood defence, erosion control and building sites."},
        ],
    },
    {
        "id": "yarn", "tab": "Yarn & rope", "title": "Yarn, twine & rope",
        "intro": "Spun jute yarn by count and ply, plus twine and rope. Count is the weight in pounds of one spyndle "
                 "(14,400 yards) of yarn, so a higher count means a thicker yarn.",
        "media": [("jute-rope.webp", "Three-strand twisted jute rope with red capped ends", "left:24%;top:50%;height:86%"),
                  ("jute-yarn-spool.webp", "Spool of natural jute yarn", "left:66%;top:32%;width:56%"),
                  ("jute-twine-ball.webp", "Ball of natural jute twine", "left:66%;top:72%;height:34%")],
        "items": [
            {"id": "p-jute-yarn", "name": "Jute yarn",
             "desc": "For weaving, carpet backing, twine making and handicrafts. Sacking (SK), hessian (HSN) and "
                     "carpet-backing (CB) qualities, on spools, in hanks or as balls.",
             "variants": ["6 lbs · 1 ply", "8 lbs · 1 ply", "9 lbs · 1 ply", "10 lbs · 1 ply", "12 lbs · 1 ply",
                          "13 lbs · 1 ply", "14 lbs · 1 ply", "16 lbs · 1–3 ply", "18 lbs · 1–3 ply",
                          "20 lbs · 1–3 ply", "22 lbs · 1 ply", "24 lbs · 1–3 ply", "26 lbs · 1–3 ply",
                          "28 lbs · 1–5 ply", "30 lbs · 1–3 ply", "32 lbs · 1–3 ply", "36 lbs · 1 ply",
                          "38 lbs · 1–3 ply", "96 lbs · 1 ply"]},
            {"id": "p-yarn-spool", "name": "Jute yarn spools", "thumb": "jute-yarn-spool.webp",
             "desc": "Evenly spun yarn wound on spools, for weaving, binding and baling.",
             "specs": [("Ply, count & spool weight", "to order")]},
            {"id": "p-twine-ball", "name": "Jute twine balls", "thumb": "jute-twine-ball.webp",
             "desc": "Hand-friendly balls of natural twine for tying, bundling, parcels and the garden.",
             "specs": [("Ply, ball weight & labelling", "to order")]},
            {"id": "p-rope", "name": "Twisted jute rope", "thumb": "jute-rope.webp",
             "desc": "Three-strand twisted rope with capped ends: strong, easy to grip and naturally biodegradable.",
             "specs": [("Diameter & length", "to order")]},
        ],
    },
    {
        "id": "raw", "tab": "Raw jute", "title": "Raw jute",
        "intro": "Graded, naturally water-retted fibre for spinning mills, twine makers and blenders, as long fibre "
                 "or as cuttings.",
        "illustration": "hank",
        "items": [
            {"id": "p-bangla-tossa", "name": "Bangla Tossa",
             "desc": "Strong, golden tossa fibre, the usual choice for yarn and twine.",
             "specs": [("Grades", "BTC · BTD · BTE · BTR")]},
            {"id": "p-bangla-white", "name": "Bangla White",
             "desc": "Paler white jute fibre for spinning and blending.",
             "specs": [("Grades", "on request")]},
            {"id": "p-meshta", "name": "Meshta",
             "desc": "Mesta, a coarser jute-like bast fibre, for rope, sacking and blends."},
            {"id": "p-cuttings", "name": "Cuttings",
             "desc": "The harder root ends cut from long fibre: an economical choice for coarse yarn and blending.",
             "variants": ["Bangla Tossa", "Bangla White", "Meshta"]},
        ],
    },
    {
        "id": "processed", "tab": "Processed", "title": "Processed jute",
        "intro": "Semi-processed fibre, ready to feed straight into spinning, rope-making and blending lines.",
        "illustration": "sliver",
        "items": [
            {"id": "p-cut-to-length", "name": "Cut-to-length fibre",
             "desc": "Fibre cut to uniform staple lengths for consistent feeding and blending.",
             "specs": [("Length", "to order")]},
            {"id": "p-carded-sliver", "name": "Carded sliver",
             "desc": "Carded fibre drawn into a continuous sliver, ready for spinning.",
             "variants": ["Cut", "Uncut", "Rolls"]},
        ],
    },
]

FOOTNOTE = ("Specifications are standard trade qualities. Final specification, packing, quantity and price are "
            "confirmed in your quotation.")


# ---------------------------------------------------------------------------
# illustrations (drawn, so nobody mistakes them for product photos)
# ---------------------------------------------------------------------------
def hank_svg():
    rnd = random.Random(7)
    paths = []
    for i in range(22):
        t = i / 21
        y_end_l = 34 + t * 92 + rnd.uniform(-3, 3)
        y_end_r = 30 + t * 100 + rnd.uniform(-3, 3)
        y_mid = 74 + (t - 0.5) * 14
        sag = rnd.uniform(-4, 4)
        paths.append(
            f'<path d="M14 {y_end_l:.1f}C52 {y_end_l + sag:.1f} 72 {y_mid:.1f} 100 {y_mid:.1f}'
            f'S150 {y_end_r - sag:.1f} 186 {y_end_r:.1f}"/>')
    return (
        '<svg class="cat-illustration" viewBox="0 0 200 150" aria-hidden="true">'
        '<g fill="none" stroke="#C4934F" stroke-width="1.6" stroke-linecap="round" opacity=".9">'
        + "".join(paths) +
        '</g><rect x="91" y="62" width="7" height="25" rx="2" fill="#7A5424"/>'
        '<rect x="102" y="62" width="7" height="25" rx="2" fill="#7A5424"/></svg>')


def sliver_svg():
    # coil ends on its right-hand side (angle 6π), where the spiral is heading
    # straight down, so the free end peels away to the right without crossing it
    pts = []
    turns = 6 * math.pi
    for k in range(0, 601):
        a = k / 600 * turns
        r = 4 + a * 2.6
        pts.append((72 + r * math.cos(a), 70 + r * math.sin(a)))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    ex, ey = pts[-1]
    tail = f"M{ex:.1f} {ey:.1f} C{ex:.1f} {ey + 30:.1f} {ex + 26:.1f} {ey + 40:.1f} 192 {ey + 36:.1f}"
    return (
        '<svg class="cat-illustration" viewBox="0 0 200 150" aria-hidden="true">'
        '<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="{d}" stroke="#D9B47C" stroke-width="7"/>'
        f'<path d="{tail}" stroke="#D9B47C" stroke-width="7"/>'
        f'<path d="{d}" stroke="#A97A3D" stroke-width="1.2" stroke-dasharray="2 5" opacity=".8"/>'
        f'<path d="{tail}" stroke="#A97A3D" stroke-width="1.2" stroke-dasharray="2 5" opacity=".8"/>'
        '</g></svg>')


ILLUSTRATIONS = {"hank": hank_svg, "sliver": sliver_svg}

# ---------------------------------------------------------------------------
e = html.escape


def add_button(label, enquiry_name):
    return (f'<button class="add-btn" type="button" data-add="{e(enquiry_name)}" aria-pressed="false" '
            f'aria-label="Add {e(enquiry_name)} to your enquiry">'
            '<span class="chip-ic" aria-hidden="true"><svg class="icon i-plus"><use href="#i-plus"/></svg>'
            '<svg class="icon i-check"><use href="#i-check"/></svg></span>'
            f'<span class="add-label" data-off="{e(label)}" data-on="Added">{e(label)}</span></button>')


def render_item(item):
    out = [f'<li class="cat-item" id="{item["id"]}">']
    if item.get("thumb"):
        out.append(f'<span class="cat-thumb"><img src="{IMG}{item["thumb"]}" alt="" loading="lazy"></span>')
    out.append('<div class="cat-item-main">')
    out.append(f'<h4>{e(item["name"])}</h4><p>{e(item["desc"])}</p>')
    if item.get("specs"):
        out.append('<dl class="specs">' + "".join(
            f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in item["specs"]) + '</dl>')
    if item.get("variants"):
        out.append(f'<div class="variants" role="group" aria-label="{e(item["name"])} options">' + "".join(
            f'<button class="variant" type="button" data-add="{e(item["name"] + " – " + v)}" aria-pressed="false">'
            f'{e(v)}</button>' for v in item["variants"]) + '</div>')
    out.append('</div>')
    if not item.get("variants"):
        out.append(add_button("Add", item["name"]))
    out.append('</li>')
    return "".join(out)


def render_media(cat):
    if cat.get("illustration"):
        inner = ILLUSTRATIONS[cat["illustration"]]()
    else:
        inner = "".join(
            f'<img src="{IMG}{f}" alt="{e(alt)}" loading="lazy" style="{css}">' for f, alt, css in cat["media"])
    return f'<div class="cat-media">{inner}</div>'


def render():
    tabs = "".join(
        f'<button class="tab" type="button" role="tab" id="tab-{c["id"]}" aria-controls="cat-{c["id"]}" '
        f'aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(c["tab"])}</button>'
        for i, c in enumerate(CATALOGUE))
    tabs_clone = "".join(f'<span class="tab">{e(c["tab"])}</span>' for c in CATALOGUE)
    panels = []
    for c in CATALOGUE:
        count = sum(len(i.get("variants") or [None]) for i in c["items"])
        panels.append(
            f'<div class="cat-panel" id="cat-{c["id"]}" role="tabpanel" aria-labelledby="tab-{c["id"]}" tabindex="-1">'
            f'<div class="cat-aside">{render_media(c)}'
            f'<h3>{e(c["title"])}</h3><p>{e(c["intro"])}</p>'
            f'<p class="cat-count">{len(c["items"])} products · {count} options</p></div>'
            f'<ul class="cat-list">{"".join(render_item(i) for i in c["items"])}</ul></div>')
    return (
        '<!-- catalogue:start (generated by source/build_catalogue.py — edit the data there, not here) -->\n'
        '        <div class="catalogue" data-catalogue data-reveal>\n'
        '          <div class="tabs-scroll"><div class="tabs" role="tablist" aria-label="Product categories">'
        f'{tabs}<div class="tabs-active" aria-hidden="true" data-tabs-active>{tabs_clone}</div></div></div>\n'
        f'          {"".join(panels)}\n'
        f'          <p class="cat-footnote">{e(FOOTNOTE)}</p>\n'
        '        </div>\n'
        '        <!-- catalogue:end -->')


def main():
    src = INDEX.read_text(encoding="utf-8")
    pattern = re.compile(r"<!-- catalogue:start.*?<!-- catalogue:end -->", re.S)
    if not pattern.search(src):
        raise SystemExit("catalogue markers not found in index.html")
    INDEX.write_text(pattern.sub(lambda _: render(), src, count=1), encoding="utf-8")
    n = sum(len(c["items"]) for c in CATALOGUE)
    print(f"catalogue written: {len(CATALOGUE)} categories, {n} products")


if __name__ == "__main__":
    main()
