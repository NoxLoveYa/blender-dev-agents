# FBX export (File > Export > FBX)

Operator `bpy.ops.export_scene.fbx`; parameters read from the 5.3.1 RNA, scale behaviour measured by parsing the written files. The FBX add-on `io_scene_fbx` is enabled by default. Use FBX for Unity, Unreal and Roblox; use glTF for Godot and the web.

## Scale: what the file stores (measured)

Measured by parsing the written FBX: a 1 m cube (scene unit scale 1.0, vertices 1.0 wide), reading the file's `UnitScaleFactor` (centimetres per file unit) and the object's `Lcl Scaling`:

| `apply_scale_options` | `global_scale` 1.0 | `global_scale` 0.01 |
|---|---|---|
| `FBX_SCALE_NONE` (default) | factor 1, **object scale 100** | factor 1, object scale 1 (1 cm cube) |
| `FBX_SCALE_UNITS` | **factor 100, object scale 1** | factor 100, object scale 0.01 (1 cm cube) |
| `FBX_SCALE_CUSTOM` | factor 1, object scale 100 | factor 0.01, object scale 100 |
| `FBX_SCALE_ALL` | factor 100, object scale 1 | factor 1, object scale 1 (1 cm cube) |

All rows give a true 1 m cube at `global_scale` 1.0, but `NONE` and `CUSTOM` write a scale of 100 on every object node (the engine shows scale 100 on the hierarchy); `UNITS` and `ALL` keep node scales at 1 and declare the unit instead. With scene unit scale 0.01 (a 100 BU cube = 1 m) `NONE`, `UNITS` and `ALL` write factor 1, node scale 1, vertices 100 wide: also clean. **Use `FBX_SCALE_UNITS`, scene `unit_settings.scale_length = 1.0`, `global_scale = 1.0`**; any other `global_scale` shrinks or grows the asset. Engine-side conversion (Unity Convert Units, Unreal Convert Scene Unit) is covered on the engine pages.

## Settings (all names checked)

| UI | Parameter | Game value |
|---|---|---|
| Include > Limit to Selected Objects | `use_selection` | True |
| Include > Object Types | `object_types` | `{'ARMATURE', 'MESH'}` (add `'EMPTY'` only for sockets) |
| Transform > Scale | `global_scale` | 1.0 |
| Transform > Apply Scalings | `apply_scale_options` | `'FBX_SCALE_UNITS'` |
| Transform > Forward / Up | `axis_forward`, `axis_up` | `'-Z'`, `'Y'` (Blender default) for Unity and Roblox export; see engine pages |
| Transform > Apply Unit | `apply_unit_scale` | True |
| Transform > Apply Transform | `bake_space_transform` | False (experimental; rotates and scales vertices instead of the node) |
| Geometry > Smoothing | `mesh_smooth_type` | `'FACE'` (also `OFF`, `EDGE`, `SMOOTH_GROUP`) `(FACE assumed; check the engine's smoothing)` |
| Geometry > Apply Modifiers | `use_mesh_modifiers` | True |
| Geometry > Triangulate Faces | `use_triangles` | True for Unreal; or add a Triangulate modifier (`quad_method` `BEAUTY` default) |
| Geometry > Tangent Space | `use_tspace` | False unless needed |
| Vertex colours | `colors_type` | `'SRGB'` default (`NONE`, `LINEAR`) |
| Armature > Primary / Secondary Bone Axis | `primary_bone_axis`, `secondary_bone_axis` | defaults `Y`, `X` (cosmetic, per forum sources) |
| Armature > Armature FBX Node Type | `armature_nodetype` | `NULL` default; `ROOT`, `LIMBNODE` |
| Armature > Only Deform Bones | `use_armature_deform_only` | True for characters |
| Armature > Add Leaf Bones | `add_leaf_bones` | **False** (default is True: extra end bones) |
| Bake Animation | `bake_anim` | True with clips; Roblox: off unless animated |
| | `bake_anim_use_all_actions` | True: every action becomes a take named `<object>\|<action>` with its own range (tested) |
| | `bake_anim_use_nla_strips` | True with NLA strips: takes from strips (tested `Armature\|walk-loop`) |
| | `bake_anim_force_startend_keying`, `bake_anim_step`, `bake_anim_simplify_factor`, `bake_anim_use_all_bones` | True, 1.0, 1.0 (keep 0 simplification for loops), True |
| Path Mode | `path_mode` | `'COPY'` with `embed_textures=True` (`AUTO ABSOLUTE RELATIVE MATCH STRIP COPY`) |
| Batch | `batch_mode` | `OFF` (or `COLLECTION`) |

With `bake_anim_use_all_actions=False` and `bake_anim_use_nla_strips=False` one take named `Scene` covering the **scene frame range** is baked (tested: 1 to 250 unless you set the range to the clip); see `blender-animation/references/game-export.md`.

## Recipe: static prop

```python
bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'},
    apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=True, mesh_smooth_type='FACE',
    bake_anim=False, path_mode='COPY', embed_textures=True, axis_forward='-Z', axis_up='Y')
```

## Recipe: skinned character with clips (run 5.3.1)

```python
bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
    apply_scale_options='FBX_SCALE_UNITS', add_leaf_bones=False, use_armature_deform_only=True,
    bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False,
    bake_anim_force_startend_keying=True, path_mode='COPY', embed_textures=True)
```

Re-imported test: bones `root hips spine thigh.L shin.L` (no leaf bones), takes `Rig|Rig|walk-loop` and `...|idle-loop` with the right ranges, and extra takes for shape-key animation (`Key.001|...`).

## Traps

- Default `add_leaf_bones=True` adds `_end` bones that appear in the engine skeleton.
- Default `FBX_SCALE_NONE` writes a scale of 100 on every object node: the usual "scale 100 in the engine" complaint.
- FBX stores custom normals poorly and smoothing groups as edge flags; set `mesh_smooth_type` and re-check shading in the engine.
- FBX does not carry procedural materials; only texture file references (embed with `COPY` + `embed_textures`).
- `use_selection=True` still exports children of selected objects only if they are selected; select armature and meshes.
- Blender's FBX importer shifts a baked take by one frame (2 to 26 for keys 1 to 25); it is an import display detail.
