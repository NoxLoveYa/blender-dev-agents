# Constraints and IK

Checked headless on 5.3.1: constraint type ids, properties and enums below.

## Add a constraint (pose bone)

```python
pb = rig.pose.bones["shin.L"]
c = pb.constraints.new('IK')          # type ids: IK, COPY_ROTATION, COPY_LOCATION, COPY_SCALE, COPY_TRANSFORMS,
                                      # DAMPED_TRACK, STRETCH_TO, TRACK_TO, LIMIT_ROTATION, CHILD_OF, ARMATURE, ...
c.target = rig; c.subtarget = "ik_foot.L"
c.pole_target = rig; c.pole_subtarget = "pole_knee.L"
c.pole_angle = math.radians(-90)      # tune until the knee points forward
c.chain_count = 2                     # shin + thigh; 0 = whole chain (slow, avoid)
c.use_stretch = True                  # IK stretch, off for game deform chains
```

UI: Pose Mode > Properties > Bone Constraints tab > Add Bone Constraint; Pose > Inverse Kinematics > Add IK to Bone (Shift+I) adds an IK constraint and a target bone in one step (menu not run).

## IK recipe for a leg

1. Bones: `thigh.L` -> `shin.L` -> `foot.L`, plus `ik_foot.L` (child of `root`, at the ankle, deform off) and `pole_knee.L` (child of `root`, about 0.5 to 1 m in front of the knee, deform off).
2. IK on `shin.L`: target `ik_foot.L`, pole `pole_knee.L`, chain count 2. Rotate the foot with `ik_foot.L` by adding Copy Rotation on `foot.L` from `ik_foot.L`.
3. Set `pole_angle` (usually -90 or 90 degrees) until the knee bends forward with no flip.
4. Lock IK on the axes a knee cannot use: pose bone `lock_ik_x/y/z` and `ik_min_x`, `ik_max_x` limits (Bone properties > Inverse Kinematics) `(UI path unverified)`.

## Copy constraints for the game rig

| Constraint | Settings that matter | Use |
|---|---|---|
| `COPY_TRANSFORMS` | `target`, `subtarget`, `mix_mode` (`REPLACE`), `owner_space`, `target_space` | Flat-hierarchy game bone follows its control bone, scale included |
| `COPY_LOCATION` + `COPY_ROTATION` | `use_offset`, `target_space`, `owner_space` (`WORLD` or `LOCAL`) | Game bone keeps its own hierarchy; no scale copied |
| `COPY_ROTATION` | `mix_mode` in `REPLACE ADD BEFORE AFTER OFFSET`, `euler_order` | Retarget (`mocap-retarget` in blender-animation) |
| `DAMPED_TRACK`, `STRETCH_TO`, `TRACK_TO` | `head_tail`, `target`; Stretch To also `rest_length`, `volume`, `bulge` | Stretchy limbs, look-at; Stretch To `rest_length` is 0 until the first evaluation, so set it (`blender-animation/references/squash-stretch.md`) |
| `MAINTAIN_VOLUME` | `mode`, `free_axis`, `volume` | Keeps volume under keyed bone scale |
| `ARMATURE` | `targets`, `use_deform_preserve_volume` | Weighted blend of several bone parents for a prop or helper (`blender-animation/references/props-on-characters.md`) |
| `LIMIT_ROTATION` | `use_limit_x/y/z`, `min_x`, `max_x`, `euler_order` | Stop a joint bending the wrong way |

`WORLD` to `WORLD` rotation copy reproduces the target's orientation even when the two bones have different rolls (retarget test, difference 0.0).

## Rules

- Constraints are not exported. Game exports need the result baked (`blender-animation/references/game-export.md`) or sampled by the exporter (glTF `export_force_sampling`, default on).
- IK on deform bones is fine in Blender, but engines get the baked FK result; never ship IK constraints.
- Mute constraints on the game rig only when fixing parents; never mute the control rig (CGDive).
- Keep control bones out of the vertex groups and out of the exported skeleton.
- IK chains longer than 3 bones or `chain_count = 0` are slow and unstable; split long chains with Stretch To or Spline IK.

## Traps

- Knee flips: the pole target sits in line with the chain, or `pole_angle` is off by 180 degrees. Move the pole forward of the knee and retune.
- IK foot slides in the engine: the animation was baked on the control bones instead of the deform bones.
- Rotation mode: IK and Copy Rotation work on quaternion or Euler bones; mixing XYZ and quaternion on one bone confuses baked keys. Use `anim.rotation_mode_convert` (params `mode`, `bake`) to change a keyed bone's mode.
