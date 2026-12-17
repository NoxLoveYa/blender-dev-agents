---
name: blender-uv-texturing
description: "UVs, materials and textures in Blender 5.3: seams and unwrap methods, packing and texel density, UDIMs, shader nodes and the Principled BSDF for PBR, procedural materials and baking them to images, texture painting, baking (normal, AO, colour; high to low, cage), trim sheets and atlases, vertex colours, pixel-art textures with Closest filtering, and round trips with Substance Painter, ArmorPaint or Krita. Use for any UV, material, texture or bake question or step."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# UVs, materials and texturing

Target: render may keep procedural node materials; game bakes every procedural shader to images first (`references/baking.md`).

Verified in Blender 5.3.1 headless. Modelling: `blender-modeling`; engine hand-off: `blender-export`; code-built character UVs: `blender-character-pipeline/references/uv-and-paint.md`.

## Rules

1. Apply scale (`Ctrl+A` > Scale) before unwrapping, texel checks and baking.
2. Seams where they hide (underside, back, hard edges). In scripts always pass `method=` to `uv.unwrap`: the operator's RNA default reads `CONFORMAL`, the UI shows Angle Based.
3. Texel density: props about 512 px/m, hero 1,024 px/m. Equalise with Average Islands Scale, then Pack Islands; check numbers with the function in `packing-texel-density.md`.
4. Padding: 4 to 8 px at 1,024 with mipmaps and Linear; 1 to 2 px with Closest and no mipmaps. Bake margin (default 16 px) must not exceed the padding.
5. Colour spaces: Base Color and Emission sRGB; Roughness, Metallic, Normal, AO, Height, masks **Non-Color**.
6. Normal maps: tangent space, OpenGL (green up). Triangulate the low mesh before baking.
7. Bake only in Cycles: select high, then low (active), `use_selected_to_active`, `cage_extrusion` 0.01 to 0.1 (cage rules: `baking-cage-multires.md`), an unconnected Image Texture node set **active** in the low material, `margin_type` EXTEND for normals.
8. Pixel looks: interpolation Closest in the node and in Texture Paint, 64 to 256 px, Viewport texture limit off, Nearest in the engine.
9. Procedural materials do not export: bake Diffuse (`pass_filter={'COLOR'}`), Roughness, Normal, AO to images.
10. Painted or generated images are lost unless saved or packed: save them next to the project.

## Routing

| Task | Load |
|---|---|
| Seams, unwrap methods, Smart UV, straighten, checks | `references/uv-unwrap.md` |
| Minimum Stretch flip flag, Follow Active Quads, stretch checks | `references/uv-stretch-and-quads.md` |
| Pack Islands, margins, texel density and add-ons, UDIM | `references/packing-texel-density.md` |
| Materials, Principled sockets, PBR map table, colour spaces, node lookup | `references/shader-nodes-pbr.md` |
| Procedural nodes, mask recipes, bake-before-export | `references/procedural-materials.md` |
| Painting in Blender: slots, brushes, options, saving, Quick Edit | `references/texture-painting.md` |
| Paint masks, Pixel Art brush limit, 5.x brush facts | `references/texture-paint-masks-and-limits.md` |
| Baking: settings, high to low, script, troubleshooting | `references/baking.md` |
| Cage rules, Multires bake test, Pointiness | `references/baking-cage-multires.md` |
| Palette textures, trim sheets, atlases, vertex colours (palette UV script: `blender-style-lowpoly/references/palette-texturing.md`; AO to vertex colour: `blender-style-retro/references/textures.md`) | `references/trims-atlases-vertex-colour.md` |
| Pixel art: Closest, pixel-snapped UVs, PS1 / PS2 textures | `references/pixel-textures.md` |
| ArmorPaint, Substance, Krita, Aseprite round trips | `references/external-painters.md` |

## Teach

- UVs unfold the 3D surface onto a 2D image: seams are the cuts, islands are the pieces.
- Texel density = pixels per metre of surface. Even density keeps detail one size; measure it.

## Do

1. Apply scale, clean the mesh (`blender-modeling/references/mesh-checks.md`).
2. Seams, unwrap with an explicit method, Average Islands Scale, Pack Islands, UV grid test image, Stretch overlay.
3. Measure texel density per object; keep min and max within 20 percent.
4. Material: Principled BSDF, image nodes by type with the right colour space.
5. Texture: paint (`texture-painting.md`), bake from a high mesh (`baking.md`), or assign palette UVs (`trims-atlases-vertex-colour.md`).
6. Check in Material Preview with a UV grid: seams, flipped islands, normal direction.
7. Save images to files with relative paths, then `blender-export`.

## Learn more

- Blender Donut Tutorial (2025) parts 4, 5 and 6 (materials, texturing, UV unwrapping with texel density), Blender Guru, free, beginner: `https://www.youtube.com/playlist?list=PLjEaoINr3zgGUwGwXlj9kBe7TrVWNjkyv`
- Blender Fundamentals 4.5 LTS, UV Unwrapping chapter ("UV Unwrapping", "Unwrapping Watering Can" free) and shading and texturing chapters, Blender Studio, beginner: `https://studio.blender.org/training/blender-fundamentals-45-lts/`
- How I Texture Paint PS2 Style Characters in Blender, phatboislumped, free, intermediate: `https://www.youtube.com/watch?v=_GOYpJza2Nw`
