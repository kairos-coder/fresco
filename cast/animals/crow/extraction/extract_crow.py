#!/usr/bin/env python3
"""Crow template breakdown on OptiPlex: pure PIL (no numpy/cv2/potrace available).
Segment dark blue/purple crow vs grey moon/sky/trees by blue-excess threshold,
largest component + hole fill, directed-edge contour -> simplified SVG path,
palette extraction, and a quantized pixel-map (PNG/SVG/JSON).
ROI-assisted heuristic test, not a general background remover.
"""
import json, math, os, sys
from collections import deque, Counter
from PIL import Image, ImageDraw, ImageFilter

SRC = sys.argv[1] if len(sys.argv) > 1 else "meta-template-crow.jpg"
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
os.makedirs(OUT, exist_ok=True)

orig = Image.open(SRC).convert("RGB")
OW, OH = orig.size
SCALE = 0.5
W, H = int(OW * SCALE), int(OH * SCALE)          # 576x1024 working size
im = orig.resize((W, H), Image.LANCZOS)
px = im.load()

# ROI around crow+cheese (fraction of frame), excludes most trees/sky
RX0, RY0, RX1, RY1 = int(W*0.13), int(H*0.14), int(W*0.90), int(H*0.995)

def crow_candidate(r, g, b):
    lum = 0.2126*r + 0.7152*g + 0.0722*b
    return lum < 105 and (b - r) >= 2 and b >= g - 2

def crow_roi(x, y):
    """Anatomical ROI caps (working coords): exclude forest band right of tail,
    branch right of feet. Orig-coord caps halved."""
    yo, xo = y*2, x*2
    xmax = 980 if yo < 650 else 830 if yo < 1050 else 740 if yo < 1300 else 505 if yo < 1600 else 495
    xmin = 180 if yo < 1500 else 340
    return xmin <= xo <= xmax

def cheese_candidate(r, g, b):
    return r > 115 and g > 80 and b < 140 and (r - b) > 50 and (r - g) > 15

def build_mask(fn, box, roi=None):
    m = bytearray(W*H)
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        base = y*W
        for x in range(x0, x1):
            if fn(*px[x, y]) and (roi is None or roi(x, y)):
                m[base+x] = 1
    return m

def components(m):
    seen = bytearray(W*H)
    comps = []
    for i in range(W*H):
        if m[i] and not seen[i]:
            q = deque([i]); seen[i] = 1; cells = []
            while q:
                c = q.popleft(); cells.append(c)
                x, y = c % W, c // W
                for nx, ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if 0 <= nx < W and 0 <= ny < H:
                        n = ny*W+nx
                        if m[n] and not seen[n]:
                            seen[n] = 1; q.append(n)
            comps.append(cells)
    return sorted(comps, key=len, reverse=True)

def fill_holes(m, box):
    """Flood background from ROI border through non-mask; unreached non-mask = hole."""
    x0, y0, x1, y1 = box
    bg = bytearray(W*H)
    q = deque()
    for x in range(x0, x1):
        for y in (y0, y1-1):
            i = y*W+x
            if not m[i] and not bg[i]: bg[i] = 1; q.append(i)
    for y in range(y0, y1):
        for x in (x0, x1-1):
            i = y*W+x
            if not m[i] and not bg[i]: bg[i] = 1; q.append(i)
    while q:
        c = q.popleft(); x, y = c % W, c // W
        for nx, ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if x0 <= nx < x1 and y0 <= ny < y1:
                n = ny*W+nx
                if not m[n] and not bg[n]:
                    bg[n] = 1; q.append(n)
    out = bytearray(m); filled = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            i = y*W+x
            if not m[i] and not bg[i]:
                out[i] = 1; filled += 1
    return out, filled

