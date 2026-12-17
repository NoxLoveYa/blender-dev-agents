# Props on characters

Checked headless on 5.3.1 unless marked. Prop modelling and origins: `blender-props`. Engine sockets: `character-to-godot` (Socket mounts), `character-to-roblox` (accessories, Tool), `blender-export/references/unreal.md`.

## Pick a method

| Need | Method |
|---|---|
| Prop stays in one hand | Parent to bone: Ctrl+P > Bone, or `ob.parent_type = 'BONE'; ob.parent_bone = "hand.R"` |
| Prop changes hands, is picked up or dropped | Child Of constraint with keyed influence (below) |
| Move animation between objects or bones in world space | Sidebar > Animation, copy and paste world-space transform (Copy Global Transform, built in since 5.0; 5.3 notes) |
| One-click pickup and drop | Dynamic Parent (free, 2.1.0, Blender 5.0+), Parent & Drop (paid) `(not run)` |

**Parent to bone puts the child's origin at the bone's tail** by default, not its head (bone head z 1.0, tail z 2.0: the prop sat at z 2.0). 5.2 added a slider: `ob.parent_bone_head_tail_factor` (0 head, 1 tail, default 1.0; checked 0.0 gave z 1.0, 0.5 gave 1.5, 1.0 gave 2.0). Set it to 0 for a prop on a hold bone, or use a socket bone whose tail is the grip, or offset `location`. Held weapons, shields and the hand-hold bone: `weapon-grips.md`.

## Child Of without a pop (checked)

