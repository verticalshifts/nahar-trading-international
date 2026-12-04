# Nahar Trading International: website

A static one-page site for Nahar Trading International (jute goods, Naya Paltan, Dhaka).
There is no build step: plain HTML, CSS and JavaScript.

## Run it locally

```sh
python3 -m http.server 5081
# open http://127.0.0.1:5081
```

## Before going live

1. **Contact details.** Open `assets/js/main.js` and fill in the `SITE` block at the top:
   `email`, `phone`, `whatsapp`. Each one that is set appears in the Contact section,
   and `email` is the address the enquiry form writes to. While `email` is empty, the
   form still opens the visitor's email app, but with no recipient filled in.
2. **Copy check.** Confirm the product range, wording and the "About us" statement with
   the customer. The catalogue's range follows the standard Bangladesh jute trade, using
   gftcl.com (a different company) only as a reference for which qualities exist. Nothing
   was copied from it: no photos, no wording, and no claims about capacity, certificates,
   export markets or MOQ. Add any of those only if Nahar confirms them for itself.
3. **Custom domain (optional).** The site is live on GitHub Pages at
   https://verticalshifts.github.io/nahar-trading-international/. If the customer gets their own
   domain, add it under the repo's Settings → Pages, then update `og:url`, `og:image` and the
   `canonical` link in `index.html` to the new address.

## Files

| Path | What it is |
| --- | --- |
| `index.html` | The page |
| `assets/css/style.css` | All styles, motion states and the reduced-motion fallbacks |
| `assets/js/main.js` | Entrance, scroll reveals, scroll-linked effects, menu, enquiry form |
| `assets/img/hero-collection.*` | The customer's product photo, cropped to the sharp area and upscaled 2× |
| `assets/img/products/*.webp` | Each product cut out of that photo |
| `source/customer-products.png` | The original photo as supplied |
| `source/cutout.py`, `source/hero.py` | Scripts that made the images above (need Pillow, NumPy, OpenCV) |
| `source/build_catalogue.py` | The product catalogue's data and the script that writes it into `index.html` |

## Editing the product catalogue

The catalogue (tabs, products, options and specs) is generated. Edit the `CATALOGUE` list at the
top of `source/build_catalogue.py`, then run:

```sh
python3 source/build_catalogue.py
```

It rewrites the block between `<!-- catalogue:start -->` and `<!-- catalogue:end -->` in
`index.html`. Don't edit that block by hand. Each product or option has an **Add** toggle. The
visitor's choices are kept in their browser, shown as an "Enquiry list" pill, and listed in the
enquiry email.

## Scroll effects

- Hero headline rises in word by word, and the photo is revealed with a clip-path wipe.
  The photo has a light parallax. Its product markers link to the matching product cards.
- A scroll progress line runs across the top. The header hides while you scroll down and
  comes back when you scroll up.
- The marquee drifts steadily. Scrolling speeds it up, and scrolling up reverses it.
- The "About us" statement lights up word by word as it passes through the screen.
- Section headings and cards reveal on entry, with short staggers.
- **Process** (screens at least 1024 px wide): the section pins, and vertical scrolling moves
  the six steps sideways. Smaller screens show a plain stacked list.
- **Why jute**: a jute thread draws itself across the section and ties a knot at each
  fact. The numbers count up.
- **Ordering**: the line between the four steps fills, and each step lights up in turn.
- The footer wordmark rises letter by letter.

With "reduce motion" turned on in the operating system, all movement is removed. Fades
stay, and every scroll effect shows its finished state.

## Deploying

Hosted on **GitHub Pages** from the `main` branch (repository root). Every push to `main`
republishes the site within a minute or two. `.nojekyll` makes Pages serve the files exactly
as they are.

Any other static host works too (Netlify, Cloudflare Pages, nginx on a VPS): upload the folder
as is. `source/` is not needed on a server.
