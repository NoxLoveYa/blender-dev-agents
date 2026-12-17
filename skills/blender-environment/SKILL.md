---
name: blender-environment
description: "Rocks, cliffs, water and sky, and dressing a scene: rock and cliff modelling (sculpt, displace, remesh, decimate), rivers, lakes and ocean (Ocean modifier, stylized water), sky (Sky Texture, HDRI world, volumetric clouds), fog and atmosphere, scatter and set dressing, and composing an environment shot. Use for natural environment pieces other than terrain and plants, and for assembling a whole scene."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Environment: rocks, water, sky, set dressing

Target: render keeps ocean, volumes and sky nodes live; game bakes them or rebuilds water and sky in the engine.

Terrain is `blender-terrain` (rock and scatter texturing: `blender-terrain/references/texturing.md`); plants are `blender-vegetation`; HDRI recipes per style are in `blender-asset-libraries`; render presets in `blender-render`; per-style looks in `blender-style-lexicon`. Verified in Blender 5.3.1 unless marked `(unverified)`.

## Rules

1. Rock families from one base: 3 to 5 variants from a seed or a few meshes, then random scale (0.6 to 1.4), rotation and 10 to 30% sink into the ground. One rock copied ten times reads as a stamp.
2. Scale cues in every shot: a 1.8 m human blockout, a door, a tree. Rocks 0.3 to 3 m, boulders larger; no scale cue means no sense of size.
3. Usual ranges by style (lexicon; recommendations, never caps): PS1 rocks 10 to 30 tris, PS2 100 to 300, flat low-poly 100 to 500, realistic 5 to 20k with normal map and AO.
4. Water = a surface plus shading. Geometry is a plane (or the Ocean modifier); the look is colour, roughness, foam and depth. Do not simulate what a shader fakes.
5. One sky, one sun per scene. The Sun lamp's direction matches the Sky Texture's sun by eye; a second light source needs a reason.
6. Scatter by rule (slope, height, minimum distance, seed), as geometry-nodes instances, not by hand. Measured: a slope mask cut 302 instances to 179 on a test hill.
7. Cheapest sky that fits the style: flat gradient or painted dome for retro and toon, Sky Texture for stylised and realistic, volumes only where the camera looks at them.
8. EEVEE volumetrics need a bounded range and tile size; keep fog density low and set `volumetric_end` to the scene's depth, not the default 100 m.
9. Compose in depth: foreground frame, mid-ground subject, background haze; check at the final aspect ratio.

## Routing

| Task | Load |
|---|---|
| Rocks and cliffs: low-poly, sculpt, displace, GN rock, variants | `references/rocks-cliffs.md` |
| Water: Ocean modifier, foam, stylised shader, shore, rivers, lakes | `references/water.md` |
| Sky, Sun, clouds, fog, volumes | `references/sky-atmosphere.md` |
| Node-only world sky: horizon mask, clouds, stars, glow | `references/procedural-sky-world.md` |
| Moving toon water: drivers, loop length, held frames | `references/toon-water-motion.md` |
| Scatter and dressing: rules, density, collections, composition | `references/set-dressing.md` |
| Camera, depth, light and grade for an environment shot | `references/environment-shots.md` |

## Teach

- Scale cues make a scene read; rocks and sets need a known size beside them.
- Light and sky set the mood: choose time of day first, then colour everything under it.
- Scatter by rule: describe where things grow or fall, not where each one sits.

## Do

1. Read style, time of day, camera, engine. Write one line each.
2. Build the ground first (`blender-terrain`), then big rocks and cliffs, water, then sky and light, then scatter, then clutter.
3. Print counts: instances, tris, materials. Render the shot at low resolution every step.
4. Compare against references: silhouette against the sky, value structure (three or four tones), colour temperature.
5. Fix the three biggest differences; re-render.
6. Game target: instance collections, LODs, collision, baked light; hand over to `blender-export`.

## Learn more

- Low Poly Rocks - Quick and Easy, Grant Abbitt, https://www.youtube.com/watch?v=1H2YaRPfpdM (beginner, free).
- Toon Water Shader Tutorial, SouthernShotty, https://www.blendernation.com/2020/08/19/toon-water-shader-tutorial (beginner, free, old UI).
- Geometry Nodes from Scratch (rock generator and scattering examples), Simon Thommes, https://studio.blender.org/training/geometry-nodes-from-scratch (membership beyond the basics).
