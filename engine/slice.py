#!/usr/bin/env python3
"""Slice a Meta grid into frames + chroma-key.

Background-color law (Matthew, 2026-12-18): every prompt names its solid
background. Green #00FF00 default; magenta #FF00FF for green/sea-green
subjects (Poseidon, Demeter) so the key does not eat the character.

Usage: slice.py grid.webp cast/hermes-walk/ [--cols 4 --rows 2] [--key green|magenta|none]
Writes frame-0.webp.. + character.json stub to eye-check before wiring.
"""
import argparse, json, os
from PIL import Image

def key(im, color):
    im = im.convert("RGBA"); px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if color == "green" and g > 150 and g - max(r, b) > 70:
                px[x, y] = (r, g, b, 0)
            elif color == "magenta" and r > 150 and b > 150 and min(r, b) - g > 70:
                px[x, y] = (r, g, b, 0)
    return im

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("grid"); ap.add_argument("outdir")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--rows", type=int, default=2)
    ap.add_argument("--key", choices=["green", "magenta", "none"], default="green")
    a = ap.parse_args()
    im = Image.open(a.grid)
    cw, ch = im.width // a.cols, im.height // a.rows
    os.makedirs(a.outdir, exist_ok=True)
    n = 0
    for r in range(a.rows):
        for c in range(a.cols):
            frame = im.crop((c*cw, r*ch, (c+1)*cw, (r+1)*ch))
            if a.key != "none":
                frame = key(frame, a.key)
            frame.save(os.path.join(a.outdir, f"frame-{n}.webp"), "WEBP", quality=92)
            n += 1
    json.dump({"action": os.path.basename(a.outdir.rstrip("/")), "frames": n,
               "fps": 8, "loop": True, "key_color": a.key, "status": "eye-check",
               "source_grid": os.path.basename(a.grid)},
              open(os.path.join(a.outdir, "character.json"), "w"), indent=1)
    print(n, "frames ->", a.outdir)
