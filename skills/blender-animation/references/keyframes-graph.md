# Keyframes, interpolation, Graph Editor

Verified headless on 5.3.1 unless marked. Hotkeys and menu paths are the 5.x defaults from the manual and memory.

## Frame rate and range

```python
sc = bpy.context.scene
sc.render.fps = 30; sc.render.fps_base = 1.0      # seconds = frames / (fps / fps_base)
sc.frame_start = 1; sc.frame_end = 24
```

Set both before keying. Output Properties > Format > Frame Rate is the same value. 23.98 means `fps = 24`, `fps_base = 1.001`.

## Insert keys

- Viewport: I over the 3D view keys the channels in Preferences > Animation > Default Key Channels; K opens the keying-set menu; Alt+I deletes keys. Hover a property and press I to key one field.
- Auto Keying: the record dot in the Timeline.
- Python (creates the action and a slot automatically in 5.x):

```python
pb = rig.pose.bones["thigh.L"]; pb.rotation_mode = 'XYZ'
pb.rotation_euler.x = math.radians(30)
pb.keyframe_insert("rotation_euler", index=0, frame=1)     # new action 'RigAction', slot 'OBRig'
```

Data API with explicit control (`actions-nla.md` has the slot setup): `channelbag.fcurves.new(data_path, index=0, group_name="thigh.L")` then `fc.keyframe_points.insert(frame, value, options={'FAST'})` and `fc.update()` once after a batch (`FAST` skips the handle recalculation).

## Interpolation, handles, easing

| Property | Values (checked) | Notes |
|---|---|---|
| `kp.interpolation` | `CONSTANT LINEAR BEZIER SINE QUAD CUBIC QUART QUINT EXPO CIRC BACK BOUNCE ELASTIC` | `BEZIER` default; `CONSTANT` = stepped |
| `kp.handle_left_type` / `handle_right_type` | `FREE ALIGNED VECTOR AUTO AUTO_CLAMPED` | `AUTO_CLAMPED` default; stops overshoot |
| `kp.easing` | `AUTO EASE_IN EASE_OUT EASE_IN_OUT` | only for the non-Bezier easing curves |
| `kp.type` | `KEYFRAME BREAKDOWN MOVING_HOLD EXTREME JITTER GENERATED` | `BREAKDOWN` marks in-betweens, `EXTREME` marks key poses |
| `fc.extrapolation` | `CONSTANT LINEAR` | before and after the keys |

UI: select keys, T in the Dope Sheet or Graph Editor sets interpolation; V sets handle type; Shift+E sets extrapolation. Operators exist: `graph.interpolation_type`, `graph.handle_type`, `graph.easing_type`, `graph.extrapolation_type`, `graph.clean`, `graph.decimate`, `graph.sample`, `graph.bake_keys`, `action.interpolation_type`, `action.clean` (params `threshold`, `channels`); they need an animation editor context, so script the data API headless instead.

## Dope Sheet vs Graph Editor

- **Dope Sheet** (Animation workspace): timing. Move, copy and scale keys across channels; Action Editor mode lists the active action; Shape Key Editor mode keys shape keys. G moves, S scales time around the cursor, Shift+D duplicates, Ctrl+Tab toggles to the Graph Editor.
- **Graph Editor:** spacing. Curve slope = speed. Flat tangents hold a pose; steep = fast. Home frames all curves; N sidebar shows the active key's value and handles; Normalize (sidebar > View) lets you read small-range channels.
- **Timeline:** playback range, auto-key, jump to keys (Up / Down arrows).

## F-curve modifiers

Motion on twos (Stepped modifier, `frame_step`, `frame_offset = 1` holds frames 1-2, 3-4): `blender-npr/references/halftone-and-stepped.md`. Type list: `NULL GENERATOR FNGENERATOR ENVELOPE CYCLES NOISE LIMITS STEPPED SMOOTH`. Modifiers are Blender-side; bake before export if an engine must see the result `(not tested through each exporter)`. Common fields: `use_restricted_range` with `frame_start` / `frame_end`, `blend_in`, `blend_out`, `use_influence` / `influence`. Operators: `graph.fmodifier_add(type, only_active)`, `fmodifier_copy`, `fmodifier_paste(only_active, replace)`.

