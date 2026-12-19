#!/usr/bin/env python3
"""Crow pixel v2: face sharpen + transitions + 20s sequence.

Classic pixel frames (72x128), hard holds, NO alpha crossfade ghost.
Transitions are pixel-space: Bayer-ordered pixel dissolve (blocks switch),
slide offsets, stepwise zoom holds, snow overlay, moon-glow pulse.
Face: head-ROI contrast/sharpness before quantize + amber eye / beak
highlight accent pixels after; cheese ROI saturation boost + gold accent.
"""
import json, math, os, subprocess
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.expanduser("~/workspace/your_files/cartoon-library/animals/crow")
KF = os.path.join(ROOT, "keyframes")
OUT = os.path.join(ROOT, "pixel", "v2")
os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
GW, GH, SCALE, FPS = 72, 128, 10, 24
COLORS = 56

POSES = ["fly-up", "fly-down", "landing", "perch-holds", "preen", "caw", "drops"]
# eye position as fraction of full frame (measured from head crops 2026-12-15)
EYE = {
    "fly-up": (0.670, 0.357), "fly-down": (0.726, 0.327),
    "landing": (0.702, 0.494), "perch-holds": (0.666, 0.317),
    "preen": (0.698, 0.370), "caw": (0.570, 0.329), "drops": (0.828, 0.476),
}
# head ROI box fractions around eye
def head_box(name):
    ex, ey = EYE[name]
    return (max(0, ex - 0.20), max(0, ey - 0.10), min(1, ex + 0.22), min(1, ey + 0.10))

kf_meta = json.load(open(os.path.join(KF, "keyframes.json")))

def enhance_region(im, box_frac, color=1.0, contrast=1.0, sharp=1.0, bright=1.0):
    W, H = im.size
    box = tuple(int(box_frac[i] * (W if i % 2 == 0 else H)) for i in range(4))
    crop = im.crop(box)
    if color != 1: crop = ImageEnhance.Color(crop).enhance(color)
    if contrast != 1: crop = ImageEnhance.Contrast(crop).enhance(contrast)
    if bright != 1: crop = ImageEnhance.Brightness(crop).enhance(bright)
    if sharp != 1: crop = ImageEnhance.Sharpness(crop).enhance(sharp)
    mask = Image.new("L", crop.size, 0)
    d = ImageDraw.Draw(mask)
    m = int(min(crop.size) * 0.12)
    d.rounded_rectangle([m, m, crop.size[0] - m, crop.size[1] - m], radius=m * 2, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(m))
    im.paste(crop, box[:2], mask)
    return im

def load(name):
    im = Image.open(os.path.join(KF, name + ".jpg")).convert("RGB")
    im = ImageEnhance.Color(im).enhance(1.7)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Sharpness(im).enhance(1.4)
    # face sharpen: local contrast + sharpness + sheen saturation
    im = enhance_region(im, head_box(name), color=1.35, contrast=1.38, sharp=2.4)
    # cheese saturation
    bb = kf_meta[name]["cheese_bbox_frac"]
    pad = 0.02
    im = enhance_region(im, (bb[0]-pad, bb[1]-pad, bb[2]+pad, bb[3]+pad),
                        color=2.3, contrast=1.12, bright=1.07)
    return im

sources = {n: load(n) for n in POSES}

# --- shared palette, head + cheese crops weighted in -------------------------
stack = Image.new("RGB", (192, 256 * len(POSES) + 160))
for i, n in enumerate(POSES):
    stack.paste(sources[n].resize((144, 256), Image.LANCZOS), (0, i * 256))
    W, H = sources[n].size
    hb = head_box(n)
    head = sources[n].crop(tuple(int(hb[j] * (W if j % 2 == 0 else H)) for j in range(4)))
    stack.paste(head.resize((48, 64), Image.LANCZOS), (144, i * 256))
    bb = kf_meta[n]["cheese_bbox_frac"]
    crop = sources[n].crop((int(bb[0]*W), int(bb[1]*H), int(bb[2]*W), int(bb[3]*H)))
    stack.paste(crop.resize((24, 22), Image.LANCZOS), (i * 24, 256 * len(POSES)))
