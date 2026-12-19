#!/usr/bin/env python3
"""Classic pixel-frame crow: Meta keyframes -> shared-palette pixel grids.

No crossfade/morph. Each pose is one hard pixel frame, held classic timing.
Grids 72x128 (x10 = 720x1280) and 36x64 (x20). One global 48-color palette
for every frame (no per-frame palette flicker); cheese crops are weighted into
the palette stack so the gold survives quantization against the moon.
"""
import json, os, subprocess
from PIL import Image, ImageEnhance, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/your_files/cartoon-library/animals/crow")
KF = os.path.join(ROOT, "keyframes")
OUT = os.path.join(ROOT, "pixel")
os.makedirs(OUT, exist_ok=True)

# pose name -> story label
POSES = [
    ("fly-up",      "Fly — wings up"),
    ("fly-down",    "Fly — downstroke"),
    ("landing",     "Landing"),
    ("perch-holds", "Holds the cheese"),
    ("preen",       "Eats / preens"),
    ("caw",         "Caws"),
    ("drops",       "Drops the cheese"),
]
# classic hold timing: (pose, seconds, caption) — hard cuts only
SEQUENCE = [
    ("fly-up",      0.42, "A crow flew through the winter night,"),
    ("fly-down",    0.42, "a crow flew through the winter night,"),
    ("fly-up",      0.42, "with stolen cheese in her beak."),
    ("fly-down",    0.42, "with stolen cheese in her beak."),
    ("landing",     0.90, "She landed on the snowy branch."),
    ("perch-holds", 1.80, "She held her prize up to the moon."),
    ("preen",       1.40, "She preened, and nibbled, and glowed."),
    ("perch-holds", 0.90, "\"What a voice you must have!\" said the fox."),
    ("caw",         1.40, "So the crow opened her beak and cawed —"),
    ("drops",       2.40, "and down fell the cheese. Flattery is not a friend."),
]
GRIDS = [(72, 128), (36, 64)]
COLORS = 48

kf_meta = json.load(open(os.path.join(KF, "keyframes.json")))

def load(name):
    im = Image.open(os.path.join(KF, name + ".jpg")).convert("RGB")
    im = ImageEnhance.Color(im).enhance(1.6)      # keep cheese gold / purple sheen
    im = ImageEnhance.Contrast(im).enhance(1.06)
    return im

sources = {n: load(n) for n, _ in POSES}

# --- one shared palette -------------------------------------------------------
stack = Image.new("RGB", (144, 256 * len(POSES) + 128))
for i, (n, _) in enumerate(POSES):
    stack.paste(sources[n].resize((144, 256), Image.LANCZOS), (0, i * 256))
    bb = kf_meta[n]["cheese_bbox_frac"]; W, H = sources[n].size
    crop = sources[n].crop((int(bb[0]*W), int(bb[1]*H), int(bb[2]*W), int(bb[3]*H)))
    stack.paste(crop.resize((20, 18), Image.LANCZOS), (i * 20, 256 * len(POSES)))
pal_img = stack.quantize(colors=COLORS, method=Image.MEDIANCUT)
pal_flat = pal_img.getpalette()[:COLORS * 3]
palette = ["#%02x%02x%02x" % tuple(pal_flat[i*3:i*3+3]) for i in range(COLORS)]

def rle_rows(idx_img):
    w, h = idx_img.size; px = list(idx_img.getdata()); rows = []
    for y in range(h):
        row = px[y*w:(y+1)*w]; runs = []; cur, cnt = row[0], 1
        for v in row[1:]:
            if v == cur: cnt += 1
            else: runs.append([cnt, cur]); cur, cnt = v, 1
        runs.append([cnt, cur]); rows.append(runs)
    return rows

data = {
    "title": "Crow — classic pixel frames",
    "source": "Meta keyframe variations in ../keyframes/ (Matthew-generated)",
    "method": "downscale LANCZOS -> shared 48-color median-cut palette, dither NONE, hard frame holds, no crossfade",
    "palette": palette,
    "sequence": [{"pose": p, "seconds": s, "caption": c} for p, s, c in SEQUENCE],
    "duration": round(sum(s for _, s, _ in SEQUENCE), 2),
    "grids": {},
}

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)

