---
name: blender-retro-render
description: "Reproduce old hardware and low-resolution rendering in Blender 5.3: PS1 vertex snapping, affine texture warp and ordered dither, nearest or soft texture filtering, vertex-colour lighting, depth fog, console texture formats and limits (PS1, N64, PS2, Dreamcast, GameCube), unlit materials that export as glTF unlit, low-resolution renders with nearest upscale, pixel-art 3D (orthographic camera, palette snap, pixel-step camera, 8-direction sprite sheets) and HD-2D scenes (sprite billboards, tilt-shift, bloom). Use when a render must behave like an old console or like pixel art."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Console-era and pixel rendering

What the old hardware did, and how to get the same artefact out of Blender 5.3. How a period piece should be designed comes from
the user, their reference, or an art-style skill if one is loaded; this skill holds the hardware facts and the setups.

Target: a render fakes snap, warp and dither in Blender. A game keeps clean assets and does them in an engine shader: none of these modifiers or materials exports, except the glTF-unlit material.

## Facts that decide the setup

1. **Snap and warp come from one machine.** The PS1 drew flat 2D triangles with whole-number coordinates and no depth. The N64 (per-draw flag) and the PS2 (with ST/Q coordinates) divide by depth, so textures stay put there.
2. **Filtering differs:** PS1 nearest (`interpolation = 'Closest'`), N64 3-point bilinear (closest in Blender: `'Linear'` on a tiny texture), PS2 / Dreamcast / GameCube bilinear with mipmaps (`'Linear'`).
3. **Lighting** was vertex colour times texture. In Blender: Image Texture x Color Attribute -> Emission, `Standard` view transform.
4. **Anti-aliasing hides in two places:** `render.filter_size` and EEVEE samples. Set 0 and 1 for hard pixels.
5. **Enlarge by whole numbers, nearest.** A smooth resize blurs the result. Dither before the enlargement, not after.
6. **Order of modifiers:** armature and Subdivision first, vertex snap pinned last.
7. **Moving orthographic cameras** need whole-pixel steps, or the pixels crawl.
8. **Colours:** set `Standard` before you judge a palette; AgX changes every palette colour.

## Routing

| Task | Load |
|---|---|
| Presets per console, unlit material with fog, glTF-unlit, nearest upscale, Pixelate (scripts) | `references/render-presets.md` |
| Vertex snapping and affine warp as Geometry Nodes (script) | `references/psx-effects.md` |
| Low-resolution painting, palettes, PS1 dither (script), vertex-colour light, atlases | `references/textures.md` |
| PS1: what caused each artefact, dither, modulation and fog maths, cut-out alpha | `references/psx.md` |
| N64: texture memory limits, filters, dither matrices, fog | `references/n64.md` |
| PS2: measured models, face UVs, lit or unlit recipe, shadows, post | `references/ps2.md` |
| PS2 texture formats, filter modes, blend functions | `references/ps2-gs-textures.md` |
| Dreamcast and GameCube: texture formats, compression, recipe | `references/dc-gc.md` |
| Pixel-art 3D: ortho preset, tone steps, outline, palette snap, direction sheets (scripts) | `references/pixel-3d.md` |
| Sprites in a 3D scene: billboards, depth of field, tilt-shift, bloom (scripts) | `references/hd-2d.md` |
| Pixel-snapped UVs and filter mechanics | `blender-uv-texturing/references/pixel-textures.md` |

Low-poly characters: `blender-characters` (by hand) or `blender-character-pipeline` (as code). Cel shading and outlines: `blender-npr`.

## Learn more

- *How PlayStation Graphics & Visual Artefacts Work*, Pikuma, https://pikuma.com/blog/how-to-make-ps1-graphics.
- *How I Make PS2 Style Characters in Blender*, phatboislumped, https://www.youtube.com/watch?v=t--Y6R2ba3E, intermediate, free.
- *How To Make PS2 Graphics*, WUSHIN, https://www.youtube.com/watch?v=L5K6BovdOsc, free; *How I Learned to Create Retro Game Characters*, KeyframeChef, https://www.youtube.com/watch?v=1FteWqBSg4c, free.
- *Exploring 3D Pixel Art in Blender 4.2*, Blender Studio, https://studio.blender.org/blog/3d-pixel-art-in-blender, free; *Blender to sprites*, MEKAI Games, https://mekaigames.com/devlog/blender-render-3d-to-sprites, free.
