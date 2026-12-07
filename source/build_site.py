#!/usr/bin/env python3
"""Build the whole Nahar Trading International site.

    python3 source/build_site.py

Writes index.html, products.html, product/<id>.html (one per product), about.html,
how-to-order.html, contact.html and sitemap.xml from the templates below and the
catalogue in source/catalogue_data.py. No dependencies. Edit content here or in
catalogue_data.py, never in the generated HTML.

Page arrangement follows the layout of asiajute.com (header with products
mega-menu, full-screen hero, story band, product card sections, category
carousel, gallery, services, counters band, query box, multi-page catalogue with
product detail pages). Only the arrangement is borrowed: every word, image and
claim on the site is Nahar's own (or GFTCL's photos, used with permission).
"""
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogue_data import CATALOGUE, CREDIT, FOOTNOTE  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://verticalshifts.github.io/nahar-trading-international/"
e = html.escape

CATS = {c["id"]: c for c in CATALOGUE}
ITEMS = {i["id"]: (i, c) for c in CATALOGUE for i in c["items"]}


def slug(item):
    return item["id"][2:]  # "p-b-twill" -> "b-twill"


def img_path(item):
    return f'assets/img/catalogue/{item["photo"]}.webp' if item.get("photo") else f'assets/img/products/{item["cutout"]}'


def cat_cover(cat):
    for i in cat["items"]:
        if i.get("photo"):
            return i
    return cat["items"][0]


# ---------------------------------------------------------------------------
# icons
# ---------------------------------------------------------------------------
ICONS = """<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
<symbol id="i-chev" viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></symbol>
<symbol id="i-left" viewBox="0 0 24 24"><path d="m15 6-6 6 6 6"/></symbol>
<symbol id="i-right" viewBox="0 0 24 24"><path d="m9 6 6 6-6 6"/></symbol>
<symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/></symbol>
<symbol id="i-x" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></symbol>
<symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24"><path d="m5 12.5 4.5 4.5L19 7.5"/></symbol>
<symbol id="i-pin" viewBox="0 0 24 24"><path d="M12 21s-7-6.1-7-11.2a7 7 0 1 1 14 0C19 14.9 12 21 12 21Z"/><circle cx="12" cy="9.8" r="2.5"/></symbol>
<symbol id="i-mail" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m3.5 7 8.5 6 8.5-6"/></symbol>
<symbol id="i-phone" viewBox="0 0 24 24"><path d="M5.2 3.8h3.6l1.9 4.7-2.4 1.5a11.5 11.5 0 0 0 5.7 5.7l1.5-2.4 4.7 1.9v3.6a2 2 0 0 1-2.2 2A16.6 16.6 0 0 1 3.2 6a2 2 0 0 1 2-2.2Z"/></symbol>
<symbol id="i-chat" viewBox="0 0 24 24"><path d="M20.5 11.6a8.4 8.4 0 0 1-12.4 7.4L3.5 20.5l1.5-4.4a8.4 8.4 0 1 1 15.5-4.5Z"/></symbol>
<symbol id="i-list" viewBox="0 0 24 24"><path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/></symbol>
<symbol id="i-up" viewBox="0 0 24 24"><path d="M12 19V5M6 11l6-6 6 6"/></symbol>
<symbol id="i-source" viewBox="0 0 24 24"><path d="M12 21V9"/><path d="M12 14c-4.2 0-6.5-3-6.5-7.5 4.2 0 6.5 3 6.5 7.5Z"/><path d="M12 10.5c3.4 0 5.5-2.6 5.5-6.5-3.4 0-5.5 2.6-5.5 6.5Z"/></symbol>
<symbol id="i-quality" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="m8.5 12.3 2.4 2.4 4.6-5"/></symbol>
<symbol id="i-box" viewBox="0 0 24 24"><path d="m3 7.5 9-4 9 4v9l-9 4-9-4v-9Z"/><path d="m3 7.5 9 4 9-4M12 11.5v9"/></symbol>
<symbol id="i-ship" viewBox="0 0 24 24"><path d="M3 15.5 5 20h14l2-4.5H3Z"/><path d="M6 15.5V9h12v6.5M9 9V5h6v4"/></symbol>
</defs></svg>"""

