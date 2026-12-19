# Meta crow → SVG part animation test (2026-12-15)

Question: can Meta images be broken into SVG and animated like the earlier
HTML cartoons (Daedalus/Livia hand-built SVG parts), instead of pixel frames?

## Answer: yes, with seams — and it's the best-looking of the three routes so far

`crow-svg-anim.html` (568 KB, self-contained) is a real layered SVG scene:
background / body / wing / head+beak / cheese as separate traced groups,
animated with part transforms on a 12 s seekable timeline
(`window.__scene {duration, beats, setBeat, play, pause, seek}`, `?t=N` stills).
Holds (bob, head tilt, wing flutter) → caw (head rotates up, cheese wobbles)
→ drops (cheese falls with spin into the snow, head tracks down) → dejected sink.
Preview: `crow-svg-preview.mp4`, 720×1280, 12.0 s, silent, rendered headless Chrome.

## Method

1. `vtracer` 1.0.0 installed into a throwaway venv (`/tmp/vtracer-venv`,
   pip + numpy) — nothing installed system-wide, OptiPlex untouched.
2. Masks from `keyframes/perch-holds.jpg` at 576×1024: crow = dark/blue-shifted
   inside a hand-drawn anatomical ROI polygon; cheese = warm-gold mask;
   head and wing = crow ∩ ROI polygons. (`masks.png`)
3. Background = original with crow+cheese diffusion-inpainted (moon stays moon);
   body base = crow with head/wing zones dark-smeared so part motion reveals
   feather-dark, not a pale hole.
4. Each layer traced separately with vtracer (color-cluster, spline):
   background half-res/24 colors, body 28, wing 20, head 20, cheese 10.
5. Rebuild: `/tmp/vtracer-venv/bin/python build_svg_crow.py` (~9 s).

## Numbers (`stats.json`)

| Layer | Paths | Bytes |
|---|---|---|
| background (288×512, scaled ×2) | 201 | 229 KB |
| body | 381 | 177 KB |
| wing | 253 | 120 KB |
| head+beak | 101 | 39 KB |
| cheese | 39 | 15 KB |
| **assembled HTML** | **975** | **568 KB** |

Full-frame traces for comparison (360×640, 40 colors): perch-holds / caw /
drops / fly-up each ≈ 955–1,011 paths, ≈ 645–665 KB **per frame** — so a
keyframe-swap SVG sequence would be ~650 KB × poses with no part motion.
The layered split is smaller than one full frame and actually animates parts.
First attempt traced the background at full res: 3,001 paths / 1.6 MB
(snow + engraving speckle) — half-res + speckle filter fixed it.

## Honest quality

**Wins vs pixel:** full detail survives — eye, purple sheen, feather scallops,
cheese holes, moon texture. Smooth part motion, no crossfade ghost, no
hard-hold static frames. Scales cleanly. This looks like the Meta image,
posterized into storybook flat color — arguably better than the photo for a cartoon.

**Wins vs HTML-first (Daedalus crow):** detail and identity come free from
Matthew's Meta image; no seat round-trips to get a beautiful crow. But the
HTML-first crow is a *rig* — poses are parametric and reusable in any scene.
This traced crow is one pose with movable head/wing/cheese; it cannot fly,
land, or preen without tracing those keyframes as alternate part sets and
swapping (feasible: fly-up/fly-down traces exist in `layers/full-*.svg`,
but part-splitting each pose is per-pose ROI work).

**Flaws visible in `contact-sheet.png`:**
- Dark seam line at the neck when the head rotates (head/body cut edge).
- Beak does not open — caw reads via head rotation + cheese wobble only.
  A separate lower-beak layer would fix it; mask is fiddly at this size.
- Wing rotation is subtle; bigger angles expose the wing cut edge.
- Background trees/branch are chunkier than the crow (half-res trace) —
  reads as depth-of-field, acceptable, dial exists.
- Per-image ROI tuning still required (same caveat as the PIL extraction);
  fly poses with streamer tails will need their own polygons.
- 975 paths is fine for one scene, heavy for a library of characters in
  one page; simplify pass (fewer colors/speckle) trades detail for weight.

## Verdict for Matthew's call

Meta → layered SVG **works** and beats pixel frames on looks and motion.
Best house pipeline is probably hybrid: Meta keyframes for identity/detail →
vtracer part layers for hero scenes (holds/caw/drops), HTML-first rigs for
reusable library characters that must pose anywhere. Nothing posted.
