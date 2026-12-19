#!/usr/bin/env python3
"""Fresco renderer — ONE renderer, v4 sequential-slide law (Matthew, 2026-12-18).

Full-screen slides in sequence like animation. Transitions INTO each frame,
zoom on the action, clear-English narration. NEVER a vertically stacked grid
visible in the reel. NEVER nested-zoom insets (rejected 2026-12-18).
Hard/short seams and deliberate silence beats (council feedback 2026-12-18).

Usage:
  python3 engine/render.py stories/greek/ring1-hermes-woodcutter.json [-o out.mp4]
Story JSON: {id,title,source,grid|panels[],focal[],caps[],lines[],door}
Grid = one image, panels stacked vertically (4) or 2x2; sliced here, shown
one full-screen slide at a time. Output 720x1280, 24fps, yuv420p.
Voice: Piper via narrate.py; missing Piper -> timed silence (honest stub).
"""
import argparse, json, math, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import narrate
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 720, 1280, 24
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def sky(w, h, seed):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im, "RGBA")
    top, mid, low = (12, 20, 58), (34, 76, 132), (238, 164, 88)
    for y in range(h):
        k = y / h
        c = tuple(int((top[i] + (mid[i]-top[i])*k*2) if k < .5
                      else (mid[i] + (low[i]-mid[i])*(k-.5)*2)) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    rng = random.Random(seed)
    for _ in range(220):
        x, y = rng.randrange(w), rng.randrange(int(h*.6)); r = rng.choice([1, 1, 2])
        d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 246, 220, 170))
    cx = w // 2
    d.polygon([(cx-520, h), (cx-150, int(h*.34)), (cx+30, int(h*.22)),
               (cx+260, int(h*.46)), (cx+560, h)], fill=(28, 34, 64, 235))
    d.polygon([(cx-50, int(h*.31)), (cx+30, int(h*.22)), (cx+110, int(h*.34)),
               (cx+45, int(h*.31)), (cx+5, int(h*.37)), (cx-20, int(h*.32))],
              fill=(240, 246, 255, 255))
    return im

def aurora_plate(w, h, seed=7):
    """Detailed fallback plate: deep indigo gradient + aurora ribbons + stars.
    Plate-ready: story plate/background_plate asset replaces this when present."""
    import numpy as np
    y=np.linspace(0,1,h)[:,None]; x=np.linspace(0,1,w)[None,:]
    a=np.zeros((h,w,3),dtype=np.float32)
    a[...,0]=8+14*y+6*x; a[...,1]=10+16*(1-y); a[...,2]=42-18*y+10*x
    for k,(amp,ph,col) in enumerate([(0.16,0.0,(40,220,170)),(0.11,1.7,(90,160,255)),(0.08,3.4,(170,90,255))]):
        band=np.exp(-((y-(0.22+0.10*k+amp*np.sin(2*np.pi*(x*1.3)+ph)))**2)/(2*0.045**2))
        for c in range(3): a[...,c]+=band*(col[c]*0.45)
    rng=np.random.default_rng(seed)
    sx=rng.integers(0,w,260); sy=rng.integers(0,int(h*0.75),260)
    a[sy,sx]=np.maximum(a[sy,sx],[235,240,220])
    # distant ridge silhouette
    ridge=(0.82+0.05*np.sin(2*np.pi*x*2.1+1.0))
    a=np.where((y>ridge)[...,None], a*0.35+np.array([10,12,30]), a)
    return Image.fromarray(np.clip(a,0,255).astype("uint8"))

