# Fresco

**Ealdforn's pixel and animation workshop.**

Fresco is a reusable cast, standing sets, stories as data, and one render
engine — built to tell any story, not one reel at a time. The medium is
**painted, volumetric pixel animation**: painted, storybook-lit sprite
panels, sliced and keyed like pixels but volumetric in feel. Pixel images,
and not. That in-between is the house style, and this repo is where it
lives.

Clean-cloned 2026-12-18 from the Gaia / Pixel Workshop animation work.
Copy, not move: Gaia and Pugna Olympi keep their own embedded assets and
never depend on this repo. Gaia is the public-facing storefront; Fresco is
the workshop floor. Development moves toward the OptiPlex station over
time, with Gaia and this repo as publish targets — git as release ledger,
not workbench.

## Project scope

**In scope**

- A reusable **cast**: characters with named animation states (walk, talk,
  fight, emote, victory, hurt, dodge…) that can be re-staged in new
  stories without regenerating them.
- Reusable **sets**: scene grids and panels today; extracted standing
  plates (Olympus ring, river, forest, underworld, village, sea) next, so
  a background is a shelf item, not a one-off painting.
- **Stories as data**: beats, narration lines, captions, focal points, and
  seams in JSON/Markdown, so a new story is a file, not a build.
- One **render engine**: grid/panels in, narrated vertical reel out
  (720×1280, 24fps), with captions, loudnorm, and upload metadata.
- The **prompt packs** that grow the cast and sets, with the house
  background-color law baked in.
- A **link ledger** of everything published from this machinery.

**The training corpus.** Greek myths come first on purpose: public domain,
one cast, effectively infinite stories, and every myth staged adds scenes
and animation states to the shelf. The corpus is how the tools get
trained. Growth beyond Greek is the point of the structure —
`stories/fables/` and `stories/ealdforn/` exist from day one, and the same
cast machinery is meant to carry fables, original Ealdforn stories, and
whatever plays come next. Same theatre, new plays.

**The direction.** The long aim is volume with quality: a pipeline that
can eventually make and post many videos a day. That is not where this
repo is today. Today is tool training — reusable scenes and characters
with enough animations to tell any story, proven one render at a time.
Platform limits and Matthew's eye gate volume; nothing here auto-posts.

**Out of scope**

- Video hosting. No mp4s live in this repo (see Constraints).
- The games. Pugna Olympi, MONOLITH, and Labyrinth live in Gaia; Fresco
  supplies animation, it does not contain gameplay.
- One-off generations with no reuse path, private screenshots, and
  third-party reference art.

## Constraints

These are hard edges, not preferences. Work that breaks them does not ship.

1. **No video in the repo.** Git never forgets; one day of reels was
   ~480MB. Published video lives on YouTube/TikTok, masters live on the
   OptiPlex reel library, and this repo carries only the link ledger
   (`renders.json`). Images are the opposite case: compressed WebP
   working frames belong here.
2. **Size budget.** The clean clone is ~1,750 files / ~64MB of working
   tree (cast ≈55MB). Keep it in that class: WebP working frames in the
   repo, PNG masters in the Gaia Pixel Workshop / on the OptiPlex. If a
   change would push the tree toward hundreds of megabytes, it belongs on
   the station, not in git.
3. **Sequential-slide law.** Full-screen slides in sequence like
   animation; transitions *into* each frame; zoom on the action. Never a
   vertically stacked grid visible in a reel. Never nested-zoom insets
   (rejected 2026-12-18 — the rejected renderer is in `archive/` for
   history, never as a default).
4. **Seams and silence.** Hard/short seams, deliberate silence beats, hook
   in the first frame. Soft hue-drifting dissolves weaken the work and
   are not the house cut.
5. **Background-color law.** Every generation prompt names its solid
   background explicitly: green `#00FF00` by default, magenta `#FF00FF`
   for green/sea-green subjects (Poseidon, Demeter) so chroma key does
   not eat the character. Scene grids keep the same layout every panel,
   Mount Olympus temple fixed top-right.
6. **Tradition labeling.** Recorded tradition and Matthew's invention
   stay separate and labeled, never merged. Kewaqu and the spiral hare
   are original stories inspired by living Wabanaki tradition, not
   traditional accounts; Cannibal Monster material credits its Passamaquoddy
   source. Greek stories cite their source (e.g. Aesop, Perry 173).
7. **Disclosure and the eye gate.** AI-generated imagery is disclosed on
   every upload; no claim of hand-drawn art. Nothing publishes, posts, or
   canonizes without Matthew's approval. `upload.py` prepares metadata;
   it does not post.
8. **Honest stubs.** Missing machinery says so. Without Piper, the
   renderer uses timed silence — never a fake voice. Proposed tooling is
   marked proposed until it exists and is verified.
9. **Plunder law.** Integrate before generating: prefer maintained
   open-source tools (ffmpeg, Piper, Pillow) over hand-rolled systems,
   check licenses, and credit what is taken (see `LICENSE-NOTES.md`).
10. **Copy, not move.** Fresco never becomes a load-bearing dependency of
    Gaia or Pugna. If this repo vanished, the games would still run.

## What this contains — the report

The repo is also its own report: contents, manifests, ledger, and
provenance are how the workshop states what exists, what state it is in,
and where it came from.

