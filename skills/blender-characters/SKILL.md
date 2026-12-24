---
name: blender-characters
description: "Characters and creatures in Blender: blockout to base mesh, measured proportions, head, jaw, face and hand topology, deformation loops, clothing (modelled, solidify, cloth simulation), shoes, hair (clumps, cards, curves), eyes and mouths ready for animation, sculpt to retopology and bake, low-poly builds by hand, matching screenshots, fixing or re-dressing a supplied model, and the hand-off to rigging. Use for any character, creature, clothing or wearable request."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Characters and creatures

Target: render has no tri target (hair curves, SSS, a control rig are fine); game uses target ranges, hair cards or meshes and a deform rig.

How the character should look comes from the owner, their reference, or an art-style skill if one is loaded. As code: `blender-character-pipeline`.
Shading: `blender-npr` (cel, outlines, painted), `blender-lookdev` (skin, eyes, strands). Rigs: `blender-rigging`.

## Rules

Blender and engine facts are fixed. Counts, sizes and ranges are starting points: the owner's words, their reference and the engine decide.

1. Agree first: height `H`, heads tall, target ranges (tris, textures, platform).
2. Measure one main reference into ratios (`references/measure-reference.md`); a generic table makes stick figures.
3. Silhouette before detail. Rank differences: proportions, topology, joints, texture; fix the top three per round.
4. Loops where it bends and talks. Quads in bend zones, poles on flat areas, same loop count per finger, rings in multiples of 4.
5. Eyes, mouth and hands are rig parts: origin at the eyeball centre, a mouth bag, even finger loops, A-pose rest.
6. Hair is a separate object and material; measure skull and shoulders without it.
7. **The body is complete and plain** (owner's rule, render or game): one closed mesh with hands and feet, skin colour only, no explicit texture or
   bump. Clothes are separate layers on top, underwear included; nothing is cut out of the body or painted on it (`references/clothing.md`
   section 0). Weights are copied, then cleaned to 4 influences for games.
8. Never import a study model into the deliverable; it is for measuring only.
9. An open mouth keeps the closed width (owner's rule; another request wins): at most 1.15 times, 1.20 for a wild grin, stacked keys included. Run
   `scripts/mouth_width.py`.
10. Head first: outline, profile and 45 degree view on a bald grey head, measured (`scripts/head_compare.py`), shown alone. A rejected face is
    usually a proportion fault.
11. Shoes: length, width and toe height before any detail (`scripts/shoe_measure.py`).
12. Stop for the owner after the blockout and before rigging; print counts and Dimensions.

## Routing (files in `references/`)

| Task | Load |
|---|---|
| Proportions, landmark fractions; measure a reference | `proportions.md`, `measure-reference.md` |
| Rebuild from screenshots or concept art | `match-screenshots.md`, `anatomy-depth.md` |
| Blockout and base meshes | `blockout-base-mesh.md` |
| Body from the side: calves, arms, feet | `anatomy-depth.md` |
| Loops through bends, fitting clothes to sliders, contact and deformation cages | `references/moving-surface.md` |
| A ridge appears only with two sliders together | `blender-rigging/references/mixed-keys.md` |
| Head and face loops, mouth interior | `head-face.md` |
| Chin, jaw, neck | `face-and-jaw.md` |
| One measured anime head | `measured-anime-head.md` |
| Eyes, mouth, blink; designed expressions, layers, fangs, tongue | `eyes-mouth.md`; `expression-keys.md` |
| Hair: choose, clumps, cards | `hair.md` |
| Low-poly head, face texture, clumped hair | `lowpoly-head-hair.md` |
| Low-poly character by hand | `lowpoly-build.md` |
| Film-style: sculpt, rough retopo, subdivide | `cartoon-build.md` |
| Realistic sculpt; retopology, bake | `realistic-sculpt.md`, `retopo-bake.md` |
| Hands, bare feet; shoes | `hands-feet.md`, `shoes.md` |
| Clothing; swappable gear; modular parts | `clothing.md`, `gear-swap.md`, `modular-parts.md` |
| Creatures | `creatures.md` |
| Fix, split or re-dress a supplied character | `fix-and-redress.md` |
| Other joins | `blender-modeling/references/joins.md` |

## Learn more

- Stylized Character Workflow, Blender Studio, partly free, intermediate. https://studio.blender.org/training/stylized-character-workflow/
- Human Hand and Human Foot, Topology Guides, free. https://topologyguides.com/human-hand
- How to Sculpt In Blender, Kenny Praise, free, 4h25. https://www.youtube.com/watch?v=7-D0kPTkmpg