def icon(name, cls="icon"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


# ---------------------------------------------------------------------------
# shared pieces
# ---------------------------------------------------------------------------
def header(r, active):
    def cls(name):
        return ' class="is-active"' if active == name else ""

    mega_cols = "".join(
        f'<div class="mega-col"><a class="mega-title" href="{r}products.html?cat={c["id"]}">{e(c["title"])}</a><ul>'
        + "".join(f'<li><a href="{r}product/{slug(i)}.html">{e(i["name"])}</a></li>' for i in c["items"][:7])
        + (f'<li><a class="mega-more" href="{r}products.html?cat={c["id"]}">All {len(c["items"])} {icon("arrow")}</a></li>'
           if len(c["items"]) > 7 else "")
        + "</ul></div>" for c in CATALOGUE)
    return f"""
<header class="site-header" data-header>
  <div class="wrap header-row">
    <a class="logo" href="{r}index.html"><img class="logo-img" src="{r}assets/img/brand/logo-header.webp" width="640" height="120" alt="Nahar Trading International — home"></a>
    <nav class="main-nav" id="main-nav" aria-label="Main" data-nav>
      <ul class="nav-list">
        <li><a href="{r}index.html"{cls("home")}>Home</a></li>
        <li class="has-sub has-mega"><a href="{r}products.html"{cls("products")}>Products {icon("chev", "icon chev")}</a>
          <button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show product categories">{icon("chev")}</button>
          <div class="mega"><div class="mega-inner">{mega_cols}</div></div></li>
        <li class="has-sub"><a href="{r}about.html"{cls("about")}>About {icon("chev", "icon chev")}</a>
          <button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show About pages">{icon("chev")}</button>
          <ul class="drop">
            <li><a href="{r}about.html">Our profile</a></li>
            <li><a href="{r}about.html#process">From field to freight</a></li>
            <li><a href="{r}about.html#why-jute">Why jute</a></li>
          </ul></li>
        <li><a href="{r}how-to-order.html"{cls("order")}>How to Order</a></li>
        <li><a href="{r}contact.html"{cls("contact")}>Contact</a></li>
      </ul>
    </nav>
    <button class="icon-btn search-btn" type="button" data-search-open aria-label="Search products">{icon("search")}</button>
    <button class="icon-btn menu-btn" type="button" data-menu aria-expanded="false" aria-controls="main-nav" aria-label="Menu">
      <span></span><span></span></button>
  </div>
</header>
<div class="search-overlay" data-search hidden>
  <div class="search-box" role="dialog" aria-modal="true" aria-label="Search products">
    <div class="search-field">{icon("search")}<input type="search" placeholder="Search products, e.g. B. Twill, hessian, yarn" aria-label="Search products" data-search-input autocomplete="off">
      <button class="icon-btn" type="button" data-search-close aria-label="Close search">{icon("x")}</button></div>
    <ul class="search-results" data-search-results></ul>
  </div>
</div>"""


def footer(r):
    cats = "".join(f'<li><a href="{r}products.html?cat={c["id"]}">{e(c["title"])}</a></li>' for c in CATALOGUE)
    featured = ["p-b-twill", "p-coffee-bag", "p-hessian-cloth", "p-yarn-spool", "p-rope", "p-bangla-tossa"]
    feat = "".join(f'<li><a href="{r}product/{slug(ITEMS[i][0])}.html">{e(ITEMS[i][0]["name"])}</a></li>' for i in featured)
    return f"""
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="footer-logo" href="{r}index.html"><img src="{r}assets/img/brand/logo-footer.webp" width="520" height="320" alt="Nahar Trading International — Connecting the World with Jute" loading="lazy"></a>
      <p>Natural jute goods from Naya Paltan, Dhaka: sacking, hessian, yarn, rope and fibre, made to your specification.</p>
    </div>
    <div><h2 class="f-h">Products</h2><ul>{cats}</ul></div>
    <div><h2 class="f-h">Featured products</h2><ul>{feat}</ul></div>
    <div><h2 class="f-h">Get in touch</h2>
      <ul class="footer-contact" data-contact-rows>
        <li>{icon("pin")}<span>Naya Paltan, Dhaka, Bangladesh</span></li>
      </ul>
      <a class="btn btn-gold btn-sm" href="{r}contact.html">Send an enquiry {icon("arrow")}</a>
    </div>
  </div>
  <div class="footer-bar"><div class="wrap footer-bar-row">
    <p>© <span data-year>2026</span> Nahar Trading International. All rights reserved.</p>
    <a class="to-top" href="#top">Back to top {icon("up")}</a>
  </div></div>
</footer>
<a class="enquiry-pill" href="{r}contact.html#enquiry" data-enquiry-pill>{icon("list")}<span>Enquiry list</span><span class="enquiry-count" data-enquiry-count>0</span></a>
<a class="fab" href="{r}contact.html" data-fab><span class="fab-label">Contact us</span><span class="fab-btn">{icon("chat")}</span></a>
<div class="toast" role="status" aria-live="polite" data-toast></div>
<p class="sr-only" role="status" aria-live="polite" data-announce></p>"""


def search_data(r):
    data = [{"n": i["name"], "c": c["title"], "u": f'product/{slug(i)}.html', "i": img_path(i)}
            for c in CATALOGUE for i in c["items"]]
    return f'<script type="application/json" id="catalogue-data">{json.dumps(data, ensure_ascii=False)}</script>'


def page(r, active, title, desc, body, path):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE_URL}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{BASE_URL}{path}">
<meta property="og:image" content="{BASE_URL}assets/img/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0D4218">
<link rel="icon" href="{r}assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{r}assets/img/brand/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{r}assets/img/brand/favicon-180.png">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Organization","name":"Nahar Trading International","slogan":"Connecting the World with Jute","url":"{BASE_URL}","logo":"{BASE_URL}assets/img/brand/logo-footer.webp","address":{{"@type":"PostalAddress","streetAddress":"Naya Paltan","addressLocality":"Dhaka","addressCountry":"BD"}}}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;1,800&family=Noto+Sans+Bengali:wght@500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/css/site.css">
</head>
<body id="top" data-root="{r}" data-page="{active}">
<a class="skip-link" href="#main">Skip to content</a>
{ICONS}
{header(r, active)}
<main id="main">
{body}
</main>
{footer(r)}
{search_data(r)}
<script src="{r}assets/js/site.js" defer></script>
</body>
</html>
"""


def add_btn(name, label="Add to enquiry"):
    return (f'<button class="add-btn" type="button" data-add="{e(name)}" aria-pressed="false" '
            f'aria-label="Add {e(name)} to your enquiry">'
            f'<span class="add-ic" aria-hidden="true">{icon("plus", "icon i-plus")}{icon("check", "icon i-check")}</span>'
            f'<span class="add-label" data-off="{e(label)}" data-on="Added">{e(label)}</span></button>')


def product_card(r, item, cat, show_cat=True, extra=""):
    media_cls = "p-img is-photo" if item.get("photo") else "p-img is-cutout"
    url = f'{r}product/{slug(item)}.html'
    meta = ""
    if item.get("variants"):
        meta = f'<p class="p-meta">{len(item["variants"])} options</p>'
    elif item.get("specs"):
        k, v = item["specs"][0]
        meta = f'<p class="p-meta">{e(k)}: <b>{e(v)}</b></p>'
    action = (f'<a class="btn-soft" href="{url}">Choose options</a>' if item.get("variants")
              else add_btn(item["name"]))
    return f"""<article class="p-card" data-cat="{cat["id"]}" data-reveal{extra}>
  <a class="{media_cls}" href="{url}" tabindex="-1" aria-hidden="true"><img src="{r}{img_path(item)}" alt="" loading="lazy" decoding="async"></a>
  <div class="p-body">
    {f'<span class="p-cat">{e(cat["tab"])}</span>' if show_cat else ''}
    <h3><a href="{url}">{e(item["name"])}</a></h3>
    <p>{e(item["desc"])}</p>
    {meta}
    <div class="p-actions"><a class="btn-soft" href="{url}">Read More</a>{action if not item.get("variants") else ''}</div>
  </div>
