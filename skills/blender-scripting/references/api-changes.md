# API changes 4.x to 5.3 that break old scripts

The single list of 5.x script traps: other skills link here instead of repeating them. "checked" = reproduced in headless 5.3.1. "Notes" = release notes (developer.blender.org/docs/release_notes, 5.0 to 5.3 python_api; 4.x pages) or a single run, not re-run. Render-only changes: `blender-render/references/changes-4x-to-53.md`. Geometry Nodes only: `blender-geometry-nodes/references/changes-5x.md`.

## Traps that look fine and are not

- `hasattr(bpy.ops.object, "anything")` is **always True**. Test an operator with `getattr(bpy.ops.wm, "obj_export").get_rna_type()`: it raises when missing. (checked)
- `matrix_world` and bounds stay stale after moving an object until `bpy.context.view_layer.update()`. (checked)
- `bm.faces[i]` raises "outdated internal index table" until `bm.faces.ensure_lookup_table()`. (checked)
- `bpy.ops.object.transform_apply` defaults to location, rotation and scale all True. (checked)
- `img.pixels = [...]` then `colorspace_settings.name = ...` on a generated image reads back 0.0 (blank): set the colour space first. Pixels written in a script reach the EEVEE render only after the image is saved and reloaded (single run). (checked / Notes)
- A driven material value reads stale on the original datablock: read `material.evaluated_get(depsgraph)`. (single run)
- `ShaderNodeMix` has two sockets named Factor (`Factor_Float`, `Factor_Vector`, one enabled): look up by identifier. (checked)
- `bpy.ops.object.modifier_add_node_group(asset_library_type=...)` returns CANCELLED headless ("asset loading unfinished"). Append the group from its .blend instead. (checked in 4 separate runs)
- `bpy.ops.wm.read_factory_settings` disables installed extensions: re-enable them after it, and never call it after enabling Rigify (single run, not re-run). `BLENDER_USER_RESOURCE...` does not redirect extension installs; they go to `%APPDATA%\Blender Foundation\Blender\5.3\extensions\user_default` (single run).
- Two headless Blenders started together with PowerShell `Start-Job` both hung at startup (cause unknown, once). Start each with `Start-Process` and its own log files (3 ran cleanly), or run one at a time.
- The first headless EEVEE render crashed once in the NVIDIA Vulkan driver; the re-run worked. Retry once before debugging.
- `--python-exit-code N` must come before `-P` / `--python-expr`; without it a failing script exits 0. (checked)

## Data and properties

