# Baking (Blender 5.3, Cycles)

Baking writes surface data (normal, AO, colour, roughness...) into an image or vertex colours. Only **Cycles** bakes (`scene.render.engine = 'CYCLES'`); EEVEE has no bake. The script and numbers below ran end to end in 5.3.1 headless (normal, AO and diffuse colour bakes returned FINISHED with sensible values). Character extrusion and ray-distance numbers: `blender-style-realistic/references/retopo-bake.md`.

## Bake types (`bpy.ops.object.bake(type=...)`, verified)

`COMBINED`, `AO`, `SHADOW`, `POSITION`, `NORMAL`, `UV`, `ROUGHNESS`, `EMIT`, `ENVIRONMENT`, `DIFFUSE`, `GLOSSY`, `TRANSMISSION`. `pass_filter` set (for DIFFUSE, GLOSSY, TRANSMISSION, COMBINED): `COLOR`, `DIRECT`, `INDIRECT`, `DIFFUSE`, `GLOSSY`, `TRANSMISSION`, `EMIT`, `NONE`. Albedo without light: `type='DIFFUSE', pass_filter={'COLOR'}`.

There is no curvature type. Curvature: Geometry `Pointiness` into Emission, bake `EMIT` (ran in 5.3.1; details in `baking-cage-multires.md`), or Bevel / AO nodes (unverified), or ArmorPaint or Substance.

## Settings (`scene.render.bake`; verified fields)

| Field | Default | Guidance |
|---|---|---|
| `margin` | 16 px | padding that fills beyond UV borders. Practice: at least 4 px at 512, 8 px at 1024, 16 px at 2048 or 4096; do not exceed the UV padding or neighbouring islands bleed |
| `margin_type` | `ADJACENT_FACES` (scene), `EXTEND` (operator) | `EXTEND` repeats border colour (good for normals and flat albedo); `ADJACENT_FACES` blends neighbours |
| `use_selected_to_active` | off | on for high-to-low |
| `cage_extrusion` | 0.0 | ray start offset in metres, 0.01 to 0.1 for most props; with a cage it is the cage distance |
| `max_ray_distance` | 0.0 (unlimited) | manual: the no-cage limit, 0.1 to 0.5 stops hits on the wrong part |
| `use_cage`, `cage_object` | off | custom cage when extrusion is not enough: `baking-cage-multires.md` |
| `normal_space` | `TANGENT` | `OBJECT` for static props with an object-space map |
| `normal_r/g/b` | POS_X, POS_Y, POS_Z | Blender's OpenGL layout; change to NEG_Y on green for DirectX |
| `use_clear` | True | clear the image first; turn off to bake several objects into one atlas |
| `use_split_materials` | off | one image per material |
| `target` | `IMAGE_TEXTURES` | or `VERTEX_COLORS` (bake into a colour attribute; no UVs or image) |
| `save_mode` | `INTERNAL` | `EXTERNAL` writes a file (`filepath`, `width`, `height`, `use_automatic_name`) |
| `image_settings` | PNG | file format of external bakes |

Cycles samples: `scene.cycles.samples` 4 to 16 is enough for normals, 16 to 64 for AO, 64 or more for noisy lighting bakes. `scene.cycles.device` `CPU` or `GPU`. Denoising (`use_denoising`) is not needed for normals.

## Receiving image

1. Create an image: Image > New (`bpy.data.images.new(name, w, h, alpha=False, float_buffer=False, is_data=True)`). Normals and masks: `is_data=True` (Non-Color). Colour: `is_data=False` (sRGB).
2. In the **target** (low) object's material add an `Image Texture` node, assign the image, and make it the **active node** (`nt.nodes.active = node`; `node.select = True`). Do not link it to anything. The bake writes to the active image node. A material with no active image node gives "no active image texture".
3. The target must have UVs with no overlaps (unless you want shared baking) and a material in every slot used.

## High to low (normal, AO, colour)

1. Name the objects `Thing_high` and `Thing_low`. Both need applied scale. High: smooth shading; low: sharp edges set (`blender-modeling/references/shading-and-normals.md`).
2. Position them in the same place; a small gap between high and low parts is fine with ray distance.
3. Select `Thing_high`, then `Thing_low` last (active). `use_selected_to_active = True`.
4. Set `cage_extrusion`, `max_ray_distance`, margin; pick `normal_space='TANGENT'`.
5. Bake: Properties > Render tab > Bake (Cycles), Bake. Script below.
6. Save the image (`img.save()` after setting `filepath_raw` and `file_format`, or Image Editor > Image > Save As).
7. Connect: `Image(Non-Color) -> Normal Map(TANGENT) -> Principled Normal`. See `shader-nodes-pbr.md`.

