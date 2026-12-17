# Rigify

Rigify ships with Blender 5.3 (add-on version 0.6.10, `addons_core/rigify`). Checked headless unless marked.

## Steps

1. Enable: Edit > Preferences > Add-ons > Rigify. Headless: `bpy.ops.preferences.addon_enable(module="rigify")` and nothing else; **do not call `bpy.ops.wm.read_factory_settings` afterwards**, it disables the add-on again.
2. Add a meta-rig: Add > Armature > Human (Meta-Rig) (`bpy.ops.object.armature_human_metarig_add()`). Others exist: `armature_basic_human_metarig_add`, `armature_basic_quadruped_metarig_add`, `armature_cat_metarig_add`, `armature_horse_metarig_add`, `armature_wolf_metarig_add`, `armature_bird_metarig_add`, `armature_shark_metarig_add`.
3. Fit the meta-rig to the mesh in Edit Mode: move heads and tails only; keep X-mirror on; keep the rolls (Rigify reads them). Scale the object first, apply it, then fit.
4. Generate: Properties > Armature data (meta-rig active) > Rigify panel > Generate Rig, or `bpy.ops.pose.rigify_generate()` with the meta-rig active. Result: an object named `rig` (name from `meta.data.rigify_rig_basename`, target `meta.data.rigify_target_rig`). Re-generating replaces it.
5. Bind the mesh to `rig` (Ctrl+P > With Automatic Weights, or `ARMATURE_AUTO`). Only deform bones get groups, so the groups come out as `DEF-*` names.

## Sizes (measured)

| Meta-rig | Meta bones | Generated bones | Deform bones | Deform without `DEF-` |
|---|---|---|---|---|
| Human | 159 | 706 | 160 | 0 |
| Basic Human | 29 | 222 | 35 | 0 |

For games start from Basic Human, or delete the face and finger rig types from the full meta-rig before generating. The 160 human deform bones are far above what a low-poly character needs.

Generated bone collections: `Face`, `Torso`, `Torso (Tweak)`, `Fingers`, `Arm.L (IK)`, `Arm.L (FK)`, `Arm.L (Tweak)`, `Leg.L (IK)` ..., `Root`, `ORG`, `MCH`, `DEF`. The `DEF` collection holds every deform bone.

## Deform bones for an engine

All deform bones are named `DEF-*`; limbs have two segments (`DEF-thigh.L`, `DEF-thigh.L.001`) with twist, and torso chains are `DEF-spine`, `DEF-spine.001` ... . Pick one route:

- **glTF direct:** select `rig` and the mesh, export with `export_def_bones=True` (File > Export > glTF 2.0 > Data > Armature > Export Deformation Bones Only). The exporter samples animation, so constraint-driven deform bones should follow the controls `(unverified on a generated Rigify rig; the deform-only drop itself is verified)`. If an animation exports flat, bake first.
- **Game-rig copy** (safest, any exporter): `deform-rig-method.md` duplicates the rig, keeps only `DEF-*` and constrains them to the control rig.
- **FBX:** `use_armature_deform_only=True`, `add_leaf_bones=False`, then bake the action onto the deform bones (Blender StackExchange answer for 4.1: Bake Action with Clear Constraints and Visual Keying, pose data only).

## Traps

- `RuntimeError: Generation has thrown an exception: 'RigifyParameters' object has no attribute 'make_custom_pivot'` means the add-on was not enabled (verified). Enable it first.
- Do not weight to `ORG-` or `MCH-` bones; they are not skin bones. Auto-weights from a Rigify rig skip them already.
- Clear animation data from the meta-rig and from `rig` before duplicating for export, or Rigify logs errors and the scene slows (CGDive, 2021, Blender 2.9 era; the layer numbers in that video are obsolete).
- `anim.rotation_mode_convert` replaces the removed `pose.convert_rotation` workflow in 5.3 notes; both operators exist in 5.3.1, prefer the new one.
- Generating also creates a collection `WGTS_rig` (custom bone shapes) and a text datablock `rig_ui.py`; neither belongs in an export (select only `rig` and the meshes).
- Rigify 5.0 supports action slots in its action and corrective set-ups (corrective set-ups can select two other set-ups): merged PR, not run here.
- Face rigs add dozens of deform bones; Godot and Roblox do not need them for a low-poly character.