def largest_clean(m, box, close=7, keep_boxes=()):
    # morphological close (dilate then erode) to bridge hatching gaps
    img = Image.frombytes("L", (W, H), bytes(v*255 for v in m))
    if close:
        img = img.filter(ImageFilter.MaxFilter(close)).filter(ImageFilter.MinFilter(close))
    m2 = bytearray(1 if v else 0 for v in img.tobytes())
    comps = components(m2)
    keep = bytearray(W*H); kept = []
    for idx, cells in enumerate(comps):
        xs = [c % W for c in cells]; ys = [c // W for c in cells]
        cx, cy = sum(xs)/len(xs), sum(ys)/len(ys)
        in_box = any(x0 <= cx <= x1 and y0 <= cy <= y1 for x0, y0, x1, y1 in keep_boxes)
        tail_ok = min(xs)*2 >= 350 and max(xs)*2 <= 530
        if idx == 0 or (len(cells) >= 120 and in_box and (cy < 555 or tail_ok)):
            kept.append({"px": len(cells),
                         "bbox_orig": [min(xs)*2, min(ys)*2, max(xs)*2, max(ys)*2]})
            for c in cells:
                keep[c] = 1
    filled_mask, filled = fill_holes(keep, box)
    return filled_mask, {"components": len(comps),
                          "largest": len(comps[0]),
                          "second": len(comps[1]) if len(comps) > 1 else 0,
                          "kept_components": kept,
                          "holes_filled_px": filled,
                          "final_px": sum(filled_mask)}

crow_raw = build_mask(crow_candidate, (RX0, RY0, RX1, RY1), roi=crow_roi)
HEAD_BOX = (250, 160, 455, 335)   # working coords
TAIL_BOX = (150, 555, 272, 1023)
crow, crow_stats = largest_clean(crow_raw, (RX0, RY0, RX1, RY1),
                                 keep_boxes=(HEAD_BOX, TAIL_BOX))
cheese_box = (int(W*0.55), int(H*0.16), int(W*0.90), int(H*0.34))
cheese_raw = build_mask(cheese_candidate, cheese_box)
cheese, cheese_stats = largest_clean(cheese_raw, cheese_box)

def bbox(m):
    xs = [i % W for i, v in enumerate(m) if v]
    ys = [i // W for i, v in enumerate(m) if v]
    return min(xs), min(ys), max(xs), max(ys)

cb = bbox(crow); hb = bbox(cheese)
ub = (min(cb[0], hb[0]), min(cb[1], hb[1]), max(cb[2], hb[2]), max(cb[3], hb[3]))

# ---------- contour: directed boundary edges, longest loop, simplify ----------
def contour(m):
    edges = {}
    def add(a, b):
        edges.setdefault(a, []).append(b)
    for y in range(H):
        for x in range(W):
            if not m[y*W+x]:
                continue
            if y == 0 or not m[(y-1)*W+x]: add((x, y), (x+1, y))
            if x == W-1 or not m[y*W+x+1]: add((x+1, y), (x+1, y+1))
            if y == H-1 or not m[(y+1)*W+x]: add((x+1, y+1), (x, y+1))
            if x == 0 or not m[y*W+x-1]: add((x, y+1), (x, y))
    loops = []
    while edges:
        start = next(iter(edges))
        loop = [start]; cur = start; prev_dir = None
        while True:
            outs = edges.get(cur, [])
            if not outs:
                break
            if prev_dir is None or len(outs) == 1:
                nxt = outs.pop()
            else:
                # prefer right turn, then straight, then left, then back (image coords, y down)
                def rank(o):
                    d = (o[0]-cur[0], o[1]-cur[1])
                    cross = prev_dir[0]*d[1] - prev_dir[1]*d[0]
                    dot = prev_dir[0]*d[0] + prev_dir[1]*d[1]
                    return {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[(cross if cross else 0, dot if not cross else 0)] if False else (0 if cross > 0 else 1 if dot > 0 else 2 if cross < 0 else 3)
                nxt = min(outs, key=rank); outs.remove(nxt)
            if not outs:
                edges.pop(cur, None)
            prev_dir = (nxt[0]-cur[0], nxt[1]-cur[1])
            cur = nxt
            if cur == start:
                break
            loop.append(cur)
        if len(loop) > 3:
            loops.append(loop)
    return sorted(loops, key=len, reverse=True)

def simplify(pts, eps):
    # drop collinear, then Douglas-Peucker on closed loop (split at farthest pair approx: index 0 and mid)
    p = []
    n = len(pts)
    for i in range(n):
        a, b, c = pts[i-1], pts[i], pts[(i+1) % n]
        if (b[0]-a[0])*(c[1]-b[1]) != (b[1]-a[1])*(c[0]-b[0]):
            p.append(b)
    def dp(chain, eps):
        if len(chain) <= 2:
            return chain
        a, b = chain[0], chain[-1]
        dx, dy = b[0]-a[0], b[1]-a[1]
        norm = math.hypot(dx, dy) or 1
        dmax, idx = 0, 0
        for i in range(1, len(chain)-1):
            d = abs(dy*chain[i][0] - dx*chain[i][1] + b[0]*a[1] - b[1]*a[0]) / norm
            if d > dmax: dmax, idx = d, i
        if dmax > eps:
            return dp(chain[:idx+1], eps)[:-1] + dp(chain[idx:], eps)
        return [a, b]
    mid = len(p)//2
    return dp(p[:mid+1], eps)[:-1] + dp(p[mid:] + [p[0]], eps)[:-1]

crow_loops = [l for l in contour(crow) if len(l) >= 40]
cheese_loops = [l for l in contour(cheese) if len(l) >= 20]
crow_loop = crow_loops[0]
crow_polys = [simplify(l, 1.6) for l in crow_loops]
cheese_polys = [simplify(l, 1.2) for l in cheese_loops]
crow_poly = crow_polys[0]; cheese_poly = cheese_polys[0]

def path_d(poly, ox, oy):
    pts = [(x-ox, y-oy) for x, y in poly]
    return "M" + " L".join(f"{x},{y}" for x, y in pts) + " Z"

vw, vh = ub[2]-ub[0]+1, ub[3]-ub[1]+1
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw*2}" height="{vh*2}">
<title>Crow silhouette traced from meta-template-crow.jpg (OptiPlex pure-PIL test)</title>
<path d="{' '.join(path_d(p, ub[0], ub[1]) for p in cheese_polys)}" fill="#d9a441"/>
<path d="{' '.join(path_d(p, ub[0], ub[1]) for p in crow_polys)}" fill="#14101f"/>
</svg>
'''
open(os.path.join(OUT, "crow-silhouette.svg"), "w").write(svg)

# ---------- masks, cutout, overlay ----------
def mask_img(m):
    return Image.frombytes("L", (W, H), bytes(v*255 for v in m))

mask_img(crow).save(os.path.join(OUT, "crow-mask.png"))
mask_img(cheese).save(os.path.join(OUT, "cheese-mask.png"))

alpha = Image.new("L", (W, H), 0)
ap = alpha.load()
for i in range(W*H):
    if crow[i] or cheese[i]:
        ap[i % W, i // W] = 255
cut = im.convert("RGBA"); cut.putalpha(alpha)
cut.crop(ub).save(os.path.join(OUT, "crow-cutout.png"))
# full-res cutout: upscale alpha nearest, apply to original
alpha_full = alpha.resize((OW, OH), Image.NEAREST)
cut_full = orig.convert("RGBA"); cut_full.putalpha(alpha_full)
fb = tuple(int(v/SCALE) for v in ub)
cut_full.crop(fb).save(os.path.join(OUT, "crow-cutout-fullres.png"))

overlay = im.convert("RGBA")
tint = Image.new("RGBA", (W, H), (255, 0, 160, 110))
overlay = Image.composite(tint, overlay, mask_img(crow).point(lambda v: 110 if v else 0))
tint2 = Image.new("RGBA", (W, H), (255, 200, 0, 130))
overlay = Image.composite(tint2, overlay, mask_img(cheese).point(lambda v: 130 if v else 0))
overlay.convert("RGB").save(os.path.join(OUT, "mask-overlay.png"))

sil = Image.new("RGB", (vw, vh), (238, 230, 214))
d = ImageDraw.Draw(sil)
for p in cheese_polys:
    d.polygon([(x-ub[0], y-ub[1]) for x, y in p], fill=(217, 164, 65))
for p in crow_polys:
    d.polygon([(x-ub[0], y-ub[1]) for x, y in p], fill=(20, 16, 31))
sil.save(os.path.join(OUT, "crow-silhouette.png"))

# ---------- palette from masked crow pixels ----------
samples = []
for i in range(0, W*H, 2):
    if crow[i]:
        samples.append(px[i % W, i // W])
strip = Image.new("RGB", (len(samples), 1))
strip.putdata(samples)
q = strip.quantize(colors=12, method=Image.MEDIANCUT)
pal = q.getpalette()[:36]
counts = sorted(q.histogram()[:12], reverse=True)
# map count back to palette index
hist = q.histogram()[:12]
order = sorted(range(12), key=lambda i: -hist[i])
palette = []
for i in order:
    rgb = tuple(pal[i*3:i*3+3])
    palette.append({"hex": "#%02x%02x%02x" % rgb, "rgb": list(rgb),
                    "share": round(hist[i]/len(samples), 4)})
json.dump(palette, open(os.path.join(OUT, "palette.json"), "w"), indent=1)
sw = Image.new("RGB", (12*64, 96), (255, 255, 255))
ds = ImageDraw.Draw(sw)
for i, p in enumerate(palette):
    ds.rectangle([i*64, 0, i*64+63, 63], fill=tuple(p["rgb"]))
    ds.text((i*64+2, 68), p["hex"], fill=(0, 0, 0))
    ds.text((i*64+2, 82), f"{p['share']:.0%}", fill=(0, 0, 0))
sw.save(os.path.join(OUT, "palette.png"))

# ---------- pixel map: block-average masked cells, k-means quantize ----------
PW = 72
bw = vw / PW
PH = int(round(vh / bw))
cells = []   # (avg rgb or None)
for gy in range(PH):
    for gx in range(PW):
        x0 = int(ub[0] + gx*bw); x1 = max(x0+1, int(ub[0] + (gx+1)*bw))
        y0 = int(ub[1] + gy*bw); y1 = max(y0+1, int(ub[1] + (gy+1)*bw))
        tot = [0, 0, 0]; n = 0; area = 0; nch = 0
        for y in range(y0, min(y1, H)):
            for x in range(x0, min(x1, W)):
                area += 1
                if crow[y*W+x] or cheese[y*W+x]:
                    c = px[x, y]; tot[0] += c[0]; tot[1] += c[1]; tot[2] += c[2]; n += 1
                    if cheese[y*W+x]: nch += 1
        if area and n/area > 0.35:
            cells.append(("cheese" if nch > n*0.5 else "crow",
                          tuple(t//n for t in tot)))
        else:
            cells.append(None)

for gy in range(PH):
    row = cells[gy*PW:(gy+1)*PW]
    idx = [i for i, c in enumerate(row) if c]
    if len(idx) >= 2:
        for i in range(idx[0], idx[-1]+1):
            if row[i] is None:
                near = min(idx, key=lambda j: abs(j-i))
                if abs(near-i) <= 10:
                    cells[gy*PW+i] = row[near]
filled = [c[1] for c in cells if c and c[0] == "crow"]
K = 9
centers = [filled[int(i*(len(filled)-1)/(K-1))] for i in range(K)]
for _ in range(24):
    groups = [[] for _ in range(K)]
    for c in filled:
        k = min(range(K), key=lambda j: sum((c[t]-centers[j][t])**2 for t in range(3)))
        groups[k].append(c)
    new = []
    for j, g in enumerate(groups):
        new.append(tuple(sum(c[t] for c in g)//len(g) for t in range(3)) if g else centers[j])
    if new == centers:
        break
    centers = new
# sort centers dark -> light, remap
order = sorted(range(K), key=lambda j: sum(centers[j]))
remap = {old: new for new, old in enumerate(order)}
centers = [centers[o] for o in order]
GOLD = (201, 154, 62)
grid = []
for c in cells:
    if c is None:
        grid.append(-1)
    elif c[0] == "cheese":
        grid.append(K)   # gold slot after crow centers
    else:
        k = min(range(K), key=lambda j: sum((c[1][t]-centers[j][t])**2 for t in range(3)))
        grid.append(remap[k])
centers = centers + [GOLD]
pm_palette = ["#%02x%02x%02x" % c for c in centers]
rows = []
for gy in range(PH):
    rows.append("".join("." if grid[gy*PW+gx] < 0 else str(grid[gy*PW+gx])
                        for gx in range(PW)))
json.dump({"width": PW, "height": PH, "palette": pm_palette, "rows": rows,
           "note": "digit = palette index, . = transparent; block-averaged from masked crow+cheese"},
          open(os.path.join(OUT, "pixel-map.json"), "w"), indent=1)

pm = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
pm.putdata([(0, 0, 0, 0) if g < 0 else centers[g] + (255,) for g in grid])
pm.resize((PW*8, PH*8), Image.NEAREST).save(os.path.join(OUT, "pixel-map.png"))

rects = []
for gy in range(PH):
    gx = 0
    while gx < PW:
        g = grid[gy*PW+gx]
        if g < 0:
            gx += 1; continue
        x0 = gx
        while gx < PW and grid[gy*PW+gx] == g:
            gx += 1
        rects.append(f'<rect x="{x0}" y="{gy}" width="{gx-x0}" height="1" fill="{pm_palette[g]}"/>')
open(os.path.join(OUT, "pixel-map.svg"), "w").write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" '
    f'width="{PW*8}" height="{PH*8}" shape-rendering="crispEdges">\n'
    + "\n".join(rects) + "\n</svg>\n")

# ---------- measurements ----------
row_widths = []
for frac in [0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95]:
    y = int(cb[1] + frac*(cb[3]-cb[1]))
    xs = [x for x in range(W) if crow[y*W+x]]
    row_widths.append({"y_frac": frac, "y_orig": int(y/SCALE),
                       "width_orig_px": int((max(xs)-min(xs)+1)/SCALE) if xs else 0,
                       "x_span_orig": [int(min(xs)/SCALE), int(max(xs)/SCALE)] if xs else None})

stats = {
    "source": os.path.basename(SRC), "orig_size": [OW, OH], "working_size": [W, H],
    "roi_working": [RX0, RY0, RX1, RY1],
    "threshold": "crow: lum<105 and (B-R)>=2 and B>=G-2, anatomical ROI caps, close5, keep largest+head/tail-box comps>=120px ; cheese: R>115,G>80,B<140,R-B>50",
    "crow": crow_stats, "cheese": cheese_stats,
    "crow_bbox_working": list(cb), "crow_bbox_orig": [int(v/SCALE) for v in cb],
    "cheese_bbox_orig": [int(v/SCALE) for v in hb],
    "crow_bbox_w_h_orig": [int((cb[2]-cb[0]+1)/SCALE), int((cb[3]-cb[1]+1)/SCALE)],
    "crow_w_over_h": round((cb[2]-cb[0]+1)/(cb[3]-cb[1]+1), 3),
    "contour_points_raw": len(crow_loop), "contour_points_simplified": sum(len(p) for p in crow_polys), "contour_loops": len(crow_polys),
    "cheese_contour_points_simplified": len(cheese_poly),
    "palette": palette, "pixel_map": {"w": PW, "h": PH, "palette": pm_palette,
                                      "filled_cells": len(filled)},
    "row_widths": row_widths,
}
json.dump(stats, open(os.path.join(OUT, "stats.json"), "w"), indent=1)
print(json.dumps(stats, indent=1))

# ---------- contact sheet ----------
panels = []
def panel(img, label):
    p = img.convert("RGB")
    p.thumbnail((360, 640))
    canvas = Image.new("RGB", (360, 672), (24, 24, 28))
    canvas.paste(p, ((360-p.width)//2, 28))
    ImageDraw.Draw(canvas).text((8, 8), label, fill=(255, 255, 255))
    return canvas

checker = Image.new("RGB", (vw, vh), (200, 200, 200))
dc = ImageDraw.Draw(checker)
for yy in range(0, vh, 24):
    for xx in range(0, vw, 24):
        if (xx//24 + yy//24) % 2:
            dc.rectangle([xx, yy, xx+23, yy+23], fill=(150, 150, 150))
checker.paste(cut.crop(ub), (0, 0), cut.crop(ub))

panels = [panel(im, "1 original (working)"),
          panel(overlay.convert("RGB"), "2 mask overlay magenta/yellow"),
          panel(checker, "3 cutout on checker"),
          panel(sil, "4 silhouette SVG render"),
          panel(pm.resize((PW*6, PH*6), Image.NEAREST).convert("RGBA"), "5 pixel map 72 wide")]
sheet = Image.new("RGB", (360*len(panels), 672), (24, 24, 28))
for i, p in enumerate(panels):
    sheet.paste(p, (i*360, 0))
sheet.save(os.path.join(OUT, "contact-sheet.png"))
print("done", OUT)
