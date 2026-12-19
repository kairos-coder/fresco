#!/usr/bin/env python3
"""Nested-zoom reel engine (reusable).
Each scene slow-zooms; during transition the NEXT scene is composited as a
feathered inset hiding inside the outgoing scene's anchor region, palette-
matched (Reinhard mean/std transfer in RGB) toward the outgoing palette,
anchor-aligned, growing to fill frame while palette relaxes to its own.
Psychedelic transition treatment: RGB channel-rotation hue drift + echo
trail (previous-frame feedback), transitions only.
PIL + numpy frames piped raw to ffmpeg. Edit SCENES to reuse on other sets.
"""
import subprocess, os, json, math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

os.chdir(os.path.dirname(os.path.abspath(__file__)))
H = os.path.expanduser("~"); F = H + "/workspace/user/files/"
W, Ht, FPS = 720, 1280, 24
TRANS = 1.6  # seconds of nested transition at end of each scene

# name, source, quadrant(x,y) or None, duration, anchor_out, anchor_in, caption
# anchors normalized (x,y); hand-picked from inspecting frames/grids.
SCENES = [
 ("famine",   F+"1000008302_6_kiji.webp", (704,0),   6.0, (0.52,0.62),(0.50,0.55), "In a hungry winter, one lodge was full.\\NAnd its master would not share."),
 ("hoarder",  F+"1000008305_3_jtjv.webp", (0,0),     5.0, (0.30,0.55),(0.32,0.50), "Neighbors begged at his door.\\NHe scorned them, and ate alone."),
 ("walk",     "scenes/walk.jpg",          None,      4.0, (0.45,0.45),(0.40,0.50), "But Mategwas was watching."),
 ("campfire", F+"1000008303_5_h87a.webp", (0,880),   4.0, (0.42,0.72),(0.50,0.45), "The marvelous master rabbit\\Ndoes not run."),
 ("leap",     "scenes/leap.jpg",          None,      5.0, (0.55,0.40),(0.50,0.45), "So the rabbit made him honest:\\Na heart of ice, in a body of ice."),
 ("morphice", "scenes/morph-ice.jpg",     None,      3.0, (0.68,0.38),(0.25,0.62), "A heart of ice, in a body of ice."),
 ("serpent",  "scenes/serpent.jpg",       None,      4.2, (0.50,0.50),(0.50,0.40), "SUMMON THE SERPENT\\NDifferent names. Same staff."),
 ("confront", "scenes/confront.jpg",      None,      5.0, (0.55,0.35),(0.68,0.42), "Now he is Kewaqu. Ravenous."),
 ("lake",     F+"1000008302_6_kiji.webp", (704,880), 4.0, (0.70,0.45),(0.50,0.55), "Outcast from every tribe, begging\\Nfor what he once withheld."),
 ("morphmoon","scenes/morph-moon.jpg",    None,      3.0, (0.62,0.30),(0.55,0.62), "Begging for what he once withheld."),
 ("feeding",  "scenes/feeding.jpg",       None,      5.0, (0.50,0.60),(0.50,0.45), "Years on, a family fed him at their fire,\\Nremembering the old law of sharing."),
 ("wolf",     "scenes/wolf.jpg",          None,      6.0, (0.50,0.42),(0.50,0.55), "He ate. Slowly. Then faster. The bowl\\Nwas never going to be enough.\\NHe looked up — at them."),
 ("ashes",    "scenes/ashes.jpg",         None,      4.0, (0.50,0.60),(0.50,0.50), "Morning: cold ashes. Tracks in the snow,\\Ntoo long a stride."),
 ("throne",   "scenes/psych-throne.jpg",  None,      3.0, (0.50,0.45),(0.50,0.45), "Feed a Kewaqu if you must —"),
 ("morphthrone","scenes/morph-throne.jpg",None,      3.0, (0.50,0.42),(0.50,0.45), "Feed a Kewaqu if you must —"),
 ("morphvillage","scenes/morph-village.jpg",None,    3.0, (0.55,0.35),(0.50,0.60), "but do not feed him at your fire."),
 ("serpend",  "scenes/serpent-end.jpg",   None,      2.8, (0.50,0.50),(0.50,0.50), "but do not feed him at your fire."),
]

