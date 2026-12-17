---
name: blender-style-lowpoly
description: "Modern flat low-poly, voxel and pixel-art 3D looks: faceted flat shading, palette-texture or vertex-colour materials, gradient atlases, voxel modelling and MagicaVoxel import, blocky characters, pixel-art 3D and HD-2D dioramas (pixelated renders, tilt-shift depth of field), usual ranges and lighting per look. Use when the owner asks for low-poly (Kenney or Synty-like), voxel or blocky, or pixel-art 3D."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Flat low-poly, voxel and pixel-art 3D

Target: pixel-3d and HD-2D are rendered in Blender (render); flat low-poly and voxel are usually game assets.

Lexicon ids: `lowpoly`, `voxel`, `pixel-3d`. Retro console looks (PS1, N64, PS2) are `blender-style-retro`; PSX-anime
characters are `lowpoly-character`.

## Rules

1. **Flat normals, no gradients.** Faceted look = `mesh.shade_flat()` on every mesh (verified in 5.3; Auto Smooth no
   longer exists). One normal per face, colour per face.
2. **One material, one palette.** All assets of a scene share one palette image or one vertex-colour setup; variants =
   swap the palette, not new textures. Image Texture `interpolation = 'Closest'`.
3. **Palette 8-32 colours**, a ramp of 3-5 values per hue; keep hue shifts in shadows.
4. **Chunky shapes, even density.** Decimate every part to similar face size; props 100-1,500 tris, characters
   500-3,000 (Kenney's mini characters 72-1,100 tris, trees 150-300).
5. **Voxel = one unit.** One cube = 6 faces; build only exposed faces; no bevels, no smooth shading, `Closest` textures.
6. **Pixel-art 3D = low-res render.** Orthographic camera, `filter_size = 0`, 1 sample, render at the final size
   (never shrink a big render), upscale by whole numbers, 3-4 flat tones per material, 1 px outline.
7. **Light simply.** One sun with shadows plus a flat sky ambient, `Standard` view. AgX washes flat colours.
8. **Pixel step.** Pan an orthographic camera in whole-pixel steps or the pixels crawl.
9. **Count tris** on the evaluated mesh (`len(mesh.polygons)` after Triangulate) and report per asset.

## Looks

| Look | Load |
|---|---|
| Flat low-poly (Kenney, Synty-like): modelling, ranges, rocks and trees | `references/lowpoly-flat.md` |
| Palette textures, UV-to-cell assignment, gradient atlas, vertex colours (script) | `references/palette-texturing.md` |
| Voxel and blocky: voxel mesh from code, MagicaVoxel import, Remesh Blocks, merging faces | `references/voxel.md` |
| Pixel-art 3D: ortho camera, preset, toon tones, outline, palette snap, direction sheets (script) | `references/pixel-3d.md` |
| HD-2D: sprite billboards, depth of field, tilt-shift and bloom compositor (script) | `references/hd-2d.md` |
| Engine and lighting presets per look (EEVEE, Workbench) | `references/render-presets.md` |

## Do

1. Name the look and the reference (Kenney, Minecraft, Octopath, Crossy Road). Pick target ranges from the rules.
2. Make the palette first (`palette-texturing.md`), then model with it; keep a flat-shaded view on.
3. Build through the scripting skill's rules (headless first); count triangles; render with the preset.
4. For pixel looks render at the final size, upscale, compare with the reference at 1:1.

## Learn more

- *Exploring 3D Pixel Art in Blender 4.2*, Blender Studio blog, https://studio.blender.org/blog/3d-pixel-art-in-blender,
  article, free (intermediate).
- *Blender to sprites: render a 3D model as an 8-direction sprite sheet*, MEKAI Games,
  https://mekaigames.com/devlog/blender-render-3d-to-sprites, guide for Blender 5.2, free.
- Kenney asset kits (CC0), https://kenney.nl/assets, study material for flat low-poly with a shared palette.