| Old | 5.3 | Status |
|---|---|---|
| `scene["cycles"]`, dict access to `bpy.props` settings | `scene.cycles.samples`; KeyError otherwise (5.0) | checked |
| `bpy.props` `get`/`set` used to transform a stored value | `get_transform` / `set_transform`; `READ_ONLY` option; a `set` without `get` is an error (5.0) | Notes |
| `Action.fcurves`, `Action.groups` | slotted layered actions: `action.layers[0].strips[0].channelbags`; use `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, obj.animation_data.action_slot).fcurves`; `cb.fcurves.new(path, index=, group_name=)` | checked (`keyframe_insert` still works and creates a slot) |
| `mesh.use_auto_smooth`, `auto_smooth_angle`, `calc_normals`, `calc_normals_split` | gone (4.1). `bpy.ops.object.shade_auto_smooth` adds a "Smooth by Angle" NODES modifier pinned last; normals via `mesh.corner_normals`, `polygon_normals`, `vertex_normals` | checked |
| `mesh.vertex_colors`, `uv_textures` | `vertex_colors` still reads; prefer `mesh.color_attributes`; `uv_textures` gone, use `uv_layers` (Blender limit: 8) | checked |
| `armature.layers`, `bone.layers` | bone collections: `armature.collections`, `bone.collections` (4.0) | checked |
| Legacy Grease Pencil (v2) | one type `GREASEPENCIL` (v3) in `bpy.data.grease_pencils` | checked |
| Light `use_contact_shadow`; Material `shadow_method` | removed. Cast shadow per object: `obj.visible_shadow`. `blend_method` and `surface_render_method` (`DITHERED`, `BLENDED`) exist | checked |
| `lights.new(..., 'SUN')` strength | starts at 10 | checked |
| `material.use_nodes = True`, `world.use_nodes`, `scene.use_nodes` | deprecated, removal 6.0. New materials, worlds and lights already have `node_tree`; setting `False` is ignored; drop the line (it warns) | checked |
| Geometry Nodes modifier `mod["Socket_2"]` (TypeError) | `mod.properties.inputs.Socket_2.value = x` (or `inputs["Socket_2"]["value"] = x`), `.type = "ATTRIBUTE"`, `.attribute_name`; outputs: `mod.properties.outputs.<id>.attribute_name` (5.2). Never `inputs[id] = x`: it replaces the group with a plain value the modifier ignores, a second assignment raises, and assigning an Object hung a run once | checked |
| Compare / Random Value socket identifiers | changed (5.2): look sockets up by name, read `identifier` | Notes |
| Sculpt: `sculpt_tool`, `brush.curve_preset`, per-scene `unified_paint_settings` | `sculpt_brush_type`, `curve_distance_falloff`, settings in the mode structs; automasking in `MeshAutomaskingSettings` (5.2) | partly checked |
| `Image.bindcode`, `bgl` | removed (5.0): `gpu.texture.from_image(image)` | checked |
| Sky Texture `NISHITA`; `sun_direction`, `turbidity`, `ground_albedo` | types `SINGLE_SCATTERING`, `MULTIPLE_SCATTERING`, `PREETHAM`, `HOSEK_WILKIE`; inputs removed (5.0); `dust_density` is `aerosol_density` | checked |
| Engine `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` (5.0); also `BLENDER_WORKBENCH`, `CYCLES` | checked |
| `ImageFormatSettings.file_format` first | set `media_type` first (5.0) | checked |
| `scene.node_tree`, Composite node, `CompositorNodeGamma` | gone. `scene.compositing_node_group` (deprecated, 6.0) or `scene.compositor_effects` (5.3); the tree ends in a Group Output | checked |
| `ShaderNodeColorRamp`, `ShaderNodeSeparateRGB`, Point Density node | `ShaderNodeValToRGB`, `ShaderNodeSeparateColor`; Point Density removed (5.0) | checked |
| Cycles `ob.cycles.use_adaptive_subdivision`, `scene.cycles.feature_set` | gone: `use_adaptive_subdivision` is on the Subdivision Surface modifier | checked |
| Boolean solver `FAST` | `FLOAT` (also `EXACT`, `MANIFOLD`) (5.0) | checked |
| `uv.unwrap` without `method=` | the operator default reads `CONFORMAL` (the UI shows Angle Based): always pass `method=` | checked |
| VSE strip `frame_final_start`, ... | `left_handle`, `duration`, ... (5.1); old names still read, removed in 6.0 | checked |
| `template_list(columns=)`; `bpy.data.all_ids` order | deprecated (5.1); order undefined (5.3) | Notes |
| `mathutils` buffer protocol | float32 buffers (5.0) | checked |

## Operators and I/O

| Old | 5.3 | Status |
|---|---|---|
| `export_scene.obj`, `import_scene.obj` | `wm.obj_export`, `wm.obj_import` | checked: old names missing |
| `export_mesh.stl`, `import_mesh.stl`, `export_mesh.ply`, `import_mesh.ply` | `wm.stl_export`, `wm.stl_import`, `wm.ply_export`, `wm.ply_import` | checked |
| glTF, FBX | still add-on operators `export_scene.gltf`, `export_scene.fbx`, `import_scene.*` (parameters: `blender-export`) | checked |
| `USD export_textures`, `Scene.alembic_export` | removed / renamed (5.0) | Notes |
| `bpy.ops.X(override_dict)` | `with bpy.context.temp_override(...)` (4.0) | single source |
| `shade_smooth(use_auto_smooth=...)` | `shade_smooth(keep_sharp_edges=)`; `shade_auto_smooth(use_auto_smooth, angle)`, `shade_smooth_by_angle` | checked |

## Python

- Python 3.13 (5.1+; 5.3.1 reports 3.13.13). `pip install bpy==5.3.1` needs CPython 3.13 exactly.
- `gpu.init()` (5.2) before GPU queries with `-b`. New built-ins in 5.3: `OpenEXR`, `opentimelineio` (Notes). `constraints.new(type, name)` takes a `name` (Notes).
- `cycles.denoising_use_gpu` defaults to False; GPU denoise added 2.6 s to a 1.5 s frame once (checked once in a render test).

## Migrate an old script

1. Run it headless with `--python-exit-code 1` and read the first traceback.
2. AttributeError: look it up above; if absent, list the real names (`[p.identifier for p in obj.bl_rna.properties]`).
3. Enum TypeError: the message lists the valid identifiers.
4. Missing operator: `get_rna_type()` check, then `dir(bpy.ops.<module>)`.
5. Re-run until the exit code is 0, then compare the numbers with the old output (tris, bounds).