def load_scene(path, quad):
    im = Image.open(path).convert("RGB")
    if quad: im = im.crop((quad[0], quad[1], quad[0]+704, quad[1]+880))
    # center-crop to 9:16, resize canvas
    tw = int(im.height * 9/16)
    if tw < im.width:
        x = (im.width - tw)//2; im = im.crop((x, 0, x+tw, im.height))
    return im.resize((W, Ht), Image.LANCZOS)

def palette(arr):
    return arr.reshape(-1,3).mean(0), arr.reshape(-1,3).std(0) + 1e-6

def saliency_centroid(arr):
    g = arr.mean(2)
    gx = np.abs(np.gradient(g, axis=1)); gy = np.abs(np.gradient(g, axis=0))
    s = gx + gy; s = s / (s.sum() + 1e-9)
    ys, xs = np.mgrid[0:s.shape[0], 0:s.shape[1]]
    return float((s*xs).sum()/s.shape[1]), float((s*ys).sum()/s.shape[0])

def reinhard(src_arr, src_pal, dst_pal):
    m, sd = src_pal; dm, dsd = dst_pal
    out = (src_arr - m) * (dsd/sd) + dm
    return np.clip(out, 0, 255).astype(np.uint8)

def hue_drift(arr, amt):
    """RGB channel rotation by amt radians-ish; dark psychedelic, no neon."""
    c, s = math.cos(amt), math.sin(amt)
    m = np.array([[c, -s*0.6, s*0.3],[s*0.5, c, -s*0.4],[-s*0.3, s*0.5, c]], dtype=np.float32)
    return np.clip(arr @ m.T, 0, 255).astype(np.uint8)

def zoom_crop(im, anchor, zoom):
    """Crop window shrinking toward anchor; zoom 1..~2.2"""
    cw, ch = W/zoom, Ht/zoom
    cx, cy = anchor[0]*W, anchor[1]*Ht
    x0 = min(max(cx-cw/2, 0), W-cw); y0 = min(max(cy-ch/2, 0), Ht-ch)
    return im.crop((int(x0), int(y0), int(x0+cw), int(y0+ch))).resize((W, Ht), Image.BILINEAR)

