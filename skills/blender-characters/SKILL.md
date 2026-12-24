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

Blender and engine facts below are fixed. Looks, shapes, counts and ranges are the usual choice for this look, used to check the work: the owner's
words, reference and approved model win (rule order in `blender-hub`).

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
8. **The body is complete and plain** (owner's rule, any style, render or game): one closed mesh with hands and feet, skin colour only, no
   explicit texture or bump. Clothes are separate layers on top, underwear included; nothing is cut out of the body or painted on it
   (`references/clothing.md` section 0). Clothes sit on the body: clearance, shared skeleton, weights copied then cleaned to 4 influences for games.
9. Never import a study model into the deliverable; study refs are for measuring only.
10. An open mouth keeps the closed mouth's width: at most 1.15 times, 1.20 for a wild grin, stacked keys included. Run
    `scripts/mouth_width.py` on every face with expressions, fix, then compare renders (`references/eyes-mouth.md` section 4).
11. Head before the rest: settle outline, profile and 45 degree view on a bald grey head, measured (`scripts/head_compare.py`), and show it alone.
    A face the owner rejects is usually a proportion fault, not a paint fault.
12. Shoes: length, width and toe height before any lace or panel, measured (`scripts/shoe_measure.py`). Short with a tall toe reads bulky however good
    the detail is (`references/shoes.md`).
13. Stop for owner review after blockout (body and head) and before rigging; print counts and Dimensions each round.

## Routing

| Task | Load |
|---|---|
| Heads tall per style, landmark fractions, measuring | `references/proportions.md` |
| Blockout to base mesh: box-model, Skin modifier, voxel, Blender Studio base mesh, MPFB | `references/blockout-base-mesh.md` |
| Head and face topology, loops, mouth interior, per-style face | `references/head-face.md` |
| Modern anime head: measured proportions, profile, order of work | `blender-style-toon/references/anime-head.md` |
| Chin, under-chin, jaw and neck: decide, build, check, any style | `lowpoly-character/references/face-and-jaw.md` |
| All other joins between parts, any style | `blender-style-lexicon/references/joins.md` |
| Hands and bare feet | `references/hands-feet.md` |
| Shoes, boots, sneakers, heels: proportions, build, weights, poses | `references/shoes.md` |
| Clothing: modelled, Solidify, Cloth, weights, layering | `references/clothing.md` |
| Swappable gear: clothes cut from the body, armour, hide-body shape keys | `references/gear-swap.md` |
| Hair by style: shells, cards, curves, anime clumps | `references/hair.md` |
| Eyes and mouth: rig-ready eyes, blink, jaw, shape keys, expressions, open mouth too wide | `references/eyes-mouth.md` |
| Creatures and quadrupeds | `references/creatures.md` |
| Fix, split or re-dress a supplied character | `lowpoly-character/references/fix-and-redress.md` |
| Low-poly / PSX character art, builds as code | `lowpoly-character`, `blender-character-pipeline` |

## Learn more

- Stylized Character Workflow, Blender Studio (Julien Kaspar). Sculpt, retopo, UV and rig a stylised character; paid
  membership with free parts, intermediate. https://studio.blender.org/training/stylized-character-workflow/
- Modeling a Human Hand and a Human Foot, Topology Guides (Johnson Martin). Free articles, intermediate.
  https://topologyguides.com/human-hand
- How to Sculpt In Blender, full course, Kenny Praise. Free, 4h25, beginner to intermediate; the sculpt chapters, not
  the stylised look. https://www.youtube.com/watch?v=7-D0kPTkmpg (chapter list only, no transcript read)
