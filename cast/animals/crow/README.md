# Crow
Status: pass 2 slim stills APPROVED for v1 by Matthew 2026-12-15. Next: Meta small-variation keyframes (META-VARIATION-PACK.md) -> OptiPlex extraction -> layered HTML, one at a time.
Pass 1 A-D superseded: Matthew verdict "too fat", body of crow is not round.
Pass 2: single A Sleek direction rebuilt from Meta template (`meta-template-crow.jpg`) extraction ratios
(`extraction/REPORT.md`, bbox w/h 0.423, tail ~46-48% of height): teardrop torso 144x70 (2.06:1),
tail 176, headR 20.5, beak 56x9.5, eyeR 5.8, default puff 0.
Poses: fly wings-up/down/glide with cheese, land talons-reach, land squash/grip, perch proud, preen,
chest puff 1/2 (action only), caw, dejected droop, head turns x4, tail fan x3, blink.
Files: crow-pass2.html, crow-pass2.png (1600x2373), crow-pass2-phone.png (1080x1602);
pass 1 crow-stills.html/.png/-A/B/C/D.png kept for reference. Reusable parts:
bodyPath/bodyTexture, foldedWing/spreadWing, tailSvg, beakSvg, legSvg, headShape/eyeSvg, cheeseSvg, drawCrow(pose).

## Keyframe set (Meta variations, 2026-12-15)
`keyframes/` fly-up, fly-down, landing, perch-holds, preen (eats), caw, drops + template.
Contact sheet + `keyframes.json` ratios/palette/cheese centers per frame.
`crow-keyframe-anim.html` layered crossfade/morph prototype, 14s seekable
(`window.__scene.setBeat(t)`, `?still=N`, `?t=N`), snow + moon-glow parallax,
Holds/Eats/Drops buttons. Rendered on OptiPlex: `crow-keyframe-preview.mp4`
720x1280 24fps 14s silent, stills in `keyframes/render-stills/`.
Caveat: crossfades ghost briefly (double cheese mid-landing); poses are
full-frame Meta images, not yet cut-out layered parts.

## Pixel frames (2026-12-15, Matthew ruling: pixels, no crossfade)
`pixel/` classic pixel animation from the Meta keyframes: 72x128 + 36x64
grids, one shared 48-color palette, hard holds 10.48s fly/land/holds/eats/
caw/drops. `crow-pixel-player.html` canvas player drawn from embedded
`pixel-frames.json` (RLE), sprite PNGs + sheets, contact sheet,
`crow-pixel-preview.mp4` 720x1280 + `.gif`. 72 grid reads clean at phone
size; 36 is silhouette-only. Full-frame scenes, not cut-out sprites yet.
See `pixel/REPORT.md`; rebuild `pixel/build_pixel_crow.py`.
