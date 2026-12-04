import sys, os, numpy as np, cv2
src, outdir = sys.argv[1], sys.argv[2]
im = cv2.imread(src)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
H, S, V = hsv[...,0], hsv[...,1], hsv[...,2]
# soft "is teal felt" score: hue near 90, saturation high
hue_d = np.abs(H - 90.0)
bg = np.clip((8.5 - hue_d) / 3.0, 0, 1) * np.clip((S - 80) / 50.0, 0, 1)
fg_soft = 1.0 - bg

boxes = {
  "dyed-hessian-roll": (72, 92, 214, 258, False),
  "jute-twine-ball":   (212, 118, 300, 222, True),
  "jute-yarn-spool":   (294, 106, 520, 238, True),
  "hessian-ribbon":    (88, 272, 208, 440, True),
  "jute-rope":         (198, 228, 328, 510, True),
  "striped-sacking":   (313, 252, 555, 533, True),
}
pad = 6
# hand-drawn outlines (original image coords) that exclude neighbouring products
SHAPES = {
  "dyed-hessian-roll": ("poly", [(70,90),(205,90),(211,120),(211,258),(70,258)]),
  "jute-twine-ball":   ("ellipse", (258,171,41,48)),
  "jute-yarn-spool":   ("poly", [(299,157),(520,157),(520,238),(299,238)]),
  "hessian-ribbon":    ("poly", [(86,270),(205,270),(205,442),(86,442)]),
  "jute-rope":         ("poly", [(208,274),(240,274),(262,232),(285,226),(306,236),(323,256),(320,262),(318,300),(316,340),(300,400),(276,462),(262,482),(256,512),(208,512)]),
  "striped-sacking":   ("poly", [(325,250),(556,250),(556,536),(316,536),(318,470),(321,330),(324,262)]),
}
SCALE = 3
for name, (x0,y0,x1,y1,despill) in boxes.items():
    x0-=pad; y0-=pad; x1+=pad; y1+=pad
    crop = im[y0:y1, x0:x1].copy()
    a = fg_soft[y0:y1, x0:x1].copy()
    shp = np.zeros(a.shape, np.uint8)
    kind, geo = SHAPES[name]
    if kind == "poly":
        pts = np.array([(px - x0, py - y0) for px, py in geo], np.int32)
        cv2.fillPoly(shp, [pts], 1)
    else:
        cx, cy, rx, ry = geo
        cv2.ellipse(shp, (cx - x0, cy - y0), (rx, ry), 0, 0, 360, 1, -1)
    a = a * shp
    hard = (a > 0.5).astype(np.uint8)
    hard = cv2.morphologyEx(hard, cv2.MORPH_OPEN, np.ones((2,2),np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(hard, 8)
    keep = np.zeros_like(hard)
    h, w = hard.shape
    if n > 1:
        areas = stats[1:, cv2.CC_STAT_AREA]
        big = int(np.argmax(areas)) + 1
        for i in range(1, n):
            x, y, ww, hh, ar = stats[i]
            touches = x == 0 or y == 0 or x + ww >= w or y + hh >= h
            if i == big or (not touches and ar >= areas.max() * 0.04):
                keep[lab == i] = 1
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((3,3),np.uint8))
    # fill only small interior holes (fibre gaps), never the rope loop
    inv = (1 - keep).astype(np.uint8)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(inv, 4)
    obj_area = keep.sum()
    for i in range(1, n2):
        x, y, ww, hh, ar = st2[i]
        touches = x == 0 or y == 0 or x + ww >= w or y + hh >= h
        if not touches and ar < obj_area * 0.01:
            keep[lab2 == i] = 1
    region = cv2.dilate(keep, np.ones((3,3),np.uint8))
    alpha = np.where(keep == 1, np.maximum(a, 0.0), 0.0)
    alpha = np.where(cv2.erode(keep, np.ones((3,3),np.uint8)) == 1, 1.0, alpha) * region
    alpha = np.clip(alpha, 0, 1)
    c = crop.astype(np.float32)
    b, g, r = c[...,0], c[...,1], c[...,2]
    if despill:
        c[...,1] = np.minimum(g, r)
        if name != "striped-sacking":
            c[...,0] = np.minimum(b, r * 0.97)
    # rebuild edge colours from the object's interior so no felt colour bleeds in
    inner = cv2.erode(keep, np.ones((5,5),np.uint8))
    edge_zone = ((region == 1) & (inner == 0)).astype(np.uint8)
    c = cv2.inpaint(np.clip(c,0,255).astype(np.uint8), edge_zone, 3, cv2.INPAINT_TELEA).astype(np.float32)
    up = cv2.resize(c, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(up, (0,0), 1.2)
    up = np.clip(up * 1.35 - blur * 0.35, 0, 255)
    al = cv2.resize(alpha, None, fx=SCALE, fy=SCALE, interpolation=cv2.INTER_CUBIC)
    al = cv2.GaussianBlur(al, (0,0), 2.0)
    al = cv2.erode(al, np.ones((3,3), np.uint8), iterations=1)
    t = np.clip((al - 0.45) / 0.4, 0, 1)
    al = t * t * (3 - 2 * t)
    rgba = np.dstack([up, al * 255]).astype(np.uint8)
    # trim to content
    ys, xs = np.where(rgba[...,3] > 8)
    rgba = rgba[max(ys.min()-4,0):ys.max()+5, max(xs.min()-4,0):xs.max()+5]
    cv2.imwrite(os.path.join(outdir, f"{name}.webp"), rgba, [cv2.IMWRITE_WEBP_QUALITY, 90])
    cv2.imwrite(os.path.join(outdir, f"{name}.png"), rgba)
    print(name, rgba.shape)
