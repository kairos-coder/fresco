# Council HTML Cartoon Competition — Fable Scenes
Each seat drafts ONE self-contained HTML file depicting the actual tale, not a door poster.
Spec: 720x1280 stage, phone-first, CSS/SVG/canvas animation loop 10s, characters actually depicted (hare/tortoise/fox/etc as simple shapes with ears/tails/shells), 3 beats (setup/action/payoff) via JS timeline, caption zone upper-third only, no external assets/CDN, no text baked lower-third, prefers-reduced-motion fallback, deterministic (seeded, no Math.random unseeded), export hooks: window.__scene = {duration:10, beats:[...]}.
Assignment: Livia=Tortoise & Hare, Calliope=Fox & Crow, Daedalus=North Wind & Sun, Claude=Lion & Mouse.
Judging: Matthew eye on phone: tale readable muted in 3s? character charm? motion? caption clear? Winner becomes template; losers fossil bed, parts plundered.
Render: OptiPlex headless Chromium capture + ffmpeg + TTS narration, Clio integrates.

## Ruling 2026-12-15
One council member at a time, one fable: Tortoise & Hare. Test/refine pipeline per LLM: prompt -> HTML -> OptiPlex render -> Matthew phone judge -> score (readable muted, charm, motion, caption) -> patch prompt/spec -> next seat. Clio template first, must look better than v1.
