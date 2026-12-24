---
name: blender-lookdev
description: "Physically based look development in Blender 5.3: skin with subsurface scattering, eyes and cornea, hair curves (grooming nodes, the 5.0 resolution trap, Principled Hair), PBR maps and game-ready PBR assets, photoreal and archviz scenes with real-world scale and light, AgX and Khronos PBR Neutral, EEVEE previews, and the loop that compares a render with reference photos. Use when a material, character or scene must match how a real thing looks, or when PBR maps for a game are made or judged."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Physically based look development

Materials, light and camera that behave like the real thing, and how to check them against photos. Which kind of realism to aim for
comes from the user, their reference, or an art-style skill if one is loaded.

Target: a render uses Cycles, subsurface, curves and volumes as they are; a game gets PBR maps baked from a high poly.

## Facts that decide the result

1. **Scale first.** Metric, scale 1.0, adult about 1.75 m, head about 0.23 m. Subsurface, hair width, bake distance and light falloff are all in scene units.
2. **Skin:** Principled, method Random Walk (Skin), Weight 1, Scale 0.005 m (5.3 default). Cycles only: EEVEE uses another approximation, so judge skin in Cycles.
3. **Hair curves in 5.x** without a `resolution` attribute evaluate 12 points per segment, about 15x the geometry of 4.5. Set Spline Resolution 1 to 3. The default profile radius 0.01 m is a 2 cm thick hair.
4. **Cornea:** its own surface, Transmission 1, Roughness 0, IOR 1.376, object shadow off.
5. **Colour spaces:** colour maps sRGB, every data map Non-Color.
6. **Compare in one view transform**, the one the reference or the engine uses. Change exposure, not lamp power, to re-expose.
7. **Detail levels:** shapes on the base mesh, displacement at subdivision 3, bump at 5 or 6; bake source and target at the same level.
8. **Uniform roughness** is the quickest way to a plastic look; drive it from a map or noise.
9. Cycles samples and denoising: ask first (`blender-render/references/cycles.md`).

## Routing

| Task | Load |
|---|---|
| Compare loop with photos, lighting ladder, light and camera defaults | `references/lookdev.md` |
| Skin: subsurface methods, maps, layers, wrinkle masks | `references/skin-shading.md` |
| Eyes: sizes, cornea, ray visibility | `references/eyes.md` |
| Hair curves: resolution trap, grooming nodes, Principled Hair | `references/hair-curves.md` |
| PBR maps and game assets: workflow, colour spaces, counts, density, checks | `references/pbr-game-assets.md` |
| Photoreal and archviz scenes: order, daylight, interiors, camera | `references/photoreal-scenes.md` |
| Cycles and EEVEE settings, colour management | `references/render-presets.md` |
| Sculpt of a realistic character | `blender-characters/references/realistic-sculpt.md` |
| Retopology, reprojection, three-level bake | `blender-characters/references/retopo-bake.md` |
| Clothing: sculpt or simulate | `blender-characters/references/clothing.md` |

Bake and UV depth: `blender-uv-texturing`. Render engines, camera and compositor: `blender-render`.

## Learn more

- Realistic Character Workflow, Blender Studio (Julien Kaspar), text pages, free to read, advanced. https://studio.blender.org/training/realistic-human-research
- Master Sculpting Heads, YanSculpts, paid ($39 basic, $59 ultimate), beginner to intermediate. https://yansculpts.gumroad.com/l/mastersculptingheads
- Realistic Skin in Blender 5, Ghost Studios, free, about 15 minutes, beginner. https://www.youtube.com/watch?v=bKJ3h4B5oFY (chapter list only, no transcript read)
