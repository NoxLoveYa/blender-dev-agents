# glTF 2.0 export (File > Export > glTF 2.0)

Operator `bpy.ops.export_scene.gltf`; every parameter below was read from the 5.3.1 operator RNA and most were run. The exporter is the bundled add-on `io_scene_gltf2` (enabled by default, also under `--factory-startup`). Material mapping rules come from the Khronos add-on docs.

## Format

`export_format`: `'GLB'` (one file, default for games) or `'GLTF_SEPARATE'` (`.gltf` + `.bin` + textures; use it for diffs). `GLTF_EMBEDDED` no longer exists in 5.3 (tested: enum error).

## Settings for games

| UI (Include / Transform / Data) | Parameter | Value | Why |
|---|---|---|---|
| Include > Selected Objects | `use_selection` | True | Cameras and lights otherwise export |
| Cameras / Punctual Lights | `export_cameras`, `export_lights` | False | |
| Transform > +Y Up | `export_yup` | True | glTF is Y-up; Blender Z-up converts, front becomes +Z |
| Mesh > Apply Modifiers | `export_apply` | True | Armature excluded automatically; shape keys need care (see below) |
| UVs, Normals | `export_texcoords`, `export_normals` | True | |
| Tangents | `export_tangents` | False | Only if the engine cannot compute them |
| Vertex Color | `export_vertex_color` | `MATERIAL` default (also `ACTIVE`, `NAME`, `NONE`) | A `COLOR_0` attribute exported with `ACTIVE` (tested) |
| Materials | `export_materials` | `EXPORT` (also `PLACEHOLDER`, `VIEWPORT`, `NONE`) | |
| Images | `export_image_format` | `AUTO` (also `JPEG`, `WEBP`, `NONE`) | AUTO keeps PNG |
| Custom properties | `export_extras` | False | True writes them to `extras` (tested) |
| Shape Keys | `export_morph`, `export_morph_normal`, `export_morph_tangent` | True, True, False | `export_try_sparse_sk` True shrinks files |
| Skinning | `export_skins`, `export_influence_nb`, `export_all_influences` | True, 4, False | Match the 4-influence rule |
| Armature | `export_def_bones` | True for characters | Drops non-deform bones (tested: root and IK bone gone, `hips` became root); needed for correct shading with blend shapes in Godot |
| | `export_leaf_bone` | False | No `_end` bones |
| | `export_rest_position_armature` | True | Bind from the rest pose, not the pose at the current frame |
| Animation | `export_animations` | True | |
| | `export_animation_mode` | `ACTIONS` default; `ACTIVE_ACTIONS`, `NLA_TRACKS`, `SCENE`, `BROADCAST` | See below |
| | `export_force_sampling`, `export_frame_step` | True, 1 | Samples constraints and drivers; 1 = every frame |
| | `export_sampling_interpolation_fallback` | `LINEAR` or `STEP` | Used for channels that cannot be analysed |
| | `export_optimize_animation_size` | True | Unchanged channels become 2-sample STEP tracks (tested) |
| | `export_frame_range` | False | True limits to the scene range |
| Compression | `export_draco_mesh_compression_enable`, `export_meshopt_compression_enable` | False | See `web.md` |

## Animation modes (tested with a walk and an idle clip)

| Mode | Result |
|---|---|
| `ACTIONS` | One glTF animation per action, named after the action, including fake-user actions not assigned to the rig |
| `NLA_TRACKS` | One animation per NLA track, named after the track; clean control for game clips |
| `ACTIVE_ACTIONS` | Only the assigned action, merged into one animation called `Animation` |
| `SCENE` | One per object (`Armature`, `Body`) |

Constant (stepped) keys survive: a 13-frame stepped rotation exported 13 per-frame samples. The manual frame range of an action cuts the export (keys 1 to 25 with range 1 to 24 gave 1 to 24).

## Materials (Principled BSDF to glTF PBR)

- Base Color, Metallic, Roughness, Alpha, Emission, Normal Map and Occlusion are read from the Principled BSDF and its image textures. Occlusion needs a glTF-specific node group in the Khronos docs; metallic and roughness pack into one image (green and blue) via a Separate Color node.
- **Backface culling:** `mat.use_backface_culling` False (the default) exports `doubleSided: true`; True omits it (tested). Godot then renders both sides; turn culling on in Blender for solid meshes.
- **Alpha:** any alpha below 1 on the Principled BSDF exported `alphaMode: BLEND`, whatever `surface_render_method` (`DITHERED` or `BLENDED`) said (tested). For cut-out leaves use an alpha-clip material in the engine, or the glTF `MASK` setup from the Khronos docs.
- Procedural nodes (noise, gradients) do not export; bake them to images first (`blender-uv-texturing`).
- Texture interpolation `Closest` exports as a NEAREST sampler (`blender-character-pipeline/references/export.md`).
- Normal maps must be tangent-space, Non-Color, OpenGL (green up); bake with `bpy.ops.object.bake(type='NORMAL')`.
- Quads and n-gons become triangles; hard edges and UV seams split vertices, so vertex counts in the engine exceed Blender's.

## Collection exporters (4.2+)

One collection per asset with its own saved settings: `bpy.ops.collection.exporter_add(name="IO_FH_gltf2")` on the active collection, set `collection.exporters[0].export_properties.filepath`, then `bpy.ops.collection.export_all()` (File > Export All Collections). Verified: writes the `.glb`. Only `IO_FH_gltf2` and an SVG handler ship in 5.3.1, so FBX needs the operator.

## One-asset script (tested)

```python
def export_glb(path, objs, anim_mode='NLA_TRACKS'):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    return bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
        export_yup=True, export_skins=True, export_influence_nb=4, export_def_bones=True, export_leaf_bone=False,
        export_morph=True, export_animations=True, export_animation_mode=anim_mode, export_force_sampling=True,
        export_cameras=False, export_lights=False, export_extras=False)
```

For static props drop `export_skins`, `export_def_bones`, `export_animations`. Script exports; do not click them. A mesh with shape keys must have no non-Armature modifier here (see Traps): `export_apply=True` would drop its keys.

## Traps

- Exporting from the authoring file with animation in `ACTIVE_ACTIONS` mode loses all other clips.
- `export_apply=True` with any non-Armature modifier (Mirror, Subsurf, Bevel...) on a mesh that has shape keys drops **every** shape key, silently, no log line (verified 5.3.1: re-import shows no keys). Apply or remove those modifiers before export, or export with `export_apply=False`; then check the key names after re-import (`verify.md`).
- Importing a glb into Blender adds a hidden `glTF_not_exported` collection with an `Icosphere` bone shape; pass `disable_bone_shape=True` on import or skip that collection when counting.
- Sparse accessors and `EXT_` or `KHR_` extensions need engine support; check the engine's glTF importer (`web.md`).