pal_img = stack.quantize(colors=COLORS, method=Image.MEDIANCUT)
pal_flat = pal_img.getpalette()[:COLORS * 3]
palette = [tuple(pal_flat[i*3:i*3+3]) for i in range(COLORS)]

EYE_RGB = (232, 138, 30)      # amber accent
GLINT_RGB = (255, 244, 214)
BEAK_RGB = (150, 165, 200)    # slate beak highlight
CHEESE_RGB = (245, 170, 35)   # saturated gold
CHEESE_DK = (196, 116, 18)

def accent_frame(name, idx_img):
    """RGB grid frame with eye/beak/cheese accent pixels."""
    im = idx_img.convert("RGB")
    px = im.load()
    ex, ey = int(EYE[name][0] * GW), int(EYE[name][1] * GH)
    # cheese: saturate gold-ish pixels inside cheese bbox
    bb = kf_meta[name]["cheese_bbox_frac"]
    x0, y0 = int(bb[0]*GW), int(bb[1]*GH)
    x1, y1 = int(bb[2]*GW), int(bb[3]*GH)
    for y in range(max(0, y0), min(GH, y1)):
        for x in range(max(0, x0), min(GW, x1)):
            r, g, b = px[x, y]
            if r > 95 and r >= g >= b and r - b > 25:
                px[x, y] = CHEESE_RGB if r > 150 else CHEESE_DK
    # beak highlight: short slate line from eye toward cheese center
    cx, cy = kf_meta[name]["cheese_center_frac"]
    tx, ty = int(cx * GW), int(cy * GH)
    if name == "drops":  # cheese gone; beak points down-right
        tx, ty = min(GW - 1, ex + 5), min(GH - 1, ey + 5)
    steps = 4
    for s in range(1, steps + 1):
        x = round(ex + (tx - ex) * s / (steps + 2))
        y = round(ey + 1 + (ty - ey) * s / (steps + 2))
        if 0 <= x < GW and 0 <= y < GH:
            px[x, y] = BEAK_RGB
    # amber eye + glint (drawn last, on top)
    if 0 <= ex < GW and 0 <= ey < GH:
        px[ex, ey] = EYE_RGB
        if ex + 1 < GW: px[ex + 1, ey] = EYE_RGB
        px[ex, ey - 1] = GLINT_RGB
    return im

frames = {}
for n in POSES:
    idx = sources[n].resize((GW, GH), Image.LANCZOS).quantize(palette=pal_img, dither=Image.NONE)
    frames[n] = accent_frame(n, idx)
    frames[n].save(os.path.join(OUT, "frames", n + ".png"))
    frames[n].resize((720, 1280), Image.NEAREST).save(os.path.join(OUT, "frames", n + "-x10.png"))
# dejected variant: drops, darkened + desaturated
dej = ImageEnhance.Color(frames["drops"]).enhance(0.45)
dej = ImageEnhance.Brightness(dej).enhance(0.68)
frames["dejected"] = dej
dej.save(os.path.join(OUT, "frames", "dejected.png"))
dej.resize((720, 1280), Image.NEAREST).save(os.path.join(OUT, "frames", "dejected-x10.png"))

# --- 20s timeline -------------------------------------------------------------
# segment: pose(s), seconds, caption, effect
# effects: slide-in, flap, slide-down, zoom-in, bob, zoom-pulse, zoom-low, zoom-out
SEGMENTS = [
    (["fly-up", "fly-down"] * 3, 2.4, "A crow flew through the winter night,", "flap-slide"),
    (["landing"], 1.2, "and landed on the snowy branch.", "slide-down"),
    (["perch-holds"], 2.6, "She held her stolen cheese up to the moon.", "zoom-in"),
    (["preen", "perch-holds", "preen", "perch-holds"], 2.4,
     "She preened, and nibbled, and glowed with pride.", "bob"),
    (["perch-holds"], 2.2, "\"What a voice you must have!\" said the fox below.", "zoom-in"),
    (["caw"], 2.4, "So the crow opened her beak — and cawed!", "zoom-pulse"),
    (["drops"], 2.8, "Down fell the cheese, into the snow.", "zoom-low"),
    (["dejected"], 4.0, "Flattery is not a friend.", "zoom-out"),
]
DURATION = sum(s[1] for s in SEGMENTS)
assert abs(DURATION - 20.0) < 1e-9, DURATION
TRANS = 0.36  # pixel-dissolve seconds between segments (not flap cuts)

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

