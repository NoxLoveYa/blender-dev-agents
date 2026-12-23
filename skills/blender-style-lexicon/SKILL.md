---
name: blender-style-lexicon
description: "What each art style means in Blender, for every object type. One definition per style (PS1, N64, PS2, Dreamcast / GameCube, low-poly anime, flat low-poly, voxel, pixel-art 3D, anime cel, toon, Ghibli-like, Spider-Verse-like, hand-painted, cartoon, clay, realistic game, photoreal) with visual markers, reference games and films, usual triangle and texture ranges, shading, outlines and render preset, plus per-object matrices (character, prop, building, vegetation, rock, terrain, water, sky) saying how the style changes geometry, texture, shading and render. Load before building or judging anything whose look is named by a style."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Style lexicon

Target: ranges and looks here are for a game and are recommendations, never caps. A render target (film, still) has no tri target: keep the look, subdivide and use SSS or volumes freely.

A style id is a starting point. When the owner's words or picture differ from a row here, they win; mixing styles on request is fine.

Meaning of every style id the hub and the style skills use. The how-to is in the family skill (`blender-style-retro`,
`-lowpoly`, `-toon`, `-stylized`, `-realistic`) and the object skills. `?` = unverified estimate.

## Styles (hero character triangles | texture px)

| id | Family | Look markers | Tris | Tex |
|---|---|---|---|---|
| psx | retro | vertex jitter, affine warp, 320x240, dither, nearest | 300-800 | 64-128 |
| n64 | retro | soft bilinear mush, fog, Gouraud | 500-1,500 | 32-128 |
| ps2 | retro | alpha-card hair, env-map metal, baked light, bloom | 2-5k | 128-256 |
| dc-gc | retro | 480p; cel + thick line, or sharp bilinear | 2-5k | 128-256 |
| lowpoly-anime | retro | chunky, cel ramp, small painted tex | 500-1.5k | 128-1,024 |
| lowpoly | lowpoly | faceted, flat shade, shared palette | 1-10k | palette |
| voxel | lowpoly | cubes, 12 tris each, flat | 1-3k ? | 16 |
| pixel-3d | lowpoly | sprite billboards in 3D, tilt-shift | sprite | 16-64 |
| anime | toon | 1-2 tones, painted shadow, face map, outline | 20-60k | 1-2k |
| toon | toon | flat colour, 1-2 cel steps, bold line | 10-30k ? | 512-1k |
| ghibli | toon | hard characters, soft painted backgrounds | 5-15k ? | 1-2k bg |
| spiderverse | toon | line, halftone, motion on twos | 20-40k ? | 2k |
| handpainted | stylized | painted diffuse, baked light, no grunge | 10-30k ? | 512-2k |
| cartoon | stylized | Pixar-like sculpted shapes, soft PBR | 10-50k ? | 1-2k |
| clay | stylized | matte, fingerprints, seams (all ?) | 20-50k ? | 1k |
| realistic-game | realistic | PBR, normal maps, LODs | 20-100k | 2-4k |
| photoreal | realistic | path-traced, scanned, DOF | 100k+ ? | 4-8k |

Full definition per id (references, usual ranges, shading, outline, render preset): `references/styles-retro-flat.md`
(psx to pixel-3d), `references/styles-cel-painted-real.md` (anime to photoreal).

## Choosing a style

- Two ids fit: offer two or three, each with one game or film ("PS1 like Silent Hill, or PS2 like Shadow of the
  Colossus?"). "Retro" alone: psx, n64 or ps2. "Stylized" alone: handpainted, cartoon or toon. "Low poly" alone: lowpoly
  (flat, modern) or psx (textured, 90s).
- One scene usually keeps one style id; anime characters on PBR-lit environments is a common split. Another mix is the owner's choice:
  check that it looks planned (shared palette, light or outline).
- Judge by a render beside the reference, not by settings.

## Objects (matrix: 17 rows, one per style id)

| Object | Load |
|---|---|
| character, creature | `references/character.md` |
| prop, weapon, vehicle | `references/prop.md` |
| building, interior | `references/building.md` |
| tree, bush, grass | `references/vegetation.md` |
| rock, cliff | `references/rock.md` |
| terrain | `references/terrain.md` |
| water | `references/water.md` |
| sky, clouds, fog | `references/sky.md` |

Columns: geometry and usual range, texture, shading / edges / render, what breaks it.

## Cross-style

- `references/defaults.md`: units, view transform per style, texture filter, normals, low-res render, outlines.
- `references/joins.md`: where parts meet (jaw, limbs, hair, clothes, props, buildings), what to decide and check in any style.
- `references/mistakes.md`: what breaks each style, and what only looks like a style fault.

## Learn more

- "How to make PS1 graphics", Pikuma (article, free): https://pikuma.com/blog/how-to-make-ps1-graphics
- "GuiltyGearXrd's Art Style: The X Factor Between 2D and 3D", Junya Motomura, GDC (video, free):
  https://www.youtube.com/watch?v=yhGjCzxJV3E
- "Triangle counts for assets from various videogames", Polycount (forum, free):
  https://polycount.com/discussion/126662/triangle-counts-for-assets-from-various-videogames
