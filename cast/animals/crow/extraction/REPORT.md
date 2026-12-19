# Crow template extraction test — OptiPlex (2026-12-15)

Source: `../meta-template-crow.jpg` (1152×2048, sha256 `6bbc8c55…aee`, verified identical on station).
Ran on kairos-coder (OptiPlex) at `~/devstation/cartoon-pipe/crow-extraction/`, outputs pulled back here.
Runtime ~6 s. No installs made, nothing animated or posted.

## Tool inventory on OptiPlex

| Tool | Status |
|---|---|
| potrace | **missing** |
| vtracer | **missing** |
| ImageMagick (`convert`/`magick`) | **missing** |
| inkscape / autotrace | **missing** |
| OpenCV (`cv2`) | **missing** |
| numpy / scikit-image / rembg | **missing** |
| Python 3.13.5 + PIL 13.0.0 | present |
| ffmpeg | present |

So this test is **pure PIL + hand-rolled algorithms** (connected components, hole fill,
directed-edge contour tracing, Douglas–Peucker simplification, k-means). It works, but it is
not a general background remover.

## Method

Working size 576×1024 (half res). The crow separates from moon/sky/trees by color, not just
darkness: crow feathers are blue/purple-shifted (`B−R ≥ 2`, luminance < 105), while moon,
snow, bark and sky are grey/warm (`B−R` negative). Cheese is a separate warm mask
(`R>115, G>80, B<140, R−B>50`). Then: morphological close (7px) to bridge engraving hatching,
keep largest component plus head/tail-box fragments, hole fill, contour trace.

Honest caveat: an **anatomical ROI** was needed — x-caps by height band (right of the tail and
right of the feet are cut off), otherwise the relaxed threshold leaks into the dark forest band
below the branch (see `variants.png`: strict threshold loses head+tail; relaxed without ROI
floods the forest). Per-image ROI tuning is the price of no rembg/OpenCV.

## Outputs (this folder)

- `contact-sheet.png` — original | mask overlay | cutout on checker | silhouette | pixel map
- `crow-silhouette.svg` — traced path, 3 loops, 307 simplified points, viewBox 388×856 (valid XML)
- `crow-silhouette.png` — render of the SVG paths
- `crow-cutout.png` (387×855) / `crow-cutout-fullres.png` (774×1710, alpha nearest-upscaled from
  half-res mask, so edges are 2px-blocky)
- `crow-mask.png`, `cheese-mask.png`, `mask-overlay.png`
- `pixel-map.json` — 72×159 grid, digit = palette index, `.` = transparent
- `pixel-map.svg` — 2,497 run-length rects, crispEdges (valid XML)
- `pixel-map.png` — nearest-neighbor render
- `palette.json` / `palette.png` — 12-color median-cut palette of masked crow pixels
- `stats.json`, `extract_crow.py` (the exact script run on the station), `variants.png`

## Measurements (original-image px)

- Crow bbox: x 208–930, y 324–2034 → **724 × 1712, w/h = 0.423** (elongated, not round — matches ruling)
- Head+beak span at y=408: 288 wide (x 596–882); cheese bbox x 826–982, y 432–580 (156×148)
- Max body width ~408 at y=922; width at branch level (y=1264) 206
- Long tail width 110–118 (y 1434–1776); tail below branch ≈ 48% of total height
- Palette (top): `#3b3c50` 10%, `#0a0b12`, `#05060b`, `#1b1e2a`, `#030407`, `#2c2c3d`,
  `#010106`, `#151520`, `#54546c`, `#232534`, `#0f111a`, `#7e7c93` 5% — blue-black to
  purple-grey sheen. Amber eye is too small to enter the palette; cheese gold `#c99a3e`
  is palette slot 9 in the pixel map.

## Honest quality

**Usable now:** silhouette proportions/ratios for the HTML crow (elongated teardrop, long tail
≈ half the height, head/beak/cheese placement), palette, pixel-map grid as a starting sprite,
cutout as reference/sticker.

**Not production-clean:**
- Back-of-head/back and chest edges are slightly shaved (blackest feather strip fails the
  blue-excess test).
- Feet/talons mostly lost; branch crossing leaves a notch.
- Lower tail edge is ragged; tail tip is a separated fragment plus a small junk loop at the
  bottom of the SVG.
- Cheese shape is simplified; beak/cheese boundary is approximate.
- Pixel map is solid after row-gap fill but speckled; cheese reads as a gold block.
- Engraving detail inside the body does not survive into the silhouette (by design — that
  detail has to be redrawn as SVG feather parts, per house method).

Grade: **B− as a proportion/palette/pixel-map extraction, C as a finished character.**
Good enough to hand Daedalus exact ratios instead of vibes; not a drop-in animated crow.

## Next step options (Matthew's call, none done)

1. `vtracer` via pip user install — real color vectorizer, likely much better layered SVG.
2. `potrace` via apt (needs Matthew sudo paste) — best-in-class B/W silhouette tracing.
3. `rembg` — AI background removal, heavy model download, best mask; then trace.
4. Keep pure-PIL pipeline and accept per-image ROI tuning (free, ~6 s/image).