Triangulate the low mesh (Triangulate modifier, or Ctrl+T in Edit Mode) **before** baking tangent normals, so the bake and the engine share one triangulation; otherwise shading artefacts at diagonals.

## Script (verified)

```
import bpy, math
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device = 'CPU'
bk = sc.render.bake
bk.use_selected_to_active = True; bk.cage_extrusion = 0.1; bk.max_ray_distance = 0.0
bk.margin = 8; bk.margin_type = 'EXTEND'; bk.normal_space = 'TANGENT'

img = bpy.data.images.new("Thing_n", 1024, 1024, alpha=False, float_buffer=False, is_data=True)
mat = low.data.materials[0]; nt = mat.node_tree
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img
nt.nodes.active = tn; tn.select = True                    # target of the bake

bpy.ops.object.select_all(action='DESELECT')
high.select_set(True); low.select_set(True)
bpy.context.view_layer.objects.active = low
bpy.ops.object.bake(type='NORMAL')                          # {'FINISHED'}
img.filepath_raw = "//Thing_n.png"; img.file_format = 'PNG'; img.save()
```
Result in the test: tangent normal image averaged (0.5, 0.5, 0.99) with min 0.27 and max 1.0, i.e. a flat-blue map with variation. AO test: average 0.69, range 0 to 1.

For AO: `bpy.ops.object.bake(type='AO')`, image `is_data=True`. For flat albedo of a procedural material: `type='DIFFUSE', pass_filter={'COLOR'}` with `use_selected_to_active=False` and a UV-unwrapped copy.

## Several maps, one asset

- One image per map; switch `tn.image` between bakes; bake order: normal, AO, colour, roughness (`type='ROUGHNESS'`).
- Pack channels afterwards (ORM) in a compositing step or a script: R occlusion, G roughness, B metallic (`shader-nodes-pbr.md`).
- To bake several materials at once: add one image node per material and leave `use_split_materials` off, or bake per material.

## Vertex-colour bake

`bk.target = 'VERTEX_COLORS'` (enum verified; the bake run itself was not tested), then bake `DIFFUSE` with `pass_filter={'COLOR'}`: the result should land in the active colour attribute; no image or UVs needed. Good for flat low-poly (`trims-atlases-vertex-colour.md`).

## Multires and displacement

`bk.use_multires`, `bk.use_lores_mesh`, `bk.displacement_space` bake a Multires sculpt down (`bpy.ops.object.bake_image`). A 5.3.1 test ran but did not match a known height: `baking-cage-multires.md`.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Black image | no active Image Texture node, no UVs, low object not selected as active | set the active node; check UV map name (`uv_layer` operator argument) |
| Normal map looks inverted | green channel flip | `normal_g='NEG_Y'` (DirectX) or fix in the node setup |
| Rays hit the wrong part | `max_ray_distance` 0 on stacked parts | set 0.1 to 0.5 (no cage); separate overlapping parts with a cage |
| Gaps or spikes at silhouettes | cage too small or large | `cage_extrusion` between 0.01 and 0.1; or custom cage (`use_cage`) |
| Visible seams in game | margin smaller than mip padding | raise `margin`, keep `EXTEND` for normals |
| Different shading in engine | triangulation differs, or tangent space method differs | triangulate low first; match the engine's baker (glTF specifies MikkTSpace tangents; check the engine, unverified) |
| Very slow | high sample count, huge high-poly | samples 4 for normals; use GPU |
| Bake runs on the wrong object, or "no valid selected objects" style error | selection order | select high, then low (active); `use_selected_to_active` on |

## Choosing what to bake

- Hand-painted or pixel-art assets: no bake; paint directly.
- Low-poly with a palette texture: no bake; palette UVs.
- Procedural materials for export: bake Diffuse (COLOR), Roughness, Normal.
- Props from a sculpt: normal + AO + curvature.
- Baked AO into the base colour for engines without SSAO: multiply AO into Base Color in the image editor or compositor.