def plate_for(w,h,story=None,seed=7):
    plate=(story or {}).get("plate") or (story or {}).get("background_plate") or os.environ.get("FRESCO_PLATE")
    if plate:
        path=plate if os.path.isabs(plate) else os.path.join(ROOT,plate)
        if os.path.exists(path):
            im=Image.open(path).convert("RGB")
            scale=max(w/im.width,h/im.height)
            im=im.resize((int(im.width*scale)+1,int(im.height*scale)+1),Image.LANCZOS)
            return im.crop(((im.width-w)//2,(im.height-h)//2,(im.width-w)//2+w,(im.height-h)//2+h))
    return aurora_plate(w,h,seed)

def dekey(panel, bg):
    """Port of pick-a-card v2 key_green: chroma green (or magenta) -> plate,
    soft alpha edge + despill. No raw chroma survives."""
    import numpy as np
    a=np.asarray(panel).astype(np.float32); plate=np.asarray(bg.resize(panel.size)).astype(np.float32)
    r,g,b=a[...,0],a[...,1],a[...,2]
    dom_g=g-np.maximum(r,b); dom_m=np.minimum(r,b)-g
    # alpha 1 = plate. Green key: g dominant; magenta key: r&b dominant over g
    alpha_g=np.clip((dom_g-28)/70.0,0,1)*np.clip((g-70)/70.0,0,1)
    alpha_m=np.clip((dom_m-35)/70.0,0,1)*np.clip((np.minimum(r,b)-70)/70.0,0,1)
    alpha=np.maximum(alpha_g,alpha_m)[...,None]
    out=a*(1-alpha)+plate*alpha
    # despill fringe on remaining subject pixels
    spill=(dom_g>22)&(alpha[...,0]<0.9)
    out[...,1]=np.where(spill,np.maximum(r,b)+8,out[...,1])
    spill_m=(dom_m>22)&(alpha[...,0]<0.9)
    cap=g+18
    out[...,0]=np.where(spill_m,np.minimum(r,cap),out[...,0])
    out[...,2]=np.where(spill_m,np.minimum(b,cap),out[...,2])
    return Image.fromarray(np.clip(out,0,255).astype("uint8"))

def load_panels(story):
    if story.get("panels"):
        panels=[]
        for i,p in enumerate(story["panels"]):
            path=p if os.path.isabs(p) else os.path.join(ROOT,p)
            panel=Image.open(path).convert("RGB")
            panels.append(dekey(panel, plate_for(panel.width,panel.height,story,90+i)))
        return panels
    im=Image.open(os.path.join(ROOT,story["grid"])).convert("RGB")
    layout=story.get("layout","stack4"); panels=[]
    if layout=="2x2":
        pw,ph=im.width//2,im.height//2
        cells=[(0,0),(pw,0),(0,ph),(pw,ph)]
        crops=[im.crop((x+6,y+6,x+pw-6,y+ph-6)) for x,y in cells]
    else:
        ph=im.height//4
        crops=[im.crop((6,i*ph+6,im.width-6,(i+1)*ph-6)) for i in range(4)]
    for i,panel in enumerate(crops):
        panels.append(dekey(panel, plate_for(panel.width,panel.height,story,90+i)))
    return panels

def slide_frame(panel, focal, k, bg):
    im = bg.copy()
    ease = k*k*(3-2*k)
    zoom = 1.0 + 2.1*ease
    pw = int(W*zoom); ph = int(pw*panel.height/panel.width)
    scaled = panel.resize((pw, ph), Image.LANCZOS)
    fx = focal + (0.5-focal)*0.35*ease
    cx, cy = int(fx*pw), int(ph*0.52)
    x0 = min(max(W//2-cx, W-pw), 0) if pw >= W else (W-pw)//2
    y0 = min(max(H//2-40-cy, H-ph), 0) if ph >= H else (H//2-40)-ph//2
    if pw < W or ph < H:
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle([x0-10, y0-10, x0+pw+10, y0+ph+10], 18,
                            fill=(6, 8, 20, 190), outline=(255, 205, 60, 255), width=5)
    im.paste(scaled, (x0, y0))
    return im

def overlay(im, story, bi, nbeats):
    d = ImageDraw.Draw(im, "RGBA")
    f = ImageFont.truetype(SERIF, 34); title = story["title"]
    while d.textlength(title, font=f) > W-70 and f.size > 20:
        f = ImageFont.truetype(SERIF, f.size-2)
    d.rounded_rectangle([36, 30, W-36, 92], 16, fill=(8, 8, 20, 185))
    d.text((W/2, 61), title, font=f, anchor="mm", fill=(255, 240, 210, 255),
           stroke_width=2, stroke_fill=(0, 0, 0, 220))
    cap = story["caps"][bi]
    fc = ImageFont.truetype(SERIF, 40 if bi == nbeats-1 else 36)
    while d.textlength(cap, font=fc) > W-90 and fc.size > 22:
        fc = ImageFont.truetype(SERIF, fc.size-2)
    d.rounded_rectangle([36, H-150, W-36, H-62], 18, fill=(255, 214, 64, 240),
                        outline=(12, 9, 6, 255), width=4)
    d.text((W/2, H-106), cap, font=fc, anchor="mm", fill=(22, 15, 8, 255))
    if bi == nbeats-1 and story.get("door"):
        fs = ImageFont.truetype(SANS, 27)
        d.text((W/2, H-196), story["door"], font=fs, anchor="mm",
               fill=(255, 246, 225, 255), stroke_width=3, stroke_fill=(0, 0, 0, 230))
    for i in range(nbeats):
        cx = W//2 + (i-(nbeats-1)/2)*34
        d.ellipse([cx-7, H-44, cx+7, H-30],
                  fill=(255, 205, 60, 255) if i == bi else (255, 255, 255, 110),
                  outline=(10, 8, 6, 255), width=2)
    return im

def render(story, out):
    lines, caps = story["lines"], story["caps"]
    n = len(lines)
    work = os.path.join(ROOT, ".render-work", story["id"])
    os.makedirs(work, exist_ok=True)
    voices, secs = [], []
    for i, line in enumerate(lines):
        wav = os.path.join(work, f"voice-{i}.wav")
        got = narrate.synthesize(line, wav)
        voices.append(got)
        secs.append(max(3.0, narrate.duration(got)+0.7) if got
                    else narrate.estimate_seconds(line))
    total = sum(secs)
    panels = load_panels(story)
    panel_of = [min(i, len(panels)-1) for i in range(n)]
    focal = story.get("focal", [0.5]*len(panels))
    bg = plate_for(W, H, story, 7)

    ainputs, afilt, starts, acc = [], [], [], 0.0
    for i, v in enumerate(voices):
        if v:
            ainputs += ["-i", v]
        else:
            ainputs += ["-f", "lavfi", "-t", f"{secs[i]:.2f}",
                        "-i", "anullsrc=r=44100:cl=stereo"]
    for s in secs:
        starts.append(acc+0.3); acc += s
    for i in range(n):
        afilt.append(f"[{i+1}:a]highpass=f=90,volume=1.35,"
                     f"adelay={int(starts[i]*1000)}|{int(starts[i]*1000)}[v{i}]")
    afilt.append("".join(f"[v{i}]" for i in range(n)) +
                 f"amix=inputs={n}:duration=first:dropout_transition=0:normalize=0,"
                 f"{narrate.LOUDNORM},alimiter=limit=0.92[aout]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + ainputs + [
           "-filter_complex", ";".join(afilt), "-map", "0:v", "-map", "[aout]",
           "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "medium",
           "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    prev_last, frames = None, 0
    try:
        for bi in range(n):
            nf = int(secs[bi]*FPS)
            for i in range(nf):
                k = i/max(1, nf-1)
                im = slide_frame(panels[panel_of[bi]], focal[panel_of[bi]], k, bg)
                im = overlay(im, story, bi, n)
                if prev_last is not None and i < int(0.55*FPS):
                    a = i/(0.55*FPS); a = a*a*(3-2*a)
                    im = Image.blend(prev_last, im, a)
                    d = ImageDraw.Draw(im, "RGBA")
                    flash = int(120*(1-a))
                    d.rectangle([0, 0, W, H], fill=(255, 214, 120, flash//3))
                    d.rectangle([0, 0, W, 16], fill=(255, 205, 60, flash+80))
                    d.rectangle([0, H-16, W, H], fill=(255, 205, 60, flash+80))
                if i == nf-1:
                    prev_last = im.copy()
                proc.stdin.write(im.tobytes()); frames += 1
    finally:
        proc.stdin.close()
    err = proc.stderr.read().decode()
    if proc.wait() != 0:
        print(err[-1500:]); raise SystemExit("encode failed")
    beats, acc = [], 0.0
    for i, s in enumerate(secs):
        beats.append((acc, acc+s, caps[i])); acc += s
    narrate.ass_captions(beats, out.rsplit(".", 1)[0] + ".ass")
    print(out, round(narrate.duration(out), 1), "s",
          os.path.getsize(out)//1024, "KB frames", frames,
          "voice", "piper" if any(voices) else "silent-stub")
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story"); ap.add_argument("-o", "--out")
    a = ap.parse_args()
    story = json.load(open(a.story))
    out = a.out or os.path.join(ROOT, "renders-out", story["id"] + ".mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    render(story, out)