mask_cache = {}
def feather_mask(w, h):
    key = (w//16, h//16)
    if key not in mask_cache:
        m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
        d.ellipse((w*0.02, h*0.01, w*0.98, h*0.99), fill=255)
        mask_cache[key] = m.filter(ImageFilter.GaussianBlur(max(8, w//16)))
    return mask_cache[key].resize((w, h))

scenes = []
log = {"canvas":[W,Ht],"fps":FPS,"transition_s":TRANS,"scenes":[]}
for name, path, quad, dur, a_out, a_in, cap in SCENES:
    im = load_scene(path, quad); arr = np.asarray(im).astype(np.float32)
    pal = palette(arr); sal = saliency_centroid(arr[::4,::4])
    scenes.append(dict(name=name, im=im, arr=arr, pal=pal, dur=dur, a_out=a_out, a_in=a_in, cap=cap))
    log["scenes"].append(dict(name=name, source=path, quadrant=quad, duration=dur,
        anchor_out_hand=a_out, anchor_in_hand=a_in,
        saliency_centroid=[round(sal[0],3), round(sal[1],3)],
        palette_mean=[round(float(x),1) for x in pal[0]],
        palette_std=[round(float(x),1) for x in pal[1]]))
# palette-matched copy of each scene toward previous scene (for nest entry)
for i in range(1, len(scenes)):
    scenes[i]["matched"] = Image.fromarray(reinhard(scenes[i]["arr"], scenes[i]["pal"], scenes[i-1]["pal"]))
    log["scenes"][i]["palette_matched_toward"] = scenes[i-1]["name"]

total = sum(s["dur"] for s in scenes); print("total", total)
# captions ASS (same styles as v1)
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
ev=[]; t=0
for s in scenes:
    style = "Serpent" if ("SERPENT" in s["cap"] or "staff" in s["cap"]) else "Cap"
    ev.append(f"Dialogue: 0,{ts(t+0.15)},{ts(t+s['dur']-0.1)},{style},,0,0,0,,{s['cap']}"); t+=s["dur"]
ass = open("../kewaqu-serpent-mash-2026-12-18/captions.ass").read().split("[Events]")[0]
ass += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
ass += "Dialogue: 0,0:00:00.30,0:00:03.80,Title,,0,0,0,,KEWAQU\nDialogue: 0,0:00:00.30,0:00:03.80,Sub,,0,0,0,,SUMMON THE SERPENT\n"
ass += "\n".join(ev)
ass += f"\nDialogue: 0,{ts(total-4.6)},{ts(total-0.2)},Credit,,0,0,0,,Ealdforn telling on living Wabanaki tradition — tellings vary\\NSerpent Staff dossier: different names, same staff?\n"
# ASS PlayRes is 1080x1920; scale is fine on 720 canvas (libass scales)
open("captions-nested.ass","w").write(ass)
json.dump(log, open("nested-log.json","w"), indent=1)

cmd = ["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{Ht}","-r",str(FPS),"-i","-",
       "-i","narration.wav","-f","lavfi","-t",str(total),"-i","sine=frequency=55:sample_rate=48000",
       "-f","lavfi","-t",str(total),"-i","sine=frequency=82.41:sample_rate=48000",
       "-f","lavfi","-t",str(total),"-i","anoisesrc=color=pink:sample_rate=48000:amplitude=0.5",
       "-filter_complex",
       f"[0:v]ass=captions-nested.ass,fade=t=in:st=0:d=0.4,fade=t=out:st={total-1.2}:d=1.2,format=yuv420p[vout];"
       f"[1:a]aresample=48000,adelay=600|600,volume=1.2[narr];[2:a]volume=0.05[d1];[3:a]volume=0.03[d2];"
       f"[4:a]lowpass=f=350,volume=0.045[wind];"
       f"[narr][d1][d2][wind]amix=inputs=4:duration=first:dropout_transition=0,alimiter=limit=0.95,afade=t=out:st={total-1.2}:d=1.2[aout]",
       "-map","[vout]","-map","[aout]","-t",str(total),"-c:v","libx264","-preset","veryfast","-crf","20",
       "-pix_fmt","yuv420p","-r",str(FPS),"-c:a","aac","-b:a","160k","-movflags","+faststart",
       "kewaqu-nested-zoom-serpent-phone.mp4"]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
prev = None
for i, s in enumerate(scenes):
    frames = int(s["dur"]*FPS); trans_frames = int(TRANS*FPS) if i < len(scenes)-1 else 0
    nxt = scenes[i+1] if i < len(scenes)-1 else None
    for f in range(frames):
        p_all = f/frames
        if nxt is not None and f >= frames-trans_frames:
            p = (f-(frames-trans_frames))/trans_frames  # 0..1 transition
            pe = p*p*(3-2*p)  # smoothstep
            # outgoing zooms hard into its anchor
            frame = zoom_crop(s["im"], s["a_out"], 1.08 + 1.15*pe)
            # incoming inset hiding in anchor, growing to fill
            scale = 0.07 + 0.93*(pe**1.7)
            iw, ih = max(24,int(W*scale)), max(42,int(Ht*scale))
            # palette relax: matched -> own as it takes over
            inc = Image.blend(nxt["matched"], nxt["im"], pe).resize((iw,ih), Image.BILINEAR)
            # anchor alignment: incoming anchor_in lands on outgoing anchor_out, easing to full frame
            ax, ay = s["a_out"][0]*W, s["a_out"][1]*Ht
            tx = ax - nxt["a_in"][0]*iw; ty = ay - nxt["a_in"][1]*ih
            tx = tx*(1-pe) + 0*pe; ty = ty*(1-pe) + 0*pe
            frame.paste(inc, (int(tx), int(ty)), feather_mask(iw, ih))
            arr = np.asarray(frame).astype(np.float32)
            arr = hue_drift(arr, 0.55*math.sin(pe*math.pi))  # drift peaks mid-transition
            if prev is not None:  # echo trail / feedback
                arr = (arr*0.82 + prev*0.18)
            frame = Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
        else:
            frame = zoom_crop(s["im"], s["a_out"], 1.0 + 0.10*p_all)
            arr = np.asarray(frame).astype(np.float32)
        prev = arr
        proc.stdin.write(frame.tobytes())
    print("scene", s["name"], "done", flush=True)
proc.stdin.close(); proc.wait()
print("render rc", proc.returncode)
