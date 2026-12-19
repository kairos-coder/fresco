# Council reel cuts — 2026-12-18 (HELD, nothing posted)

Three cuts from the same 10 spiral/Mategwas/Kewaqu grids, one per council
seat actually visited that day. No nest, no stacked grid on screen in any
cut. Baseline held cut remains
`../spiral-hare-reel-2026-12-18/spiral-hare-kewaqu-phone.mp4` (61.9s),
not overwritten. Matthew judges which lives.

Seat chats (provenance — each seat designed its own cut, Clio rendered):
- Livia (ChatGPT): https://chatgpt.com/c/6b25c85d-5d68-83ea-a750-948e88392ccf
- Daedalus (DeepSeek): https://chat.deepseek.com/a/chat/s/c30db0d1-cc34-4785-9205-b35c4a548fa3
- Calliope (Gemini): https://gemini.google.com/app/70ae4321b919ea72

## The three cuts (all 720x1280, 30fps, Piper en_GB-alan, burned captions, drone bed)

1. **Livia — THE HUNGER THAT NEVER THAWS** `livia-hunger-never-thaws-phone.mp4`
   52.0s, 20MB, mean -18.5dB / max -0.6dB. Hook: red-moon ice giant,
   "He had enough food to save them all. He fed no one." Warning-not-fairy-tale
   narration to the end, 24 panels with hoarder/heart/ghost returns, 0.20s
   crossfades, no hue drift, hard interruption at the curse, silence before
   "He devoured them.", final dies to black over the tagline.
2. **Daedalus — KEWAQU: The Ice That Wouldn't Thaw** `daedalus-ice-wouldnt-thaw-phone.mp4`
   48.0s, 18MB, mean -19.5dB / max -1.3dB. Hook: creation hand hard cut,
   dry hammer lines, no music under voice; narration ends ~31.9s, then silent
   drone coda of repeat panels, black end card with tagline as TEXT only.
   0.30s fades, no hue drift, umber/bone grade throughout.
3. **Calliope — KEWAQU: The Ice That Refuses to Thaw** `calliope-ice-refuses-thaw-phone.mp4`
   48.0s, 17MB, mean -18.0dB / max -1.4dB. Hook: red-moon giant hard snap,
   "He kept every crumb in a famine—so the rabbit made him winter." 15 beats,
   longer holds, HARD CUTS everywhere, white flash at curse panel, crimson
   flash at galaxy mouth, no crossfade/hue/palette homogenization. Her
   invented cellar/knife/crown details and unverified URL were NOT used;
   story kept to Matthew's ruling.

All end cards carry invention-vs-tradition credit: Ealdforn telling on
living Wabanaki tradition; Kee-wakw/Chenoo tellings vary; hoarder, curse,
and Scrooge frame are the teller's invention.

## Verification
ffprobe each: 720x1280, durations 52/48/48s, audio present. Volumedetect
above. Beat sheets `check/{livia,daedalus,calliope}-beats.jpg` eyeballed:
no grid, no nest insets, faces/action in frame, captions readable
bottom-safe, end cards legible.

## Caveats
- Livia narration runs to 51.3s, so the spoken tagline lands as the picture
  dies to black (by her spec); captions fade with it at the very end.
- Daedalus narration ends 31.9s (spec ~29s); drone fades in from 27s, so it
  brushes the last two hammer lines instead of starting clean after.
- Calliope narration ends 37.1s; spoken tagline lands before the sun-sea
  panel, then ~11s of held panels/end card in drone. Easy to re-space.
- Runtime restart interrupted the first render pass; Livia completed,
  Daedalus/Calliope were re-rendered clean. Final files verified above.

Engine: `council_reels.py` (edit CUTS to rerun). Scene log: `scene-log.json`.
