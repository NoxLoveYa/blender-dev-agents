# Mocap and retargeting

Retargeting = playing a clip made for rig A on rig B. Constraint code verified headless on 5.3.1 (different bone rolls, rotation difference 0.0). Mixamo and add-on facts come from search results and are marked.

## Import

- **FBX (Mixamo, most libraries):** `bpy.ops.wm.fbx_import(filepath=..., use_anim=True, ignore_leaf_bones=True, global_scale=1.0)` is the 5.0+ importer; `import_scene.fbx` is the legacy one. Parameters, action and slot names, scale trap: `mixamo-fbx-import.md`. Rename the imported action.
- **BVH (the bundled `io_anim_bvh` add-on):** `bpy.ops.import_anim.bvh(target='ARMATURE', global_scale, frame_start, use_fps_scale, update_scene_fps, update_scene_duration, use_cyclic, rotate_mode, axis_forward, axis_up)`; `rotate_mode` includes `QUATERNION`, `NATIVE` and the Euler orders. Since 5.0 the BVH and legacy FBX importers always name the action slot "Slot" (5.0 notes).
- **glTF:** `bpy.ops.import_scene.gltf`; clips become actions named after the glTF animations. Use `disable_bone_shape=True` to skip the helper bone-shape object.

Check scale after import: the character height must match your rig (`dimensions.z`), and the armature object scale should be 1.

## Mixamo specifics

- Free with an Adobe account; licence, formats and the other libraries: `motion-libraries.md`.
- Bones are `mixamorig:Hips`, `Spine`, `Spine1`, `Spine2`, `Neck`, `Head`, `LeftShoulder`, `LeftArm`, `LeftForeArm`, `LeftHand`, `LeftUpLeg`, `LeftLeg`, `LeftFoot`, `LeftToeBase` and the right side `Right...` (names from memory).
- Motion is on `Hips` (no root bone). "In Place" versions remove travel. Armature scale 0.01 on import: `mixamo-fbx-import.md`.
- For better results upload your character to Mixamo so its auto-rig matches your proportions (suggested by retarget guides in the search results), or retarget onto your own rig.

## Retarget by constraints and bake (verified)

Works when both rigs rest in the **same pose** (T-pose to T-pose); bone rolls and names may differ, because the rotation is copied in world space.

```python
from bpy_extras import anim_utils
def retarget(src, dst, bonemap, f0, f1, loc_bones=()):
    """bonemap {dst_bone: src_bone}; loc_bones copy world location too (usually the hips)."""
    for d, s in bonemap.items():
        pb = dst.pose.bones[d]
        c = pb.constraints.new('COPY_ROTATION'); c.target = src; c.subtarget = s
        c.target_space = 'WORLD'; c.owner_space = 'WORLD'
        if d in loc_bones:
            l = pb.constraints.new('COPY_LOCATION'); l.target = src; l.subtarget = s
            l.target_space = 'WORLD'; l.owner_space = 'WORLD'
    opts = anim_utils.BakeOptions(only_selected=False, do_pose=True, do_object=False, do_visual_keying=True,
        do_constraint_clear=True, do_parents_clear=False, do_clean=True, do_location=True, do_rotation=True,
        do_scale=False, do_bbone=False, do_custom_props=False)
    return anim_utils.bake_action(dst, action=None, frames=range(f0, f1 + 1), bake_options=opts)

act = retarget(src, dst, {"DEF-hips": "mixamorig:Hips", "DEF-thigh.L": "mixamorig:LeftUpLeg"}, 1, 25, loc_bones=("DEF-hips",))
act.name = "walk-loop"
```

Steps: 1. match both rigs' rest poses (edit the target's pose and apply, or the source's). 2. Build the bone map (keep a table, one row per bone). 3. Retarget over the source's frame range. 4. Remove the constraints (the bake did), check `loop_seam`, fix hips height, rename, set fake user and range, push to NLA (`actions-nla.md`).

Limits: a hips **location** copy is only right when both rigs have the same leg length; scale the hips curve by the leg-length ratio, or key a separate root. Feet slide when proportions differ: add foot IK and re-bake. Fingers and twist bones need their own map rows or are left at rest.

## Add-ons (when constraints are not enough)

| Tool | Cost | Notes |
|---|---|---|
| Retarget (KBS-DEV) on extensions.blender.org | free | Presets for Mixamo, Unreal, VRoid, MMD, DAZ, Auto-Rig Pro; listing says Blender 5.0 and newer; 5.3 not tried here |
| Rokoko Blender plugin | retargeting needs no paid account | Release 1.4.4 is "tested up to 5.2"; 5.3 not tried |
| Auto-Rig Pro Remap | in the paid ARP package | Maps by bone names and rest orientation; changelog mentions 5.2 fixes |
| Expy Kit | free | Unmaintained since 2022; use Retarget |

Status details and ARP export warnings: `mixamo-fbx-import.md`.

## Engine-side retargeting

Godot (BoneMap + SkeletonProfileHumanoid import), Unity Humanoid avatars and Unreal's IK Retargeter retarget at import, so the Blender rig only needs a standard humanoid layout and a clean T-pose. Cheaper than baking per character when many characters share clips `(engine features from memory, not checked)`.

## Traps

- Different rest poses (A vs T): arms end up rotated; fix the rest pose first.
- Quaternion vs Euler on source and target: the bake normalises it, but do not mix hand keys and baked keys in one action.
- Copy Rotation with `LOCAL` spaces only works when the rolls match; use `WORLD` otherwise.
- Cleaning (`do_clean=True`) can remove small foot-plant keys; compare before and after.
- A retargeted loop is rarely a perfect loop: run `loop_seam` and blend the last frames into the first.
