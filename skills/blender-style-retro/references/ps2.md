# PS2 (id `ps2`)

The era has thin tutorial coverage. Numbers come from measured game models and developer documents; the workflow part
from creator videos (Sources). Tell the owner which is which.

## What defines the look

| Trait | Fact | Source kind |
|---|---|---|
| Perspective-correct texturing | no PS1 warp (jitter is not a PS2 trait) | Copetti architecture article |
| Filtered textures | bilinear and trilinear with mipmaps | same |
| Tiny VRAM | 4 MB eDRAM holds frame buffer, depth buffer and textures; the rest streams from 32 MB | PS2 developer tutorials |
| Palettes, colour depth | 8-bit and 4-bit indexed textures were normal; some games (RE4 PS2) used 16-bit colour to save VRAM bandwidth | same, WUSHIN |
| Vertex colour modulates texture, 0x80 = 1.0 | vertex colours above half brighten up to 2x | PS2 Linux tutorial |
| No pixel shaders | effects by layering: Shadow of the Colossus fur is 5-6 stacked shell layers | Team Ico making-of, GBAtemp |
| Shadows from a low-poly proxy | SotC shadow model about 1/40 of the real one | Team Ico making-of |
| Resolution | SotC 512x448, 640x448 progressive | GBAtemp analysis |

## Ranges (measured models)

| Model | Tris | Textures |
|---|---|---|
| GTA San Andreas player / pedestrian | about 2,000 / 1,200 | 256x256 / 256x128, 8-bit |
| Jak and Daxter, Jak | about 4,000 | |
| MGS2 Snake / MGS3 Snake | 3,800 / 4,000-4,800 | |
| Shadow of the Colossus hero | about 3,000 | |
| Silent Hill 3 Heather / Douglas | 5,731 / 8,799 (one video says Heather is near 8,000) | |
| Dragon Quest VIII hero | under 3,000 (video claim) | |
| SotC colossi | 15,900-20,800 | 23-26 textures, nearly all 64x64 or 128x128 |
| Gran Turismo 3 / 4 cars | 2,000-4,000 / 2,000-5,000 | |

Quote ranges, not single numbers.

**Working range (recommended, not a cap):** usual 1,500-5,000 (ikamu64: GameCube / PS2 / Xbox 1,500-4,500); minor
characters and pedestrians 1,000-2,500; close-up heroes up to 8,000-10,000 (WUSHIN: stay under about 10,000); prop
200-1,500; vehicle 2,000-5,000. Texture: the games used many small pieces of 64-256 px; the original single-sheet
character is 256x256 or 256x128. A modern recreation with one atlas per character: 512 or less, 1,024 when the detail
needs it (ikamu64, WUSHIN; recommendation, it drifts toward a modern stylised look). Colossus-size creatures may reach
20,000 with 128 px textures.

## Triangle spending (WUSHIN; seen on Leon in RE4 and Tidus in FFX)

- Face and head take the most triangles; body parts elsewhere stay very low. Detail off the face is painted, not
  modelled: Snake's MGS2 vest is nearly a box with painted depth.
- Eyes, two routes. **Western / Konami style:** eyeballs are spheres, with teeth and tongue modelled when there is
  voice acting or close-ups. **Square Enix style (Kingdom Hearts, FFX):** eyes painted on the face texture, no eye mesh.
- Mid-poly build (phatboislumped, video descriptions): vertex-by-vertex, geometry balanced against texture detail.
  Comment trick (single source): flatten geometry that only casts shadows.

## Modelling

1. Silhouette first; anything not needed for it is painted later. Block out at about 40% of the target range; edge loops
   at joints and where the silhouette changes.
2. Quads by default, smooth shading is fine; keep a flat-shaded view to find bad vertices. **Triangles are a tool:**
   cut a quad to choose its fold direction; a triangle at a knee or elbow helps the bend (KeyframeChef).
3. Fingers may merge (mitten with thumb); ears and nose are shapes.
4. Posture: pelvis and rib cage tilt in opposite directions, neck slightly forward, a subtle S curve; avoid a hunch
   (KH / FFX fix-up video). Keep the proportion change as a shape key to compare before and after.
5. Hair: a solid shell plus alpha cards for ends; clothes get geometry only where the outline changes (belts, collars,
   hems).
6. Triangulate at the end and count (`len(mesh.loop_triangles)` on the evaluated mesh).

## UVs and texturing