The constraint gives `world = parent_world @ inverse @ basis`. To keep the prop where it is at frame F when a new parent takes over: `inverse = parent_world(F)^-1 @ W @ basis^-1` (W = the prop's world matrix just before). Pickup (10), hand A to B (20), put down (30):

```python
def grab(prop, frame, bone, name):
    at(frame); W = prop.matrix_world.copy(); B = prop.matrix_basis.copy()      # at() = frame_set + view_layer.update
    c = prop.constraints.new('CHILD_OF'); c.name = name; c.target = arm; c.subtarget = bone; c.influence = 0.0
    c.inverse_matrix = (arm.matrix_world @ arm.pose.bones[bone].matrix).inverted() @ W @ B.inverted()
    c.keyframe_insert("influence", frame=max(1, frame - 1)); c.influence = 1.0; c.keyframe_insert("influence", frame=frame)
    return c

def let_go(prop, c, frame):                   # old constraint off, basis keyed to the world pose so the prop stays put
    at(frame); W = prop.matrix_world.copy(); old = prop.matrix_basis.copy()
    c.influence = 1.0; c.keyframe_insert("influence", frame=frame - 1)
    prop.matrix_basis = old; [prop.keyframe_insert(p, frame=frame - 1) for p in ("location", "rotation_euler", "scale")]
    c.influence = 0.0; c.keyframe_insert("influence", frame=frame)
    prop.matrix_basis = W; [prop.keyframe_insert(p, frame=frame) for p in ("location", "rotation_euler", "scale")]
# then set every influence, location, rotation and scale key CONSTANT (set_interp in a loop over the channelbag)
```

Hand-over = `let_go(prop, cA, 20)` then `grab(prop, 20, "hand.B", "Grab B")`. Result at each switch frame: position error 0.000000 m, rotation 0.000000 rad, no drift after the drop. Set Inverse alone at the hand-over (basis left at its old value) would have thrown the prop 0.46 m.

UI route for the same job: at frame F, Object > Apply > Visual Transform (`object.visual_transform_apply`, bakes the constraint result into the basis), key the old influence 1 at F-1 and 0 at F, key Location, Rotation, Scale at F-1 and F, add the second Child Of, pick the bone, press Set Inverse, key its influence 0 at F-1 and 1 at F. Set the new keys CONSTANT or the prop slides. `constraint.childof_set_inverse(constraint=name, owner='OBJECT')` and `childof_clear_inverse` ran headless under `temp_override(object=..., constraint=...)`. Menu path from memory `(unverified)`. Set Inverse and Clear Inverse affect the stored matrix only; do them before moving the target.

## Child Of details (checked)

- A Child Of made by script starts with `set_inverse_pending = True`: the first evaluation stores an inverse so the prop stays where it is. Assigning `c.inverse_matrix` (as `grab()` does) clears the flag (False after the assignment), so your matrix is not overwritten.
- Per-channel following: `use_location_x/y/z`, `use_rotation_x/y/z`, `use_scale_x/y/z`. With rotation off on all three axes the prop stayed at rotation 0 while the bone twisted 90 degrees; with `use_location_y` off the prop ignored the bone's Y. Use it to keep a hat level or a shoulder bag upright.
- Child Of cannot follow a connected bone chain (head to tail) `(unverified)`. For a weighted blend of several bones use the Armature constraint (`ARMATURE`, `targets`, `use_deform_preserve_volume`).
- Copy a constraint stack to other objects: Ctrl+L > Copy Constraints, `bpy.ops.object.make_links_data(type='CONSTRAINTS')` (5.2 notes; `CONSTRAINTS` is in the checked enum, test copied `COPY_LOCATION` and `TRACK_TO`); on bones `pose.constraints_copy`.
- Geometry Attribute constraint (5.0, `GEOMETRY_ATTRIBUTE`; `target`, `attribute_name`, `domain`, `data_type`, `sample_index`, `mix_loc`, `mix_rot`, `mix_scl`): reads a vector, quaternion or matrix attribute from geometry onto a transform, a route from a geometry-nodes simulation to a bone `(properties checked, evaluation not run)`.

## Two-handed prop (checked)

The right hand holds the prop (Child Of to a socket bone). Parent an empty `grip.L` to the prop at the second grip; give the left forearm an IK constraint (`chain_count = 2`) targeting it. The left hand stayed on the grip (distance 0.0000 m at frames 1, 7, 13, 19, 25) while the right hand moved. The grip must be within arm reach and the IK chain needs a slight rest bend (`character-craft.md`).

## Sockets and export (checked)

A non-deform **socket bone** at the grip, with the prop (or an Empty) parented to it. glTF node tree after export, `export_def_bones` True or False:

```text
root > spine > hand.R > socket.R > Rifle [mesh]
root > spine > hat_socket                          (an Empty parented to the spine bone)
```

The socket bone survived `export_def_bones=True` because something hangs on it. Prop origin at the grip, transforms applied. Engine side: Godot reads the joint as a `BoneAttachment3D` target (`character-to-godot`), Roblox maps sockets to Attachments (`character-to-roblox/references/r15-avatar.md`), Unreal uses `SOCKET_` names (`blender-export/references/unreal.md`).

## Animate both

- The prop gets its own action: Child Of influence plus basis keys, one slot, named for the clip (`rifle-reload`). The character's clip and the prop's clip share the same frame range.
- **Engines cannot read Child Of influence.** Either bake (below) or, better, reparent in the engine at the pickup frame and export only the prop's local motion (a magazine sliding in the rifle).
- Bake to plain world keys (checked: constraints left 0, world error 0.000000 m over 7 frames):

```python
opts = anim_utils.BakeOptions(only_selected=False, do_pose=False, do_object=True, do_visual_keying=True,
    do_constraint_clear=True, do_parents_clear=False, do_clean=False, do_location=True, do_rotation=True,
    do_scale=False, do_bbone=False, do_custom_props=False)
anim_utils.bake_action(prop, action=None, frames=range(1, 41), bake_options=opts).name = "prop-baked"
```

Baked world keys detach the prop from the hand: right for a cutscene, wrong for gameplay.

## Learn more

- *Parent to a bone and swap parents (Child Of)*, Blender manual, https://docs.blender.org/manual/en/latest/animation/constraints/relationship/child_of.html, reference, free.
- *Dynamic Parent*, RomanVolodin, https://extensions.blender.org/add-ons/dynamic-parent/, add-on, free.
