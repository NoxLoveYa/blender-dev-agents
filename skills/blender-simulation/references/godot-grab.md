# Godot 4.8: a grab handle on a skinned model

Example: drag a mascot's cheek while its smile plays. The scripts provide the spring, hit sphere and bone modifier. Your game supplies the weighted rig, input routing and occlusion. For pressure from a moving collider see `references/contact.md`. The two headless fixtures check the solver and a synthetic skeleton; verify the final skin and camera in your scene.

## Wire one region

1. In the source rig, place a deforming leaf bone near the center of the mobile region. Parent it to a stable animated bone. Paint a feathered patch, transferring a share of the parent's weight. Give the leaf a meaningful local Y compression axis. Verify that its neutral transform leaves the skin unchanged. Export the bone and skin weights. On import find the actual `Skeleton3D` and check `find_bone(name) >= 0`, a valid parent, and a non-singular transform. Prefer unit scale.
2. Copy [zone.gd](../scripts/zone.gd) and [handle.gd](../scripts/handle.gd) side by side into the Godot project. In a wrapper or inherited scene, add a `SkeletonModifier3D` child directly under the skeleton, attach `handle.gd` and set `bone_name` to that leaf's imported name. Use one modifier per leaf, influence 1 for matching the analytic hit center. Place after modifiers that move its parent. Keep other writers off this leaf.
3. Set Skeleton3D's `modifier_callback_mode_process` to **Physics**. Align animation playback to physics and keep its time step fixed. The modifier receives the current pose after animation. Do not separately call `tick` every render frame. A callback can have zero delta; reapply the previous offset without advancing time. For manual mode, `advance(dt)` schedules processing; read results on `modification_processed` or `skeleton_updated`. Consecutive manual advances can accumulate before processing.
4. After the first evaluation, use `handle.zone` for picking. With one world unit per meter the example radius is 6 cm and maximum travel is 2.5 cm. Fit them to the patch and camera. `omega` is radians/s, `damping` a ratio in `(0,1]`, `inertia` a multiplier. Use positive finite travel and frequency. These are illustrative controls, not tissue measurements.

## Input adapter

Use the camera's own viewport pixel coordinates. For a `SubViewport` displayed in a UI, map through the displayed content rect, accounting for margins, stretching and camera viewport resolution. Derive rays on press and drag from the current camera. For ordinary perspective or orthographic cameras:

```gdscript
var origin := camera.project_ray_origin(pixel)
var ray := camera.project_ray_normal(pixel).normalized()
var forward := -camera.get_camera_transform().basis.z.normalized()
```

- Start in `_unhandled_input` so sliders and buttons own their presses. Skip invalid, disabled, hidden, off-camera and out-of-range handles. For each eligible `zone`, call `hit_distance(origin, ray)` and discard infinity. Choose the smallest visible entry distance. A sphere around the ray origin returns zero; decide whether that is selectable in a close camera.
- For occlusion, cast against scene blockers and **other** foreground body proxies along that same ray. Reject a hit behind the nearest blocker. Compare ray distances from the same origin. A protruding pick sphere can poke through a thin occluder; tighten it or use an ID/depth pass on the posed surface. Skinned visuals do not automatically update collision meshes. Queue physics queries for the physics tick where required.
- Call `zone.grab(origin, ray, forward)` on the winner. Capture that pointer ID only on success and suspend conflicting orbit controls. The plane through the hit and the center-to-hit offset prevent a snap. While captured call `zone.drag(origin, ray)` on movement. A nearly parallel or backward ray can miss the plane; preserve the last valid goal. Freeze orbit or refresh the ray when the camera moves. Drag stays on the press plane; provide a separate depth gesture if needed.
- Receive matching release and cancellation even over UI or outside the original target, for example in `_input` while captured. Call `zone.release()` and clear capture. Cancel on focus loss, hidden region, input mode change and scene exit. Offer a reset and a reduced-motion option. For a teleport, seek, rig change or discontinuous preset, clear capture and call `handle.rebase()` before the next update. Skip picks until that update. This clears inherited speed and compression. A tick longer than 0.1 s also resets the zone; clear stale capture if `held` becomes false.

## How motion reaches the mesh

`get_bone_global_pose(parent)` is in skeleton space. Multiply by `sk.global_transform` to get the parent frame in world space. Transform the current unsimulated leaf position by that frame. The solver stores world displacement; convert it back with the inverse **parent basis** (a vector has no translation) and add it to the fresh local pose. Reading a previous simulated result as the next anchor adds feedback and drift.

The free target is `-inertia * anchor_acceleration / omega²`, capped to travel. During a grab the target is the held world goal relative to the moving anchor. The solver integrates a damped spring for a constant target over the tick. It limits offset and removes outward speed at the boundary. Release keeps current velocity. Rapidly alternating anchor samples can still chatter; align update rates or filter acceleration. There is no gravity sag in this helper. Author the resting shape or drive a separate gravity-relative correction.

The example ramps `pressure` toward one while held and zero after release. It shortens local Y by up to 12% and multiplies each perpendicular scale by `1/sqrt(y)`. This gives the isolated scale matrix determinant one. Skin weights, neighboring bones and clipping can still change mesh volume. If the pivot, axis or silhouette is wrong, set `squeeze = false` and map `zone.pressure` to a sculpted corrective via `find_blend_shape_by_name` and `set_blend_shape_value` on the **MeshInstance3D**. Check the index first. Compose animation, customization and contact once per target and keep a single writer.

## Sliders and animated surfaces

A shape key can move the surface without moving its bone. Calibrate a small table of center offsets, radius and clearance in parent space at default and endpoints. Blend the offsets with the same normalized weights as the surface, then check the mixed preset. For a higher fidelity anchor use a fixed source triangle with barycentric coordinates, evaluated with the current morphs and skeletal pose **before** the simulated leaf offset. Guard against topology changes and stale mesh indices.

The example assumes the leaf origin follows its patch. For a changing pick center, use the calibrated point for `zone.tick` and keep the original bone position as the base for applying displacement. A pick correction alone does not move the squeeze pivot. Refit the rig or prefer a corrective if the pivot drifts. Updating size while held can shift the target abruptly; rebase on a preset jump, and separate gradual morph motion from the acceleration used for inertia if it causes kicks. A rebase invalidates picking until a valid pose arrives. The first moving sample establishes speed without an acceleration impulse. A missing bone or singular parent transform disables the handle for that update.

Debug with a drawn anchor, pick sphere, target, displaced center and velocity. Compare these with the **actual skin** at full and partial weights. Imported animations may overwrite sliders; check the same controls with playback on and off.
