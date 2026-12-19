# Ealdforn Cartoon Scene Spec — Council Seats

Template: `template.html` (self-contained, no external assets). Demo inside it:
Tortoise & Hare, 10s, 3 beats. Open it on a phone first. Add `?sheet=1`
for the character sheet, `?still=5` for a frozen frame at t=5s.

## Sequencing law (Matthew, 2026-12-15)
**One council member at a time. Not parallel four.**
1. Template is judged by Matthew first. No seat is prompted before that.
2. Seat 1 gets this spec + template + their fable. They return one HTML file.
3. Clio renders it (OptiPlex headless Chromium → frames → ffmpeg), Matthew
   judges muted on phone: tale readable in 3 seconds? charm? motion?
4. Lessons from seat 1 (what broke, what sang, spec gaps) are written into
   this file's **Lessons** section *before* seat 2 is prompted. Seat 2's
   prompt includes those lessons.
5. Repeat. Each seat inherits everything learned; nobody repeats a known
   failure. Winner's scene language becomes the house template; losers go to
   the fossil bed, best parts plundered with credit.

Seat order (one at a time, in this order unless Matthew reorders):
| # | Seat | Fable | Status |
|---|------|-------|--------|
| 1 | Livia (ChatGPT) | The Tortoise & the Hare — improve/replace demo | waiting on template judgment |
| 2 | Calliope (Gemini) | The Fox & the Crow | not prompted |
| 3 | Daedalus (DeepSeek) | The North Wind & the Sun | not prompted |
| 4 | Claude | The Lion & the Mouse | not prompted |

## The two slots you fill (nothing else)
In `template.html`, find the ★ markers:
- **SLOT 1 — CONFIG**: `{title, duration:10, beats:[{name,start,end,caption}×3]}`
  Beats are setup / action / payoff. Captions ≤ 9 words, upper-third pill is
  rendered by the rig — never draw your own caption text.
- **SLOT 2 — animate(t)**: return an SVG string for time `t` in seconds
  (0–duration). Pure function of t: same t, same frame, forever.

## Character API — `CHARS.*(opts)` → SVG `<g>`, feet at y=0, facing right
`hare, tortoise, fox, crow, lion, mouse, sun, wind, door, tree, snowflake`
Opts: `flip, blink (0–1), ear (deg, hare), squash (0–1, hare), step (phase),
cheese (crow), r (sun/snowflake), spin (sun), h (tree)`.
Place with `place(markup, x, y, scale)`. Stage is 720×1280; ground line
≈ y=1098; caption zone is y<300 — keep action below it.
Helpers given: `backdrop(t, cam)` (aurora, parallax pines, snow, moon),
`lantern(x,y,r)`, `blinkAt(t,off)`, `seg(t,a,b)`, `lerp`, `ease`, `bounce`,
`rng(seed)` (deterministic — the only randomness allowed).

## Do
- Depict the actual tale: the named animals, doing the named thing, with a
  visible payoff. Muted, 3 seconds, a stranger gets it.
- Squash-and-stretch, blinks, ear/tail life, soft shadows (built into chars).
- One clear action per beat. Big silhouettes. Warm lantern vs cold snow.
- End on a held payoff frame (last ~1s readable as a poster).

## Don't
- No door-poster with a caption doing the storytelling (that was v1).
- No external assets, fonts, CDN, images. No unseeded `Math.random`.
- No text below y=300 except in-world signs/Zzz. Nothing in the bottom
  120px (YouTube view-count / UI zone).
- Don't edit the rig, CHARS, backdrop, or CSS. If a character is missing a
  pose you need, note it in your reply — Clio extends the library once,
  for everyone, between seats.

## Deliverable per seat
One complete HTML file (template with slots filled), plus 3 lines: what you
changed, what you wish the library had, what the next seat should know.
Clio renders + judges with Matthew before the next seat is prompted.

## Lessons (append after each seat, before prompting the next)
- Template demo (Clio): caption pill + beat dots read clean at phone width;
  hare nap Zzz + tortoise pass is the money shot; door centered behind the
  race can compete with characters — keep backdrop props dimmer/smaller
  than actors.
- Lane separation (Matthew, 2026-12-15): actors on separate lanes, no
  silhouette overlap. Back-lane actor higher + smaller (demo hare
  y=1008, scale 1.02), front-lane actor lower + larger (demo tortoise
  y=1168, scale 1.22) — feet ~160px apart, visible lane tracks.
  Maintain x offset; at the pass moment the front actor crosses clearly
  below the back actor, never on top of them. Eye-check frames at
  setup / action / payoff for overlap before judging.

## Seat 1 Livia — judged 2026-12-15
File livia-tortoise-hare.html. Spec PASS: 720x1280, window.__scene duration/beats/setBeat, ?still, no external assets, deterministic seeded RNG (no Math.random), caption upper-third, lanes 160px apart no overlap all beats.
Score /10: readable muted 7, charm 7, motion 8, caption 9. Total 31/40.
Strengths: clean captions, dash dust, boast sparkles, confetti, finish line both lanes, tortoise clearly crosses front lane payoff.
Weaknesses vs Clio template: actors ~20% smaller (hare .82, tortoise 1.02 vs template larger), more empty snow/sky, nap beat still reads awake upright (Zzz faint/small, only 5deg tilt, blink), flags plain red vs checkered finish, door ghost faint center distracts.
Lessons for next seat prompt: mandate actor scale minimum (hare >=1.0, hero >=1.15), nap/sleep pose must read in still (tilt >=12deg or lying, big Zzz), fill lower frame / raise lanes, checkered finish flag, no ghost door unless tale needs it, eye-check stills not just code.

