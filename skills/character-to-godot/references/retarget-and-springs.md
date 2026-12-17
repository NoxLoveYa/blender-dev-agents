# Godot: humanoid retargeting and spring bones

Engine facts from the Godot 4.8 (stable) class and tutorial pages and the 4.4 spring-bone page; nothing here was run in Godot. Blender side: `blender-rigging/references/humanoid-bone-profiles.md`, `blender-simulation/references/engine-side.md`.

## Retargeting by bone map

- Godot animations are bone transform tracks addressed by node path, so animations do not transfer just because bone names match: the bone rests must match too. A glTF from Blender carries the bones' edit-bone orientation as the rest rotation; a glTF from Maya often has none.
- In the advanced scene import, select the `Skeleton3D`, create a `BoneMap` and a `SkeletonProfile` (`SkeletonProfileHumanoid`: 56 bones, root `Root`, scale base bone `Hips`). Auto-mapping runs when the profile is set and uses bone-name pattern matching, so common English names help. Missing, duplicate or wrongly parented mappings show in magenta or red; the import still runs.
- **Rest Fixer** options: Apply Node Transforms (fixes a skeleton that has a node transform, for example from an export without applied transforms); Normalize Position Tracks (scales position tracks by the scale base bone's height, stored as `motion_scale`, so models of different heights do not slip); Overwrite Axis (rewrites each bone rest to the profile's reference pose; the most important option for sharing, but it can ruin a model whose own rest matters); Fix Silhouette (pulls the model toward the reference T-pose; cannot fix a very different silhouette or bone roll; needed for A-pose models, with a `filter` array for bones such as feet that should stay).
- **Remove Tracks** (Except Bone Transform, Unimportant Positions, Unmapped Bones): recommended when importing an `AnimationLibrary` to share; turn them off when importing a scene, or animated accessories may stop moving.
- Profile reference pose: T-pose, facing +Z, no node transform, +Y from parent to child joint, +X rotation bends the joint like a contracting muscle.

## SpringBoneSimulator3D (4.4 and later)

- A `SkeletonModifier3D` for hair, cloth and tails that returns toward the original pose (unlike `PhysicalBoneSimulator3D`). One setting entry = one chain from a root bone to an end bone; Y-shaped chains are not supported.
- Per chain: stiffness, drag (the greater the value the more wiggle is suppressed), gravity and gravity direction, radius, rotation axis, each with a damping `Curve` over the chain; switch on `individual_config` to set values per joint.
- Collisions are `SpringBoneCollision3D` children of the simulator (a collision that is not a child does nothing); a chain can use all child collisions or an include or exclude list.
- Centre: world origin, a node, or a bone. With the skeleton as centre, moving the character through the world does not count as bone motion.
- A skeleton or simulator with scale will not behave: keep both at scale 1.
- Call `reset()` after `AnimationPlayer.play()` without a fade, or when the character teleports, so the solver does not start violently.
- Stable docs list `external_force` (wind or anti-gravity, a constant force on the bones) and `mutable_bone_axes` (true reads the bone axis from the pose every frame; false caches it from the rest and ignores pose position changes made earlier).
- Never ship baked wiggle keys and the simulator on the same chain.

## Sources

- https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html
- https://docs.godotengine.org/en/stable/classes/class_skeletonprofilehumanoid.html
- https://docs.godotengine.org/en/stable/classes/class_springbonesimulator3d.html
