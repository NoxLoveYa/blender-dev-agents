# Dreamcast and GameCube (id `dc-gc`)

Two consoles, one look: the first generation where textures are sharp and filtered, models are rounded, and artists
reach for cel shading and outlines because the hardware could do it cleanly. Cel and outline details live in
`blender-style-toon`; this file sets target ranges, textures and the render preset.

## Hardware facts that shape the art

| Fact | Consequence | Source kind |
|---|---|---|
| Dreamcast: bilinear, trilinear, mipmaps, environment and bump mapping, order-independent transparency | soft alpha works, reflective metal is cheap, sharp textures at distance | Copetti |
| Dreamcast texture formats RGB565, ARGB1555 (on/off alpha), ARGB4444 (gradient alpha), 4- or 8-bit palettes, plus VQ compression (lossy, decoded by the chip; one example shrinks 1024x1024 RGB565 from 2 MB to 344 KB, about 6:1, and the ratio depends on the image) | textures 128-256 px with some colour banding; VQ adds blocky noise | dreamcast.wiki, KallistiOS, Sega Retro, Dreamcastify |
| GameCube formats RGB5A3 and DXT1 (S3TC, about 6:1) | slight block artefacts, little alpha precision | same |
| GameCube TEV combiner | cel steps, water ripples and reflections done in hardware | Sonic Retro |
| Sonic Adventure (DC) Sonic 1,001 tris; Saturn's Sonic R about 286 | tenfold polygon jump over the generation before | Copetti |
| Sonic Adventure DX (GC) rebuilt characters with more polygons but rougher textures | resolution of the texture matters more than triangles for charm | Dreamcastify |

More PVR texture facts (https://dreamcast.wiki/Texture_Formats , https://kos-docs.dreamcast.wiki/group__pvr__txr__fmts.html): textures are normally twiddled (stored in a Z pattern so neighbours sit close, which makes filtering cheaper) and twiddled sizes must be powers of two; palette textures are always twiddled; the 4-bit and 8-bit palettes (1024 bytes in total) are shared by the whole chip, not per texture; mip-maps add about one third to a texture's size; non-power-of-two sizes need "strided" textures. None of this restricts Blender; it explains why Dreamcast art uses power-of-two images and few palette colours.

## Numbers

| Item | Value |
|---|---|
| Hero | 1,000-5,000 tris (Sonic 1,001 on DC; GC hero rebuilds higher; Metroid Prime Samus about 7,600-9,800, polycount thread) |
| Prop | 100-800 tris |
| Texture | 128-256 px; 512 rare |
| Output | 640x480 typical (not sourced in detail) |
| Colours | saturated, flat fields; painted highlights |

## Wind Waker facts worth copying (each single source)

- Miyamoto said the toon look was less a goal than a result of liking Link's proportions, which also let the in-game art match the box art (https://www.gamecubicle.com/interview-legend_of_zelda_wind_waker_miyamoto.htm).
- A 2014 Japanese analysis of the textures reports that Link's shadow comes from one direction only (the nearest light when there are two), that ground shadows are decals independent of terrain bumps, and that the telescope's stars are polygons, not a texture (https://gigazine.net/news/20140617-legend-of-zelda-analysis-texture).
- Two-band cel lighting: the hard edge slides across the surface as the light moves (https://soyouwannagame.dev/watch/cel-lighting). Triangle and texture counts for the game were not found.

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
