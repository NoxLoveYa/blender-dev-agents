# Armature basics

Verified in 5.3.1 headless. Menu paths and hotkeys are the 5.x defaults from the manual and memory, not run.

## Bone roles

| Role | Deform | Example names | Goes to the engine |
|---|---|---|---|
| Deform (skin) | on | `hips`, `thigh.L`, Rigify `DEF-thigh.L` | yes |
| Control (animator) | off | `ik_foot.L`, `fk_arm.R`, `root` widget | no |
| Mechanism / helper | off | Rigify `MCH-*`, `pole_knee.L` | no |
| Original / org | off (Rigify sets some on) | Rigify `ORG-*` | no |
| Socket (attachment) | off | `HatSocket`, `RightGrip` | yes, if the engine mounts props (glTF `export_def_bones=False` keeps them) |

## Build by hand

Shift+A > Armature > Single Bone, Tab for Edit Mode, then:

- E extrudes a bone from the tail (a child, connected). Shift+E extrudes with X-mirror.
- Ctrl+P > Keep Offset / Connected parents; Alt+P clears.
- N panel > Item: Roll, Head, Tail. Armature > Bone Roll > Recalculate Roll (Shift+N) aligns the roll to an axis.
- Armature > Symmetrize mirrors `.L` to `.R` (needs `.L` / `.R` or `_L` / `_R` names). Armature > Names > Auto-Name Left/Right fixes names.
- Ctrl+Tab toggles Pose Mode; R / G / S pose a bone; Alt+G, Alt+R, Alt+S clear.

- 5.2 added Armature > Duplicate and Rename (`bpy.ops.armature.duplicate_rename(do_flip_names, search, replace)`, checked): duplicates the selected bones with a name search and replace, so no `.001` suffixes. `bpy.ops.armature.bone_primitive_add(name, space, align, length, use_deform)` has those options in its redo panel, so controls can be added with Deform off. Menu location from the 5.2 notes, not run.

Rules: spine chain Z up, limb bones along their length, roll so the bend axis matches (knee and elbow rotate on local X). Keep heads and tails on the joint, not beside it.

## Build as code

```python
ad = bpy.data.armatures.new("Rig"); rig = bpy.data.objects.new("Rig", ad)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
b = ad.edit_bones.new("hips"); b.head = (0, 0, 1.0); b.tail = (0, 0, 1.2); b.use_deform = True
c = ad.edit_bones.new("spine"); c.head = b.tail; c.tail = (0, 0, 1.6); c.parent = b; c.use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')   # edit_bones exist only in Edit Mode
```

`edit_bones` works only in Edit Mode; `ad.bones` and `rig.pose.bones` in Object and Pose Mode. Bone properties checked: `use_deform`, `use_connect`, `inherit_scale` (`'FULL'` default), `use_inherit_rotation`, `roll` (edit bones), `envelope_distance`, `bbone_segments`. Pose bones: `rotation_mode` (`QUATERNION` default, plus Euler orders and `AXIS_ANGLE`), `lock_location`, `lock_rotation`, `lock_scale`, `constraints`, `custom_shape`.

## Bone collections (4.0+)

```python
col = ad.collections.new("DEF")            # armature data, not the object
col.assign(ad.bones["hips"])               # also: col.unassign(bone)
col.is_visible = False                     # hide a collection
[c.name for c in ad.collections_all]       # includes nested ones; ad.collections is the top level
bone.collections                           # collections one bone belongs to
```

UI: Properties > Armature (Object Data) > Bone Collections; M moves selected bones to a collection (`bpy.ops.armature.collection_assign` exists). Suggested split: `DEF`, `CTRL`, `MCH`, `SOCKETS`. Hide `CTRL` before an export-by-selection check.

## Rest pose and pose

- `ad.pose_position` is `'POSE'` or `'REST'`. Use `'REST'` to measure the bind pose without clearing keys.
- Pose > Apply > Apply Pose as Rest Pose (`bpy.ops.pose.armature_apply`) makes the current pose the new rest; re-bind or re-weight if the mesh was bound in the old rest.
- Clear all: Pose Mode, A, Alt+G, Alt+R, Alt+S (`bpy.ops.pose.transforms_clear`).

## Traps

- Bones with zero length are deleted on leaving Edit Mode (unverified); give every bone a length of at least 0.01 m.
- Auto-generated names (`Bone.001`) reach the engine and break retargets; rename before skinning.
- `use_connect` forces the head onto the parent tail and moves it; set the head first, then connect.
- Non-uniform scale on a parent bone shears children in the engine; keep deform bones at scale 1.
- Parent deform bones to deform bones. glTF `export_def_bones=True` dropped a non-deform `root` and `hips` became the skeleton root; a non-deform bone between two deform bones is not covered by that test, so use the game-rig copy (`deform-rig-method.md`) when the chain has one.