- **Order.** The manual says a stack runs top to bottom, Cycles must be first and cannot be combined with Smooth, and Smooth must be first. `fc.modifiers.new` does not enforce any of it (SMOOTH then CYCLES, NOISE then CYCLES were accepted), so add Cycles or Smooth first yourself.
- **Cycles** (`mode_before`, `mode_after` in `NONE REPEAT REPEAT_OFFSET MIRROR`; `cycles_before`, `cycles_after` counts, 0 = endless). `REPEAT_OFFSET` on keys 0 to 1 over frames 1 to 10 read 2.0 at frame 19 and 3.0 at frame 28: a walk's forward travel without more keys. With Repeat or Repeat with Offset on both ends and default options, Auto Bezier handles become cycle-aware and Cycle-Aware Keying follows the loop (manual 5.3, not run); that beats copying the first key to the last frame.
- **Smooth (Gaussian)**, new in 5.1: `sigma` (default 0.33), `filter_width` (default 6), non-destructive. A 1.0 zigzag curve read 0.305 at sigma 3, width 6. Use it on noisy mocap before reaching for destructive Clean or Decimate. The destructive tools: Key > Smooth > Smooth (Gaussian) `graph.gaussian_smooth(factor, sigma, filter_width)`, Smooth (Legacy) `graph.smooth`, Butterworth Smooth `graph.butterworth_smooth(cutoff_frequency, filter_order, samples_per_frame, blend, blend_in_out)` (menu path from the manual).
- **Noise.** Measured with `depth` 0, `scale` 5, `strength` 1 on a flat curve at 0: REPLACE gave -0.22 to 0.38 (centred), ADD gave 0.29 to 0.88, SUBTRACT -0.88 to -0.29. ADD and SUBTRACT are **not centred**: they shift the curve by about half the strength. For a shake that must stay on the pose, use REPLACE on a zero curve or offset `offset`. Manual ranges: Replace -0.5 to 0.5, the others 0 to 1. `scale` is frames per wave (larger = slower), `strength` the height.
- **Stepped:** `frame_step`, `frame_offset`; `use_frame_start` and `use_frame_end` are off by default.
- Handle smoothing: `fc.auto_smoothing = 'CONT_ACCEL'` (UI: F-Curve panel, Continuous Acceleration) suits limited animation with few keys; the default `NONE` keeps Auto Clamped handles. Discrete properties (booleans, menus) always show stepped curves (manual 5.2).
- Preference `edit.use_keyframe_insert_available` ("Only Insert Available") is **on** by default in 5.3.1 (the 5.2 release note states only the default). What it changes for the I key was not run: if a fresh bone gets no key, check this switch.

## Timing and spacing rules of thumb

- Heavier = slower ease in and out; lighter = snappier. Overshoot sparingly with `BACK` or `ELASTIC`.
- Key on every 2 to 4 frames for hand-keyed loops, fewer for slow moves; let interpolation do the rest.
- Mark key poses `EXTREME` and in-betweens `BREAKDOWN` so cleanup and mirroring tools can find them.
- Cleaning noisy mocap: `action.clean` with `threshold` 0.001 to 0.01; check the pose after (merges too much and the foot slides).

## Traps

- `action.fcurves` no longer exists (5.0). Old scripts using `action.fcurves.new` fail with `AttributeError`.
- A bone evaluates only the channels of its `rotation_mode` (`QUATERNION` is the default for pose bones): Euler keys on a quaternion bone do nothing `(behaviour from the manual, not run)`. Set the mode first, or convert with `anim.rotation_mode_convert` (params `mode`, `bake`).
- Euler gimbal flips show as a 360 degree spin between two keys: apply the Euler Discontinuity Filter (Graph Editor > Key > Discontinuity (Euler) Filter) `(path unverified)` or key quaternions.
- Keys outside the action's manual frame range are not exported: a clip keyed 1, 13, 25 with range 1 to 24 came back as 1 to 24 (glTF).

## Learn more

- *Graph Editor* chapter of the free 3D Animation course (bouncing ball: isolate a channel, fix a loop, scale handles), Blender Studio, https://studio.blender.org/training/blender-fundamentals-45-lts/blender-5-2-graph-editor, beginner, free.
