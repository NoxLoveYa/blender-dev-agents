# Unity (Blender side)

Use FBX for skinned and animated assets. Unity side from the Unity 6.7 manual (Model tab reference, LOD pages) and forum threads; Blender settings from 5.3.1 tests. The forum guidance on axes and the experimental Apply Transform conflicts: test one cube and one rig before batch work.

## Blender settings

```python
bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
    apply_scale_options='FBX_SCALE_UNITS', global_scale=1.0, axis_forward='-Z', axis_up='Y',
    bake_space_transform=False, add_leaf_bones=False, use_armature_deform_only=True,
    bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False,
    mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True)
```

- Scene units metric, scale 1.0 (`scene.unit_settings.scale_length = 1.0`); apply object transforms first (`bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`).
- `FBX_SCALE_UNITS` writes unit factor 100 and node scale 1 (`fbx.md`), which gives a clean root with Unity's **Convert Units** on.
- Unity's physics expects 1 m = 1 unit in the file. If a model arrives 100 times off, check Convert Units and Scale Factor in the Model tab before touching Blender.
- Forum reports disagree about `bake_space_transform` ("Apply Transform", experimental): one says it breaks hierarchies deeper than two levels. Keep it off and use Unity's **Bake Axis Conversion** instead (Model tab) if rotated roots appear.
- Do not export cameras and lights unless needed (`object_types`).

## Unity import settings that touch Blender work (Model tab)

| Setting | Use |
|---|---|
| Scale Factor, Convert Units | Fix scale; Convert Units on reads the file's unit factor |
| Bake Axis Conversion | Bakes the axis rotation into the data instead of the root transform |
| Import BlendShapes | Shape keys; blend shape normals need smoothing groups in the FBX |
| Import Visibility, Cameras, Lights | Off for meshes |
| Preserve Hierarchy | On when several FBX files share one rig (animation-only files) |
| Mesh Compression, Read/Write | Leave Read/Write off unless a Mesh Collider, particle shape or script needs it |
| Generate Colliders | Auto mesh colliders for static level geometry only |
| Normals / Tangents | `Import` normals; `Calculate Mikktspace` tangents when the FBX carries none |
| Generate Mesh LODs (Unity 6) | Automatic LODs on import; alternative to authoring LODs |
| Weld Vertices, Index Format | defaults |

## Humanoid rigs

- Rig tab > Animation Type **Humanoid** builds an Avatar from the bones; the rig needs the standard layout (hips, spine, chest, neck, head, shoulders, upper arm, lower arm, hand, upper leg, lower leg, foot, toes) in a **T-pose** `(Unity page not re-read here)`.
- Export deform bones only with `add_leaf_bones=False`; names do not need to match, the Avatar maps them.
- Generic rigs: Animation Type Generic, pick a root bone.
- Mixamo and other humanoid libraries retarget through the same Avatar system: no baking in Blender is needed when both rigs are Humanoid.

## Animation

Clips arrive as FBX takes (one per action with `bake_anim_use_all_actions=True`). Set Loop Time and root motion per clip in the Animation tab; split a single long take into clips there if you bake one timeline. See `blender-animation/references/game-export.md`.

## LODs and colliders

- Name LOD meshes `Name_LOD0`, `Name_LOD1` ... (`_LODX` suffix, LOD0 = most detailed, maximum 8 levels): Unity builds a LOD Group on import (Unity manual). One forum report: with several LOD-suffixed objects inside one FBX, the group sits on the parent so all children switch together; check the result.
- Collision meshes: Unity reads no name suffixes; use Generate Colliders for static geometry or add colliders in the editor. `lods-collision.md`.

## glTF

Unity's model importer in the pages read lists FBX; glTF has needed a package (for example glTFast or UnityGLTF) `(package names and current built-in status from memory, not checked)`.

## Checks

1. 1 m cube imports as 1 m (Inspector shows Scale 1; mesh bounds 1 x 1 x 1).
2. Character height matches the capsule; feet at y = 0.
3. Humanoid Avatar shows green mapping; blend shapes listed on the SkinnedMeshRenderer.
4. Re-import headless in Blender (`verify.md`) for the counts.
