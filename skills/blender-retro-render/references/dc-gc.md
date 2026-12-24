# Dreamcast and GameCube hardware and render recipe

Textures are filtered and mipmapped, soft alpha works, and cel steps or fake reflections were cheap. Cel and outline setups: `blender-npr`.

## Hardware facts

| Fact | Consequence | Source kind |
|---|---|---|
| Dreamcast: bilinear, trilinear, mipmaps, environment and bump mapping, order-independent transparency | soft alpha works, reflective metal is cheap, sharp textures at distance | Copetti |
| Dreamcast texture formats RGB565, ARGB1555 (on/off alpha), ARGB4444 (gradient alpha), 4- or 8-bit palettes, plus VQ compression (lossy, decoded by the chip; one example shrinks 1024x1024 RGB565 from 2 MB to 344 KB, about 6:1, and the ratio depends on the image) | textures 128-256 px with some colour banding; VQ adds blocky noise | dreamcast.wiki, KallistiOS, Sega Retro, Dreamcastify |
| GameCube formats RGB5A3 and DXT1 (S3TC, about 6:1) | slight block artefacts, little alpha precision | same |
| GameCube TEV combiner | cel steps, water ripples and reflections done in hardware | Sonic Retro |
| Sonic Adventure (DC) Sonic 1,001 tris; Saturn's Sonic R about 286 | tenfold polygon jump over the generation before | Copetti |
| Sonic Adventure DX (GC) rebuilt characters with more polygons but rougher textures | more triangles did not make up for worse textures | Dreamcastify |

More PVR texture facts (https://dreamcast.wiki/Texture_Formats , https://kos-docs.dreamcast.wiki/group__pvr__txr__fmts.html): textures are normally twiddled (stored in a Z pattern so neighbours sit close, which makes filtering cheaper) and twiddled sizes must be powers of two; palette textures are always twiddled; the 4-bit and 8-bit palettes share one bank of 1,024 entries of 32 bits for the whole chip (https://dreamcast.wiki/Paletted_Textures), not one per texture; mip-maps add about one third to a texture's size; non-power-of-two sizes need "strided" textures. None of this restricts Blender; it explains why Dreamcast art uses power-of-two images and few palette colours.

## Measured

Sonic (Dreamcast) 1,001 triangles; Metroid Prime's Samus about 7,600-9,800 (polycount thread). Textures usually 128-256 px, 512 rare. Output 640x480 typical (not sourced in detail).

## Observed in Wind Waker (each single source)

- Link's shadow comes from the nearest light only, ground shadows are decals independent of terrain bumps, and the telescope's stars are polygons, not a texture (https://gigazine.net/news/20140617-legend-of-zelda-analysis-texture).
- The hard edge of the two-band light slides across the surface as the light moves (https://soyouwannagame.dev/watch/cel-lighting).

## Blender recipe

1. Preset: `psx_render_preset(sc, (640, 480))` from `render-presets.md`, `filter_size = 0.5-1.0`.
2. Textures: `Linear`; keep images 128-256 px. To fake VQ, quantise to 64-128 colours in an image editor.
3. Shading: unlit with painted light, or a two-step cel shader (`blender-npr/references/cel-shading.md`).
4. Outline, if the reference is inked (Jet Set Radio is, Wind Waker is not): inverted hull (`blender-npr/references/outlines.md`), one per object, not per piece.
5. Fog: soft depth fog (`render-presets.md` fog option).

## Traps

- `Closest` filtering looks like a PS1 instead.
- VQ and DXT artefacts belong to single textures; noise over the whole frame does not imitate them.
