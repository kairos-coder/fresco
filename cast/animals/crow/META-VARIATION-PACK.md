# Crow — Meta variation pack (keyframe extraction)

Matthew approved crow pass 2 for v1, 2026-12-15. Goal: very similar images, small pose variations only,
each extracted on the OptiPlex into ratios/palette, then Daedalus layers body/wing/head/tail/cheese
in reusable HTML and animates pose-to-pose. One at a time — send each image back as it lands.

Identity lock: if Meta lets you edit/vary the template image, start every variation from
`meta-template-crow.jpg` rather than text alone. Same crow, same branch, same moon — only the pose changes.
If a result drifts (rounder body, shorter tail, different branch/moon), reject it; drift breaks the layer math.

Approved proportions to hold: elongated, bbox w/h ~0.423, tail ~46-48% of height, torso teardrop 2.06:1.

## 01 wings raised

```
Vertical 9:16, the exact same single sleek crow in profile, elongated teardrop body NOT round, long tail, glossy blue-black feathers with subtle purple sheen, sharp beak, amber eye, same bare winter branch, same bare trees and huge full moon behind, snow, dark storybook engraving style, clean silhouette readable at thumbnail size, crow large centered, no text, no other animals, wings raised high mid-flight approaching the branch, wedge of yellow cheese held firmly in beak, tail fanned slightly, legs tucked
```

## 02 wings downstroke

```
Vertical 9:16, the exact same single sleek crow in profile, elongated teardrop body NOT round, long tail, glossy blue-black feathers with subtle purple sheen, sharp beak, amber eye, same bare winter branch, same bare trees and huge full moon behind, snow, dark storybook engraving style, clean silhouette readable at thumbnail size, crow large centered, no text, no other animals, wings swept down in a powerful downstroke mid-flight approaching the branch, wedge of yellow cheese held firmly in beak, tail fanned slightly, legs tucked
```

## 03 landing

```
Vertical 9:16, the exact same single sleek crow in profile, elongated teardrop body NOT round, long tail, glossy blue-black feathers with subtle purple sheen, sharp beak, amber eye, same bare winter branch, same bare trees and huge full moon behind, snow, dark storybook engraving style, clean silhouette readable at thumbnail size, crow large centered, no text, no other animals, landing on the branch, wings spread braking, talons reaching forward to grip the branch, wedge of yellow cheese held firmly in beak, tail fanned for balance
```

## 04 perched proud

```
Vertical 9:16, the exact same single sleek crow in profile, elongated teardrop body NOT round, long tail, glossy blue-black feathers with subtle purple sheen, sharp beak, amber eye, same bare winter branch, same bare trees and huge full moon behind, snow, dark storybook engraving style, clean silhouette readable at thumbnail size, crow large centered, no text, no other animals, perched proudly upright on the branch, chest puffed, head high, wedge of yellow cheese held firmly in beak, long tail hanging straight down
```

## 05 preening

```
Vertical 9:16, the exact same single sleek crow in profile, elongated teardrop body NOT round, long tail, glossy blue-black feathers with subtle purple sheen, sharp beak, amber eye, same bare winter branch, same bare trees and huge full moon behind, snow, dark storybook engraving style, clean silhouette readable at thumbnail size, crow large centered, no text, no other animals, perched on the branch, head turned back preening its folded wing, wedge of yellow cheese tucked under one talon on the branch, long tail hanging down
```

## 06 cawing

```
Vertical 9:16, the exact same single sleek crow in profile, elongated teardrop body NOT round, long tail, glossy blue-black feathers with subtle purple sheen, sharp beak, amber eye, same bare winter branch, same bare trees and huge full moon behind, snow, dark storybook engraving style, clean silhouette readable at thumbnail size, crow large centered, no text, no other animals, perched on the branch, beak wide open cawing, wedge of yellow cheese wobbling and just slipping from the beak tip, chest puffed, head thrown back
```

## 07 cheese falling

```
Vertical 9:16, the exact same single sleek crow in profile, elongated teardrop body NOT round, long tail, glossy blue-black feathers with subtle purple sheen, sharp beak, amber eye, same bare winter branch, same bare trees and huge full moon behind, snow, dark storybook engraving style, clean silhouette readable at thumbnail size, crow large centered, no text, no other animals, perched on the branch leaning forward, beak open, head looking straight down, wedge of yellow cheese falling below the branch, wings half-spread in alarm
```

## 08 dejected

```
Vertical 9:16, the exact same single sleek crow in profile, elongated teardrop body NOT round, long tail, glossy blue-black feathers with subtle purple sheen, sharp beak, amber eye, same bare winter branch, same bare trees and huge full moon behind, snow, dark storybook engraving style, clean silhouette readable at thumbnail size, crow large centered, no text, no other animals, perched on the branch dejected, head bowed low, empty closed beak, chest deflated, wings drooping, long tail drooping, no cheese
```

## When an image lands (Clio/Daedalus, not Matthew)

1. Save as `animals/crow/meta-keyframes/<nn>-<pose>.jpg`, add to manifest with sha256.
2. OptiPlex extraction: silhouette, bbox w/h vs 0.423, tail share, palette, pixel map (pure-PIL route proven 2026-12-15).
3. Compare part ratios to crow-pass2 (torso 144x70, tail 176, headR 20.5, beak 56). Flag drift before Daedalus sees it.
4. Daedalus: layered HTML parts only (body/wing/head/tail/beak/cheese), pose keyframes, interpolate wing/head/tail/cheese pivots.
5. Stills/pose check with Matthew before any Fox & Crow v3 animation or upload. Fox v3 still needs finished-cut approval; no Fox cut in tonight's 19:15 run.
