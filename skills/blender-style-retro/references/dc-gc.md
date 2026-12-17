# Dreamcast and GameCube (id `dc-gc`)

Two consoles, one look: the first generation where textures are sharp and filtered, models are rounded, and artists
reach for cel shading and outlines because the hardware could do it cleanly. Cel and outline details live in
`blender-style-toon`; this file sets target ranges, textures and the render preset.

## Hardware facts that shape the art

| Fact | Consequence | Source kind |
|---|---|---|
| Dreamcast: bilinear, trilinear, mipmaps, environment and bump mapping, order-independent transparency | soft alpha works, reflective metal is cheap, sharp textures at distance | Copetti |
| Dreamcast texture formats RGB565, ARGB1555, ARGB4444, plus VQ compression (about 8:1) | textures 128-256 px with some colour banding; VQ adds blocky noise | Sega Retro hardware table, Dreamcastify |
| GameCube formats RGB5A3 and DXT1 (S3TC, about 6:1) | slight block artefacts, little alpha precision | same |
| GameCube TEV combiner | cel steps, water ripples and reflections done in hardware | Sonic Retro |
| Sonic Adventure (DC) Sonic 1,001 tris; Saturn's Sonic R about 286 | tenfold polygon jump over the generation before | Copetti |
| Sonic Adventure DX (GC) rebuilt characters with more polygons but rougher textures | resolution of the texture matters more than triangles for charm | Dreamcastify |

## Numbers

| Item | Value |
|---|---|
| Hero | 1,000-5,000 tris (Sonic 1,001 on DC; GC hero rebuilds higher; Metroid Prime Samus about 7,600-9,800, polycount thread) |
| Prop | 100-800 tris |
| Texture | 128-256 px; 512 rare |
| Output | 640x480 typical (not sourced in detail) |
| Colours | saturated, flat fields; painted highlights |

## Blender recipe

1. Preset: `psx_render_preset(sc, (640, 480))` from `render-presets.md`, `filter_size = 0.5-1.0`.
2. Textures: `Linear`; keep images 128-256 px. To fake VQ, quantise to 64-128 colours in an image editor.
3. Shading: either unlit with painted light (Dreamcast arcade look), or **two-step cel**: Principled -> Shader to
   RGB -> Color Ramp (constant, two stops) -> Base colour, and in 5.3 the new light nodes (see toon skill). Wind Waker and
   Jet Set Radio are the references (lexicon).
4. Outline: Solidify inverted hull (Thickness negative, `use_flip_normals = True`, `material_offset` to an outline slot,
   backface culling on that material; verified properties). One outline per object, not per piece.
5. Fog: soft depth fog (`render-presets.md` fog option).
6. Skip bloom unless the reference game used it.

## Characters

Rounded, chunky shapes; hands as mitts; big readable face painted on a 128-256 px texture; hair as a few solid clumps.
Use `lowpoly-character` for the build rules and relax its PSX range (1,000-3,000 tris body).

## Traps

- Gradient shading on a cel game reads as wrong era.
- Outlines on every piece, or on eyes and mouth, break the look (outline whole objects only).
- `Closest` filtering on Dreamcast textures reads as PS1.
- VQ and DXT artefacts are a texture-quality choice; do not add noise everywhere.
