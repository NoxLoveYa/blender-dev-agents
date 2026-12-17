# PS1 / PSX (id `psx`)

## What the hardware did, and the Blender imitation

| Artefact | Cause | In Blender |
|---|---|---|
| Textures swim on big faces | affine mapping: the GPU only has 2D screen coordinates, no depth per vertex | `psx-effects.md` affine nodes (verified), or keep faces small |
| Vertices jitter | integer screen coordinates, no sub-pixel | `psx-effects.md` snap group (verified) |
| Crisp, shimmering textures | no mipmaps, no filtering | Image Texture `interpolation = 'Closest'` |
| Dither on textured surfaces | 24 to 15 bit with a 4x4 offset table | `textures.md` script (verified on bytes) |
| Polygons pop in front of each other | order by average depth per polygon, no depth buffer | not imitated; avoid thin overlapping faces |
| Big faces vanish near the camera | near clipping; Sony told developers to subdivide them | subdivide floors and walls near the path |
| Gaps (sparks) at T-junctions | fixed-point rounding | not imitated |

Source for the cause column: Pikuma's article (see SKILL.md). Dither table: the psx-spx GPU page (https://psx-spx.consoledev.net/graphicsprocessingunitgpu/); fog: the psx-spx GTE page (https://psx-spx.consoledev.net/geometrytransformationenginegte/).

## Numbers

| Item | Value | Note |
|---|---|---|
| Hero character | 300-800 tris | Spyro 411, Leon in RE2 732 (Jaybee's overview); a fan rip of Mega Man Legends' hero has 486 (single source) |
| Prop | 50-300 tris | |
| Frame | 3,000-9,000 textured polygons | realistic range given by the same overview |
| Texture | 64-128 px common, 256x256 page limit | 4-bit (16 colours) and 8-bit (256) palettes, or 15-bit direct |
| Atlas | one shared sheet per character or room | saved VRAM; PSX Retro Tools can bake one |
| Output | 320x240 default; 256x240, 512x240, 640x480 also | |
| Transparency | cut-out (1 bit) or additive | no soft alpha |

Crash Bandicoot as a reference point (Andy Gavin's blog posts): the hero is 512 polygons, textured only for spots and shoelaces; most characters use untextured polygons with corner (vertex) colours, because polygons a few pixels wide look better shaded than textured and it saves texture memory. Frame counts they give: over 1,800 polygons per frame in Crash 1, about 3,100 in Crash 2. https://blog.mascherato.com/2011/02/04/making-crash-bandicoot-part-3/ , https://all-things-andy-gavin.com/2011/02/16/crash-bandicoot-an-outsiders-perspective-part-8

## Dither, modulation, fog (psx-spx hardware document)

- **Dither**: one bit in the draw-mode word (GP0 E1h, bit 9) turns on 24 to 15 bit dithering. Each pixel in a repeating 4x4 block gets an offset added to its 8-bit channels, the sum is clamped to 0..255 and divided by 8: rows `-4 +0 -3 +1 / +2 -2 +3 -1 / -3 +1 -4 +0 / +3 -1 +2 -2`. It touches only Gouraud-shaded or modulated polygons; flat untextured polygons and all rectangles (sprites) are never dithered; lines always are. Script: `textures.md`.
- **Modulation**: final channel = texel x vertex colour / 128, clamped. 128 is neutral, 255 gives about twice the brightness. Untextured primitives use 255 as full white. In Blender: Image Texture colour x Color Attribute x 2.0, with 0.5 grey vertex colour as the neutral value (arithmetic, nodes not run here).
- **Textures**: a texture page is 256x256 texels in 4-bit palette (16 colours), 8-bit palette (256) or 15-bit direct colour. The texture window repeats a sub-area of a page, at most 256x256. No filtering, so nearest.
- **Fog (depth cue)**: the geometry engine gives each vertex a factor from 0 to 1 (0 to 1000h in fixed point), about `(H / SZ) x DQA + DQB` (H projection distance, SZ screen depth, DQA and DQB set by the game), clamped; the vertex colour then moves toward the far colour by `colour + (far - colour) x factor`. The fog sits in the vertex colour, so a big face fogs unevenly between its corners (my inference from that design).

## Build steps

1. Set the scene unit scale and the preset (`render-presets.md`) first, so the camera and the pixel grid are fixed.
2. Block out with a few large faces. Triangulate at the end (Modifier > Triangulate, `min_vertices = 4`, verified; or Edit
   Mode > Face > Triangulate Faces, `Ctrl+T`, menu path unverified); count tris.
3. Flat colours or vertex colours carry the light: paint ambient occlusion and a fake sun gradient into a Color
   Attribute (Properties > Data > Color Attributes, UI path unverified). Materials multiply texture by vertex colour (`render-presets.md`).
4. UVs: straight, pixel-aligned islands on a 64 / 128 / 256 grid; horizontal and vertical lines stay crisp, diagonals
   blur. Do not mirror a face texture if expressions must differ.
5. Subdivide only the faces that warp too much (floors, walls the camera passes). Subdivision modifier with
   `subdivision_type = 'SIMPLE'` keeps the shape (verified enum); apply it, then check the tri count.
6. Trees and grass: 3-5 crossed alpha cards on a 6-sided trunk (lexicon values, not measured); cut-out alpha needs the
   `Math ROUND` trick (below) and `material.surface_render_method = 'DITHERED'`.
7. Render at the preset size; upscale; compare.

Cut-out alpha, nodes: `Image Texture(Alpha) -> Math(ROUND) -> Mix Shader(Fac)`, shader 1 `Transparent BSDF`, shader 2
`Emission(texture colour)`. Verified in 5.3.

## Characters

Use `lowpoly-character` (`lowpoly-character/references/style-psx-anime.md`): box-modelled torso, 5-6 sided limbs, texture detail painted,
face on its own texture. The numbers there (body 500-1,000 tris, whole character about 3,000 at the top) are the generous end of
PS1; shrink them for a strict 300-800 look.

## Traps

- **Smooth shading looks wrong?** With unlit emission materials normals do not matter. If you add lights, use flat
  shading (`mesh.shade_flat()`, verified in 5.3); the old Auto Smooth setting is gone, use *Shade Auto Smooth* /
  `bpy.ops.object.shade_smooth_by_angle(angle=...)` only when you want smooth.
- **Jitter on a static render** is invisible; it only shows in animation. Do not spend time on it for stills.
- **Warp reads as a bug** on a single big floor quad. Warp is wanted on walls and floors seen at a grazing angle, and
  not wanted on faces and signs: subdivide those.
- **AgX or Filmic** washes colours; use `Standard`.
- **Anti-aliasing** hides in two places: `filter_size` and EEVEE samples. Set both (preset).