</article>"""


def title_band(crumbs, h1, sub=""):
    trail = " <span>/</span> ".join(
        f'<a href="{u}">{e(t)}</a>' if u else f'<span aria-current="page">{e(t)}</span>' for t, u in crumbs)
    return f"""<section class="title-band">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb">{trail}</nav>
    <h1>{e(h1)}</h1>
    {f'<p>{e(sub)}</p>' if sub else ''}
  </div>
</section>"""


def sec_head(eyebrow, title, sub="", light=False):
    return f"""<div class="sec-head{' is-light' if light else ''}" data-reveal>
  {f'<p class="eyebrow-spaced">{e(eyebrow)}</p>' if eyebrow else ''}
  <h2 class="sec-title">{e(title)}</h2>
  {f'<p class="sec-sub">{e(sub)}</p>' if sub else ''}
</div>"""


# ---------------------------------------------------------------------------
# pages
# ---------------------------------------------------------------------------
PROCESS = [
    ("Grown", "Jute is sown in spring and grows tall in the warm, wet delta, ready for harvest in about four months."),
    ("Retted", "Harvested stalks soak in water until the fibre loosens, then it is stripped and dried in the sun."),
    ("Graded", "Fibre is sorted by colour, strength and length, so every order starts with the right raw material."),
    ("Spun & twisted", "Mills spin the fibre into yarn and twine, and twist yarn into strands and rope."),
    ("Woven", "Looms weave yarn into hessian and sacking cloth, plain, striped or dyed."),
    ("Packed & shipped", "We check, pack and label your order, ready for delivery in Bangladesh or shipment abroad."),
]
FACTS = [
    ("100", "%", "Natural plant fibre, biodegradable and compostable at the end of its life."),
    ("120", " days", "Roughly how long jute takes from seed to harvest, with little need for fertiliser or pesticide."),
    ("1", "", "Bangladesh is the world’s largest exporter of raw jute (No. 1)."),
]
SERVICES = [
    ("source", "Sourcing", "Raw fibre and finished goods from established mills across Bangladesh, matched to your quality and budget.", "bangla-tossa"),
    ("quality", "Specification & checks", "Ply, count, weight, width, size and colour agreed in writing before production, and checked before packing.", "hessian-cloth"),
    ("box", "Packing & labelling", "Bales, rolls, reels or bundles, marked and labelled for your market.", "cotton-pack"),
    ("ship", "Dispatch", "Ready for delivery inside Bangladesh or for shipment abroad, on the schedule agreed in your quotation.", "rice-bag"),
]
STEPS = [
    ("Tell us what you need", "Product, specification, quantity and where it’s going. Add items to your enquiry list as you browse."),
    ("Agree the details", "We confirm the specification and packing with you. Samples on request."),
    ("Get your quotation", "A clear price, lead time, payment and trade terms, in writing."),
    ("Production & dispatch", "We keep you updated until your goods are delivered."),
]


def home():
    r = ""
    best = ["p-b-twill", "p-heavy-cees", "p-binola", "p-sugar-twill", "p-coffee-bag", "p-rice-bag"]
    more = ["p-hessian-cloth", "p-hessian-bags", "p-yarn-spool", "p-rope"]
    cards = "".join(product_card(r, *ITEMS[i], extra=f' style="--i:{n % 3}"') for n, i in enumerate(best))
    cards2 = "".join(product_card(r, *ITEMS[i], extra=f' style="--i:{n % 4}"') for n, i in enumerate(more))
    tiles = "".join(f"""<a class="cat-tile" href="products.html?cat={c["id"]}">
      <span class="cat-tile-img"><img src="{img_path(cat_cover(c))}" alt="" loading="lazy"></span>
      <span class="cat-tile-name">{e(c["title"])}</span><span class="cat-tile-count">{len(c["items"])} products</span></a>"""
                    for c in CATALOGUE)
    gallery_ids = ["p-cotton-pack", "p-bangla-tossa", "p-b-twill", "p-hessian-cloth", "p-sliver-rolls",
                   "p-coffee-bag", "p-meshta", "p-potato-bag", "p-yarn-spool", "p-tossa-cutting"]
    gallery = "".join(f'<a class="g-item" href="product/{slug(ITEMS[i][0])}.html" title="{e(ITEMS[i][0]["name"])}">'
                      f'<img src="{img_path(ITEMS[i][0])}" alt="{e(ITEMS[i][0].get("alt", ITEMS[i][0]["name"]))}" loading="lazy"></a>'
                      for i in gallery_ids)
    services = "".join(f"""<article class="svc" data-reveal style="--i:{n % 2}">
      <div class="svc-img"><img src="assets/img/catalogue/{img}.webp" alt="" loading="lazy"></div>
      <div class="svc-body">{icon(ic, "svc-icon")}<h3>{e(t)}</h3><p>{e(d)}</p></div></article>"""
                       for n, (ic, t, d, img) in enumerate(SERVICES))
    counters = "".join(f"""<div class="counter" data-reveal style="--i:{n}">
      <p class="counter-num">{'No. ' if v == '1' else ''}<span data-count="{v}">{v}</span>{e(u)}</p><p class="counter-label">{e(t)}</p></div>"""
                       for n, (v, u, t) in enumerate(FACTS))
    flow = "".join(f'<li data-reveal style="--i:{n}"><span>{n + 1:02d}</span><b>{e(t)}</b></li>' for n, (t, _) in enumerate(PROCESS))
    body = f"""
