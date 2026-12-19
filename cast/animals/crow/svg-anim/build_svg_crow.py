#!/usr/bin/env python3
"""Meta crow image -> layered vtracer SVG -> part-transform HTML animation test.
Layers traced separately: background(inpainted) / body / wing / head+beak / cheese.
Run with the vtracer venv python: /tmp/vtracer-venv/bin/python build_svg_crow.py
"""
import json, re, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import vtracer

ROOT = Path(__file__).resolve().parent
KF = ROOT.parent / "keyframes"
LAYERS = ROOT / "layers"; LAYERS.mkdir(exist_ok=True)
W, H = 576, 1024  # trace space; displayed 720x1280

def poly_mask(points_frac):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(x*W, y*H) for x, y in points_frac], fill=255)
    return m

def mask_and(a, b=None, invert_b=False):
    pa, out = a.load(), Image.new("L", (W, H), 0); po = out.load()
    pb = b.load() if b else None
    for y in range(H):
        for x in range(W):
            v = pa[x, y]
            if pb:
                v = v if (pb[x, y] == 0 if invert_b else pb[x, y] > 0) else 0
            po[x, y] = v
    return out

def inpaint(img, hole, dark=False):
    """Diffusion inpaint at quarter res: hole fills from its edges (moon stays moon)."""
    import numpy as np
    sw, sh = W // 4, H // 4
    a = np.asarray(img.resize((sw, sh))).astype(np.float32)
    m = np.asarray(hole.resize((sw, sh))) > 40
    a[m] = a[~m].mean(axis=0)
    for _ in range(400):
        avg = (np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 4
        a[m] = avg[m]
    fill = Image.fromarray(a.astype("uint8")).resize((W, H), Image.BICUBIC)
    if dark:  # body under head/wing: keep feather-dark, no pale seam
        fill = fill.point(lambda v: int(v * 0.35))
    return Image.composite(fill, img, hole.filter(ImageFilter.GaussianBlur(2)))

def trace(png, svg, max_colors, speckle=6):
    cfg = vtracer.Config()
    cfg.max_colors = max_colors
    cfg.filter_speckle = speckle
    cfg.color_precision = 6
    cfg.layer_difference = 20
    cfg.corner_threshold = 60
    cfg.length_threshold = 4
    cfg.splice_threshold = 45
    cfg.path_precision = 1
    vtracer.convert_file(str(png), str(svg), cfg)
    text = svg.read_text()
    return {"file": svg.name, "bytes": len(text), "paths": text.count("<path")}

# ---------- masks from perch-holds ----------
src = Image.open(KF / "perch-holds.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
px = src.load()
crow_roi = poly_mask([(0.50,0.285),(0.66,0.295),(0.83,0.335),(0.80,0.365),(0.72,0.42),
                      (0.735,0.52),(0.66,0.67),(0.57,0.71),(0.60,0.76),(0.48,0.79),
                      (0.40,0.77),(0.30,0.85),(0.10,0.855),(0.065,0.765),(0.16,0.63),
                      (0.20,0.50),(0.30,0.425),(0.43,0.365)])
crow = Image.new("L", (W, H), 0); pc = crow.load(); pr = crow_roi.load()
cheese = Image.new("L", (W, H), 0); pch = cheese.load()
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]
        lum = 0.299*r + 0.587*g + 0.114*b
        if pr[x, y] and lum < 135 and b - r >= -6:
            pc[x, y] = 255
        if 0.70*W < x < 0.88*W and 0.31*H < y < 0.42*H and r > 110 and g > 70 and r - b > 45:
            pch[x, y] = 255
crow = crow.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
crow = mask_and(crow, crow_roi)
cheese = cheese.filter(ImageFilter.MaxFilter(3))
crow = mask_and(crow, cheese, invert_b=True)

head_roi = poly_mask([(0.465,0.30),(0.55,0.282),(0.70,0.30),(0.835,0.338),(0.80,0.368),
                      (0.68,0.385),(0.55,0.40),(0.475,0.375)])
wing_roi = poly_mask([(0.20,0.50),(0.30,0.425),(0.43,0.41),(0.52,0.44),(0.50,0.53),
                      (0.40,0.60),(0.24,0.68),(0.13,0.70),(0.16,0.585)])
head_m = mask_and(crow, head_roi)
wing_m = mask_and(crow, wing_roi)

def layer_png(name, base_img, mask):
    out = base_img.convert("RGBA"); out.putalpha(mask)
    p = LAYERS / f"{name}.png"; out.save(p); return p

hole = mask_and(Image.new("L", (W, H), 255), crow)  # placeholder
hole = Image.new("L", (W, H), 0); ph, pcr, pche = hole.load(), crow.load(), cheese.load()
for y in range(H):
    for x in range(W):
        ph[x, y] = 255 if (pcr[x, y] or pche[x, y]) else 0
hole = hole.filter(ImageFilter.MaxFilter(9))
bg_img = inpaint(src, hole)
# body base: crow with head/wing zones smeared dark so part motion reveals feather, not moon
part_hole = Image.new("L", (W, H), 0); pp, phd, pwg = part_hole.load(), head_m.load(), wing_m.load()
for y in range(H):
    for x in range(W):
        pp[x, y] = 255 if (phd[x, y] or pwg[x, y]) else 0
body_img = inpaint(src, part_hole.filter(ImageFilter.MaxFilter(5)), dark=True)

stats = {}
for name, img, mask, colors in [
    ("background", bg_img, None, 40),
    ("body", body_img, crow, 28),
    ("wing", src, wing_m, 20),
    ("head", src, head_m, 20),
    ("cheese", src, cheese, 10),
]:
    png = LAYERS / f"{name}.png"
    if mask is None:
        img.save(png)
        small = img.resize((W // 2, H // 2), Image.LANCZOS)
        sp = LAYERS / f"{name}-small.png"; small.save(sp)
        stats[name] = trace(sp, LAYERS / f"{name}.svg", 24, speckle=14)
        print(name, stats[name]); continue
    else:
        layer_png(name, img, mask)
    stats[name] = trace(png, LAYERS / f"{name}.svg", colors)
    print(name, stats[name])

# ---------- full-frame traces for comparison ----------
for pose in ["perch-holds", "caw", "drops", "fly-up"]:
    im = Image.open(KF / f"{pose}.jpg").convert("RGB").resize((360, 640), Image.LANCZOS)
    p = LAYERS / f"full-{pose}.png"; im.save(p)
    stats[f"full-{pose}"] = trace(p, LAYERS / f"full-{pose}.svg", 40, speckle=8)
    print(f"full-{pose}", stats[f"full-{pose}"])

# mask contact sheet
sheet = Image.new("RGB", (W*3//2, H//2), (20, 20, 28))
for i, m in enumerate([crow, head_m, wing_m]):
    sheet.paste(m.resize((W//2, H//2)).convert("RGB"), (i*W//2, 0))
sheet.paste(cheese.resize((W//2, H//2)).convert("RGB"), (2*W//2, 0))
sheet.save(ROOT / "masks.png")

# ---------- assemble HTML ----------
def inner(svg_name):
    t = (LAYERS / svg_name).read_text()
    t = re.sub(r"^.*?<svg[^>]*>", "", t, flags=re.S)
    return t.replace("</svg>", "").strip()

groups = '<g id="background" transform="scale(2)">' + inner("background.svg") + "</g>\n" + "\n".join(
    f'<g id="{n}">{inner(n + ".svg")}</g>'
    for n in ["body", "wing", "head", "cheese"])

html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Crow SVG part animation — Ealdforn Studios test</title>
<style>body{{margin:0;background:#0a0c14;display:grid;place-items:center;min-height:100vh}}
#stage{{width:min(100vw,56.25vh);aspect-ratio:9/16;position:relative}}
svg{{width:100%;height:100%;display:block}}
#cap{{position:absolute;top:4%;left:50%;transform:translateX(-50%);background:rgba(10,12,20,.72);
color:#f3e7d2;font:600 25px Georgia,serif;padding:8px 18px;border-radius:999px;white-space:nowrap}}
#bar{{position:absolute;bottom:0;left:0;height:4px;background:#d19a2f;width:0}}</style></head>
<body><div id="stage">
<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{groups}<g id="snow"></g></svg>
<div id="cap"></div><div id="bar"></div></div>
<script>
const $=id=>document.getElementById(id);
const snow=$('snow');let flakes='';
for(let i=0;i<70;i++){{const x=(i*83)%576,y=(i*137)%1024,r=1+(i%3);
 flakes+=`<circle cx="${{x}}" cy="${{y}}" r="${{r}}" fill="#fff" opacity=".55"/>`;}}
snow.innerHTML=flakes;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const seg=(t,a,b)=>clamp((t-a)/(b-a),0,1);
const ease=v=>v*v*(3-2*v);
const DUR=12;
function setBeat(t){{
 t=((t%DUR)+DUR)%DUR;
 // head: proud tilt -> caw up (4-5s) -> look down at fall (6.5-8) -> dejected droop
 let headA = Math.sin(t*1.4)*1.6 - ease(seg(t,4,5))*13 + ease(seg(t,6.2,7.4))*22 + ease(seg(t,9,10.5))*7;
 let headY = Math.sin(t*2.2)*2 - ease(seg(t,4,5))*7 + ease(seg(t,9,10.5))*9;
 $('head').setAttribute('transform',`rotate(${{headA}} 330 385) translate(0 ${{headY}})`);
 // wing: idle flutter, bigger shrug at caw, droop after drop
 let wingA = Math.sin(t*2.6)*1.1 - ease(seg(t,4.2,5))*4 + ease(seg(t,7,9))*5;
 $('wing').setAttribute('transform',`rotate(${{wingA}} 265 455)`);
 // body: breath bob, sink dejected
 let bodyY = Math.sin(t*2.2)*1.6 + ease(seg(t,9,10.5))*7;
 $('body').setAttribute('transform',`translate(0 ${{bodyY}})`);
 $('wing').setAttribute('transform',`translate(0 ${{bodyY}}) rotate(${{wingA}} 265 455)`);
 // cheese: wobble in beak, falls with gravity+spin at 6.2s, lands in snow ~8.6s
 const f=seg(t,6.2,8.6), fall=ease(f)*f*560, spin=f*300;
 const wob = t<6.2 ? Math.sin(t*7)*ease(seg(t,5,6.2))*5 : 0;
 $('cheese').setAttribute('transform',
   `translate(${{wob - f*30}} ${{fall}}) rotate(${{spin + wob}} 455 372)`);
 snow.setAttribute('transform',`translate(0 ${{(t*26)%1024}})`);
 $('cap').textContent = t<4 ? 'The crow holds the cheese.' :
   t<6.2 ? 'Flattered, she opens her beak to sing—' :
   t<9 ? '—and down it falls.' : 'Flattery is not a friend.';
 $('bar').style.width=(t/DUR*100)+'%';
}}
let playing=true,start=performance.now(),offset=0;
function loop(now){{ if(playing) setBeat(offset+(now-start)/1000); requestAnimationFrame(loop); }}
requestAnimationFrame(loop);
const q=new URLSearchParams(location.search);
if(q.has('t')){{playing=false;setBeat(parseFloat(q.get('t')));}}
window.__scene={{duration:DUR,beats:[0,4,6.2,9],setBeat,
 play:()=>{{playing=true;start=performance.now();}},
 pause:()=>{{playing=false;}},seek:setBeat}};
</script></body></html>"""
(ROOT / "crow-svg-anim.html").write_text(html)
stats["html_bytes"] = len(html)
(ROOT / "stats.json").write_text(json.dumps(stats, indent=1))
print("html", len(html))
