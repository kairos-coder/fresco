#!/usr/bin/env python3
"""Narration: Piper TTS (en_GB-alan house voice) + .ass captions + loudnorm.

Extracted from council_reels.py / spiral_hare.py (2026-12-18).
Piper lives on the OptiPlex (python3 -m piper, model path via $PIPER_MODEL
or ~/devstation/piper/en_GB-alan-medium.onnx). If Piper is unavailable,
synthesize() returns None and the renderer falls back to timed silence —
honest stub, never fake voice.
"""
import os, subprocess, textwrap

MODEL_CANDIDATES = [
    os.environ.get("PIPER_MODEL", ""),
    os.path.expanduser("~/devstation/piper/en_GB-alan-medium.onnx"),
    "/tmp/piperpkg/en_GB-alan-medium.onnx",
]

def find_model():
    for m in MODEL_CANDIDATES:
        if m and os.path.exists(m):
            return m
    return None

def synthesize(text, wav_path, length_scale=1.0):
    """Text -> wav via Piper. Returns wav_path or None if Piper/model missing."""
    model = find_model()
    if not model:
        return None
    txt = wav_path + ".txt"
    open(txt, "w").write(text)
    env = dict(os.environ)
    if os.path.isdir("/tmp/piperpkg"):
        env["PYTHONPATH"] = "/tmp/piperpkg"
    try:
        subprocess.run(["python3", "-m", "piper", "-m", model, "-i", txt,
                        "-f", wav_path, "--length-scale", str(length_scale)],
                       check=True, env=env, capture_output=True)
        return wav_path
    except Exception:
        return None

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out) if out else 0.0

def estimate_seconds(text, wps=2.6):
    """Fallback beat length when no voice: clear-English pace."""
    return max(3.0, len(text.split()) / wps + 0.7)

def ass_captions(beats, path, width=720, height=1280):
    """beats: list of (start_s, end_s, caption). Deterministic .ass timing."""
    def ts(s):
        h, m = int(s // 3600), int(s % 3600 // 60)
        return f"{h}:{m:02d}:{s % 60:05.2f}"
    head = ("[Script Info]\nScriptType: v4.00+\n"
            f"PlayResX: {width}\nPlayResY: {height}\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, "
            "BackColour, Bold, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
            "Style: Cap,DejaVu Serif,40,&H00150F08,&H00000000,&H40FFD640,-1,2,0,2,40,40,90\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Text\n")
    lines = [head]
    for start, end, cap in beats:
        wrapped = "\\N".join(textwrap.wrap(cap, 26))
        lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},Cap,{wrapped}")
    open(path, "w").write("\n".join(lines) + "\n")
    return path

LOUDNORM = "loudnorm=I=-15:TP=-1.5:LRA=11"  # house target, council 2026-12-18