<section class="hero" data-hero>
  <div class="hero-slides" aria-hidden="true">
    <img class="hero-slide is-on" src="assets/img/concept/hero-concept.webp" alt="">
    <img class="hero-slide" src="assets/img/catalogue/cotton-pack.webp" alt="">
    <img class="hero-slide" src="assets/img/catalogue/bangla-white.webp" alt="">
  </div>
  <svg class="hero-wave" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0 0h1440v38c-90 30-170 58-260 40-110-22-150-70-260-62S760 96 650 92 470 40 360 46 170 112 80 96 20 60 0 52Z" fill="#fff"/>
    <path d="M0 52c20 8 30 44 80 44s190-60 280-50 180 46 290 46 160-72 270-80 150 40 260 62c90 18 170-10 260-40v18c-90 32-180 56-270 40-110-20-150-64-260-56S760 110 650 106 470 58 360 62 170 128 80 112 18 76 0 70Z" fill="#fff" opacity=".45"/>
  </svg>
  <div class="hero-inner wrap">
    <p class="hero-pre"><span class="bn" lang="bn">সোনালী আঁশ</span> Welcome to</p>
    <h1 class="hero-title">The Golden Fibre<br>of Bangladesh</h1>
    <p class="hero-sub">Sacking bags, hessian, jute yarn, rope and raw jute from Naya Paltan, Dhaka.<br>Supplier, trader and exporter, working to your specification.</p>
    <div class="hero-btns">
      <a class="btn-outline-light" href="products.html?cat=sacking">Sacking {icon("arrow")}</a>
      <a class="btn-outline-light" href="products.html?cat=hessian">Hessian {icon("arrow")}</a>
      <a class="btn-outline-light" href="products.html?cat=yarn">Jute Yarn {icon("arrow")}</a>
    </div>
  </div>
