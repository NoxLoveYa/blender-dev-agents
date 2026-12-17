# Late-90s low-poly anime (id `lowpoly-anime`)

The Mega Man Legends look: a PS1-era character with chunky anime proportions, a big painted face, a hair helmet of a
few spiky clumps, and almost no shading. The owner's reference course is Crashsune's low poly character series (Love-chan).

## Numbers

| Item | Value | Note |
|---|---|---|
| Original hero | about 486 tris | a fan rip of the Legends hero, Sketchfab (single source) |
| Course character | not stated by the course | build to the `lowpoly-character` target ranges: body 500-1,000, head 150-250, hair 200-600 |
| Texture | Love-chan sheet 1024x512 (powers of two; overlapping UVs are fine for this style) | course transcript |
| Original textures | 64-128 px | PS1 hardware, see `psx.md` |
| Shading | flat or very soft; painted shadow; no outline | |

Choose the texture size by how faithful the owner wants to be: 128-256 px for a PS1 look, 512-1024 px for the course look.

## What the original team said (translated interviews and an article; each a single source)

- Silhouette first: the team searched for a simple but unique silhouette per character (Tron's bold hair is the example), and the artists wanted anime-style faces with many expressions because plain polygon faces felt expressionless. https://shmuplations.com/rockmandash/
- Round mecha: perfect circles are hard in polygons, so the team overlapped polygons in a cross pattern to fake roundness (same interview). Our reading: build round parts from a few crossed discs or a low ring count, not a smooth sphere.
- Look in play: angular models, most polygons meeting at 90 degrees, flat or almost absent shading, fake shading from minimal line work on the characters. http://www.hardcoregaming101.net/mega-man-legends
- The two sources disagree on whether the game counts as pioneering cel shading (one article says so, the other says shading is flat or absent); the build rules here follow the flat reading.

## The course route (EQHdi5rX5fs, 3 h 31 min, free)

Chapters from the video page, so the owner can jump in: downloading the face texture 0:31, legs 13:26, upper body
28:16, face 48:17, hair part 1 59:49, hair part 2 1:16:21, intro to UVs 1:28:49, UV unwrapping 1:45:28, rigging 2:48:12,
weight painting 3:07:42, texture animation 3:31:29. Series entry (part 1 of 14, scene setup and references):
https://www.youtube.com/watch?v=Use9T2IX1XE. Free textures for the course: Crashsune's Patreon post
`low-poly-love-109722076`. Paid extras: full course (about 7 h), body parts kit, five rigged characters, shader series.

What the method teaches (from chapters, the course page and the creator's design note):

1. Blockout from cubes and a rounded cube head; judge silhouette first, from several angles; Legends proportions.
2. Mirror modifier with Clipping on so the halves do not cross; legs first, then upper body, then face.
3. A very simple neck: no more than a single loop is needed in this style.
4. Hair as a helmet with spikes, built in two passes.
5. UV unwrap with overlaps allowed where parts mirror.
6. Texture on a 2D sheet; **texture animation** swaps face frames (blink, mouth).
7. Rigify rig, weights, a short walk cycle.

## Creator cross-check (KeyframeChef, retro game characters)

A second creator, aiming slightly above PS1 (PSP / DS-like), agrees on the main points: PS1 characters usually 400-800
tris and 128 px textures (256 px absolute maximum); model to the concept, silhouette first, paint what the silhouette
does not need; straight UV islands with even pixel density, the face doubled and the back of the head smaller; lighting is
painted. Painting order: greyscale values, flat colour in Hard Light, overpaint. Looking back, one texture (or two 128 px
maps) would have been enough. Source: https://www.youtube.com/watch?v=1FteWqBSg4c. Pixel snapping steps:
`blender-uv-texturing/references/pixel-textures.md`.

## Blender build, in this order

Part-by-part recipes, hair shell and painting settings: `lowpoly-anime-build.md`.

1. Reference planes (front, side) at the scene origin; units metres; character 1.7-2 m or the game's height.
2. Box-model in the course order; `Modifier > Mirror` with `use_clip = True`. For the code route, build with
   `blender-character-pipeline` instead, which keeps the same ring counts.
3. Triangulate to count; keep a flat-shaded view on.
4. UVs: face as one island at full width; body parts straight and rectangular (see `lowpoly-character`).
5. Material: unlit (`render-presets.md`) with `Closest` for the PS1 look or `Linear` for the soft look.
6. Face frames: `Texture Coordinate(UV) -> Mapping(Point; Scale = 1/cols, 1/rows; Location = col/cols, row/rows) ->
   Image Texture(Closest)`. Animate the Mapping location with stepped keys (constant interpolation) or a driver on a
   custom property (frame number). Node and socket names verified in 5.3.
7. Render 320x240 or larger with `render-presets.md`; compare with a Legends screenshot at the same size.

## Traps

- Smooth, round, modern anime topology: this style is faceted; edge loops only at bends.
- A full-height normal-mapped face reads as a later era.
- Cel outline: Legends has none; add it only if the owner wants Dreamcast-style (`dc-gc.md`).
- Course textures at 1024 px next to 64 px props look mismatched; keep one texel density per scene.
- Hair as a sheet or strands: build solid clumps (see `lowpoly-character/references/head-face-hair.md`).
- Shaded face on a painted-light model: for a Kingdom Hearts / FFX look use the unlit material in `render-presets.md`
  and project the face UVs from the front view (`ps2.md`).
