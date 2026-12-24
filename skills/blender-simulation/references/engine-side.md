# Secondary motion in the engine

These chain settings come from engine docs, plugin pages and sample metadata. For an interactive patch with a tested Godot 4.8 modifier, see `references/godot-grab.md`. For a game, pick baked (`spring-bones.md`) or engine-simulated per chain.

## Baked or engine

| | Baked in the clip | Simulated in the engine |
|---|---|---|
| Looks the same every play | yes | no, reacts to speed, turns, hits |
| Works with any blend or ragdoll | no, baked wiggle fights a blend | yes |
| Cost | none (keys) | per-frame solve |
| Use for | cutscenes, trailers, a fixed loop | gameplay hair, tails, capes, body-part jiggle |

**Never ship both on one chain**: keep the spring bones at rest in the exported clip, or exclude them from the clip, when the engine simulates them.

## What Blender must supply

- A bone chain per soft part: unbranched, parent first, no scale, names that say what they are (`hair.back.1`, `tail.2`, `breast.L`), deform on, weights smooth (`blender-rigging`).
- A chain root on a bone that animates (head, spine, hips); the end bone short, or an extension the engine adds.
- Collider volumes are authored in the engine (sphere, capsule, plane) on body bones; note their positions from Blender (`blender-scripting/references/measure-and-check.md`).
- Rest pose clean; export with `export_def_bones=True` (the chain is deform bones) (`blender-export`).

## Godot 4.4 and later: `SpringBoneSimulator3D`

- A `SkeletonModifier3D` child of `Skeleton3D` (class added in 4.4). Per chain (settings entry): root bone, end bone, stiffness, drag, gravity and gravity direction, radius, rotation axis (X, Y, Z or all), centre (world, node or bone: moving the character does not count as bone motion when the skeleton is the centre).
- It wiggles hair, cloth and tails and **returns toward the original pose**. A non-zero gravity means it never fully returns (docs). Chains must not branch (no Y shape).
- A chain whose end bone equals the root needs the end bone extended (`extend_end_bone`) to wiggle. Per-joint values come from a `Curve`, or switch on individual configuration.
- Collisions: `SpringBoneCollisionSphere3D`, `...Capsule3D`, `...Plane3D`, children of the simulator, optionally tied to a bone (`bone_name`, `position_offset`). A collision that is not a child does nothing.
- Do not scale the skeleton or the simulator. Call `reset()` after `AnimationPlayer.play()` without a fade or when the character teleports.
- `external_force` and `mutable_bone_axes` are in the stable (4.8) docs. Drag: the greater the value the more wiggle is suppressed.
- Our baker's frequency and damping ratio are not Godot's stiffness and drag: tune in the engine by eye.

## VRM, Unity

VirtualCast's Seed-san sample has nine hair and wire chains, seven capsule colliders, one sphere and two collider groups. Only the longer hair tail and wire reference groups. Check which chains can actually reach an obstacle before assigning every collider to every chain. These are counts from the sample metadata, not simulation measurements.

- **VRM 1.0** `VRMC_springBone`: per joint `stiffness`, `dragForce`, `gravityPower`, `gravityDir`, `hitRadius`, plus sphere and capsule collider groups. Godot's simulator is adapted from it. UniVRM runs it in Unity (MIT; it also works on non-VRM rigs: stiffness 1, gravity 0, drag 0.4 are its defaults).
- **UnityChanSpringBone** (MIT) and **Automatic-DynamicBone** (MIT) are free; **Magica Cloth 2** is a paid Asset Store package (BoneCloth for chains, BoneSpring for localised spring motion such as a chest, MeshCloth for meshes; Unity 2022.3+; one licence per developer; no redistribution). A frequent cause of "it does not move" is Animator culling: use Always Animate while testing.

## Unreal

- **AnimDynamics** node in the Animation Blueprint: built in, light, single bodies or chains with box constraints, linear and angular springs and planar or spherical limits. Bodies are boxes used for inertia only: collision is not calculated, the constraints do the limiting. Chain mode: Bound Bone is the top, Chain End the bottom; Box Extents and Local Joint Offset set the body and its pivot (an offset of 0 means nothing swings). Angular Damping Override defaults to 0.7 and lower values have no effect. One node covers one bone or one continuous chain; chains cost much more than single bodies (Epic docs UE 4.27 and 5.9, not run).
- **KawaiiPhysics** plugin (free; versions per Unreal release, 5.3 to 5.9 on v1.22.x): one node, root bone, limits (sphere, capsule, plane, box), keeps bone length, aimed at hair, skirts and breasts. Start with stiffness near 0.05 and damping 0.1 to 0.3 (its FAQ).
- Sockets from Blender: `SOCKET_` names (`blender-export/references/unreal.md`).

## Roblox

Roblox documents no cloth simulation, though joints and parts can be physically simulated (Creator Hub). No native spring bones: the sourced answer is a script that drives `Motor6D.C0` offsets each frame (research, `(single source)`), or Roblox Bones in R15 avatars `(not researched)`. A baked clip plays as a normal animation (`blender-export/references/roblox.md`).

## Sources

- https://docs.godotengine.org/en/4.4/classes/class_springbonesimulator3d.html and https://docs.godotengine.org/en/4.4/classes/class_springbonecollision3d.html (Godot).
- https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_springBone-1.0/README.md (VRM 1.0 spring bone spec).
- https://github.com/unity3d-jp/UnityChanSpringBone, https://assetstore.unity.com/packages/tools/physics/magica-cloth-2-242307, https://magicasoft.jp/en/mc2_about/ (Unity).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprint-animdynamics-in-unreal-engine, https://dev.epicgames.com/documentation/en-us/unreal-engine/animdynamics?application_version=4.27 and https://github.com/pafuhana1213/KawaiiPhysics (Unreal).
- https://create.roblox.com/docs/onboarding/artists (Roblox).
- https://zenn.dev/unitychan/articles/a4fb924659526c (VRMSpringBone and Magica settings notes, Japanese).