</section>

<section class="intro">
  <div class="wrap narrow" data-reveal>
    <p>Nahar Trading International is a jute trading house in Naya Paltan, Dhaka. We supply sacking bags, hessian cloth and bags, jute yarn, twine and rope, and raw and processed jute to mills, packers, growers and importers at home and abroad.</p>
    <p>Every order starts with your specification. We source from established mills across Bangladesh, check the goods against what you asked for, and pack and label them for your market.</p>
  </div>
</section>

<section class="story">
  <div class="wrap story-grid">
    <div class="story-text" data-reveal>
      <h2 class="sec-title is-light">Our Story</h2>
      <p>Jute has been Bangladesh’s golden fibre for generations. We put it to work for buyers who need the right sack, cloth, yarn or fibre, made to their specification and delivered on schedule.</p>
      <a class="btn-outline-light" href="about.html">Read our story {icon("arrow")}</a>
    </div>
    <figure class="story-img" data-reveal style="--i:1"><img src="assets/img/concept/story-concept.webp" alt="A hank of golden raw jute fibre with a coil of jute rope and folded hessian on a wooden table" loading="lazy"></figure>
  </div>
</section>

<section class="section">
  <div class="wrap">
    {sec_head("", "Sacking Bags", "Our most requested sacks")}
    <div class="p-grid">{cards}</div>
    <div class="center"><a class="btn-outline" href="products.html?cat=sacking">More sacking bags {icon("arrow")}</a></div>
  </div>
</section>

<section class="section section-tight">
  <div class="wrap">
    {sec_head("", "Hessian & Yarn", "Cloth, bags, yarn and rope")}
    <div class="p-grid p-grid-4">{cards2}</div>
    <div class="center"><a class="btn-outline" href="products.html">View all products {icon("arrow")}</a></div>
  </div>
</section>

<section class="band-grey">
  <div class="wrap">
    <div class="carousel-head"><h2 class="h-plain">Featured Products Category</h2>
      <div class="carousel-arrows"><button class="arrow-btn" type="button" data-carousel-prev aria-label="Previous categories">{icon("left")}</button>
        <button class="arrow-btn" type="button" data-carousel-next aria-label="Next categories">{icon("right")}</button></div></div>
    <div class="carousel" data-carousel>{tiles}</div>
  </div>
</section>

<section class="section gallery-sec">
  <div class="wrap gallery-grid">
    <div class="gallery-text" data-reveal>
      <h2 class="sec-title">Products in Focus</h2>
      <p>Bales, bags, cloth and fibre: a closer look at the jute goods we supply. Select a photo to see the product.</p>
      <a class="btn-outline" href="products.html">Browse the catalogue {icon("arrow")}</a>
    </div>
    <div class="g-photos" data-reveal style="--i:1">{gallery}</div>
  </div>
</section>

<section class="band-grey services">
  <div class="wrap">
    {sec_head("Focus on", "Our Services")}
    <div class="svc-grid">{services}</div>
    <div class="center"><a class="btn-outline" href="how-to-order.html">How to order {icon("arrow")}</a></div>
  </div>
</section>

<section class="section">
  <div class="wrap find-grid">
    <div class="find-img" data-reveal>
      <img class="f1" src="assets/img/products/jute-rope.webp" alt="" loading="lazy">
      <img class="f2" src="assets/img/products/jute-yarn-spool.webp" alt="" loading="lazy">
      <img class="f3" src="assets/img/products/jute-twine-ball.webp" alt="" loading="lazy">
    </div>
    <div class="find-text" data-reveal style="--i:1">
      <h2 class="sec-title">Everything in one place</h2>
      <p>Search the catalogue with the search button at the top of any page, or browse by category.</p>
      <p>Press <b>Add to enquiry</b> on anything you need. Your list follows you around the site, and you send it in one go from the contact page. We reply with options and a quotation.</p>
    </div>
  </div>
</section>

<section class="band-blue">
  <div class="wrap">{sec_head("Dedicated to", "Natural Fibre")}</div>
</section>
<section class="counters-band">
  <div class="wrap counters">{counters}</div>
</section>

<section class="section flow-sec">
  <div class="wrap flow-grid">
    <div data-reveal>
      <p class="eyebrow-spaced">Work plan</p>
      <h2 class="sec-title">From Field to Freight</h2>
      <a class="btn-outline" href="about.html#process">See the full process {icon("arrow")}</a>
    </div>
    <ol class="flow">{flow}</ol>
  </div>
</section>