for gw, gh in GRIDS:
    gdir = os.path.join(OUT, f"frames-{gw}x{gh}"); os.makedirs(gdir, exist_ok=True)
    scale = 720 // gw
    frames = {}
    sheet = Image.new("RGB", (gw * scale // 2 * len(POSES), gh * scale // 2 + 34), (16, 18, 28))
    d = ImageDraw.Draw(sheet)
    for i, (n, label) in enumerate(POSES):
        idx = sources[n].resize((gw, gh), Image.LANCZOS).quantize(palette=pal_img, dither=Image.NONE)
        idx.save(os.path.join(gdir, n + ".png"))                                   # native sprite
        big = idx.convert("RGB").resize((720, 1280), Image.NEAREST)
        big.save(os.path.join(gdir, f"{n}-x{scale}.png"))                         # phone-size nearest
        frames[n] = {"label": label, "rows_rle": rle_rows(idx)}
        half = idx.convert("RGB").resize((gw * scale // 2, gh * scale // 2), Image.NEAREST)
        sheet.paste(half, (i * gw * scale // 2, 0))
        d.text((i * gw * scale // 2 + 8, gh * scale // 2 + 6), f"{i+1} {n}", fill=(235, 230, 215), font=font_sm)
    sheet.save(os.path.join(OUT, f"sprite-sheet-{gw}x{gh}.png"))
    data["grids"][f"{gw}x{gh}"] = {"w": gw, "h": gh, "frames": frames}

json.dump(data, open(os.path.join(OUT, "pixel-frames.json"), "w"), separators=(",", ":"))

# --- contact sheet: original vs 72 vs 36 --------------------------------------
cw, ch = 240, 427
sheet = Image.new("RGB", (cw * len(POSES), ch * 3 + 40), (16, 18, 28))
d = ImageDraw.Draw(sheet)
for i, (n, label) in enumerate(POSES):
    sheet.paste(sources[n].resize((cw, ch), Image.LANCZOS), (i * cw, 0))
    for r, (gw, gh) in enumerate(GRIDS):
        p = Image.open(os.path.join(OUT, f"frames-{gw}x{gh}", n + ".png")).convert("RGB")
        sheet.paste(p.resize((cw, ch), Image.NEAREST), (i * cw, ch * (r + 1)))
    d.text((i * cw + 8, ch * 3 + 8), f"{i+1} {n}", fill=(235, 230, 215), font=font_sm)
for r, t in enumerate(["original", "72x128", "36x64"]):
    d.rectangle([0, r * ch, 108, r * ch + 30], fill=(0, 0, 0))
    d.text((8, r * ch + 5), t, fill=(255, 220, 130), font=font_sm)
sheet.save(os.path.join(OUT, "contact-sheet.png"))

# --- preview mp4 (72 grid, hard holds) + gif (36 grid) -------------------------
seqdir = os.path.join(OUT, "_seq"); os.makedirs(seqdir, exist_ok=True)
concat = []
for i, (pose, secs, _c) in enumerate(SEQUENCE):
    src = os.path.join(OUT, "frames-72x128", f"{pose}-x10.png")
    dst = os.path.join(seqdir, f"{i:02d}.png")
    Image.open(src).save(dst)
    concat.append(f"file '{dst}'\nduration {secs}")
concat.append(f"file '{os.path.join(seqdir, f'{len(SEQUENCE)-1:02d}.png')}'")
open(os.path.join(seqdir, "list.txt"), "w").write("\n".join(concat))
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(seqdir, "list.txt"),
                "-vf", "fps=24,format=yuv420p", "-t", str(data["duration"]), "-c:v", "libx264", "-crf", "18",
                os.path.join(OUT, "crow-pixel-preview.mp4")], check=True, capture_output=True)

gif_frames, gif_durs = [], []
for pose, secs, _c in SEQUENCE:
    p = Image.open(os.path.join(OUT, "frames-36x64", pose + ".png")).convert("RGB")
    gif_frames.append(p.resize((360, 640), Image.NEAREST)); gif_durs.append(int(secs * 1000))
gif_frames[0].save(os.path.join(OUT, "crow-pixel-preview.gif"), save_all=True,
                   append_images=gif_frames[1:], duration=gif_durs, loop=0)

print("duration", data["duration"], "palette", len(palette))
for f in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, f)
    if os.path.isfile(p): print(f, os.path.getsize(p))

# --- HTML canvas player: draws live from the embedded pixel JSON --------------
PLAYER = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Crow — Classic Pixel Frames</title>
<style>
  *{box-sizing:border-box} body{margin:0;background:#0b0e18;color:#ece5d2;
  font-family:Georgia,serif;display:flex;flex-direction:column;align-items:center;min-height:100vh}
  h1{font-size:20px;margin:14px 0 2px;letter-spacing:.04em}
  .sub{font-size:13px;opacity:.75;margin-bottom:10px;font-style:italic}
  #stage{width:min(94vw,430px);aspect-ratio:9/16;background:#000;border:3px solid #2c3049;
  border-radius:6px;image-rendering:pixelated}
  #caption{min-height:52px;width:min(94vw,430px);text-align:center;font-size:18px;
  padding:10px 6px 2px;line-height:1.35}
  #pose{font-size:12px;opacity:.65;text-align:center;letter-spacing:.12em;text-transform:uppercase}
  .row{display:flex;gap:8px;margin:10px 0 4px;flex-wrap:wrap;justify-content:center}
  button{background:#1b2036;color:#ece5d2;border:1px solid #454b6e;border-radius:999px;
  padding:10px 18px;font-size:15px;font-family:inherit;cursor:pointer;min-height:44px}
  button.on{background:#d9a441;color:#171207;border-color:#d9a441;font-weight:bold}
  input[type=range]{width:min(94vw,430px);accent-color:#d9a441;height:36px}
  .note{font-size:12px;opacity:.6;max-width:430px;text-align:center;padding:4px 14px 22px;line-height:1.5}
</style></head><body>
<h1>The Crow &amp; the Cheese</h1>
<div class="sub">classic pixel frames — hard holds, no crossfade</div>
<canvas id="stage" width="720" height="1280"></canvas>
<div id="caption"></div><div id="pose"></div>
<div class="row">
  <button id="play">Pause</button>
  <button id="prev">Prev frame</button><button id="next">Next frame</button>
</div>
<div class="row">
  <button id="g72" class="on">72x128</button><button id="g36">36x64</button>
</div>
<input id="scrub" type="range" min="0" max="1000" value="0">
<div class="note">Drawn live on canvas from pixel-frames.json data (shared 48-color
palette, RLE rows) embedded in this file. 7 poses: fly up/down, landing, holds, eats, caw, drops.</div>
<script>
const DATA = __DATA__;
const cv=document.getElementById('stage'), ctx=cv.getContext('2d');
ctx.imageSmoothingEnabled=false;
let grid='72x128', t=0, playing=true, last=performance.now();
const seq=DATA.sequence, dur=DATA.duration;
let starts=[], acc=0; for(const s of seq){starts.push(acc); acc+=s.seconds;}
function frameAt(tt){ tt=((tt%dur)+dur)%dur;
  for(let i=seq.length-1;i>=0;i--) if(tt>=starts[i]) return i; return 0; }
function draw(i){
  const g=DATA.grids[grid], f=g.frames[seq[i].pose];
  const cw=720/g.w, ch=1280/g.h;
  f.rows_rle.forEach((runs,y)=>{ let x=0;
    for(const [cnt,idx] of runs){ ctx.fillStyle=DATA.palette[idx];
      ctx.fillRect(x*cw, y*ch, cnt*cw+0.5, ch+0.5); x+=cnt; }});
  document.getElementById('caption').textContent=seq[i].caption;
  document.getElementById('pose').textContent=
    seq[i].pose.replace('-',' ')+' - frame '+(i+1)+'/'+seq.length+' - '+grid;
  document.getElementById('scrub').value=Math.round(t/dur*1000);
}
function tick(now){ if(playing){ t=(t+(now-last)/1000)%dur; draw(frameAt(t)); }
  last=now; requestAnimationFrame(tick); }
const playBtn=document.getElementById('play');
function setPlaying(p){ playing=p; playBtn.textContent=p?'Pause':'Play'; }
playBtn.onclick=()=>setPlaying(!playing);
document.getElementById('next').onclick=()=>{ setPlaying(false);
  const i=(frameAt(t)+1)%seq.length; t=starts[i]+0.001; draw(i); };
document.getElementById('prev').onclick=()=>{ setPlaying(false);
  const i=(frameAt(t)-1+seq.length)%seq.length; t=starts[i]+0.001; draw(i); };
document.getElementById('scrub').oninput=e=>{ t=e.target.value/1000*dur; draw(frameAt(t)); };
function setGrid(g){ grid=g;
  document.getElementById('g72').classList.toggle('on',g==='72x128');
  document.getElementById('g36').classList.toggle('on',g==='36x64');
  draw(frameAt(t)); }
document.getElementById('g72').onclick=()=>setGrid('72x128');
document.getElementById('g36').onclick=()=>setGrid('36x64');
const q=new URLSearchParams(location.search);
if(q.get('grid')==='36') setGrid('36x64');
if(q.has('t')){ t=parseFloat(q.get('t'))||0; setPlaying(false); }
draw(frameAt(t)); requestAnimationFrame(tick);
window.__scene={duration:dur,beats:seq.map((s,i)=>({t:starts[i],pose:s.pose,caption:s.caption})),
  setBeat(tt){t=tt;draw(frameAt(t));},seek(tt){t=tt;draw(frameAt(t));},
  play(){setPlaying(true);},pause(){setPlaying(false);},setGrid};
</script></body></html>
'''
html = PLAYER.replace("__DATA__", json.dumps(data, separators=(",", ":")))
open(os.path.join(OUT, "crow-pixel-player.html"), "w").write(html)
print("player bytes", len(html))
