# Rigid body: setup and bake to keys

Checked headless on 5.3.1. Render target: the live cached simulation. Game target: bake to keys, then export like any animation (`bake-for-export.md`).

## Setup

```python
bpy.context.view_layer.objects.active = ground
bpy.ops.rigidbody.world_add()                                  # sc.rigidbody_world
for ob, typ in ((ground, 'PASSIVE'), (crate, 'ACTIVE')):
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        bpy.ops.rigidbody.object_add(type=typ)
crate.rigid_body.friction = 0.6; crate.rigid_body.restitution = 0.3
```

UI (labels from memory): Physics tab > Rigid Body, or Object > Rigid Body > Add Active / Add Passive. Properties (checked): `type, mass, friction, restitution, kinematic, collision_shape, enabled, linear_damping, angular_damping`. `kinematic` is the Animated checkbox: tick it on an object whose keys must drive the physics (a door, a platform), or the keys are ignored. Constraints (hinge, slider, spring, motor and others) are separate objects with a Rigid Body Constraint; key their influence to release a joint.

Test: a crate dropped from z 2.0 settled at z 0.350 on a ground slab (top 0.1 plus half the 0.5 crate).

## Bake to keyframes (headless: use the script)

Object > Rigid Body > Bake To Keyframes works in the GUI. **Headless it fails** (`bpy.ops.rigidbody.bake_to_keyframes` stops at "keyframe_insert_by_name.poll() failed, context is incorrect"). The same recipe in the data API:

```python
mats = {}
sc.frame_set(1)
for f in range(1, 49):                                      # run from the first frame, in order
    sc.frame_set(f); mats[f] = crate.matrix_world.copy()
with bpy.context.temp_override(object=crate, active_object=crate, selected_objects=[crate]):
    bpy.ops.rigidbody.object_remove()                       # leave the simulation before keying
crate.rotation_mode = 'QUATERNION'
for f in range(1, 49):
    crate.location = mats[f].to_translation(); crate.rotation_quaternion = mats[f].to_quaternion()
    crate.keyframe_insert("location", frame=f); crate.keyframe_insert("rotation_quaternion", frame=f)
```

Result: 7 F-curves of 48 keys, no rigid body left, and frames 1, 20 and 48 read in any order gave z 0.350 at the end (deterministic). glTF export of the crate wrote `translation` and `rotation` with 48 samples each.

- The Blender operator also flips a quaternion to the sign nearest the previous frame, drops keys that change less than 0.0001 and sets LINEAR interpolation (read from `bl_operators/rigidbody.py`); the recipe above does none of that, so thin long clips yourself.
- Several objects: collect all matrices in the same pass, then key. Parented objects need the parent-space conversion the operator does (`matrix_parent_inverse.inverted() @ parent.matrix_world.inverted() @ mat`).
- Fracture and wall destruction (Cell Fracture add-on) produce hundreds of bodies: bake them and export meshes with animation only for a cutscene; in a game use the engine's physics instead (`engine-side.md`).

## Traps (general behaviour, not tested)

- Starting the sim from a frame other than the world's start frame gives a different result; reset to `frame_start` first.
- Overlapping or intersecting shapes at frame 1 explode. Use a collision shape that fits (box, convex hull) and a margin; mesh shapes are slow.
- Physics ignores a passive object's keys unless `kinematic` is on.
- Changing the cache range or settings after a bake needs Delete Bake (`ptcache.free_bake`) first.

## Learn more

- *Simulate Real-World Physics in Blender (5.2 LTS)*, Kenny Phases, CG Cookie, https://www.cgcookie.com/courses/core-5-2-fundamentals-of-physics, paid (rigid bodies and all eight constraints, baking to keyframes).