- Unwrap normally, straight islands, equal texel density, except: face about double, back of the head smaller
  (KeyframeChef). **Painted face:** Edit Mode > select the face polygons > front view (`Numpad 1`) >
  `UV > Project from View` (`uv.project_from_view(orthographic=True)`, parameter verified) so the face is painted exactly
  as drawn. Pixel snapping steps: `blender-uv-texturing/references/pixel-textures.md`.
- Limited palette: **one dominant hue per region** (blonde hair stays blonde, Leon's clothes mostly grey); the original
  used indexed 8-bit, so quantise at the end (PSX Retro Tools' texture generator or an image editor).
- Bake light into the diffuse: shadow around eyes, jaw and nose, hair shadow painted on the forehead, AO in creases, a
  warm top and a cool bottom. About 90% of the detail lives in the texture (WUSHIN). Bake AO with Cycles Bake
  (`blender-uv-texturing`). Start from real photos, downscale, paint shadows on top.
- **Painting order** (KeyframeChef): greyscale values first (recover unmodelled detail), then a flat colour layer in
  Hard Light blend mode (an editor layer mode; Blender's Mix node has no Hard Light), then an overpaint layer.
- **Stencil painting from photos** (phatboislumped): Texture Paint with a photo as a stencil brush texture and a mask for
  placement; fix seams by painting over the UV edge. (Mapping menu path unverified.)
- Paint a little harder contrast than you want: bilinear and mips soften (Froyok: the colossus textures hold many
  bright pixels against blur).

## Blender render recipe

1. `psx_render_preset(sc, (640, 448))` from `render-presets.md`; then `filter_size = 0.5` to 1.0 for a slightly soft edge.
2. Textures: Image Texture `interpolation = 'Linear'`. Do **not** use `Closest` (that is PS1).
3. Material, two routes. **Lit (SotC, SH3):** unlit `make_psx_material(..., gain=2.0)` for baked light, or Principled
   with roughness 1, specular 0, one sun and an ambient world colour; fill lights `use_shadow = False`. **Unlit
   (Kingdom Hearts, FFX):** no real-time light, only a brightness change per scene, all detail painted: use
   `make_unlit_material` in `render-presets.md` (renders flat, exports to glTF as `KHR_materials_unlit`, verified).
4. Metal and glass: sample a small image through `Texture Coordinate > Reflection` into Emission (fake environment map).
5. Bloom: compositor `Glare` with `Type = 'Bloom'` (EEVEE's own bloom setting no longer exists). Threshold 1.0,
   Strength 0.5 (starting point).
6. Transparency: hair cards and leaves `surface_render_method = 'DITHERED'` (crisp) or `'BLENDED'` (smooth, can sort
   wrongly like the real thing).

## Per object (lexicon values; mark unverified)

| Object | PS2 version |
|---|---|
| Character | 1,500-5,000 tris, 256-512 px atlas, painted light |
| Tree, foliage | alpha-card canopy, 128-256 px, mips |
| Rock | 100-300 tris, tiled texture |
| Terrain | height grid, tiled 256-512 textures, splat blend |
| Water | translucent plane, fake env map, scrolling UV |
| Sky, building | box or dome 512-1,024 px, fog matched; modular 256-512 px tiles |

## Traps

- Hand-painted detail at 1,024 px or more reads as a modern stylised game; keep one texel density per character.
- Full PBR skin or normal maps read as PS3 or later.
- Too clean: PS2 textures carry noise from photo sources and visible seams; keep a little.
- Aliased edges are correct: no MSAA on most games (`filter_size` low, one sample). No PS1 vertex snapping.

## Sources

Game numbers: polycount thread, Froyok SotC breakdown, Team Ico making-of PDF, Copetti. Workflow: phatboislumped and
Thomas Potter PS2 character videos (descriptions, chapters). Creator material (`research/ps2-retro-transcript-digests.md`):
- *How To Make PS2 Graphics*, WUSHIN, https://www.youtube.com/watch?v=L5K6BovdOsc
- *Okay, Fine... I'll Fix Your Furry Models* (KH / FFX look), https://www.youtube.com/watch?v=jQfVoXErHa0
- *How I Learned to Create Retro Game Characters*, KeyframeChef, https://www.youtube.com/watch?v=1FteWqBSg4c
- Model workflow page, ikamu64, https://ikamu64.neocities.org/pg/ikamu3dmodelworkflow
