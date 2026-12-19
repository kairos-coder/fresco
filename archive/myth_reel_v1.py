#!/usr/bin/env python3
"""Myth reel synthesis — extension of yesterday's ambrosia python, not a rebuild.

Plundered house parts:
  aphrodite_synth.py  beat/blend/xfade render shape, older-reel stock law
  forge.py            voice chain piper > edge-tts > espeak-ng
  ambrosia_score.py   numpy score render (drone/pads/bells)
New layer: Pugna sprite grids (extracted from game index.html base64) animated
as transparent PIL overlays, composited over older reel footage transitions,
TTS narration per beat, captions, score ducked under voice.
Usage: myth_reel_synth.py [--myth ring1...]   (default all in myths.json)
"""
import argparse, base64, io, json, math, os, re, shutil, subprocess, sys, textwrap
sys.path.insert(0, os.environ.get("REEL_LIB", os.path.expanduser("~/workspace/toolchain/reel-library")))
sys.path.insert(0, HERE if "HERE" in dir() else ".")
from PIL import Image, ImageDraw, ImageFont
import ambrosia_score

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
YOUR = os.environ.get("REEL_VIDEOS", os.path.expanduser("~/workspace/your_files"))
GAME = os.path.join(YOUR, "cartoon-library/pixel-workshop/battle-olympus/index.html")
W, H, FPS = 720, 1280, 12
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def run(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if p.returncode != 0:
        print(p.stderr[-2000:]); raise SystemExit(f"failed: {cmd[0]}")
    return p

def dur(path):
    p = run(["ffprobe","-v","error","-show_entries","format=duration",
             "-of","csv=p=0", path]); return float(p.stdout.strip())

_grids = None
def grid(key):
    """Sprite grid frames from the game monolith (4x2, 768x384)."""
    gp = os.path.join(HERE, "grids", key + ".png")
    if os.path.exists(gp):
        im = Image.open(gp).convert("RGBA")
        cw, ch = im.width // 4, im.height // 2
        out=[]
        for i in range(8):
            fr=im.crop(((i % 4) * cw, (i // 4) * ch, (i % 4 + 1) * cw, (i // 4 + 1) * ch))
            bb=fr.getchannel("A").getbbox(); out.append(fr.crop(bb) if bb else fr)
        return out
    global _grids
    if _grids is None:
        s = open(GAME, errors="ignore").read()
        _grids = dict(re.findall(
            r"([A-Za-z0-9_\-]{3,40})[\"']?\s*[:=]\s*[\"']data:image/[^;]+;base64,([A-Za-z0-9+/=]+)", s))
    im = Image.open(io.BytesIO(base64.b64decode(_grids[key]))).convert("RGBA")
    cw, ch = im.width // 4, im.height // 2
    out=[]
    for i in range(8):
        fr=im.crop(((i % 4) * cw, (i // 4) * ch, (i % 4 + 1) * cw, (i // 4 + 1) * ch))
        bb=fr.getchannel("A").getbbox()
        out.append(fr.crop(bb) if bb else fr)
    return out

def voice(line, out):
    """forge.py voice chain, house order. Piper local (en_US-ryan-high);
    edge-tts blocked by egress CA in this VM, kept as fallback."""
    model = os.environ.get("PIPER_MODEL","/tmp/piper-voice/en_US-ryan-high.onnx")
    if not os.path.exists(model):
        import requests
        os.makedirs("/tmp/piper-voice", exist_ok=True)
        base = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ryan/high/"
        for f in ("en_US-ryan-high.onnx", "en_US-ryan-high.onnx.json"):
            r = requests.get(base + f, timeout=180); r.raise_for_status()
            open("/tmp/piper-voice/" + f, "wb").write(r.content)
    env = dict(os.environ, PYTHONPATH="/tmp/tts" + os.pathsep + os.environ.get("PYTHONPATH",""))
    p = subprocess.run([sys.executable,"-m","piper","-m",model,"--length-scale","1.12",
                        "-f",out], input=line.encode(), capture_output=True, env=env)
    if p.returncode == 0 and os.path.getsize(out) > 1000: return "piper ryan-high"
    env = dict(os.environ, PYTHONPATH="/tmp/tts" + os.pathsep + os.environ.get("PYTHONPATH",""))
    p = subprocess.run([sys.executable,"-m","edge_tts","--voice","en-US-ChristopherNeural",
                        "--rate=-8%","--text",line,"--write-media",out],
                       capture_output=True, env=env)
    if p.returncode == 0 and os.path.getsize(out) > 1000: return "edge-tts Christopher"
    if shutil.which("espeak-ng"):
        run(["espeak-ng","-v","en-us","-s","145","-w",out,line]); return "espeak-ng"
    raise SystemExit("no TTS engine")

PROP = {  # glyph, color
 "river":("≋",(120,190,255)), "goldaxe":("⚒",(255,205,60)),
 "silveraxe":("⚒",(220,228,240)), "gate":("⌂",(255,215,120)),
 "chains":("∞",(200,200,210)), "quake":("✦",(255,180,90)),
 "pine":("♣",(120,220,150)), "roses":("✿",(255,140,170)),
 "spear":("➶",(240,220,180)), "boar":("♞",(200,160,130)),
 "flower":("✿",(255,90,110)), "spring":("≈",(140,210,255)),
 "splash":("✧",(180,230,255))}

def overlay_frames(beat, title, source, seconds, outdir):
    """Transparent sprite-scene layer: actors walk/bob, prop glyph, captions."""
    os.makedirs(outdir, exist_ok=True)
    n = int(seconds * FPS)
    actors = [(grid(k), x, f) for k, x, f in beat["actors"]]
    glyph, gcol = PROP.get(beat.get("prop","gate"), PROP["gate"])
    ft = ImageFont.truetype(SERIF, 34 if len(title)>24 else 40); fc = ImageFont.truetype(SANS, 34)
    fs = ImageFont.truetype(SANS, 24)
    fg = ImageFont.truetype(SERIF, 96)
    lines = textwrap.wrap(beat["line"], 30)
    for i in range(n):
        t = i / FPS
        im = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(im)
        # ground shadow band
        pass  # no ground disc
        for frames, xf, face in actors:
            fr = frames[int(t * 7) % 8]
            if face < 0: fr = fr.transpose(Image.FLIP_LEFT_RIGHT)
            scale = 520 / max(1, fr.height)
            fr = fr.resize((int(fr.width*scale), int(fr.height*scale)), Image.NEAREST)
            bob = int(math.sin(t*7 + xf*9) * 7)
            drift = int(math.sin(t*0.7 + xf*5) * 26)
            x = int(xf*W - fr.width/2) + drift; y = H - 430 - fr.height + bob
            d.ellipse([x+50, H-445, x+fr.width-50, H-405], fill=(0,0,0,110))
            im.alpha_composite(fr, (x, y))
        # title + source
        d.text((W/2, 92), title, font=ft, anchor="mm", fill=(255,240,210,255),
               stroke_width=2, stroke_fill=(0,0,0,200))
        d.text((W/2, 140), source, font=fs, anchor="mm", fill=(230,220,200,220),
               stroke_width=1, stroke_fill=(0,0,0,180))
        # caption plate
        ph = 58 + 44*len(lines)
        d.rounded_rectangle([36, H-ph-36, W-36, H-36], 22, fill=(8,8,18,205))
        for j, ln in enumerate(lines):
            d.text((W/2, H-ph-36+44+j*44), ln, font=fc, anchor="mm",
                   fill=(255,248,230,255))
        im.save(os.path.join(outdir, f"{i:04d}.png"))
    return n

def render(myth):
    work = os.path.join(HERE, "work", myth["id"]); os.makedirs(work, exist_ok=True)
    segs, voices, total = [], [], 0.0
    for bi, beat in enumerate(myth["beats"]):
        vpath = os.path.join(work, f"voice{bi}.mp3")
        engine = "cached" if os.path.exists(vpath) and os.path.getsize(vpath)>1000 else voice(beat["line"], vpath)
        secs = max(4.0, dur(vpath) + 1.4)
        print(f'{myth["id"]} beat{bi+1} voice={engine} {secs:.1f}s', flush=True)
        seg = os.path.join(work, f"seg{bi}.mp4")
        if os.path.exists(seg) and os.path.getsize(seg)>10000:
            segs.append((seg, secs)); voices.append((vpath, total + 0.7)); total += secs; continue
        odir = os.path.join(work, f"ov{bi}")
        overlay_frames(beat, myth["title"], myth["source"], secs, odir)
        bg = os.path.join(YOUR, beat["bg"])
        # older reel footage = transition bed; sprite layer composited over it
        run(["ffmpeg","-y","-v","error","-stream_loop","-1","-ss",str(beat["bg_off"]),
             "-t",str(secs),"-i",bg,"-framerate",str(FPS),"-i",os.path.join(odir,"%04d.png"),
             "-filter_complex",
             "[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,"
             "fps=12,eq=saturation=1.08:contrast=1.04,format=rgba[bg];"
             "[bg][1:v]overlay=0:0,format=yuv420p[v]",
             "-map","[v]","-an","-c:v","libx264","-preset",os.environ.get("X264_PRESET","medium"),"-threads",os.environ.get("FF_THREADS","0"),"-crf","20",seg])
        segs.append((seg, secs)); voices.append((vpath, total + 0.7)); total += secs
    # xfade chain (aphrodite_synth shape, 0.7s dissolves)
    inputs, filt, prev, off = [], [], "0:v", segs[0][1] - 0.7
    for i,(seg,_) in enumerate(segs): inputs += ["-i", seg]
    for i in range(1, len(segs)):
        out = f"x{i}" if i < len(segs)-1 else "vx"
        filt.append(f"[{prev}][{i}:v]xfade=transition=fade:duration=0.7:offset={off:.2f}[{out}]")
        prev, off = out, off + segs[i][1] - 0.7
    filt.append("[vx]scale=1080:1920:flags=lanczos,fps=24[vout]")
    vtotal = total - 0.7*(len(segs)-1)
    # score from ambrosia_score.py, ducked under TTS
    score = os.path.join(work, "score.wav")
    m = myth["music"]; ambrosia_score.render(vtotal+2, m["root"], m["mode"], m["seed"], score)
    ainputs, afilt = [], [f"[{len(segs)}:a]volume=0.16,afade=t=out:st={vtotal-2:.1f}:d=2[mus]"]
    for j,(vp, at) in enumerate(voices):
        ainputs += ["-i", vp]
        afilt.append(f"[{len(segs)+1+j}:a]adelay={int(at*1000)}|{int(at*1000)},volume=1.15[v{j}]")
    afilt.append("[mus]" + "".join(f"[v{j}]" for j in range(len(voices))) +
                 f"amix=inputs={len(voices)+1}:duration=first:dropout_transition=0[aout]")
    out = os.path.join(HERE, myth["id"] + ".mp4")
    run(["ffmpeg","-y","-v","error"] + inputs + ["-i", score] + ainputs +
        ["-filter_complex", ";".join(filt+afilt), "-map","[vout]","-map","[aout]",
         "-t",str(vtotal),
         "-c:v","libx264","-preset",os.environ.get("X264_PRESET","medium"),"-threads",os.environ.get("FF_THREADS","0"),"-crf","19","-pix_fmt","yuv420p",
         "-c:a","aac","-b:a","160k","-movflags","+faststart", out])
    # contact sheet
    run(["ffmpeg","-y","-v","error","-i",out,"-vf",
         "fps=1/9,scale=270:480,tile=4x1","-frames:v","1",
         os.path.join(HERE, myth["id"]+"-contact.jpg")])
    print(out, round(dur(out),1), "s", os.path.getsize(out)//1024, "KB", flush=True)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--myth", default="")
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(HERE, "myths.json")))
    for myth in cfg["myths"]:
        if a.myth and a.myth not in myth["id"]: continue
        render(myth)
