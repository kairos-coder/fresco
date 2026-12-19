# Crow pixel v2 — face sharpen + transitions, 20s (2026-12-15)

Matthew: "sharpen the face a little bit... play with transitions for the
frames and expanding it a bit... shoot for 20s?" Classic pixel kept, no
alpha crossfade ghost.

## Face / cheese sharpening
- Head ROI (per-pose, around measured eye position): contrast x1.38,
  sharpness x2.4, color x1.35 before quantize, feather-pasted.
- Cheese ROI: saturation x2.3, contrast x1.12, brightness x1.07.
- Shared palette raised 48 -> 56 colors; head + cheese crops weighted into
  the palette stack.
- Post-quantize accent pixels on the 72x128 grid: amber eye (2px) + white
  glint, slate beak-highlight line toward the cheese, cheese gold recolor
  (#f5aa23 / #c47412) for gold-ish pixels inside the cheese bbox.
- Result vs v1 (contact-sheet-v2.png): eye now reads at phone size, beak
  separates from head, cheese is vivid orange-gold instead of pale wash.

## Transitions (all pixel-space, no ghost)
- **Bayer pixel dissolve** 0.36s between segments: 4x4 ordered-dither
  blocks switch from old frame to new — checker dissolve, zero alpha blend.
- Flap = hard cuts (classic), with slide-in from left + 1px bob.
- Landing slides down into frame; eats segment bobs 1px alternating
  preen/holds; holds zoom in stepwise (nearest-neighbor crop); caw zoom
  pulses; drops zooms toward the snow; dejected zoom-out.
- Snow overlay in grid space (chunky pixel snow, heavier in dejected hold)
  + moon-glow annulus pulse.

## 20.0s timeline (480 frames, 24fps, 720x1280)
0.0-2.4 fly flap x3 slide-in · 2.4-3.6 landing slide-down ·
3.6-6.2 holds zoom-in · 6.2-8.6 eats/preen bob · 8.6-10.8 holds, fox line ·
10.8-13.2 caw zoom-pulse · 13.2-16.0 drops zoom-low ·
16.0-20.0 dejected hold (darkened/desaturated drops frame, zoom-out,
heavy snow, "Flattery is not a friend." + Ealdforn Studios end card).
Captions burned in upper pill, gold border, clear of the crow.

## Files
- `crow-pixel-v2-preview.mp4` — 720x1280 H.264 24fps, 20.00s, silent, 4.1MB
- `contact-sheet-v2.png` — v1 vs v2 frames, all 7 poses
- `timeline-stills-v2.png` — 10 stills across the 20s
- `frames/` — v2 native 72x128 + x10 phone PNGs, incl. dejected variant
- `timeline-v2.json` — segments/effects/captions/eye positions
- Rebuild: `python3 ../build_pixel_crow_v2.py` (~45s)

## Honest notes
- Snow is deliberately chunky (1 grid px = 10px); reads as classic pixel
  snow but is heavy in the dejected hold — easy dial if Matthew wants less.
- Dejected is a darkened drops frame, not a new pose; a Meta dejected
  variation would drop straight in.
- Eats still alternates preen/holds (no true nibble in-between yet).
- Silent preview; narration not yet muxed.
