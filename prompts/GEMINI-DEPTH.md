# Gemini depth techniques — scene 2 woods trail
Provenance: Gemini bench actual, OptiPlex ~/devstation/cli/bench ask --seat calliope (gemini-3.5-flash-lite), 2026-12-15. Returned full HTML demo; distilled usable parts below. Not yet applied to Livia HTML.

## Numbers that matter (720x1280)
- Parallax layers: far speed 0.2 blur6 low-contrast silhouette #141d2b; mid 0.5 blur2.5 desat greens #294032/#233529; near 1.0 no blur dark #17100a trunks. Camera drift sin/cos deterministic: driftX=sin(t*.5)*12, driftY=cos(t*.3)*8, layer translate -drift*speed.
- Fog: linearGradient transparent top -> #8fa3bf .65 far, #cbe3ef .35 mid, rect overlay per layer (atmospheric perspective: far paler/bluer).
- Trail ribbon: stroke gradient across width dark edge #2d2215 -> center wear #8c6d48 -> shadow #231a10; center highlight stroke #a4835a width ~25% trail, opacity .4-.5. Taper: width 50 bottom near, 32 mid, thinner up-screen (segment trail per depth band).
- Lighting: moon radial glow #fff5cc->#ffd27f transparent r140 + core r45; vignette radial transparent 60% -> #03050a .75 edge; actor ellipse ground shadow + feDropShadow dy15 blur8 .7.
- Occlusion: foreground massive trunks left/right edges drawn AFTER actors, bark lines, canopy hanging top-left — actors pass behind = depth. Frame shot with leaning right tree.
- Actors sorted Y-depth in one group.

## Clever applies for Matthew trail
- Trail path S-weave bottom-left -> top -> top-right -> down: draw in 3 depth segments widths 46/30/18 with same gradient+center wear; far segment fog overlay over it.
- Larger trees: near trunks 90-140 wide at edges, mid canopies r60-80, far silhouettes dense.
- Hare nap beside mid tree, Zzz offset; tortoise passes in near layer in front of sleeping hare, behind one foreground trunk momentarily.

Full Gemini HTML demo was returned in bench output (sky/fog/trail gradients, 3 layers, hare/tortoise, foreground trunks, drift JS). Re-ask bench or lift snippets above into Livia v5 integration.
