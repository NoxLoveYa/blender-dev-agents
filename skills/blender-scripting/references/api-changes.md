# API changes 4.x to 5.3 that break old scripts

"Checked" = reproduced in headless 5.3.1. "Notes" = from the release notes at developer.blender.org/docs/release_notes (5.0, 5.1, 5.2, 5.3 python_api; 4.x pages) only. Render-specific changes are in `blender-render` `references/changes-4x-to-53.md`.

## Quick test for "does this operator exist"

`hasattr(bpy.ops.object, "anything")` is **always True** (checked with a made-up name). Test an operator with `getattr(getattr(bpy.ops, "wm"), "obj_export").get_rna_type()`: it raises when the operator is missing.

## Data and properties

| Old | 5.3 | Status |
|---|---|---|
| `scene["cycles"]`, dict access to `bpy.props` settings | `scene.cycles.samples`; KeyError otherwise (5.0) | checked |
| `bpy.props` `get`/`set` used to transform a stored value | `get_transform` / `set_transform`; `READ_ONLY` option; a `set` without `get` is an error (5.0) | Notes |
| `Action.fcurves`, `Action.groups` | layered actions: `action.layers`, `action.slots`; use `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, obj.animation_data.action_slot).fcurves` | checked (`keyframe_insert` still works and creates a slot) |
| `mesh.use_auto_smooth`, `auto_smooth_angle`, `calc_normals`, `calc_normals_split` | gone (4.1). Use `bpy.ops.object.shade_auto_smooth` / `shade_smooth_by_angle` or the Smooth by Angle modifier; normals via `mesh.corner_normals`, `polygon_normals`, `vertex_normals` | checked |
| `mesh.vertex_colors`, `uv_textures` | `vertex_colors` still reads (compat); prefer `mesh.color_attributes`; `uv_textures` gone, use `uv_layers` | checked |
| `armature.layers`, `bone.layers` | bone collections: `armature.collections`, `bone.collections` (4.0) | checked |
| Legacy Grease Pencil (`bpy.data.grease_pencils` v2) | one type `GREASEPENCIL` (v3): `bpy.data.grease_pencils` holds the new data | checked: type exists, no `grease_pencils_v3` |
| Light `use_contact_shadow` | removed; `shadow_soft_size`, `use_shadow_jitter` remain | checked |
| Material `shadow_method`, Blend Mode UI | `shadow_method` gone; `blend_method` and `surface_render_method` (`DITHERED`, `BLENDED`) exist | checked |
| `material.use_nodes = True` | new materials, worlds and lights already have a node tree; `use_nodes` and `scene.use_nodes` warn (removal 6.0) | checked |
| Geometry Nodes modifier `mod["Socket_2"]`, `mod["Socket_2_attribute_name"]` | `mod.properties.inputs.Socket_2.value`, `.type = "ATTRIBUTE"`, `.attribute_name`; `mod.properties.outputs.<id>.attribute_name` (5.2) | checked |
| Compare / Random Value node socket identifiers | changed (5.2): look sockets up by name, read `identifier` | Notes |
| Sculpt: `sculpt_tool`, `brush.curve_preset`, per-scene `unified_paint_settings`, radial symmetry on tool settings | `sculpt_brush_type` (checked), `curve_distance_falloff`, settings moved to the mode structs; automasking in `MeshAutomaskingSettings` (5.2) | partly checked |
| `Image.bindcode`, `bgl` module | removed (5.0): `gpu.texture.from_image(image)`, the `gpu` module | checked |
| Sky Texture `NISHITA` type, `sun_direction`/`turbidity`/`ground_albedo` inputs | `SINGLE_SCATTERING`, `MULTIPLE_SCATTERING`; inputs removed (5.0) | checked |
| Render engine `BLENDER_EEVEE_NEXT` | `BLENDER_EEVEE` (5.0) | checked |
| `ImageFormatSettings.file_format` first | set `media_type` first (5.0) | checked |
| `scene.node_tree`, Composite node | `scene.compositing_node_group` (deprecated) or `scene.compositor_effects` (5.3) | checked |
| Deprecated compositor / separate-combine nodes, Point Density texture node | removed (5.0): `ShaderNodeSeparateRGB` gone, use `ShaderNodeSeparateColor` | checked (`SeparateRGB`) |
| VSE strip time properties (`frame_final_start`, ...) | `left_handle`, `duration`, ... (5.1); both names read in 5.3 (old ones deprecated, removed in 6.0) | checked |
| `template_list(columns=)` | deprecated (5.1) | Notes |
| `mathutils` buffer protocol | float32 buffers (5.0) | checked (`memoryview(Vector).format == "f"`) |
| `bpy.data.all_ids` order | undefined (5.3): never rely on it | Notes |

## Operators and I/O

| Old | 5.3 | Status |
|---|---|---|
| `bpy.ops.export_scene.obj`, `import_scene.obj` | `bpy.ops.wm.obj_export`, `wm.obj_import` | checked: old names missing |
| `export_mesh.stl`, `import_mesh.stl`, `export_mesh.ply`, `import_mesh.ply` | `wm.stl_export`, `wm.stl_import`, `wm.ply_export`, `wm.ply_import` | checked |
| glTF, FBX | still add-on operators: `export_scene.gltf`, `export_scene.fbx`, `import_scene.gltf`, `import_scene.fbx` (parameters: `blender-export`) | checked: exist |
| `USD export_textures`, `Scene.alembic_export`, boolean solver `FAST` | removed / renamed `FLOAT` (5.0) | Notes (single source: research) |
| `bpy.ops.X(override_dict)` | `with bpy.context.temp_override(...)` (4.0) | single source |
| `bpy.ops.object.shade_smooth(use_auto_smooth=...)` | `shade_smooth` now only takes `keep_sharp_edges`; `shade_auto_smooth(use_auto_smooth, angle)` and `shade_smooth_by_angle` exist | checked |

## Python and environment

- Python 3.13 (5.1+; 5.3.1 reports 3.13.13). `pip install bpy==5.3.1` needs CPython 3.13 exactly.
- `gpu.init()` (5.2) before GPU queries in `-b`.
- Built-in modules new in 5.3: `OpenEXR`, `opentimelineio` (Notes).
- 5.3: `Image.colorspace_settings.interop_id`; `constraints.new(type, name)` takes a `name` (Notes).
- 5.0: `bpy.types.AssetHandle`, `UILayout.template_asset_view` removed, `Image.bindcode` removed; Python log format changed (Notes).

## How to migrate an old script quickly

1. Run it headless with `--python-exit-code 1` and read the first traceback.
2. For each AttributeError: look it up above; if absent, list the real names (`[p.identifier for p in obj.bl_rna.properties]`) instead of guessing.
3. For each enum TypeError: the error message lists the valid identifiers.
4. For a missing operator: `get_rna_type()` check, then search `dir(bpy.ops.<module>)`.
5. Re-run until the exit code is 0, then compare the numbers with the old output (tris, bounds).
