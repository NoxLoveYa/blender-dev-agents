---
name: blender-style-realistic
description: "Realistic and photoreal work in Blender 5.3: realistic game assets (AAA-style PBR, high-to-low bake, texel density, scans), photoreal film and archviz scenes (Cycles, real-world scale and light), realistic characters (anatomy, sculpt, retopology, skin with subsurface scattering, eyes, hair with curves, clothing), and the look-dev loop against reference photos. Use when the owner asks for realistic, photoreal or AAA-quality results."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Realistic and photoreal

Target: render is Cycles lookdev with SSS and volumes; game is PBR maps baked from high poly to the target range.

Lexicon ids: `realistic-game`, `photoreal`. Neighbours: character topology, proportions, clothing and hair
approaches in `blender-characters`; bake, UV and PBR node detail in `blender-uv-texturing`; render engines in
`blender-render`; low-poly and toon looks in their own style skills.

## Rules

1. Real-world scale from the first step: metric, scale 1.0, adult 1.75 m, head about 0.23 m. SSS, hair width, bake
   distances and light falloff all depend on it.
2. Reference photos before modelling, one comparison render per round (`references/lookdev.md`). Fix the three
   biggest differences, not everything.
3. Start from an A-pose, even-quad base mesh. Get the design approved on the sculpt; retopology locks after that.
4. Three levels of detail: shapes at subdivision 0, displacement at 3, bump at 5 or 6. Bake source to target at the
   same level; native multires baking was improved in 5.0, try it first (`references/retopo-bake.md`).
5. Skin: Principled BSDF, Subsurface method Random Walk (Skin), Weight 1, Scale 0.005 m (default in 5.3), judged in
   Cycles. Varied roughness, never uniform (`references/skin-shading.md`).
6. Hair curves in 5.x: a Curves object without a `resolution` attribute evaluates 12 points per segment; set Spline
   Resolution 1 to 3 or hair costs about 15x more than in 4.5 (`references/hair-curves.md`). Default hair radius
   0.01 m is 2 cm thick: set the profile.
7. Cornea: separate surface, Transmission 1, Roughness 0, IOR 1.376, shadow off (`references/eyes.md`).
8. Colour: Cycles final, AgX view (default), data maps Non-Color. Compare in the view transform the reference uses.
9. Ranges are recommendations, not caps: hero game character 20k to 100k tris, textures 2K to 4K; film has no triangle
   target, 4K to 8K UDIM (`references/budgets.md`). Ask for the platform first.
10. Stop for owner review after the design sculpt, after retopology, and before hair and final shading.

## Routing

| Task | Load |
|---|---|
| Realistic game assets: PBR maps, bake, texel density, scans | `references/pbr-game-assets.md` |
| Photoreal scenes: scale, light, camera, archviz | `references/photoreal-scenes.md` |
| Character design sculpt: base mesh, A-pose, Multires, sculpt layers | `references/character-sculpt.md` |
| Retopology loops, reprojection, three-level baking, Cycles normal bake | `references/retopo-bake.md` |
| Skin shading: Random Walk (Skin), maps, pores, freckles | `references/skin-shading.md` |
| Hair curves: grooming nodes, 5.0 resolution trap, Principled Hair | `references/hair-curves.md` |
| Eyes: sizes, cornea, ray visibility | `references/eyes.md` |
| Look-dev loop and lighting ladder against reference photos | `references/lookdev.md` |
| Cycles and EEVEE realistic settings, colour management | `references/render-presets.md` |
| Game versus film triangle, texture and texel-density ranges | `references/budgets.md` |
| Clothing: sculpt versus simulate, cloth, solidify | `blender-characters/references/clothing.md` |
| Base meshes, MPFB, proportions, hands, face loops | `blender-characters` references |

Clothing was merged into `blender-characters` (one file for every style).

## Render presets

`references/render-presets.md`: a verified Cycles final script, defaults for samples, denoiser, bounces, curve shapes,
AgX looks, EEVEE (`BLENDER_EEVEE`) properties.

## Do

1. Confirm target (game, film, still), platform, and target ranges. Collect references.
2. Base mesh and sculpt, approval stop, retopology, shapes and bakes, textures, shading, hair, eyes, light, render.
3. Run the checks per file; print triangle counts and the Dimensions each round.

## Learn more

URLs are in `SOURCES.md`.

- Realistic Character Workflow, Blender Studio (Julien Kaspar). Production method from the film Heist; text pages,
  free to read, advanced. https://studio.blender.org/training/realistic-human-research
- Master Sculpting Heads, YanSculpts. Paid ($39 basic, $59 ultimate), skull to realistic head in Blender, beginner to
  intermediate. https://yansculpts.gumroad.com/l/mastersculptingheads
- Realistic Skin in Blender 5, Ghost Studios. Free, about 15 minutes, multires skin, colour and SSS, beginner.
  https://www.youtube.com/watch?v=bKJ3h4B5oFY (chapter list only, no transcript read)
