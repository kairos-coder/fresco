# KEWAQU — spiral hare reel (NO NEST)
2026-12-18. HELD — nothing posted. Matthew eye/ear gates.

Matthew: "Can u do something with this. Don't nest i dont like it" — 10 new
4-panel psychedelic grids. The nested-zoom reel stays held and superseded
in style by this cut.

## Deliverable
- `spiral-hare-kewaqu-phone.mp4` — 720x1280, 61.9s, 25MB, 30fps.
  Narration (Piper en_GB-alan, per-line timed) + burned captions +
  drone (55Hz/82.41Hz) + pink-noise wind bed, loudnorm I=-16.
  Verified: ffprobe 720x1280/61.85s/audio; volumedetect mean -17.7dB,
  max -1.3dB (prior nest cut was mean -26.3dB, too quiet).
- Reusable no-nest engine: `spiral_hare.py` (edit SCENES/LINES to rerun).
- Scene log: `scene-log.json`. Beat checks: `check/beats.jpg`,
  `check/seam.jpg`, `check/contact.jpg` (all 10 grids mapped).

## Technique (no nest anywhere)
- 30 quadrants sliced from the 10 grids, full-screen vertical slides in
  sequence like animation. Stacked 4-panel grid never on screen.
- Per panel: Ken Burns slow zoom (alternating in/out, ~13%) + drift toward
  a hand-picked focal point (spiral, eye, fire, heart, axe, egg).
- Transitions: 0.45s crossfade with psychedelic seam only — RGB
  channel-rotation hue drift peaking mid-seam, 15% echo trail, incoming
  panel palette-graded toward outgoing (Reinhard mean/std, relaxing as it
  takes over). No image hides inside another; no insets.
- End card over sun-sea panel: KEWAQU / the Scrooge of the ice + credit.

## Scene order (curated arc, not upload order)
Creation hand -> brothers/wolf -> staff/deer -> hare under great eye ->
gold spiral -> fire portal -> candle hare -> black hare holds fire ->
man+hare share fire -> net weaving -> campfire ghost -> net/rabbits ->
fire gift in snow -> woodcutter golden axe -> ice giant hoards (red
moon) -> empty nest -> ice giant shore -> king red heart/white hare ->
throne heart -> standing heart offering -> dead hare, heart taken ->
king raises heart -> throne ghost hare -> galaxy-mouth hare -> raccoon
glowing egg -> thunderbird chase -> thunderbird spiral -> axe whirlpool
-> golden axe orb -> sun-sea close -> end card.

Dropped quadrants (10, duplicates/weaker): 8327 candle variants TR/BL/BR,
8324 man-spiral-nest TL + blue-flame hare BL, 8326 king-nest BL,
8323 wolf-man red BR, 8322 bird-carries-raccoon BR, 8329 well-village BL,
8319 heart-offering ghost BR.

## Narration (12 lines, scary/plain)
Spiral over water -> Mategwas carries fire -> teaches weave/wait/share ->
one man loved stores more than kin -> famine, shut door -> curse: heart
of ice, hunger no bottom -> Kewaqu outcast beggar -> family fed him ->
he ate them -> no thaw -> thunderbird/egg omen -> "Share your fire, or
the ice will share you."

## Provenance
Matthew's Ealdforn telling on living Wabanaki tradition. Kee-wakw/Chenoo
tellings vary by nation and teller; the hoarder, Mategwas-as-curser, and
Scrooge frame are his invention — stated on the end card.

## Caveats
- Captions wrap to two centered lines on longer sentences (one line would
  be unreadably small); short lines sit on one line.
- 9:16 crop cuts panel sides; focal drift keeps faces/action in frame,
  checked on beat sheet.
- Panel pace ~1.9s/step is brisk; slow it by lengthening narration
  (length-scale) if Matthew wants more dwell.