<section class="query">
  <img class="query-bg" src="assets/img/catalogue/bangla-white.webp" alt="" loading="lazy">
  <div class="wrap">
    <div class="query-box" data-reveal>
      <span class="gold-line"></span>
      <h2>Have a Query?</h2>
      <p>Tell us the product, specification, quantity and destination, and we’ll come back with options and a quotation.</p>
      <ul class="query-contact" data-contact-rows data-light><li>{icon("pin")}<span>Naya Paltan, Dhaka, Bangladesh</span></li></ul>
      <a class="btn btn-gold" href="contact.html">Send an enquiry {icon("arrow")}</a>
      <span class="gold-line"></span>
    </div>
  </div>
</section>"""
    return page(r, "home", "Nahar Trading International — Jute Sacking, Hessian, Yarn & Raw Jute | Dhaka",
                "Nahar Trading International supplies jute sacking bags, hessian cloth and bags, jute yarn, twine and rope, and raw and processed jute from Naya Paltan, Dhaka.",
                body, "")


def products_page():
    r = ""
    filters = '<button class="filter is-on" type="button" data-filter="all">All products</button>' + "".join(
        f'<button class="filter" type="button" data-filter="{c["id"]}">{e(c["tab"])}</button>' for c in CATALOGUE)
    cards = "".join(product_card(r, i, c, extra=f' style="--i:{n % 3}"') for c in CATALOGUE for n, i in enumerate(c["items"]))
    total = sum(len(c["items"]) for c in CATALOGUE)
    body = f"""{title_band([("Home", "index.html"), ("Products", "")], "Jute Products", "Sacking, hessian, yarn and rope, raw and processed jute. Add what you need to your enquiry.")}
<section class="section section-top">
  <div class="wrap">
    <div class="shop-bar">
      <div class="filters" role="group" aria-label="Filter by category">{filters}</div>
      <p class="result-count" data-result-count>Showing all {total} products</p>
    </div>
    <h2 class="sr-only">Product list</h2>
    <div class="p-grid" data-product-grid>{cards}</div>
    <p class="fine">{e(FOOTNOTE)}</p>
    <p class="fine">{e(CREDIT)}</p>
  </div>
</section>"""
    return page(r, "products", "Jute Products — Nahar Trading International",
                "Browse jute sacking bags, hessian cloth and bags, jute yarn, twine and rope, raw jute and processed jute from Nahar Trading International, Dhaka.",
                body, "products.html")


def product_page(item, cat):
    r = "../"
    rows = [("Product", item["name"]), ("Category", cat["title"]), ("Material", "100% natural jute"),
            ("Origin", "Bangladesh")] + list(item.get("specs", [])) + [("Packing & quantity", "To your order")]
    table = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k, v in rows)
    if item.get("variants"):
        opts = "".join(f'<button class="variant" type="button" data-add="{e(item["name"] + " – " + v)}" aria-pressed="false">{e(v)}</button>'
                       for v in item["variants"])
        buy = f'<div class="pd-options"><p class="pd-label">Choose the options you need</p><div class="variants" role="group" aria-label="{e(item["name"])} options">{opts}</div></div>'
    else:
        buy = f'<div class="pd-buy">{add_btn(item["name"])}</div>'
    credit = ('<p class="fine">Photo: courtesy of The Golden Fibre Trade Centre Ltd. (GFTCL), used with permission.</p>'
              if item.get("photo") else "")
    related = [i for i in cat["items"] if i["id"] != item["id"]][:4]
    rel = "".join(product_card(r, i, cat, show_cat=False, extra=f' style="--i:{n}"') for n, i in enumerate(related))
    media_cls = "pd-img is-photo" if item.get("photo") else "pd-img is-cutout"
    body = f"""{title_band([("Home", "../index.html"), ("Products", "../products.html"), (cat["title"], f"../products.html?cat={cat['id']}"), (item["name"], "")], item["name"])}
<section class="section section-top">
  <div class="wrap pd-grid">
    <figure class="{media_cls}"><img src="{r}{img_path(item)}" alt="{e(item.get('alt', item['name']))}"></figure>
    <div class="pd-info">
      <a class="p-cat" href="../products.html?cat={cat['id']}">{e(cat["title"])}</a>
      <p class="pd-desc">{e(item["desc"])}</p>
      {buy}
      <div class="pd-ctas"><a class="btn btn-dark" href="../contact.html#enquiry">Request a quotation {icon("arrow")}</a></div>
      <table class="spec-table"><caption>Specification</caption><tbody>{table}</tbody></table>
      <p class="fine">{e(FOOTNOTE)}</p>
      {credit}
    </div>
  </div>
</section>
<section class="section band-grey-soft">
  <div class="wrap">
    <h2 class="h-plain">Related products</h2>
    <div class="p-grid p-grid-4">{rel}</div>
  </div>
