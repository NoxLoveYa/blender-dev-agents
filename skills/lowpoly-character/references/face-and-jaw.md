# Face, chin, under-chin, jaw and neck: what to decide and check

For any head in any style. The shape comes from the owner's words, then the reference or approved model, then the style. This page helps you
decide it, build it cleanly and find mistakes. The numbers at the end are **one measured head, an example and not a target.**
All other joins: `blender-style-lexicon/references/joins.md`.

## 1. Write the shape down first

Answer from the request and the picture, in words, then measure the reference for the ones that matter:

| Decide | Range of right answers |
|---|---|
| Chin | pointed, round, square, flat, double, muzzle, none |
| Jaw from the front | V, oval, box, wide and heavy, no visible jaw |
| Jaw edge | hard line, soft bevel, melts into the neck |
| Under-chin | long and level, short, sloped, full, hidden |
| Neck | thin, thick, short, none, leaning or upright |
| Face front | flat and painted, big planes, full relief, separate eyes and mouth |
| Head and neck | one skin, separate pieces, socket or cut line (doll, robot) |

Left open: take what fits the style, say so in the report. If the owner's picture disagrees with a "usual" value, the picture is right.

## 2. What the style usually wants

General craft knowledge, not measurements.

| Style | Usual |
|---|---|
| psx, n64, lowpoly | few planes, hard jaw edge, under-chin of a few faces; a separate head piece is fine on a segmented model |
| voxel | box head on the body or on a small neck box, no slope |
| chibi, many toon designs | round underside, tiny or no neck: do not force a jaw line into it |
| anime | small chin, clean jaw line, simple under-chin; proportions first (`blender-style-toon/references/anime-head.md`), then the shadow shape |
| handpainted, cartoon | large clear planes or one exaggerated shape, softened edge |
| realistic | rounded jawbone, soft skin under the chin, neck muscles, loops for speech |
| creature, robot | follow its own anatomy or construction |

## 3. Look for these mistakes

Each one is a fault **only when it is not what was asked for.**

| Looks like | Usual cause | Try |
|---|---|---|
| egg with a painted face | no relief, jaw rounds into the neck | bigger planes or relief; give the jaw its own edge |
| mask in front of the neck | under-chin climbs straight from chin to ear | run it back toward the throat before it climbs |
| face fades into the neck | no plane change and the same tone | a jaw edge, or a slightly darker neck |
| wedge or "alien" from the side | nape far above a low chin | bring nape and chin closer, check the reference side view |
| fan of thin creases under the chin | jaw joined straight to the neck with very different outlines | a ring between them, or a better diagonal |
| dark folds along the jaw | long thin triangles, uneven heights along the jaw | even out the line, change the diagonal |
| head stuck on a pole | neck too thin or too upright, or no contact shape | compare neck width and lean with the reference |
| box-shaped shadow round the face | painted shadow ignores the jaw | let it follow the jaw line |
| lost likeness on a supplied model | face smoothed or redrawn | restore its measured depths (`fix-and-redress.md`) |

## 4. Tools

- **Jaw as its own ring of points** gives control over V, oval or box: move the points, keep the line even unless the design is jagged.
- **Ring between jaw and neck:** `blender-character-pipeline/scripts/chin_join.py`. `at=()` joins directly (hard, few faces), `at=(.5,)` adds one
  ring, `at=(.35, .7)` two; `even=0` keeps the heights exactly as you placed them. Compare the options in clay and keep the one that fits.
- **Face relief on a ring-built head:** replace the front with placed lines (brow, lids, bridge, mouth, midline), triangulate with those
  lines as fixed edges (`mathutils.geometry.delaunay_2d_cdt`), build one half and mirror it if the face is symmetric, reuse the border vertices.
- **Talking or realistic face:** edge loops instead, `blender-characters/references/head-face.md`.
- **Weights:** blend head to neck over the top of the neck; the jaw edge usually follows the head bone only.

## 5. Check before you show it

`blender-character-pipeline/scripts/clay_sheet.py <model> <out.png> chin=<height of the chin / total height> hide=hair,collar`

1. Beside the reference, same camera: does each row of the table in part 1 match? This comes before any clean-mesh check.
2. Front, 3/4, side, then **from below** (side and 3/4). Low views show under-chin faults the others hide.
3. With hair, collar and texture back on, from the usual game or shot camera.
4. Head turned, tilted up and down; jaw open if it opens.
5. One closed skin has no open edges; separate pieces overlap with no gap in any pose.

## Example: one measured head

Pointed V jaw, stylised adult, 20 columns, whole body about 3,500 triangles. Use it to see how the parts relate, or as a start when the owner asks
for that look. H = chin to skull top, W/2 = half the widest head width.

- Jaw line, out from the middle (W/2) / above the chin (H) / behind the chin (H): 0.16 / 0.03 / 0.02, 0.31 / 0.07 / 0.04, 0.42 / 0.10 / 0.08, 0.50 / 0.12 / 0.17.
- Throat 0.21 H behind the chin and 0.03 H higher; nape 0.11 H higher than the chin; neck half width 0.37 of W/2.
- Depth behind the nose tip (H): brow 0.05, bridge 0.07, under the nose 0.06, lips 0.07, under the lip 0.09, chin 0.12.
- Average crease between chin and throat: 23 deg joined directly, 12 deg with one ring, 10 deg with two. One ring cost 40 triangles.