def pose_at(seg, local):
    poses, secs = seg[0], seg[1]
    i = min(len(poses) - 1, int(local / secs * len(poses)))
    return poses[i]

def transform(im, effect, p, t):
    """Pixel-space transform; p = segment progress 0..1."""
    if effect == "flap-slide":
        dx = int(-14 * max(0.0, 1 - p * 2.2))          # slide in from left
        dy = int(round(math.sin(t * 9) * 1))            # flap bob 1px
        out = Image.new("RGB", (GW, GH), (10, 13, 24))
        out.paste(im, (dx, dy)); return out
    if effect == "slide-down":
        dy = int(-10 * max(0.0, 1 - p * 1.8))
        out = Image.new("RGB", (GW, GH), (10, 13, 24))
        out.paste(im, (0, dy)); return out
    if effect == "bob":
        dy = 1 if int(t * 2.5) % 2 else 0
        out = Image.new("RGB", (GW, GH), (10, 13, 24))
        out.paste(im, (0, dy)); return out
    # zooms: stepwise crop, nearest back to grid (classic)
    if effect == "zoom-in":   s, cx, cy = 1.0 + 0.16 * p, 0.52, 0.42
    elif effect == "zoom-pulse": s, cx, cy = 1.10 + 0.05 * math.sin(p * math.pi * 3), 0.55, 0.38
    elif effect == "zoom-low":   s, cx, cy = 1.0 + 0.18 * p, 0.55, 0.62
    elif effect == "zoom-out":   s, cx, cy = 1.16 - 0.16 * p, 0.52, 0.48
    else: return im
    w, h = GW / s, GH / s
    x0 = min(max(0, cx * GW - w / 2), GW - w)
    y0 = min(max(0, cy * GH - h / 2), GH - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((GW, GH), Image.NEAREST)

def dissolve(a, b, p):
    """Bayer pixel dissolve: blocks switch, no alpha ghost."""
    out = a.copy(); pa, pb, po = a.load(), b.load(), out.load()
    thr = p * 16
    for y in range(GH):
        brow = BAYER[y % 4]
        for x in range(GW):
            if brow[x % 4] < thr:
                po[x, y] = pb[x, y]
    return out

# deterministic snow (grid space) + moon glow
SNOW = [((i * 37) % GW, (i * 53) % GH, 0.6 + (i % 5) * 0.35) for i in range(90)]
def overlay(im, t, heavy=False):
    out = im.copy(); px = out.load()
    glow = 10 + int(8 * (0.5 + 0.5 * math.sin(t * 1.4)))
    for y in range(GH):
        for x in range(GW):
            d = math.hypot(x - 36, (y - 34) * 1.0)
            if 25 < d < 33:
                r, g, b = px[x, y]
                k = glow * (1 - abs(d - 29) / 4)
                px[x, y] = (min(255, int(r + k)), min(255, int(g + k)), min(255, int(b + k * 0.85)))
    n = 90 if heavy else 55
    for i in range(n):
        x0, y0, sp = SNOW[i]
        x = (x0 + int(t * sp * 2)) % GW
        y = (y0 + int(t * sp * 14)) % GH
        px[x, y] = (245, 248, 255)
    return out

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)

def caption_overlay(big, text, alpha=235):
    d = ImageDraw.Draw(big, "RGBA")
    # wrap to <= 30 chars
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > 30: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur)
    lh = 44; h = lh * len(lines) + 28
    y0 = 118
    d.rounded_rectangle([46, y0, 674, y0 + h], radius=22, fill=(8, 10, 20, alpha),
                        outline=(217, 164, 65, alpha), width=3)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=font)
        d.text(((720 - tw) / 2, y0 + 14 + i * lh), ln, font=font, fill=(246, 236, 210, 255))
    return big

starts, acc = [], 0.0
for s in SEGMENTS:
    starts.append(acc); acc += s[1]

def seg_frame(i, t):
    seg = SEGMENTS[i]; local = t - starts[i]; p = local / seg[1]
    return transform(frames[pose_at(seg, local)], seg[3], p, t)