</section>"""
    return page(r, "products", f'{item["name"]} — Nahar Trading International',
                f'{item["name"]}: {item["desc"]} From Nahar Trading International, Dhaka.', body, f'product/{slug(item)}.html')


def about_page():
    r = ""
    labels = "".join(f'<a href="products.html?cat={c["id"]}">{e(c["title"])}</a>' for c in CATALOGUE)
    feats = [("quality", "Your specification", "Ply, count, weight, width, size and colour agreed with you before anything is produced."),
             ("source", "Established mills", "Raw fibre and finished goods sourced from established jute mills across Bangladesh."),
             ("box", "Packed for your market", "Bales, rolls, reels or bundles, marked and labelled the way you need them."),
             ("chat", "One contact", "One team for the whole order, from first enquiry to delivery.")]
    feat = "".join(f'<div class="feat" data-reveal style="--i:{n}">{icon(i, "svc-icon")}<h3>{e(t)}</h3><p>{e(d)}</p></div>'
                   for n, (i, t, d) in enumerate(feats))
    steps = "".join(f'<li class="step" data-reveal style="--i:{n % 3}"><span class="step-num">{n + 1:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>'
                    for n, (t, d) in enumerate(PROCESS))
    counters = "".join(f"""<div class="counter" data-reveal style="--i:{n}">
      <p class="counter-num">{'No. ' if v == '1' else ''}<span data-count="{v}">{v}</span>{e(u)}</p><p class="counter-label">{e(t)}</p></div>"""
                       for n, (v, u, t) in enumerate(FACTS))
    body = f"""{title_band([("Home", "index.html"), ("About", "")], "About Nahar Trading International")}
<section class="section section-top">
  <div class="wrap about-grid">
    <div data-reveal>
      <p class="tagline">Connecting the World with Jute</p>
      <p class="lead">Nahar Trading International is a jute trading house in Naya Paltan, Dhaka, supplying natural jute goods to buyers in Bangladesh and abroad.</p>
      <p>Jute has been Bangladesh’s golden fibre for generations. We buy it from the country’s mills, check it against your specification, and deliver fibre, yarn, rope, cloth and sacks that do exactly the job you bought them for, order after order.</p>
      <div class="label-row">{labels}</div>
    </div>
    <figure class="about-img" data-reveal style="--i:1"><img src="assets/img/concept/about-concept.webp" alt="A field of tall green jute plants under a monsoon sky" loading="lazy"></figure>
  </div>
</section>
<section class="band-grey">
  <div class="wrap">
    {sec_head("Inside our business", "Why Buyers Work With Us")}
    <div class="feat-grid">{feat}</div>
  </div>
</section>
<section class="section" id="process">
  <div class="wrap">
    {sec_head("Work plan", "From Field to Freight", "Every metre of cloth and every coil of rope starts in the fields of the Bengal delta.")}
    <ol class="steps">{steps}</ol>
  </div>
</section>
<section class="band-blue" id="why-jute">
  <div class="wrap">{sec_head("Dedicated to", "Why Jute", "Strong, breathable, low-cost, and kind to the soil it grows in and returns to.")}</div>
</section>
<section class="counters-band"><div class="wrap counters">{counters}</div></section>
<section class="section center-sec">
  <div class="wrap narrow" data-reveal>
    <h2 class="sec-title">Let’s Work Together</h2>
    <p class="sec-sub">Tell us what you need and we’ll come back with options and a quotation.</p>
    <div class="center"><a class="btn btn-dark" href="contact.html">Send an enquiry {icon("arrow")}</a></div>
  </div>
</section>"""
    return page(r, "about", "About — Nahar Trading International",
                "Nahar Trading International is a jute trading house in Naya Paltan, Dhaka, supplying sacking, hessian, yarn, rope and raw jute.",
                body, "about.html")


def order_page():
    r = ""
    steps = "".join(f'<li class="step" data-reveal style="--i:{n}"><span class="step-num">{n + 1:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>'
                    for n, (t, d) in enumerate(STEPS))
    checklist = ["The products, and the options you need (size, weight, count, ply, colour)",
                 "Quantity, as pieces, bales, metres, tonnes or containers",
                 "Packing and marking requirements",
                 "Delivery country and port, and the trade term you prefer",
                 "When you need the goods"]
    items = "".join(f"<li>{icon('check')}<span>{e(t)}</span></li>" for t in checklist)
    body = f"""{title_band([("Home", "index.html"), ("How to Order", "")], "How to Order", "Four steps from enquiry to delivery.")}
<section class="section section-top">
  <div class="wrap"><h2 class="sr-only">Steps</h2><ol class="steps steps-4">{steps}</ol></div>
</section>
<section class="band-grey">
  <div class="wrap terms-grid">
    <div data-reveal>
      <h2 class="h-plain">What to include in your enquiry</h2>
      <ul class="checklist">{items}</ul>
    </div>
    <div data-reveal style="--i:1">
      <h2 class="h-plain">Payment and trade terms</h2>
      <p>Payment terms, trade terms (for example EXW, FOB, CFR or CIF), lead time and delivery schedule are agreed in writing with each quotation.</p>
      <h2 class="h-plain">Samples</h2>
      <p>Samples are available on request, so you can check quality before you order.</p>
      <a class="btn btn-dark" href="contact.html#enquiry">Start an enquiry {icon("arrow")}</a>
    </div>
  </div>
