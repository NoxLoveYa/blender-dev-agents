---
name: lowpoly-character
description: "Design and art-direct a stylised low-poly game character (PSX / Y2K anime look, hand-modelled feel, pixel textures) for any engine: style rules with numbers, how to measure reference models into proportion targets, head / face / hair / body / clothes / props rules, triangle ranges, the render-compare review loop, owner-feedback patterns, and reference sourcing with licences. Lessons from building a character end to end. Use for any character or wearable model brief, review or fix, in Godot or Roblox; pair with blender-character-pipeline for the build and character-to-godot / character-to-roblox for the engine side."
metadata:
  blender-dev-agents: true
---

# Low-poly character (engine-neutral)

The art side of a character: what to build and how to judge it. The build mechanics are in `blender-character-pipeline`; engine import and rig contracts are in `character-to-godot` and `character-to-roblox`.

## Rules that held up (each one cost a review round when broken)

1. **Measure, do not eyeball.** Turn every reference into numbers before building: landmark heights as fractions of total height H, widths as fractions of H or of the face width W, all measured from meshes or pixel grids. Keep the targets in a table (ref | ours now | target | why). See `references/proportions.md`.
2. **Proportions come from one primary reference model**, adapted to the game's height, not from a generic spec table. A spec like "6 heads, crotch 0.72 m" made a stick figure ("enderman"). Copying the primary ref's landmark ratios fixed it.
3. **Silhouette first, front and 3/4 first.** Every review ranks differences as: silhouette and proportions > polygon density and edge flow > joints and transitions > texture. Fix only the top three per round.
4. **Big flat facets, painted detail.** Limbs 5-6 sides, torso about 8 around, head about 10 around, edge loops only at bends and silhouette changes. Eyes, folds, seams, wear and shading are painted into small nearest-filtered textures. No subdivision, no normal maps, nearly unlit. See `references/style-psx-anime.md`.
5. **Hair is a full volume, never strand cards or a sheet.** Flat strand cards read as "weird strands"; a single shaped shell reads as a sheet or cape from the side. Build thick rounded clumps with depth, layered over an inner mass, full at the back and sides. See `references/head-face-hair.md`.
6. **Spend on charm points.** Give the head, the hair and the character's signature pieces (hat brim, boots, flares) the triangles and texels. Flatten what only shows from above or below.
7. **Target ranges (never caps; when you rebuild from pictures, count the facets in the picture instead):** body with clothes 500-1,000 tris, head 150-250, hair 200-600 (long hair at the top end), each prop 50-300; whole character up to about 3,000 (aim 1,500-2,000). Print counts per object and per material every round; state any gap in one line, not as a failure.
8. **Look at every step.** Render front / side / 3/4 / back (flat and shaded) plus wireframes after each step. Build a compare sheet against the refs at the same scale with guide lines, list the three biggest differences, fix, re-render. See `references/review-loop.md`.
9. **Study references are for measuring only.** Never import, trace or sample a reference mesh or texture into the deliverable, and keep downloads git-ignored. See `references/references-and-licences.md`.
10. **Depth is where rebuilds fail.** A front view that matches proves nothing about the side. Judge every shape in untextured clay from the side, 3/4 and top (`blender-character-pipeline/scripts/clay_sheet.py`) before you paint. See `references/anatomy-depth.md`.
11. **The owner's eye wins.** When the owner names a problem ("chin too wide", "no neck", "hair flat"), restate it as a measurable target, write it into the style spec as an owner decision, and check it with a number and a picture.

## Routing

| Task | Load |
|---|---|
| Style rules, target ranges, the PSX / leedoppo tips (UV strips, layered paint, joints) | `references/style-psx-anime.md` |
| Turning a reference model into landmark ratios; heads-tall; shoulder and arm measuring traps | `references/proportions.md` |
| **Rebuild a character from screenshots, "1:1"**: views, camera, masks, gates, colour | `references/match-screenshots.md` |
| Side view of legs, torso, arms, hands, heels, collar and hems | `references/anatomy-depth.md` |
| Head shape, face layout ratios, chin and neck, hair shell construction, hat and pack fits | `references/head-face-hair.md` |
| Body curves, shoulders, clothes as body surface, outfits, props and sockets | `references/body-clothes-props.md` |
| Review sheets, compare layouts, what to measure each round, feedback patterns | `references/review-loop.md` |
| Finding study models, licences, what may be downloaded and kept | `references/references-and-licences.md` |
| Making the character customisable: slots on one skeleton, body regions, garment layering, shade map + tint mask with headroom, face / scalp / prop masks, catalogue | `references/modular-parts.md` |

## Step order that worked (12 steps)

Setup with ref planes and locked blockout guides -> base body (box-modelled, limbs extruded, mirrored) -> head joined at the neck -> hair -> clothes as body surface -> props with origins at their sockets -> UVs and textures -> measured rework passes (face, body ratios, shoulders, hair) -> outfit -> rig and sockets with test poses -> export and engine check -> clean the scene for the owner to hand-edit. Stop for owner review after body + head, and before rig.