def render(t):
    i = max(j for j in range(len(SEGMENTS)) if t >= starts[j])
    im = seg_frame(i, t)
    # pixel dissolve in from previous segment
    if i > 0 and t - starts[i] < TRANS:
        prev = seg_frame(i - 1, starts[i] - 1 / FPS)
        im = dissolve(prev, im, (t - starts[i]) / TRANS)
    im = overlay(im, t, heavy=(i == len(SEGMENTS) - 1))
    big = im.resize((720, 1280), Image.NEAREST)
    cap = SEGMENTS[i][2]
    # caption fade-step: hide during first 0.2s of dissolve
    if not (i > 0 and t - starts[i] < 0.2):
        big = caption_overlay(big, cap)
    if i == len(SEGMENTS) - 1 and t - starts[i] > 2.6:
        d = ImageDraw.Draw(big, "RGBA")
        txt = "EALDFORN STUDIOS"
        tw = d.textlength(txt, font=font_sm)
        d.text(((720 - tw) / 2, 1150), txt, font=font_sm, fill=(217, 164, 65, 255))
    return big

seqdir = os.path.join(OUT, "_seq"); os.makedirs(seqdir, exist_ok=True)
nframes = int(DURATION * FPS)
for f in range(nframes):
    render(f / FPS).save(os.path.join(seqdir, f"{f:04d}.png"))
subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(seqdir, "%04d.png"),
                "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "18",
                os.path.join(OUT, "crow-pixel-v2-preview.mp4")], check=True, capture_output=True)

# contact sheet: v1 frame vs v2 frame (face/cheese) + timeline stills
v1dir = os.path.join(ROOT, "pixel", "frames-72x128")
cw, ch = 240, 427
sheet = Image.new("RGB", (cw * len(POSES), ch * 2 + 40), (16, 18, 28))
d = ImageDraw.Draw(sheet)
font18 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
for i, n in enumerate(POSES):
    sheet.paste(Image.open(os.path.join(v1dir, n + ".png")).convert("RGB").resize((cw, ch), Image.NEAREST), (i * cw, 0))
    sheet.paste(frames[n].resize((cw, ch), Image.NEAREST), (i * cw, ch))
    d.text((i * cw + 8, ch * 2 + 8), n, fill=(235, 230, 215), font=font18)
for r, t_ in enumerate(["v1", "v2 face+cheese"]):
    d.rectangle([0, r * ch, 150, r * ch + 30], fill=(0, 0, 0))
    d.text((8, r * ch + 5), t_, fill=(255, 220, 130), font=font18)
sheet.save(os.path.join(OUT, "contact-sheet-v2.png"))

stills_t = [0.6, 2.2, 3.0, 5.0, 7.2, 9.4, 11.5, 13.5, 16.5, 19.4]
sheet2 = Image.new("RGB", (cw * 5, ch * 2 + 40), (16, 18, 28))
d2 = ImageDraw.Draw(sheet2)
for i, tt in enumerate(stills_t):
    sheet2.paste(render(tt).resize((cw, ch), Image.LANCZOS), ((i % 5) * cw, (i // 5) * ch))
    d2.text(((i % 5) * cw + 8, (i // 5) * ch + ch - 28), f"t={tt}s", fill=(255, 220, 130), font=font18)
sheet2.save(os.path.join(OUT, "timeline-stills-v2.png"))

meta = {
    "title": "Crow pixel v2 — face sharpen + transitions, 20s",
    "duration": DURATION, "fps": FPS, "grid": [GW, GH],
    "segments": [{"poses": s[0], "seconds": s[1], "caption": s[2], "effect": s[3],
                  "start": starts[i]} for i, s in enumerate(SEGMENTS)],
    "transitions": "Bayer pixel dissolve 0.36s between segments; flap hard cuts; slide-in/down; stepwise zoom holds; snow overlay; moon glow pulse. No alpha crossfade.",
    "face": "head-ROI contrast1.38/sharp2.4/color1.35 pre-quantize; amber eye+glint and slate beak accent pixels post; cheese saturation2.3 + gold accent recolor",
    "eye_frac": EYE,
}
json.dump(meta, open(os.path.join(OUT, "timeline-v2.json"), "w"), indent=1)
print("duration", DURATION, "frames", nframes)
for f in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, f)
    if os.path.isfile(p): print(f, os.path.getsize(p))