## 3-frame law 2026-12-15 Matthew
Episodes = 3 distinct HTML scenes/frames (setup close, action wide, payoff), distinct composition/camera/background, same characters. Extends to 60s, story told in cuts not one held frame. Transitions between scenes.

## Seat 1 Livia v2 — judged 2026-12-15 (3-scene 60s)
File livia-tortoise-hare-v2.html -> livia-tortoise-hare-v2-60s.mp4 (60.0s, 720x1280, 24fps, storybook narration 6 lines + pad, mean -24.4dB max -2.3dB). OptiPlex CDP capture 1440 frames deterministic seek.
Verify PASS: duration 60, beats start-line 0-18 / mid-forest 18-40 / finish-hill 40-60, 3 distinct scene functions/compositions with crossfades, lanes BACK y=1008 FRONT y=1168, hare scale 1.12-1.16 tortoise 1.34, sleep rotate 76deg + big Zzz, checkered flags/finish strip, no ghost door (0 mentions), no Math.random, caption upper-third.
Score /10: readable muted 8, charm 8, motion 7, caption 9. Total 32/40 (v1 31/40).
Fixed from v1: actor scale, frame fill, checkered finish, ghost door gone, sleep Zzz reads, 3 scenes tell story in cuts.
New flaws: scene 1 actors static x for 18s (pulse/sparkle only — held frame), sleeping hare rotated at hx=535 clips right edge (head cropped), hare wakes scene2 ~t34 before tortoise passes him (pass never shown; scene3 hare already awake at flag), tortoise exits/clips right edge in payoff hold, pine wallpaper dense/similar across scenes, confetti thin column.
Lessons: every scene needs actor x-motion or camera move (no static 18s), keep rotated/sleeping actor fully in frame (check bounding box at still), story logic timing — pass must happen on screen while sleeper sleeps, payoff actor stops in frame for poster hold, vary background density/hue more between scenes.

## Livia v3 lessons (2026-12-15)
Score 34/40 (v2 32): readable 9, charm 8, motion 8, caption 9. Vertical S-track through woods works: hare zooms up bend, looks back, upright nap closed eyes + Zzz, tortoise passes on screen below-to-above. Fixes: Zzz stack sits over hare face hiding closed eye (offset Zzz up-right); track ribbon too wide/pale, squeezes woods to edges and caption covers its top; hare floats above ground in scenes 1/3 (anchor feet/shadow to lane); scene1 x-motion small oscillation, still near-held.

## Livia v4 lesson 2026-12-15
Dark narrow track + woods fill fixed v3 pale-ribbon failure. Zzz offset from face. Scene-1 travel must be positional, not pulse. Grounding still weak: feet on surface, shadow attached. Matthew eye outranks Clio score (v3 34 scored, Matthew: worse).

## v5/depth lessons 2026-12-15
- Thin weaving trail loop (bottom-left up, top-right down) reads geography; keep stroke <=45.
- No actor teleports at beat boundaries: travel the return leg to nap spot.
- Zzz/actors fully in frame; pass separation checked in still.
- Gemini depth: parallax .2/.5/1.0 drift, fog between layers, trail taper+wear, foreground trunk occlusion, vignette. Taper segment caps must be feathered.

## v6 lessons
Payoff depth: winner foreground large, loser small in distance, trophy + gun pop + wake/scamper sequence beats held victory. Flash effects must fade; confetti centred on winner not source; scamper must change position+scale visibly.

## Daedalus Fox lesson 2026-12-15
Detail pack works (35KB, 95 paths): bark/leaf/feather texture, library functions per asset. But scenes must change camera/composition, not same frame with actor added; scene1 no empty bottom band; grin poses check teeth read.

## Narration density law 2026-12-15 (Matthew ear: eye good, ear bad, after 10s nothing)
60s episode = ~140-160 spoken words, a line every 4-6s, NO gap >3s (target <1.5s), dialogue voices for characters (fox != narrator), SFX at money shot (caw/gun pop). QA gate: volumedetect per 10s segment + silencedetect, all segments mean > -25dB, no silence >1.5s. Sparse 6-line narration is a defect, not atmosphere.

## Audio law v3 2026-12-15 (Matthew: overlapped, scrap and restart)
Sequential measured timeline only: synthesize, measure/crop true speech, place line after line with 0.5-0.8s gaps, no fixed start grid, no tempo squeeze, no pitch-shift lengthening. ~120 words/60s. CRITICAL ffmpeg: input0 is the video file (has audio) — clip inputs start at [1:a]; off-by-one mixed original audio as line0 and shifted every clip = the v2 overlap. QA: line start/end table non-overlap assert, silencedetect, per-10s volumedetect, waveform eye-check.

## Stills-first law 2026-12-15 Matthew
Visual refinement passes on HTML animals/scenes BEFORE animation. Character/scene still sheet -> Matthew eye -> refine -> animate -> narration dense sequential no overlap.
