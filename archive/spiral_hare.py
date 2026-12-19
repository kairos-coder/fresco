#!/usr/bin/env python3
"""SPIRAL HARE — no-nest reel renderer (2026-12-18).

Matthew ruling: "Don't nest i dont like it." So: full-screen vertical
slides in sequence, Ken Burns zoom/pan per panel, clean crossfade with a
brief psychedelic seam (hue drift + echo + palette-match grade) BETWEEN
panels only. No image ever hides inside another. No stacked grid visible.

Edit SCENES / LINES to rerun on another grid set.
"""
import os, subprocess, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

H = os.path.expanduser("~")
OUT = os.path.join(H, "workspace/proactivity/spiral-hare-reel-2026-12-18")
SRC = os.path.join(H, "workspace/user/files")
W, Hh, FPS = 720, 1280, 30
TRANS = 0.45  # seam seconds

# file, quadrant (0=TL 1=TR 2=BL 3=BR), focal x, focal y, label
SCENES = [
    ("1000008323_18_91oj.webp", 0, .55, .35, "creation hand spiral"),
    ("1000008323_18_91oj.webp", 1, .55, .40, "brothers wolf spiral"),
    ("1000008323_18_91oj.webp", 2, .45, .55, "staff deer spiral"),
    ("1000008328_13_a6zg.webp", 0, .60, .30, "hare under great eye"),
    ("1000008328_13_a6zg.webp", 1, .55, .35, "hare under gold spiral"),
    ("1000008328_13_a6zg.webp", 2, .60, .55, "hare fire portal"),
    ("1000008327_14_d54t.webp", 0, .45, .40, "hare candle spiral moon"),
    ("1000008324_15_doll.webp", 1, .60, .40, "black hare holds fire"),
    ("1000008324_15_doll.webp", 3, .55, .65, "man and hare share fire"),
    ("1000008321_20_0sgt.webp", 0, .45, .45, "hare teaches net weaving"),
    ("1000008321_20_0sgt.webp", 1, .60, .55, "campfire ghost"),
    ("1000008321_20_0sgt.webp", 2, .45, .60, "net and rabbits snow"),
    ("1000008321_20_0sgt.webp", 3, .50, .60, "hare gives fire in snow"),
    ("1000008325_16_mykb.webp", 0, .45, .45, "woodcutter golden axe nest"),
    ("1000008325_16_mykb.webp", 1, .55, .45, "ice giant hoards red moon"),
    ("1000008325_16_mykb.webp", 2, .50, .50, "empty nest red moon"),
    ("1000008325_16_mykb.webp", 3, .55, .60, "ice giant shore hoard"),
    ("1000008326_17_hvll.webp", 0, .45, .45, "king red heart white hare"),
    ("1000008326_17_hvll.webp", 1, .55, .45, "throne heart white hare"),
    ("1000008326_17_hvll.webp", 3, .50, .55, "standing heart offering"),
    ("1000008319_21_1gmo.webp", 0, .50, .55, "dead hare heart taken"),
    ("1000008319_21_1gmo.webp", 1, .55, .40, "king raises red heart"),
    ("1000008319_21_1gmo.webp", 2, .50, .50, "throne ghost hare"),
    ("1000008328_13_a6zg.webp", 3, .55, .50, "hare galaxy mouth"),
    ("1000008322_19_1cci.webp", 0, .50, .45, "raccoon glowing egg"),
    ("1000008322_19_1cci.webp", 1, .55, .40, "thunderbird chase"),
    ("1000008322_19_1cci.webp", 2, .55, .45, "thunderbird spiral moon"),
    ("1000008329_12_1lsv.webp", 0, .55, .50, "axe man whirlpool"),
    ("1000008329_12_1lsv.webp", 1, .55, .35, "golden axe galaxy orb"),
    ("1000008329_12_1lsv.webp", 3, .60, .45, "sun sea axe man"),
]

LINES = [
    "In the beginning, the spiral turned over the water.",
    "Mategwas, the Master Rabbit, carried fire in his hands.",
    "He taught the people to weave, to wait, to share.",
    "But one man loved his stores more than his kin.",
    "In the famine, he shut his door. He would not share.",
    "So Mategwas cursed him: a heart of ice, a hunger with no bottom.",
    "Kewaqu. Outcast from every tribe. Begging at every fire.",
    "A family fed him once, out of pity.",
    "He ate. And then, he ate them.",
    "No thaw came. No spring forgave him.",
    "The thunderbird still circles. The egg still glows in the nest.",
    "Share your fire, or the ice will share you.",
]

