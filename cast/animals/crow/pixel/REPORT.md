# Crow — classic pixel frames (2026-12-15)

Matthew's ruling: break the Meta keyframes down into pixels — a set of HTML
pixel frames like classic animation. No crossfade ghost. This replaces the
crossfade keyframe prototype as the direction; that file is kept for reference.

## Method
- Sources: `../keyframes/` fly-up, fly-down, landing, perch-holds, preen
  (eats), caw, drops (1152x2048 Meta variations).
- Saturation x1.6 + contrast x1.06 first (cheese gold / purple sheen would
  otherwise quantize away against the moon).
- Downscale LANCZOS to **72x128** and **36x64**, quantize to ONE shared
  48-color median-cut palette for all frames (no per-frame palette flicker),
  dither NONE. Cheese crops weighted into the palette stack so gold survives.
- Hard frame holds only. Sequence 10.48s: fly-up/down x2 (0.42s flap),
  landing 0.9, holds 1.8, eats 1.4, holds 0.9, caw 1.4, drops 2.4.
- Rebuild: `python3 build_pixel_crow.py`

## Files
- `crow-pixel-player.html` — self-contained canvas player; draws live from the
  embedded pixel JSON (not images). Play/pause, frame step, scrub, 72/36
  toggle, captions, `window.__scene {duration, beats, setBeat, seek, play,
  pause, setGrid}`, `?t=N`, `?grid=36`.
- `pixel-frames.json` (415K) — palette hex + per-grid frames as RLE rows
  `[count, paletteIndex]`, sequence + captions. RLE validated: every row sums
  to grid width, all indices in palette.
- `frames-72x128/` + `frames-36x64/` — native sprite PNGs per pose plus
  nearest-neighbor phone upscales (`-x10` / `-x20` = 720x1280).
- `sprite-sheet-72x128.png`, `sprite-sheet-36x64.png` — labeled strips.
- `contact-sheet.png` — original vs 72 vs 36, all 7 poses.
- `crow-pixel-preview.mp4` — 720x1280 H.264 24fps, 10.5s, silent, 72 grid.
- `crow-pixel-preview.gif` — 360x640, 36 grid, same timing, loops.

## Honest readability
- **72x128: genuinely good.** Every pose reads at phone size — wings up/down,
  landing talons, holds, head-down eats, head-up caw, cheese on the snow in
  drops. Moon/branch/woods survive as pixel texture. Cheese is pale gold,
  ~6px, visible but not the orange wedge of the original; eye is gone;
  purple sheen mutes to blue-black. Streamer tail survives in fly frames.
- **36x64: silhouette only.** Crow + moon + branch read, caw head-up reads,
  but beak/head detail mushes and cheese is near-invisible except the drops
  frame. Good for icons/thumbnails, not storytelling.
- Motion is classic limited animation: flap alternation + hard pose cuts.
  Holds are truly static — no in-betweens, no bob. More Meta in-between
  variations (mid-flap, head-turn steps, cheese mid-fall) would smooth it
  without any crossfade.
- These are full-frame pixel scenes, not cut-out character sprites: the crow
  cannot move independently of moon/branch yet. Next step if wanted: pixel
  cutout layers (crow / cheese / background) from the extraction pipeline,
  or simply more keyframe variations in this same style — the pipeline now
  turns any new variation into frames in seconds.
