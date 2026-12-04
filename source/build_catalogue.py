#!/usr/bin/env python3
"""Build the product catalogue block in index.html.

Edit CATALOGUE below, then run:   python3 source/build_catalogue.py
The script rewrites everything between <!-- catalogue:start --> and
<!-- catalogue:end --> in index.html. No dependencies.

Content rules for this catalogue (agreed 2026-12-04):
- Photos: Nahar's own cut-outs ("cutout": assets/img/products) where Nahar has
  them; otherwise GFTCL's product photos ("photo": assets/img/catalogue), used
  with GFTCL's permission and credited under the catalogue. Prepare new GFTCL
  photos with source/catalogue_images.py.
- Wording is our own. No GFTCL claims about supply capacity, certificates,
  export markets or MOQ.
- Numbers appear only for standard trade specifications. Everything else is
  "to order" and confirmed in the quotation.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"

# item keys: id (anchor "p-…"), name, desc, photo (GFTCL file in assets/img/catalogue)
# or cutout (Nahar file in assets/img/products), alt, specs [(label, value)],
# variants [label] (each its own enquiry line "<name> – <label>"), wide (spans two columns)
CATALOGUE = [
    {
        "id": "sacking", "tab": "Sacking", "title": "Sacking bags & cloth",
        "intro": "Heavy, tightly woven jute sacks for grain, sugar, coffee, cocoa, cotton seed and other agricultural "
                 "commodities, in standard trade qualities or cut to your size.",
        "items": [
            {"id": "p-b-twill", "name": "Standard B. Twill bag", "photo": "b-twill",
             "alt": "Standard B. Twill jute sack with blue stripes",
             "desc": "The classic striped sack for heavy bulk commodities such as grain, coffee, cocoa and cashew.",
             "specs": [("Capacity", "90 kg"), ("Size", "44″ × 26.5″"), ("Weight", "2.25 lb"), ("Porter × shot", "6 × 8")]},
            {"id": "p-l-twill", "name": "Standard L. Twill bag", "photo": "l-twill",
             "alt": "Standard L. Twill jute sack",
             "desc": "A lighter twill sack for grain and general produce."},
            {"id": "p-heavy-cees", "name": "Standard Heavy Cees bag", "photo": "heavy-cees",
             "alt": "Heavy Cees jute sack with a green stripe",
             "desc": "A heavy sacking bag for bulk agricultural goods."},
            {"id": "p-light-cees", "name": "Standard Light Cees bag", "photo": "light-cees",
             "alt": "Light Cees jute sack with a green stripe",
             "desc": "A lighter Cees-quality sack for bulk agricultural goods."},
            {"id": "p-dw-fb", "name": "Standard DW Flour Bag", "photo": "dw-fb",
             "alt": "Double-warp jute flour bag",
             "desc": "A double-warp sack, traditionally used for flour and other fine goods."},
            {"id": "p-binola", "name": "Standard Binola bag", "photo": "binola",
             "alt": "Binola jute sack with blue stripes",
             "desc": "The traditional sack for cotton seed (binola)."},
            {"id": "p-sugar-twill", "name": "Sugar Twill bag", "photo": "sugar-twill",
             "alt": "Sugar Twill jute sack with a red stripe",
             "desc": "A twill sack made for packing sugar."},
            {"id": "p-cut-b-twill", "name": "Cut-size B. Twill bag", "photo": "cut-b-twill",
             "alt": "Cut-size B. Twill jute sack",
             "desc": "B. Twill quality made up in a smaller bag size."},
            {"id": "p-cut-binola", "name": "Cut-size Binola bag", "photo": "cut-binola",
             "alt": "Cut-size Binola jute sack",
             "desc": "Binola quality made up in a smaller bag size."},
            {"id": "p-cut-dw-fb", "name": "Cut-size DW Flour Bag", "photo": "cut-dw-fb",
             "alt": "Cut-size double-warp jute flour bag",
             "desc": "DW Flour Bag quality made up in a smaller bag size."},
            {"id": "p-coffee-bag", "name": "Coffee bag", "photo": "coffee-bag",
             "alt": "Jute coffee bag filled with coffee beans",
             "desc": "A breathable sack for green coffee beans, in the 60 kg export class.",
             "specs": [("Capacity", "60 kg")]},
            {"id": "p-rice-bag", "name": "Rice bag", "photo": "rice-bag",
             "alt": "Jute rice bag with a green stripe, filled",
             "desc": "A sturdy sack for milled rice and grain."},
            {"id": "p-potato-bag", "name": "Potato bag", "photo": "potato-bag",
             "alt": "Jute potato bag filled with potatoes",
             "desc": "A breathable sack for potatoes and other fresh produce."},
            {"id": "p-sand-bag", "name": "Sand bag", "photo": "sand-bag",
             "alt": "Filled jute sand bag",
             "desc": "A heavy sacking sand bag for flood defence and building sites."},
            {"id": "p-sacking", "name": "Sacking cloth", "cutout": "striped-sacking.webp",
             "alt": "Folded jute sacking cloth with three blue stripes",
             "desc": "Heavy twill-woven jute cloth, plain or with blue stripes, by the roll or bale for making up sacks."},
        ],
    },
    {
        "id": "hessian", "tab": "Hessian", "title": "Hessian cloth & bags",
        "intro": "Lighter plain-weave jute fabric for wrapping, packing, lining, upholstery and covering: by the roll "
                 "or bale, cut into ribbon, dyed, or made up into bags and packs.",
        "items": [
            {"id": "p-hessian-cloth", "name": "Hessian cloth", "photo": "hessian-cloth", "wide": True,
             "alt": "Close-up of natural plain-weave hessian cloth",
             "desc": "Plain-weave jute cloth by width and weight. Weight is ounces per yard on a 40″ width basis, unless "
                     "marked /45″. Pick the qualities you need.",
             "variants": ["40″ · 9 oz", "40″ · 10 oz", "44″ · 6.5 oz", "45″ · 6.5 oz", "45″ · 7 oz", "45″ · 7.5 oz",
                          "45″ · 9 oz/45″", "45″ · 10 oz", "45″ · 11 oz/45″", "48″ · 7 oz", "54″ · 9 oz",
                          "54″ · 10 oz", "60″ · 9 oz", "60″ · 10 oz", "72″ · 9 oz"]},
            {"id": "p-hessian-ribbon", "name": "Hessian ribbon roll", "cutout": "hessian-ribbon.webp",
             "alt": "Roll of natural hessian ribbon",
             "desc": "Natural hessian cut into neat rolls for gift and floral wrap, tree wrap, events and crafts.",
             "specs": [("Width & length", "to order")]},
            {"id": "p-dyed-hessian", "name": "Dyed hessian roll", "cutout": "dyed-hessian-roll.webp",
             "alt": "Roll of royal blue dyed hessian",
             "desc": "The same strong hessian in solid colours for décor, display and packaging. Shown in royal blue.",
             "specs": [("Colour", "on request")]},
            {"id": "p-hessian-bags", "name": "Hessian bag", "photo": "hessian-bag",
             "alt": "Hessian bag filled with cocoa beans",
             "desc": "Made-up hessian bags for lighter goods, retail packing and promotion."},
            {"id": "p-cotton-pack", "name": "Cotton pack", "photo": "cotton-pack",
             "alt": "Cotton bales wrapped in hessian packs",
             "desc": "A large hessian pack that wraps and protects baled cotton in transit."},
            {"id": "p-wool-pack", "name": "Wool pack", "photo": "wool-pack",
             "alt": "Hessian wool pack",
             "desc": "A large hessian pack for baled wool."},
            {"id": "p-hessian-sand-bags", "name": "Hessian sand bag", "photo": "hessian-sand-bag",
             "alt": "Stack of empty hessian sand bags with ties",
             "desc": "A lighter sand bag with ties, for flood defence, erosion control and building sites."},
        ],
    },
    {
        "id": "yarn", "tab": "Yarn & rope", "title": "Yarn, twine & rope",
        "intro": "Spun jute yarn by count and ply, plus twine and rope. Count is the weight in pounds of one spyndle "
                 "(14,400 yards) of yarn, so a higher count means a thicker yarn.",
        "items": [
            {"id": "p-yarn-spool", "name": "Jute yarn", "photo": "jute-yarn", "wide": True,
             "alt": "Spool of natural jute yarn",
             "desc": "For weaving, carpet backing, twine making and handicrafts. Sacking (SK), hessian (HSN) and "
                     "carpet-backing (CB) qualities, on spools, in hanks or as balls. Pick the counts you need.",
             "variants": ["6 lbs · 1 ply", "8 lbs · 1 ply", "9 lbs · 1 ply", "10 lbs · 1 ply", "12 lbs · 1 ply",
                          "13 lbs · 1 ply", "14 lbs · 1 ply", "16 lbs · 1–3 ply", "18 lbs · 1–3 ply",
                          "20 lbs · 1–3 ply", "22 lbs · 1 ply", "24 lbs · 1–3 ply", "26 lbs · 1–3 ply",
                          "28 lbs · 1–5 ply", "30 lbs · 1–3 ply", "32 lbs · 1–3 ply", "36 lbs · 1 ply",
                          "38 lbs · 1–3 ply", "96 lbs · 1 ply"]},
            {"id": "p-twine-ball", "name": "Jute twine ball", "cutout": "jute-twine-ball.webp",
             "alt": "Ball of natural jute twine",
             "desc": "Hand-friendly balls of natural twine for tying, bundling, parcels and the garden.",
             "specs": [("Ply & ball weight", "to order")]},
            {"id": "p-rope", "name": "Twisted jute rope", "cutout": "jute-rope.webp",
             "alt": "Three-strand twisted jute rope with red capped ends",
             "desc": "Three-strand twisted rope with capped ends: strong, easy to grip and naturally biodegradable.",
             "specs": [("Diameter & length", "to order")]},
        ],
    },
    {
        "id": "raw", "tab": "Raw jute", "title": "Raw jute",
        "intro": "Graded, naturally water-retted fibre for spinning mills, twine makers and blenders, as long fibre "
                 "or as cuttings.",
        "items": [
            {"id": "p-bangla-tossa", "name": "Bangla Tossa", "photo": "bangla-tossa",
             "alt": "Bundles of golden Bangla Tossa raw jute fibre",
             "desc": "Strong, golden tossa fibre, the usual choice for yarn and twine.",
             "specs": [("Grades", "BTC · BTD · BTE · BTR")]},
            {"id": "p-bangla-white", "name": "Bangla White", "photo": "bangla-white",
             "alt": "Pale Bangla White raw jute fibre",
             "desc": "Paler white jute fibre for spinning and blending.",
             "specs": [("Grades", "on request")]},
            {"id": "p-meshta", "name": "Meshta", "photo": "meshta",
             "alt": "Hanks of Meshta fibre",
             "desc": "Mesta, a coarser jute-like bast fibre, for rope, sacking and blends."},
            {"id": "p-tossa-cutting", "name": "Bangla Tossa cuttings", "photo": "tossa-cutting",
             "alt": "Pile of Bangla Tossa root cuttings",
             "desc": "The harder root ends cut from tossa fibre: an economical choice for coarse yarn and blending."},
            {"id": "p-white-cutting", "name": "Bangla White cuttings", "photo": "white-cutting",
             "alt": "Bangla White root cuttings",
             "desc": "Root-end cuttings of white jute for coarse yarn and blending."},
            {"id": "p-meshta-cutting", "name": "Meshta cuttings", "photo": "meshta-cutting",
             "alt": "Meshta root cuttings",
             "desc": "Root-end cuttings of meshta for coarse yarn and blending."},
        ],
    },
    {
        "id": "processed", "tab": "Processed", "title": "Processed jute",
        "intro": "Semi-processed fibre, ready to feed straight into spinning, rope-making and blending lines.",
        "items": [
            {"id": "p-cut-to-length", "name": "Cut-to-length fibre", "photo": "cut-to-length",
             "alt": "Pile of cut-to-length jute fibre",
             "desc": "Fibre cut to uniform staple lengths for consistent feeding and blending.",
             "specs": [("Length", "to order")]},
            {"id": "p-sliver-cut", "name": "Carded sliver, cut", "photo": "sliver-cut",
             "alt": "Length of cut carded jute sliver",
             "desc": "Carded fibre drawn into sliver and cut to length."},
            {"id": "p-sliver-uncut", "name": "Carded sliver, uncut", "photo": "sliver-uncut",
             "alt": "Loose uncut carded jute sliver",
             "desc": "Carded sliver supplied loose and uncut, ready for spinning."},
            {"id": "p-sliver-rolls", "name": "Carded sliver rolls", "photo": "sliver-rolls",
             "alt": "Roll of carded jute sliver",
             "desc": "Continuous carded sliver wound into rolls for easy handling."},
        ],
    },
]

FOOTNOTE = ("Specifications are standard trade qualities. Final specification, packing, quantity and price are "
            "confirmed in your quotation.")
CREDIT = ("Product photos of sacking bags, hessian cloth, bags and packs, jute yarn, and raw and processed jute: "
          "courtesy of The Golden Fibre Trade Centre Ltd. (GFTCL), used with permission.")

e = html.escape


def add_button(name):
    return (f'<button class="add-btn" type="button" data-add="{e(name)}" aria-pressed="false" '
            f'aria-label="Add {e(name)} to your enquiry">'
            '<span class="chip-ic" aria-hidden="true"><svg class="icon i-plus"><use href="#i-plus"/></svg>'
            '<svg class="icon i-check"><use href="#i-check"/></svg></span>'
            '<span class="add-label" data-off="Add" data-on="Added">Add</span></button>')


def render_media(item):
    alt = e(item.get("alt", item["name"]))
    if item.get("photo"):
        return (f'<div class="cat-card-media is-photo"><img src="assets/img/catalogue/{item["photo"]}.webp" '
                f'alt="{alt}" width="800" height="600" loading="lazy" decoding="async"></div>')
    return (f'<div class="cat-card-media is-cutout"><img src="assets/img/products/{item["cutout"]}" '
            f'alt="{alt}" loading="lazy" decoding="async"></div>')


def render_item(item):
    cls = "cat-card is-wide" if item.get("wide") else "cat-card"
    out = [f'<li class="{cls}" id="{item["id"]}">', render_media(item), '<div class="cat-card-body">',
           f'<h4>{e(item["name"])}</h4><p>{e(item["desc"])}</p>']
    if item.get("specs"):
        out.append('<dl class="specs">' + "".join(
            f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in item["specs"]) + '</dl>')
    if item.get("variants"):
        out.append(f'<div class="variants" role="group" aria-label="{e(item["name"])} options">' + "".join(
            f'<button class="variant" type="button" data-add="{e(item["name"] + " – " + v)}" aria-pressed="false">'
            f'{e(v)}</button>' for v in item["variants"]) + '</div>')
    else:
        out.append(f'<div class="cat-card-foot">{add_button(item["name"])}</div>')
    out.append('</div></li>')
    return "".join(out)


def render():
    tabs = "".join(
        f'<button class="tab" type="button" role="tab" id="tab-{c["id"]}" aria-controls="cat-{c["id"]}" '
        f'aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(c["tab"])}</button>'
        for i, c in enumerate(CATALOGUE))
    tabs_clone = "".join(f'<span class="tab">{e(c["tab"])}</span>' for c in CATALOGUE)
    panels = []
    for c in CATALOGUE:
        n = len(c["items"])
        panels.append(
            f'<div class="cat-panel" id="cat-{c["id"]}" role="tabpanel" aria-labelledby="tab-{c["id"]}" tabindex="-1">'
            f'<div class="cat-head"><div><h3>{e(c["title"])}</h3><p>{e(c["intro"])}</p></div>'
            f'<p class="cat-count">{n} product{"s" if n != 1 else ""}</p></div>'
            f'<ul class="cat-grid">{"".join(render_item(i) for i in c["items"])}</ul></div>')
    return (
        '<!-- catalogue:start (generated by source/build_catalogue.py — edit the data there, not here) -->\n'
        '        <div class="catalogue" data-catalogue data-reveal>\n'
        '          <div class="tabs-scroll"><div class="tabs" role="tablist" aria-label="Product categories">'
        f'{tabs}<div class="tabs-active" aria-hidden="true" data-tabs-active>{tabs_clone}</div></div></div>\n'
        f'          {"".join(panels)}\n'
        f'          <p class="cat-footnote">{e(FOOTNOTE)}</p>\n'
        f'          <p class="cat-credit">{e(CREDIT)}</p>\n'
        '        </div>\n'
        '        <!-- catalogue:end -->')


def main():
    for c in CATALOGUE:
        for i in c["items"]:
            img = (ROOT / "assets/img/catalogue" / f'{i["photo"]}.webp') if i.get("photo") \
                else (ROOT / "assets/img/products" / i["cutout"])
            if not img.exists():
                raise SystemExit(f'missing image for {i["id"]}: {img}')
    src = INDEX.read_text(encoding="utf-8")
    pattern = re.compile(r"<!-- catalogue:start.*?<!-- catalogue:end -->", re.S)
    if not pattern.search(src):
        raise SystemExit("catalogue markers not found in index.html")
    INDEX.write_text(pattern.sub(lambda _: render(), src, count=1), encoding="utf-8")
    n = sum(len(c["items"]) for c in CATALOGUE)
    print(f"catalogue written: {len(CATALOGUE)} categories, {n} products, all with a picture")


if __name__ == "__main__":
    main()
