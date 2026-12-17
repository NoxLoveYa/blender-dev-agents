---
name: blender-style-retro
description: "Retro console looks in Blender 5.3: PS1 (PSX), N64, PS2, Dreamcast / GameCube and late-90s low-poly anime. Per-era triangle and texture ranges, texture resolution, nearest filtering and dithering, vertex-colour lighting, imitating affine warp and vertex snapping, low-resolution renders and nearest upscale, fog, and how characters, props and environments change per era. Use when the owner names one of these looks or a game from that era."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Retro styles (PS1, N64, PS2, Dreamcast / GameCube, low-poly anime)

Target: render fakes snap, affine warp and dither in Blender; game keeps clean assets and does them in an engine shader.

Lexicon ids: `psx`, `n64`, `ps2`, `dc-gc`, `lowpoly-anime`. Characters in these looks: `lowpoly-character` (art rules) and
`blender-character-pipeline` (build as code). Flat modern low-poly is `blender-style-lowpoly`.

## Rules

1. **Era first.** Ask which console or game. Usual ranges differ ten times between PS1 and PS2; a PS2 character built on
   PS1 rules, or the reverse, reads as wrong.
2. **Filter decides the era.** PS1 = nearest (Image Texture `interpolation = 'Closest'`). N64 = soft 3-point bilinear.
   PS2, DC, GC = bilinear plus mips: crisp, not blocky.
3. **Light is painted or in vertex colours.** No PBR, no normal maps, no real-time shadows. Build materials unlit
   (Emission), render in `Standard` view.
4. **Render small, upscale by whole numbers.** PS1 / N64 320x240, PS2 about 512x448 or 640x448. `filter_size = 0`,
   1 sample, then nearest-neighbour x2 to x4. A smooth upscale ruins the look.
5. **Only PS1 jitters and warps.** Vertex snap and affine texture warp come from the PS1's integer 2D rasteriser. The
   N64 and PS2 divide by depth per pixel (perspective-correct); adding jitter or warp to N64, PS2, DC, GC is wrong.
6. **Textures are tiny and paletted-looking.** PS1 usually 64-128 px (up to 256, the console's page size), N64 usually under 4 KB (32x32 RGBA16 up to 64x64
   4-bit), PS2 64-256 px per piece, 512-1,024 for a modern atlas (ranges). Paint at final size.
7. **Subdivide big faces near the camera** on PS1 only (the console clipped them).
8. **Count triangles per object and per frame** (Triangulate modifier, then Statistics overlay or
   `len(mesh.loop_triangles)`), against the table below.
9. **Check at 1:1 and at x4.** The look is judged at the output size, not in the viewport.

## Eras

| Era (id) | Hero tris | Textures | Filter | Look in one line |
|---|---|---|---|---|
| PS1 (`psx`) | 300-800 | 64-128, up to 256 | nearest | warp, jitter, dither, vertex-colour Gouraud |
| N64 (`n64`) | 500-1,500 | 32-64 | 3-point bilinear | soft, smeared textures, vertex colour, fog |
| PS2 (`ps2`) | 1,500-5,000 | 64-256 pieces; one atlas 512-1,024 | bilinear + mips | mid-poly, painted-in light, bloom |
| DC / GC (`dc-gc`) | 1,000-5,000 | 128-256 | bilinear / trilinear | sharp textures, cel and effects, outlines |
| Anime (`lowpoly-anime`) | 500-1,500 | 256-1024 | nearest or bilinear | Mega Man Legends: chunky, painted face |

## Routing

| Task | Load |
|---|---|
| PS1 hardware to Blender, ranges, UV and build steps | `references/psx.md` |
| N64: TMEM limits, blur, fog, vertex colour | `references/n64.md` |
| PS2: triangle spending, eyes, painted face UVs, KH / FFX unlit look, lighting | `references/ps2.md` |
| Dreamcast and GameCube: VQ and S3TC textures, cel, outlines | `references/dc-gc.md` |
| Late-90s low-poly anime, Crashsune course route | `references/lowpoly-anime.md` |
| Render preset script, unlit PSX material with fog, glTF-unlit material, nearest upscale, Pixelate | `references/render-presets.md` |
| Vertex snapping and affine warp as Geometry Nodes (script) | `references/psx-effects.md` |
| Painting at low resolution, palettes, PS1 dither script, vertex colours, atlases | `references/textures.md` |
| Filter and pixel-snapped UV mechanics (shared, not retro-only) | `blender-uv-texturing/references/pixel-textures.md` |

## Do

1. Name the era and game; pick target ranges from the table (recommendations); load that era's file.
2. Build with the scripting skill's rules (headless first, backup before edits).
3. Apply the preset from `render-presets.md`; add `psx-effects.md` only for PS1.
4. Render, upscale, then compare against a reference frame at the same size; fix the three biggest differences.

## Learn more

- *Create a 3D Low Poly Character (even if you've never opened Blender)*, Crashsune Academy,
  https://www.youtube.com/watch?v=EQHdi5rX5fs, beginner to intermediate, free (3.5 h; paid full course exists).
- *How I Make PS2 Style Characters in Blender*, phatboislumped, https://www.youtube.com/watch?v=t--Y6R2ba3E,
  intermediate, free (9 min).
- *How To Make PS2 Graphics*, WUSHIN, https://www.youtube.com/watch?v=L5K6BovdOsc, free; *How I Learned to Create
  Retro Game Characters*, KeyframeChef, https://www.youtube.com/watch?v=1FteWqBSg4c, free.
- *How PlayStation Graphics & Visual Artefacts Work*, Pikuma, https://pikuma.com/blog/how-to-make-ps1-graphics.
