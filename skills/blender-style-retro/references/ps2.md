# PS2 (id `ps2`)

The era has the thinnest tutorial coverage. The numbers below come from measured game models and developer documents;
the workflow part comes from one creator's video descriptions (see Sources note). Mark as such when you tell the owner.

## What defines the look

| Trait | Fact | Source kind |
|---|---|---|
| Perspective-correct texturing | no PS1 warp (jitter is not a PS2 trait) | Copetti architecture article |
| Filtered textures | bilinear and trilinear with mipmaps | same |
| Tiny VRAM | 4 MB eDRAM holds frame buffer, depth buffer and textures; the rest streams from 32 MB | PS2 developer tutorials |
| Palettes | 8-bit and 4-bit indexed textures were normal | same |
| Vertex colour modulates texture, 0x80 = 1.0 | vertex colours above half brighten up to 2x | PS2 Linux tutorial |
| No pixel shaders | effects by layering: Shadow of the Colossus fur is 5-6 stacked shell layers | Team Ico making-of, GBAtemp |
| Shadows from a low-poly proxy | SotC shadow model about 1/40 of the real one | Team Ico making-of |
| Resolution | SotC 512x448, 640x448 progressive | GBAtemp analysis |

## Ranges (measured models)

| Model | Tris | Textures |
|---|---|---|
| GTA San Andreas player | about 2,000 | one 256x256, 8-bit |
| GTA SA pedestrian | about 1,200 | one 256x128, 8-bit |
| Jak and Daxter, Jak | about 4,000 | |
| MGS2 Snake / MGS3 Snake | 3,800 / 4,000-4,800 | |
| Shadow of the Colossus hero | about 3,000 | |
| Silent Hill 3 Heather / Douglas | 5,731 / 8,799 | |
| SotC colossi | 15,900-20,800 | 23-26 textures, nearly all 64x64 or 128x128 |
| Gran Turismo 3 / 4 cars | 2,000-4,000 / 2,000-5,000 | |

(Polycount "triangle counts" thread via search snippets, Froyok's SotC breakdown, Team Ico document. Quote ranges, not
single numbers.)

**Working range (recommended, not a cap):** hero 2,000-5,000 tris (body, clothes and head; head and hair take roughly a third, starting point
not measured), prop 200-1,500, vehicle 2,000-5,000, texture one 256x256 or 256x128 per character. Colossus-size
creatures may reach 20,000 with 128 px textures.

## Modelling (mid-poly)

phatboislumped (video descriptions, not transcripts): PS2 topology is **mid-poly**, built vertex by vertex for control,
balancing geometry against texture detail; references Silent Hill 3 and Shadow of the Colossus. Comment trick (single
source): flatten geometry that only casts shadows.

1. Block out at about 40% of the target range; add edge loops at joints and where the silhouette changes.
2. Quads, smooth shading is fine (Gouraud-lit); keep a flat-shaded view to find bad vertices.
3. Fingers may merge (mitten with thumb), eyes are painted, ears and nose are shapes.
4. Hair: a solid shell plus alpha cards for ends; clothes get geometry only where the outline changes (belts, collars,
   hems), the rest is paint.
5. Triangulate at the end and count (`len(mesh.loop_triangles)` on the evaluated mesh).

## Texturing

- One atlas per character, 256x256 or 256x128; face gets a fair share. Keep to a limited palette (the original used
  indexed 8-bit; quantise at the end with PSX Retro Tools' texture generator or an image editor).
- **Stencil painting from photos** (phatboislumped): Texture Paint mode with a photo as a stencil brush texture and a
  mask for placement; fix seams by painting over the UV edge; no Substance needed. (Mapping menu path unverified.)
- Textures must look sharp because filtering and mips soften them: Froyok notes the colossus textures hold many bright
  pixels to counter bilinear blur. Paint a little harder contrast than you want.
- Paint shadow and light in: ambient occlusion in creases, a warm top, a cool bottom. Bake AO with Cycles Bake
  (see `blender-uv-texturing`).

## Blender render recipe

1. `psx_render_preset(sc, (640, 448))` from `render-presets.md`; then `filter_size = 0.5` to 1.0 for a slightly soft edge.
2. Textures: Image Texture `interpolation = 'Linear'`. Do **not** use `Closest` (that is PS1).
3. Material: unlit `make_psx_material(..., gain=2.0)` for baked light, or Principled with roughness 1, specular
   0, plus one sun and an ambient world colour. Lighting in the games: a flat ambient plus one source (single-source
   remark from a "How to make PS2 graphics" video). Set `light.use_shadow = False` on fill lights.
4. Metal and glass: sample a small image through `Texture Coordinate > Reflection` into Emission (fake environment
   map). Node output verified; the look is lexicon-level.
5. Bloom: compositor `Glare` with `Type = 'Bloom'` (menu value accepted in 5.3; EEVEE's own bloom setting no longer
   exists). Typical settings Threshold 1.0, Strength 0.5 (starting point).
6. Transparency: hair cards and leaves `surface_render_method = 'DITHERED'` (crisp) or `'BLENDED'` (smooth, can sort
   wrongly like the real thing).

## Per object (lexicon values; mark unverified)

| Object | PS2 version |
|---|---|
| Character | 2,000-5,000 tris, 256 px atlas, painted light |
| Hair | shell plus alpha cards |
| Tree, foliage | alpha-card canopy, 128-256 px, mips |
| Rock | 100-300 tris, tiled texture |
| Terrain | height grid, tiled 256-512 textures, splat blend |
| Water | translucent plane, fake env map, scrolling UV |
| Sky | box or dome with 512-1,024 px texture, fog matched |
| Building | modular, 256-512 px tiles |
| Vehicle | 2,000-5,000 tris, reflection map |

## Traps

- Hand-painted detail at 1,024 px reads as a modern stylised game.
- Full PBR skin or normal maps read as PS3 or later.
- Too clean: PS2 textures carry noise from photo sources and visible seams; keep a little.
- Aliased edges are correct: no MSAA on most games (render with `filter_size` low and one sample).
- Do not add PS1 vertex snapping.

## Sources note

Game numbers: polycount thread (search snippet), Froyok SotC breakdown, Team Ico making-of PDF, Copetti. Workflow:
phatboislumped's PS2 character videos (descriptions and comments only; transcripts were blocked), Thomas Potter's PS2
character video chapters (reference, base mesh, clothing, UVs, textures, rigging).