def quadrant(fname, q):
    im = Image.open(os.path.join(SRC, fname)).convert("RGB")
    w, h = im.size
    x0, y0 = (w // 2 if q % 2 else 0), (h // 2 if q >= 2 else 0)
    box = (x0 + 6, y0 + 6, x0 + w // 2 - 6, y0 + h // 2 - 6)
    return im.crop(box)

def stats(im):
    a = np.asarray(im.resize((90, 112))).astype(np.float32)
    return a.reshape(-1, 3).mean(0), a.reshape(-1, 3).std(0) + 1e-3

def frame_of(panel, fx, fy, prog, zoom_in):
    """Ken Burns: crop window (9:16) in panel, zoom + drift toward focal."""
    pw, ph = panel.size
    z = 1.0 + 0.13 * (prog if zoom_in else 1 - prog)
    cw = min(pw, ph * W / Hh) / z
    ch = cw * Hh / W
    if ch > ph:
        ch = ph / z; cw = ch * W / Hh
    # center drifts from panel center toward focal point
    cx = pw * (0.5 + (fx - 0.5) * (0.35 + 0.65 * prog))
    cy = ph * (0.5 + (fy - 0.5) * (0.35 + 0.65 * prog))
    x0 = min(max(cx - cw / 2, 0), pw - cw)
    y0 = min(max(cy - ch / 2, 0), ph - ch)
    return panel.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, Hh), Image.BILINEAR)

def hue_drift(arr, amt):
    """RGB channel-rotation hue drift, amt radians."""
    c, s = math.cos(amt), math.sin(amt)
    m = np.array([[c + (1 - c) / 3, (1 - c) / 3 - s / math.sqrt(3), (1 - c) / 3 + s / math.sqrt(3)],
                  [(1 - c) / 3 + s / math.sqrt(3), c + (1 - c) / 3, (1 - c) / 3 - s / math.sqrt(3)],
                  [(1 - c) / 3 - s / math.sqrt(3), (1 - c) / 3 + s / math.sqrt(3), c + (1 - c) / 3]], np.float32)
    return np.clip(arr @ m.T, 0, 255)

def grade_toward(arr, src_stats, dst_stats, strength):
    """Reinhard mean/std palette transfer, partial strength."""
    sm, ss = src_stats; dm, ds = dst_stats
    graded = (arr - sm) * (ds / ss) + dm
    return np.clip(arr * (1 - strength) + graded * strength, 0, 255)

def end_card(panel):
    im = frame_of(panel, .6, .45, 1.0, True)
    im = ImageEnhance.Brightness(im).enhance(0.45)
    d = ImageDraw.Draw(im)
    serif = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
    sans = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    def center(text, y, font, fill):
        tw = d.textlength(text, font=font)
        d.text(((W - tw) / 2, y), text, font=font, fill=fill)
    center("KEWAQU", 430, ImageFont.truetype(serif, 92), (245, 220, 170))
    center("the Scrooge of the ice", 545, ImageFont.truetype(serif, 40), (230, 225, 215))
    lines = ["An Ealdforn telling on living Wabanaki tradition.",
             "Kee-wakw / Chenoo tellings vary by nation and teller.",
             "The hoarder, the curse, and the Scrooge frame",
             "are the teller's invention."]
    y = 800
    for ln in lines:
        center(ln, y, ImageFont.truetype(sans, 27), (215, 212, 205)); y += 42
    return im

