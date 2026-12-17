# FBX import, Mixamo and retarget add-ons

Importer and slot behaviour verified on Blender 5.3.1 with a tiny rig exported from Blender (two actions). Mixamo-only facts have no Mixamo file behind them and are tagged. Retarget code: `mocap-retarget.md`. Licences: `motion-libraries.md`.

## Two FBX importers (5.0 and later)

| | `bpy.ops.wm.fbx_import` (new, default in File > Import) | `bpy.ops.import_scene.fbx` (legacy Python, deprecated) |
|---|---|---|
| Parameters (checked) | `filepath, global_scale, use_custom_normals, use_custom_props, import_colors, import_subdivision, ignore_leaf_bones, validate_meshes, use_anim, anim_offset, mtl_name_collision_mode` | adds `automatic_bone_orientation, primary_bone_axis, secondary_bone_axis, force_connect_children, use_prepost_rot, axis_forward, axis_up, bake_space_transform` |
| Action name for a take `Rig\|walk-loop` | `Rig\|walk-loop` | `Rig\|Rig\|walk-loop` (object name added) |
| Slot identifier | `OBRig` (named for the object) | `OBSlot` |
| Leaf bones | `ignore_leaf_bones=True` dropped `arm_end` | same |

- Both importers made one action per take and assigned **one** of them to the rig (here `idle-loop`); the other action sits unassigned. Assign `ad.action` and `ad.action_slot` yourself (`actions-nla.md`) and read the real names after import; any code that parses `<armature>|<take>` is for the old importer.
- The release notes (5.0) tell add-ons to move from `import_scene.fbx` to `wm.fbx_import`. The legacy operator still exists in 5.3.1.
- No `automatic_bone_orientation` on the new importer in 5.3.1. The 5.4 development notes add an Auto Bone Orientation option, on by default `(5.4 notes, not run)`. For Mixamo bones that arrive with odd rolls, either import with the legacy operator and `automatic_bone_orientation=True`, or keep the new importer and retarget by world-space constraints (rolls do not matter there, `mocap-retarget.md`).
- **Force Connect Children:** the C++ importer's author says it can turn animated armatures into garbage on several rigs and left it out; a 2025 Mixamo guide recommends it on the legacy importer. They conflict: leave it off for animated rigs and compare.
- Legacy importer reads curves as baked keys with linear interpolation, and assigns actions to the first matching object, bone or shape key only.

```python
bpy.ops.wm.fbx_import(filepath=path, ignore_leaf_bones=True, use_anim=True)
rig = bpy.context.selected_objects[0]
for a in bpy.data.actions: print(a.name, [s.identifier for s in a.slots], tuple(a.frame_range))
```

## Scale trap (checked)

A rig at object scale 0.01 with location keys in centimetres: after Object > Apply > Scale the keys stayed at 50 and the hips moved to z = 50 m (0.5 m before the apply); bone length became 0.01. Applying a scale after animation exists does not rescale the location curves. Keep the 0.01 scale everywhere, or apply it before any action is attached, or multiply the location curves by the same factor.

## Mixamo downloads

- Mixamo FBX arrives with 0.01 scale on the armature and 100 on the skinned mesh `(single source, 2026 guide)`. Keep both, or fix as above.
- "With Skin" for the first clip, "Without Skin" for the rest; set the download frame rate to the scene's `(single source)`.
- Tick In Place for locomotion the engine will move. Leave it off when you plan to bake root motion from `Hips` onto a root bone (`game-export.md`).
- Import Mixamo - Root Motion (extension, GPL-3.0-or-later, v1.0.4, listed for 4.2 LTS; 5.1 and later marked unsupported in the listing): batch-imports a folder, strips `mixamorig:`, names actions after the files and bakes root motion to a `Root` bone.

## Retarget add-ons: status in December 2026

| Tool | Status | Notes |
|---|---|---|
| Retarget (KBS-DEV, GPL-3.0-or-later) | v5.0.5 (2026-06) and v5.2.0 (2026-08); the listing says Blender 5.0 and newer only | A fork of Expy Kit and AnimAide. Presets: Mixamo, Unreal, VRoid, MMD, DAZ, Auto-Rig Pro. Bind to Active Armature, Bake Constrained Actions, Transfer Root Motion. 5.3 not tried here |
| Rokoko Blender plugin | release 1.4.4: Blender 3.3 to 5.2, "tested up to 5.2" | Retargeting does not need a paid account. Straighten Arms for A-pose rigs. Use Pose: both rigs in the same pose. Feet through the floor or hips stuck: Auto Scale off or Use Pose = Current |
| Expy Kit | last release v0.5.2 (2022); a November 2025 request for a 5.0 update got no reply | Treat as unmaintained on 5.x; Retarget replaces it |
| Auto-Rig Pro Remap | paid; vendor log lists 5.2 fixes in 3.79.x | Zero the skeleton position before an FBX export, or root motion leaks into other clips. FBX export gained a Meters unit option and glTF export Step and Sampling options (3.78.64). |

## Traps

- An action name with a doubled object prefix (`Rig|Rig|take`) or a slot called `OBSlot` means the legacy importer ran.
- A script-made NLA strip picks the first slot whose type fits; an imported action with several slots can play the wrong one: set `st.action_slot`.
- Set the scene frame rate to the clip's before import (`motion-libraries.md`).
