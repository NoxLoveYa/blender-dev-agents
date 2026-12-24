---
name: blender-npr
description: "Non-photorealistic rendering and shading technique in Blender 5.3: cel shading (Shader to RGB, colour ramps, the 5.3 Light Evaluation / Light Accumulation nodes), outlines (inverted hull, Line Art, Freestyle, compositor), custom face normals and SDF face shadow maps, layered eyes, painted and emissive textures, hatching and paint shaders, Kuwahara, halftone, stepped animation, NPR foliage and sky, clay material with boiling noise, flat unlit renders, and view transform and light settings for all of them. Use when a render or preview must look drawn, painted, cel-shaded, flat, printed or like clay."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# NPR: drawn, painted, flat and clay rendering

How to get a non-photoreal result out of Blender 5.3. What the picture should look like comes from the user, their reference, or an
art-style skill if one is loaded; this skill only says which tool produces it and where that tool fails.

Target: a render uses these setups as they are. For a game, **node shaders, Line Art and Freestyle do not export**: bake the look to a texture or rebuild it in the engine. An inverted hull does export once
Solidify is applied: it is geometry, about doubles the triangles, and needs its own material with backface culling in the engine.

## Facts that decide the setup

1. **EEVEE only** for Shader to RGB and the 5.3 light nodes. In Cycles they render flat colour or black (measured); Cycles has only the Toon BSDF.
2. **View transform.** A new scene uses AgX, which shifts and greys authored colours. `Standard` shows the colour you typed (numbers in `references/render-presets.md`).
3. **Tone steps** come from a Color Ramp set to Constant; Linear gives a soft gradient. One stop per tone.
4. **Two shading routes.** Shader to RGB: every version, sees world light, sums all lights before the step. The 5.3 Light Evaluation chain: per light, shadows on demand, no world light. Use one per material.
5. **A blotchy shadow edge** is usually normals, but cast shadows, a second light or the texture can do it too. Look at one light, shadows off, plain material: what stays is normals or topology. Then transfer clean normals.
6. **Inverted hull:** Solidify with Flip Normals and a material offset, outline material with Backface Culling on. EEVEE only; in Cycles it covers the model in black.
7. **Stepped motion:** the Stepped F-curve modifier, on the character. Keep the camera smooth unless the shot wants it stepped as well.
8. Test on a flat grey or single-colour material with one light before you add rim, shine or texture. Faults are visible there.

## Routing

| Task | Load |
|---|---|
| Tone steps, rim, shine, tint maps; Shader to RGB or the 5.3 light nodes | `references/cel-shading.md` |
| Outlines: hull, Line Art, Freestyle, compositor edge | `references/outlines.md` |
| Clean light on a face or body: proxy normals, Normal Edit, SDF shadow map | `references/face-normals.md` |
| Bands split during a morph, blurred normals, GLB shading differs | `blender-export/references/morph-shading.md` |
| Hair clumps and shine, layered eyes and lashes | `references/hair-eyes.md` |
| Painted backgrounds, paint strokes, hatching, Kuwahara | `references/paint-and-hatching.md` |
| Halftone, animation on twos, colour offset, comic lines | `references/halftone-and-stepped.md` |
| Grass, trees, sky and painted shadows for NPR scenes | `references/foliage-and-sky.md` |
| Hand-painted textures: bake helpers, paint slots, unlit and lit setups | `references/painted-textures.md` |
| Clay material, fingerprints, boiling noise, stop-motion timing | `references/clay.md` |
| Colour management, lights and samples for cel and line renders | `references/render-presets.md` |
| The same for painted, cartoon and clay renders | `references/painted-clay-presets.md` |
| Flat unlit or one-sun renders (scripts for EEVEE and Workbench) | `references/flat-render.md` |

Head and face shape: `blender-characters`. Console-era effects, pixel-art 3D and HD-2D: `blender-retro-render`. Ink and fluid motion on water: `blender-environment/references/toon-water-motion.md`.

## Learn more

- GDC 2015, "GuiltyGearXrd's Art Style: The X Factor Between 2D and 3D", Junya C. Motomura, https://www.youtube.com/watch?v=yhGjCzxJV3E. Advanced, free: edited normals, vertex-colour shadow threshold, hull width per vertex, keyed limited animation.
- "Smooth 3D Anime Shading For Impatient People", Noggi, https://www.youtube.com/watch?v=kU9paK3H374. Beginner to intermediate, free.
- "How Blender 5.3's New EEVEE Material Lighting Nodes Actually Work", PIX Cores, https://www.youtube.com/watch?v=HPXNHdvTWqs. Intermediate, free.
