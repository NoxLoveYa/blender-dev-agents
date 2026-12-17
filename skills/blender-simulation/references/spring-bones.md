# Spring and jiggle bones

Checked headless on 5.3.1 unless marked. Game target: bake to keys for cutscenes, or let the engine simulate (`engine-side.md`). Render target: live add-on or baked keys. Rig basics: `blender-rigging`.

## What and where

A spring bone chain (hair, tail, cape, scarf, antenna) and **body-part jiggle** (breast, belly, cheek, upper arm) use one technique: a small chain or single short bone below the body bone, weighted to the soft region, whose tail is pulled by a damped spring toward where the animated parent puts it. It is cheap, loops, bakes to keys and has an engine twin, so it beats cloth or soft body for characters.

- Body-part bones: `breast.L`, `breast.R`, `belly`, `cheek.L`, `cheek.R` as children of `chest`, `hips`, `head`, pointing outward, 5 to 10 cm long, deform on. Weight the soft region 1.0 to the jiggle bone, falling off smoothly into the parent (`blender-rigging/references/weights.md`).
- The visible jiggle is bone length x angle: on 8 cm bones a 15 cm hip drop gave only 4.6 mm of tail travel, the tip of a 3 x 30 cm tail chain moved 13 cm. Raise the amplitude with a longer lever, a softer spring (lower frequency, lower damping ratio) or stronger motion; do not exaggerate past the style.
- Chains: no branches (Godot's simulator does not support Y-shaped chains). Keep chains short (2 to 4 bones), roots on the body, bones ordered parent first, no scale on bones.
- Rest pose: keys on the spring bones must be absolute rotations; clear the pose before the bake.

## A spring baker, no add-on (checked)

Models each bone's tail as a point mass on a damped spring toward the tail the animated parent would give it (the model Godot and VRM use), keeps the bone length, aims the bone at the point and keys `rotation_quaternion`. Parameters in physical units: `freq` Hz, `zeta` damping ratio (0.1 bouncy, 1 no overshoot).

```python
def bake_springs(arm, bones, f0, f1, freq=3.0, zeta=0.25, gravity=(0, 0, 0), preroll_cycles=2, substeps=8):
    sc = bpy.context.scene; dt = 1.0 / (sc.render.fps / sc.render.fps_base) / substeps
    w = 2 * math.pi * freq; k, c, g = w * w, 2 * zeta * w, Vector(gravity)
    pbs = [arm.pose.bones[n] for n in bones]                    # parents first
    for pb in pbs: pb.rotation_mode = 'QUATERNION'
    state = {}
    # warm-up cycles run f0..f1-1 (f1 repeats f0 in a loop); the keyed pass runs f0..f1
    plan = [(c_, f) for c_ in range(preroll_cycles) for f in range(f0, f1)] + [(preroll_cycles, f) for f in range(f0, f1 + 1)]
    for cyc, f in plan:
        sc.frame_set(f)
        for pb in pbs: pb.rotation_quaternion = (1, 0, 0, 0)
        bpy.context.view_layer.update()
        for pb in pbs:
            head = arm.matrix_world @ pb.head; target = arm.matrix_world @ pb.tail; length = (target - head).length
            P, V = state.get(pb.name, (target.copy(), Vector()))
            for _ in range(substeps):
                V = V + (k * (target - P) - c * V + g) * dt
                P = head + (P + V * dt - head).normalized() * length     # integrate, keep the length
            state[pb.name] = (P, V)
            R = (arm.matrix_world @ pb.matrix).to_3x3().normalized()
            q = (target - head).normalized().rotation_difference((P - head).normalized())
            pb.rotation_quaternion = (R.inverted() @ q.to_matrix() @ R).to_quaternion()
            bpy.context.view_layer.update()                             # children read this pose
            if cyc == preroll_cycles: pb.keyframe_insert("rotation_quaternion", frame=f)

bake_springs(arm, ["breast.L", "breast.R"], 1, 49, freq=5.0, zeta=0.15)
bake_springs(arm, ["tail.1", "tail.2", "tail.3"], 1, 49, freq=2.5, zeta=0.3, gravity=(0, 0, -4.0))
```

Test (49-frame loop, hips drop 15 cm and chest twist): tail tip moved 0.129 m off the unsprung pose, bone lengths stayed 0.300 m, first key = last key (seam 0.00000 thanks to the two warm-up cycles), and a glTF export re-imported matched joint positions to 0.00000 m at five frames. Without warm-up the first frames start at rest and the loop seam shows. Run each chain separately when stiffness differs.

## Wiggle Bones add-on (free, GPL-3.0+)

Wiggle Bones 1.1.2 (Hans_Xwh, a refactor of Wiggle 2; the listing says Blender 4.5+, the README 5.0+) loaded and ran headless on 5.3.1 (loaded from a folder, not through the extension installer). Wiggle 2: RTX Edition 2.4.2 (min 4.2) is the other listing `(not run)`.

- Enable: `scene.wiggle.enable = True`; per pose bone `pb.wiggle.tail = True` (or `.head` for a translation spring `(not run)`); settings `mass, stiff, damp, stretch, gravity, chain, wind` (used mass 1, stiff 400, damp 8, gravity 1). Live: step the frames in order with `scene.frame_set`; tail.3 moved 0.148 m off the unsprung tail.
- Bake: Bake Wiggle (`bpy.ops.wiggle.bake()`, armature active, Pose Mode) selects the wiggle bones only and makes a new action `WiggleAction` holding location, rotation and scale of **those bones**; the hand-keyed action stays separate. For one action with everything, bake visually while stepping:

```python
opts = anim_utils.BakeOptions(only_selected=False, do_pose=True, do_object=False, do_visual_keying=True,
    do_constraint_clear=False, do_parents_clear=False, do_clean=False, do_location=True, do_rotation=True,
    do_scale=False, do_bbone=False, do_custom_props=False)
act = anim_utils.bake_action(arm, action=None, frames=range(1, 50), bake_options=opts)    # hips, root and tails; tip error 0.00000
```

Then turn `scene.wiggle.enable` off: the keys carry the motion. Add-ons change with Blender: re-test before a shot (`blender-addons`). Solvers, pinning and the other add-ons: `spring-addon-compare.md`.

## Export

Baked clips are ordinary rotation keys: glTF wrote `rotation` channels with 49 samples per joint (static translation and scale channels collapsed to 2). To use engine springs instead, keep the spring bones at rest in the exported clip and set the chain up in the engine (`engine-side.md`); never ship baked wiggle and engine wiggle together.

## Learn more

- *Wiggle Bones*, Hans_Xwh, https://extensions.blender.org/add-ons/wiggle-bones/, add-on, free.
- *SpringBoneSimulator3D*, Godot 4.4 docs, https://docs.godotengine.org/en/4.4/classes/class_springbonesimulator3d.html, reference, free.
