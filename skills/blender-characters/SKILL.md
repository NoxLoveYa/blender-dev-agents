---
name: blender-characters
description: "Characters and creatures in any style: proportions and heads-tall per style, blockout to base mesh, head, face and hand topology, deformation loops, clothing (modelled, solidify, cloth simulation), hair approaches (cards, mesh clumps, curves), eyes and mouths ready for animation, usual triangle ranges per style, and the hand-off to rigging. Use for any character or creature request; style specifics come from the lexicon and the style skill, code-built low-poly characters from lowpoly-character and blender-character-pipeline."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Characters and creatures

Target: render has no tri target (hair curves, SSS, a control rig are fine); game uses target ranges, hair cards and a deform rig.

Style-neutral technique. Low-poly / PSX characters built as code: `lowpoly-character` (art rules, measuring, review
loop) and `blender-character-pipeline` (builder scripts, UVs, rig as code, export); engines: `character-to-godot`,
`character-to-roblox`. Realistic sculpt, skin, eyes and hair curves: `blender-style-realistic`. Anime face, outlines and
shading: `blender-style-toon`. Rigs and weights: `blender-rigging`.

## Rules

1. Ask style, target ranges (tris, textures, platform) and height first. Write them as a contract: `H`, heads tall, tri range (recommended, never a cap).
2. Measure one primary reference into landmark ratios (method in `lowpoly-character/references/proportions.md`);
   a generic spec table makes stick figures.
3. Silhouette before detail, front and 3/4 first. Rank differences: silhouette and proportions, then topology, then
   joints, then texture; fix the top three per round.
4. Loops where it bends and talks: eyes, mouth, shoulders, elbows, hips, knees, wrist. Quads in bend zones, poles on
   flat areas, same loop count per finger, rings in multiples of 4.
5. The tri range sets the method: low-poly is box-modelled and painted; stylised is sculpt then retopo; realistic is a base
   mesh, sculpt, retopo and bake.
6. Eyes, mouth and hands are rig parts: origin at the eyeball centre, mouth bag and jaw plan, even finger loops,
   A-pose rest (`references/eyes-mouth.md`).
7. Hair inflates widths: measure the skull and deltoids without it. Hair is a separate object and material slot.
8. Clothes sit on the body: clearance, shared skeleton, weights copied then cleaned to 4 influences for games.
9. Never import a study model into the deliverable; study refs are for measuring only.
10. Stop for owner review after blockout (body and head) and before rigging; print counts and Dimensions each round.

## Routing

| Task | Load |
|---|---|
| Heads tall per style, landmark fractions, measuring | `references/proportions.md` |
| Blockout to base mesh: box-model, Skin modifier, voxel, Blender Studio base mesh, MPFB | `references/blockout-base-mesh.md` |
| Head and face topology, loops, mouth interior, per-style face | `references/head-face.md` |
| Hands and feet | `references/hands-feet.md` |
| Clothing: modelled, Solidify, Cloth, weights, layering | `references/clothing.md` |
| Swappable gear: clothes cut from the body, armour, hide-body shape keys | `references/gear-swap.md` |
| Hair by style: shells, cards, curves, anime clumps | `references/hair.md` |
| Eyes and mouth: rig-ready eyes, blink, jaw, shape keys | `references/eyes-mouth.md` |
| Creatures and quadrupeds | `references/creatures.md` |
| Low-poly / PSX character art, builds as code | `lowpoly-character`, `blender-character-pipeline` |

## Teach

- Proportions come before detail: heads tall and landmark heights fix the silhouette.
- Topology serves deformation: loops follow the muscles and the joints that will bend.
- The target range decides the method: triangles and texture size choose between box-model, sculpt or bake.

## Do

1. Brief: style id, target ranges, height, engine, references (licensed, kept out of the file).
2. Blockout with Mirror and guide Empties; check Dimensions and silhouette; owner review.
3. Head and body topology (loops above); hands and feet; stop if the owner wants changes.
4. Hair, eyes, mouth; clothes; test poses with a temporary rig or shape keys.
5. UV, textures, rig, export in the style or engine skills. Re-measure and render compare sheets each round.

## Learn more

URLs are in `SOURCES.md`.

- Stylized Character Workflow, Blender Studio (Julien Kaspar). Sculpt, retopo, UV and rig a stylised character; paid
  membership with free parts, intermediate. https://studio.blender.org/training/stylized-character-workflow/
- Modeling a Human Hand and a Human Foot, Topology Guides (Johnson Martin). Free articles, intermediate.
  https://topologyguides.com/human-hand
- How to Sculpt In Blender, full course, Kenny Praise. Free, 4h25, beginner to intermediate; the sculpt chapters, not
  the stylised look. https://www.youtube.com/watch?v=7-D0kPTkmpg (chapter list only, no transcript read)