def main():
    os.makedirs(OUT, exist_ok=True)
    # --- narration, per line for exact caption timing ---
    env = dict(os.environ, PYTHONPATH="/tmp/piperpkg")
    model = H + "/workspace/proactivity/abenaki-ice-giant-reel-2026-12-18/en_GB-alan-medium.onnx"
    wavs, spans, t = [], [], 0.35
    for i, line in enumerate(LINES):
        txt, wav = f"{OUT}/line{i}.txt", f"{OUT}/line{i}.wav"
        open(txt, "w").write(line)
        subprocess.run(["python3", "-m", "piper", "-m", model, "-i", txt, "-f", wav,
                        "--length-scale", "1.18"], check=True, env=env, capture_output=True)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                    "format=duration", "-of", "csv=p=0", wav]))
        spans.append((t, t + dur, line)); wavs.append(wav); t += dur + 0.55
    narr_total = t + 0.4
    print("narration span", round(narr_total, 1), "s")

    # concat narration with pauses via ffmpeg adelay/amix
    inputs, filt = [], []
    for i, (wav, (s, e, _)) in enumerate(zip(wavs, spans)):
        inputs += ["-i", wav]
        filt.append(f"[{i}:a]adelay={int(s*1000)}|{int(s*1000)}[a{i}]")
    filt.append("".join(f"[a{i}]" for i in range(len(wavs))) +
                f"amix=inputs={len(wavs)}:normalize=0,apad,atrim=0:{narr_total+5}[narr]")
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs +
                   ["-filter_complex", ";".join(filt), "-map", "[narr]",
                    f"{OUT}/narration.wav"], check=True)

    # --- panels ---
    panels = [quadrant(f, q) for f, q, fx, fy, _ in SCENES]
    pstats = [stats(p) for p in panels]
    n = len(SCENES)
    step = (narr_total - TRANS) / n
    scene_dur = step + TRANS
    end_dur = 4.6
    total = narr_total + end_dur - TRANS
    print(f"{n} panels step={step:.2f}s total={total:.1f}s")

    # captions ASS (one line each, bottom)
    def ts(x):
        return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
    ass = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 720\nPlayResY: 1280\n\n"
           "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, "
           "BackColour, Bold, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
           "Style: Cap,DejaVu Serif,40,&H00F5E6C8,&H00000000,&H64000000,1,3,1,2,40,40,90\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Text\n")
    for s, e, line in spans:
        ass += f"Dialogue: 0,{ts(s)},{ts(e+0.3)},Cap,{line}\n"
    open(f"{OUT}/captions.ass", "w").write(ass)

    # --- render frames -> ffmpeg pipe ---
    end_im = end_card(panels[-1])
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{Hh}", "-r", str(FPS), "-i", "-",
         "-i", f"{OUT}/narration.wav",
         "-f", "lavfi", "-i", f"sine=frequency=55:duration={total}",
         "-f", "lavfi", "-i", f"sine=frequency=82.41:duration={total}",
         "-f", "lavfi", "-i", f"anoisesrc=color=pink:duration={total}:amplitude=0.5",
         "-filter_complex",
         "[0:v]ass=" + f"{OUT}/captions.ass" + f",fade=t=in:st=0:d=0.4,fade=t=out:st={total-1.2}:d=1.2[vout];"
         "[1:a]volume=1.15[n];[2:a]volume=0.10[d1];[3:a]volume=0.07[d2];"
         "[4:a]lowpass=f=350,volume=0.05[wind];"
         "[n][d1][d2][wind]amix=inputs=4:normalize=0,"
         "loudnorm=I=-16:TP=-1.5:LRA=11[aout]",
         "-map", "[vout]", "-map", "[aout]", "-t", f"{total}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
         f"{OUT}/spiral-hare-kewaqu-phone.mp4"],
        stdin=subprocess.PIPE)

    prev = None
    nframes = int(total * FPS)
    for fi in range(nframes):
        t = fi / FPS
        if t < narr_total:
            idx = min(int(t // step), n - 1)
            local = t - idx * step
            prog = min(local / scene_dur, 1.0)
            cur = np.asarray(frame_of(panels[idx], SCENES[idx][2], SCENES[idx][3],
                                      prog, idx % 2 == 0)).astype(np.float32)
            seam = local - step  # >0 during crossfade into next
            if seam > 0 and idx + 1 < n:
                p = seam / TRANS
                nxt_prog = (seam) / scene_dur
                nxt = np.asarray(frame_of(panels[idx + 1], SCENES[idx + 1][2],
                                          SCENES[idx + 1][3], nxt_prog,
                                          (idx + 1) % 2 == 0)).astype(np.float32)
                nxt = grade_toward(nxt, pstats[idx + 1], pstats[idx], (1 - p) * 0.55)
                frame = cur * (1 - p) + nxt * p
                frame = hue_drift(frame, 0.5 * math.sin(p * math.pi))
                if prev is not None:
                    frame = frame * 0.85 + prev * 0.15  # echo trail, seam only
            else:
                frame = cur
        else:
            # crossfade into end card, then hold with slow push
            p = min((t - narr_total) / TRANS + 1, 1.0) if t < narr_total + TRANS else 1.0
            last = np.asarray(frame_of(panels[-1], SCENES[-1][2], SCENES[-1][3],
                                       1.0, (n - 1) % 2 == 0)).astype(np.float32)
            frame = last * (1 - p) + np.asarray(end_im).astype(np.float32) * p
            if p < 1:
                frame = hue_drift(frame, 0.4 * math.sin(p * math.pi))
        prev = frame
        proc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close(); proc.wait()
    assert proc.returncode == 0, proc.returncode

    log = {"panels": [{"file": f, "quadrant": q, "label": lab} for f, q, fx, fy, lab in SCENES],
           "narration_s": round(narr_total, 2), "total_s": round(total, 2),
           "step_s": round(step, 3), "transition_s": TRANS, "nest": False}
    json.dump(log, open(f"{OUT}/scene-log.json", "w"), indent=1)
    print("done", f"{OUT}/spiral-hare-kewaqu-phone.mp4")

if __name__ == "__main__":
    main()