```
fresco/
  README.md            this file: scope, constraints, contents, use
  LICENSE-NOTES.md     imagery, code, and story credits
  engine/              the one renderer and its tools
    render.py          story JSON -> 720x1280 reel (sequential-slide law)
    narrate.py         Piper voice (en_GB-alan) + .ass captions + loudnorm
    slice.py           Meta grid -> keyed frames + character.json stub
    pack.py            base64 asset packs + sha256 manifest; verified unpack
    upload.py          story JSON -> YouTube/TikTok metadata queue entries
  cast/                1,687 files: WebP working frames by action
    <character>-<action>/   frames + character.json manifest
    animals/           animal cast (14 dirs, rigs and stills)
    cast-index.json    action -> frame-count index
    GODS-README.md     cast notes and identity reference
  sets/                32 files: scene grids, spiral/Kewaqu panels,
                       HTML stage template (template.html)
  stories/
    greek/             training corpus: myths.json + ring1-4 story JSON
    fables/            reserved; first fable stories land here
    ealdforn/          original stories (Kewaqu cuts, spiral hare)
  prompts/             Meta grid packs (background-color law baked in)
  archive/             superseded renderers v1-v3, council/spiral/hero
                       cuts, rejected nested zoom — history, not defaults
  renders.json         title -> YouTube/TikTok URL ledger (no mp4s)
  packs/               base64 chunks + sha256 manifest of binary assets,
                       for GitHub snapshot pushes (see How to use)
```

**Manifests and status reporting.** Every cast action carries a
`character.json`: character, action, frame count, fps, loop, format,
key color, status, and provenance (Meta AI generation directed by
Matthew, sliced/keyed date). `cast/cast-index.json` rolls those up into
one action index. Story JSON reports its own source and tradition label
(`source`, `tradition`, `door`) beside its beats (`grid`/`panels`,
`focal`, `caps`, `lines`), so a story file states what it is before it
renders. `renders.json` is the publication report: title → public URL,
with an honest note when a dump is still finishing. `packs/manifest.json`
reports sha256 and byte size per packed file, so an unpack can be
verified byte-identical rather than trusted.

**Known gaps, stated plainly.** Standing set plates are not yet
extracted — Olympus ring, river, forest, and underworld still live inside
scene grids; extracting them is the main build after the clone.
`stories/fables/` is empty. Some cast members are stubs or carry
identity-drift notes in their manifests; status fields say which.
Batch-render queues, scheduling, and analytics feedback are **proposed**
machinery for the volume direction, not implemented here.

## How to use it

**Render one story**

```bash
python3 engine/render.py stories/greek/ring1-hermes-woodcutter.json
# -> renders-out/ring1-hermes-woodcutter.mp4 (720x1280, 24fps, yuv420p)
```

Deps: Python 3, Pillow, ffmpeg. Voice: Piper (`en_GB-alan`) on the
OptiPlex (`$PIPER_MODEL` or `~/devstation/piper/`); without it the render
uses timed silence and says so. Verified at clone time: Hermes and the
Woodcutter rendered from this tree alone (43.5s).

**The maker loop — prompt to slice to story**

1. **Prompt.** Take a pack from `prompts/` (or write one in its shape):
   painted volumetric panels, consistent characters, full bodies, no
   text, and the solid background color named explicitly.
2. **Generate.** Run the prompt in Meta; Matthew's eye judges the grid
   before anything is wired.
3. **Slice.** `python3 engine/slice.py grid.webp cast/<character>-<action>/`
   with `--key green|magenta|none` — writes keyed frames and a
   `character.json` stub.
4. **Manifest.** Fill in the manifest honestly: identity notes that must
   not drift, status, provenance. Eye-check the frames.
5. **Stage.** Write or extend a story JSON in `stories/<corpus>/`: grid
   or panels, focal points, captions, narration lines, source and
   tradition label, door link.
6. **Render.** `engine/render.py` as above. Watch it at phone size;
   check hook, seams, silence, caption timing.
7. **Gate.** Matthew approves, holds, or sends it back. Held is a normal
   outcome, not a failure.
8. **Publish and report.** `python3 engine/upload.py stories/...json`
   emits the metadata entry (public, not made for kids, AI disclosure
   yes, tradition label where required). After posting, add the public
   URL to `renders.json` — the ledger is part of the deliverable.

**Quality gates** (a cut that fails one does not post): hook readable in
the first frame; no stacked grid, no nested inset; narration clear and
caption-synced; tradition label correct; door present and working.

**Restoring packed assets.** Binary assets also travel as `packs/`
base64 chunks because the GitHub snapshot path pushes text only.
`python3 engine/pack.py unpack packs/ .` restores the tree and verifies
sha256 per file. In a normal clone the working frames are already
present; packs are the transport, not a second copy to edit.

**Adding beyond Greek.** New corpus, same loop: fable or original story
JSON in its folder, cast and sets reused from the shelf, new states
prompted only where the shelf is missing them. Every addition should
leave the shelf richer than it found it — that is the whole design.

## Doors

- Gaia: https://kairos-coder.github.io/gaia/
- Pugna Olympi: https://kairos-coder.github.io/gaia/battle-olympus/
- YouTube: https://www.youtube.com/@Digital_Divination
- TikTok: https://www.tiktok.com/@ealdforn_author

## Provenance

This README was assembled by Clio from council drafts written for this
repo on 2026-12-18: **Livia** (ChatGPT) — scope, medium, and voice;
**Daedalus** (DeepSeek) — structure, constraints, and verification;
**Calliope** (Gemini) — maker workflow and quality gates. The seats
worked separately; there was no unanimity, and their drafts disagreed in
places. Facts were corrected to the actual tree at assembly, and
machinery that does not exist yet is marked proposed. Fresco itself was
named and commissioned by Matthew Hogan (Ealdforn). Imagery, code, and
story credits are in `LICENSE-NOTES.md`.