</section>"""
    return page(r, "order", "How to Order — Nahar Trading International",
                "How to order jute products from Nahar Trading International: enquiry, specification, quotation, production and dispatch.",
                body, "how-to-order.html")


def contact_page():
    r = ""
    units = "".join(f"<option>{u}</option>" for u in ["Pieces", "Bales", "Metres", "Tonnes", "Containers"])
    terms = "".join(f"<option>{t}</option>" for t in ["Not sure yet", "EXW", "FOB", "CFR", "CIF", "DDP"])
    methods = "".join(f'<label class="radio"><input type="radio" name="method" value="{m}"{" checked" if n == 0 else ""}><span>{m}</span></label>'
                      for n, m in enumerate(["Email", "WhatsApp", "Phone call"]))
    body = f"""{title_band([("Home", "index.html"), ("Contact", "")], "Get in Touch", "We’d love to hear from you. Send us your requirement and we’ll reply with options and a quotation.")}
<section class="section section-top">
  <div class="wrap contact-grid">
    <aside class="contact-info" data-reveal>
      <h2 class="h-plain">Visit or write to us</h2>
      <ul class="contact-rows" data-contact-rows>
        <li>{icon("pin")}<span>Naya Paltan, Dhaka, Bangladesh<br><a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=Naya+Paltan%2C+Dhaka%2C+Bangladesh" target="_blank" rel="noopener">Open in Google Maps</a></span></li>
      </ul>
      <div class="info-card"><h3>How we reply</h3><p>We read every enquiry and reply with options and a quotation. The more detail you give (specification, quantity, destination), the faster we can quote.</p></div>
    </aside>
    <form class="enquiry" id="enquiry" data-form novalidate data-reveal style="--i:1">
      <h2 class="h-plain">Send us a message</h2>
      <fieldset class="field">
        <legend>Your enquiry list</legend>
        <ul class="tokens" data-tokens aria-live="polite"></ul>
        <p class="tokens-empty" data-tokens-empty>Nothing added yet. <a class="link" href="products.html">Browse the products</a> and press <b>Add to enquiry</b>, or describe what you need below.</p>
      </fieldset>
      <div class="row2">
        <div class="field"><label for="f-name">Name *</label><input id="f-name" name="name" autocomplete="name" required><p class="err" id="f-name-err"></p></div>
        <div class="field"><label for="f-org">Organization</label><input id="f-org" name="org" autocomplete="organization"></div>
      </div>
      <div class="row2">
        <div class="field"><label for="f-email">Email *</label><input id="f-email" name="email" type="email" autocomplete="email" required><p class="err" id="f-email-err"></p></div>
        <div class="field"><label for="f-phone">Phone / WhatsApp</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
      </div>
      <div class="row2">
        <div class="field"><label for="f-qty">Total requirement</label>
          <div class="qty"><input id="f-qty" name="qty" inputmode="decimal" placeholder="e.g. 20,000"><select name="unit" aria-label="Unit">{units}</select></div></div>
        <div class="field"><label for="f-term">Trade term</label><select id="f-term" name="term">{terms}</select></div>
      </div>
      <div class="row2">
        <div class="field"><label for="f-port">Port of destination</label><input id="f-port" name="port"></div>
        <div class="field"><label for="f-country">Country</label><input id="f-country" name="country" autocomplete="country-name"></div>
      </div>
      <div class="field"><label for="f-msg">Inquiry details</label><textarea id="f-msg" name="message" rows="5" placeholder="Specification, packing, timeline…"></textarea></div>
      <fieldset class="field"><legend>Preferred contact</legend><div class="radios">{methods}</div></fieldset>
      <button class="btn btn-dark btn-block" type="submit" data-submit><span data-submit-label>Send enquiry</span>{icon("arrow")}</button>
      <p class="fine center">Opens your email app with the enquiry written out, ready to send.</p>
    </form>
  </div>
</section>"""
    return page(r, "contact", "Contact — Nahar Trading International",
                "Contact Nahar Trading International, Naya Paltan, Dhaka. Send your jute product enquiry and get a quotation.",
                body, "contact.html")


def main():
    out = {"index.html": home(), "products.html": products_page(), "about.html": about_page(),
           "how-to-order.html": order_page(), "contact.html": contact_page()}
    (ROOT / "product").mkdir(exist_ok=True)
    for c in CATALOGUE:
        for i in c["items"]:
            out[f"product/{slug(i)}.html"] = product_page(i, c)
    for path, text in out.items():
        (ROOT / path).write_text(text, encoding="utf-8")
    urls = "".join(f"<url><loc>{BASE_URL}{'' if p == 'index.html' else p}</loc></url>" for p in out)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
        encoding="utf-8")
    print(f"wrote {len(out)} pages + sitemap.xml")


if __name__ == "__main__":
    main()
