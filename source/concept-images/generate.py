#!/usr/bin/env python3
"""Generate the site's conceptual images with MuAPI Nano Banana 2 (2026-12-07).

Replaced Nahar's product photo in the hero, Our Story band and About page at
the user's request ("use any conceptual image"). No people, text or logos, so
nothing reads as Nahar's own stock or premises.

  python3 source/concept-images/generate.py submit   # records request ids in orders.json
  python3 source/concept-images/generate.py poll     # downloads finished images
Needs MUAPI_KEY in the environment (~/.config/muapi/.env). Never auto-retries an order.
"""
import json, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDERS = HERE / "orders.json"
BASE = "https://api.muapi.ai/api/v1"
STYLE = ("Photorealistic editorial photograph, natural light, rich but true colours, shallow depth of field, "
         "no people, no text, no logos, no watermark.")
JOBS = {
    "hero-concept": ("16:9", "Wide cinematic landscape at sunrise in rural Bangladesh: long bamboo racks hung with "
                     "freshly washed golden jute fibre drying in the sun beside a calm river, soft mist over the water, "
                     "green fields and palm trees on the far bank, warm golden light glowing through the hanging fibre. "
                     "Plenty of calm, evenly lit space in the centre for overlaid text. " + STYLE),
    "story-concept": ("5:4", "Still life on a weathered dark wooden table: a thick hank of glossy golden raw jute fibre "
                      "tied in the middle with twine, a coil of three-strand natural jute rope beside it, and a neatly "
                      "folded natural hessian sack behind, warm low side light from a window, deep soft shadow "
                      "background. " + STYLE),
    "about-concept": ("5:4", "A lush field of tall green jute plants in Bangladesh during the monsoon, slender stems "
                      "reaching above head height, a narrow water channel running through the field, dramatic soft "
                      "grey-blue monsoon sky with a break of warm evening light. " + STYLE),
    # "Everything in one place": same kind as the user's reference (assorted jute goods outdoors on rustic
    # wood, soft green bokeh) but a different arrangement and set of objects.
    "find-concept": ("5:4", "Overhead three-quarter view of a long weathered wooden garden bench in soft late-afternoon "
                     "sunlight, arranged with an abundant collection of natural jute goods: a large woven jute basket "
                     "holding a green potted plant, a stack of neatly folded hessian cloth tied with twine, a jute "
                     "shopping tote with round jute handles, several plump balls of jute twine, a thick coil of "
                     "three-strand jute rope, a hessian sack spilling coffee beans, small drawstring jute pouches and a "
                     "roll of natural burlap ribbon. Lush green garden softly out of focus behind, warm golden rim light, "
                     "earthy tan and green palette, inviting and abundant. " + STYLE),
}


def req(method, url, body=None):
    import os
    r = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None,
                               headers={"x-api-key": os.environ["MUAPI_KEY"], "content-type": "application/json"})
    with urllib.request.urlopen(r, timeout=90) as f:
        return json.loads(f.read())


def load():
    return json.loads(ORDERS.read_text()) if ORDERS.exists() else {}


def submit():
    orders = load()
    for name, (ar, prompt) in JOBS.items():
        if name in orders:
            print("already ordered", name); continue
        d = req("POST", f"{BASE}/nano-banana-2",
                {"prompt": prompt, "aspect_ratio": ar, "resolution": "2k", "output_format": "jpg"})
        orders[name] = {"request_id": d.get("request_id"), "status": "submitted"}
        ORDERS.write_text(json.dumps(orders, indent=1))
        print("submitted", name, d.get("request_id"))


def poll():
    orders = load()
    for _ in range(60):
        open_ = [n for n, o in orders.items() if o["status"] not in ("done", "failed")]
        if not open_:
            break
        for n in open_:
            d = req("GET", f"{BASE}/predictions/{orders[n]['request_id']}/result")
            st = d.get("status")
            if st == "completed":
                url = d["outputs"][0]
                ext = ".png" if url.lower().split("?")[0].endswith(".png") else ".jpg"
                urllib.request.urlretrieve(url, HERE / f"{n}{ext}")
                orders[n].update(status="done", file=f"{n}{ext}")
                print("done", n)
            elif st == "failed":
                orders[n].update(status="failed", error=d.get("error"))
                print("FAILED", n, d.get("error"))
        ORDERS.write_text(json.dumps(orders, indent=1))
        time.sleep(10)


if __name__ == "__main__":
    {"submit": submit, "poll": poll}[sys.argv[1]]()
