# Camera animation

Checked headless on 5.3.1 unless marked. Lens table, aiming and DoF settings: `blender-render/references/camera.md`. Turntable code: `blender-render/references/output-and-batch.md`.

## Rig as constraints (checked)

Three empties deep: **Dolly** (moves and aims) -> **Shake** (noise) -> **Cam**.

```python
dolly = bpy.data.objects.new("Dolly", None); sc.collection.objects.link(dolly)
fp = dolly.constraints.new('FOLLOW_PATH'); fp.target = path_obj
fp.use_fixed_location = True; fp.use_curve_follow = False       # offset_factor 0..1 = start..end
fp.offset_factor = 0.0; fp.keyframe_insert("offset_factor", frame=1)
fp.offset_factor = 1.0; fp.keyframe_insert("offset_factor", frame=120)
tt = dolly.constraints.new('TRACK_TO'); tt.target = aim              # Follow Path first, Track To under it
tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
shake = bpy.data.objects.new("Shake", None); sc.collection.objects.link(shake); shake.parent = dolly
cam.parent = shake
```

Result: the camera ran x -6, -0.08, 6 over frames 1, 60, 120 and looked within 0.018 rad of the aim with shake on.

- **Track To replaces the camera's own rotation** (rotation (0.5, 0.5, 0.5) vs 0 gave a 0.000 rad difference). Keys or Noise on a Track To camera's rotation vanish: shake a child empty, as above.
- Constant speed along the path: set the offset keys to LINEAR (`blender-animation/references/keyframes-graph.md`); Bezier eases in and out. Raise the curve's `resolution_u` if the path looks faceted (one video says up to 64, single source).
- Roll: key the aim's rotation with Track To `use_target_z = True` (one video, not run).
- Build the rig around the origin; a camera placed away from it can behave oddly (one video, single source).
- Hand-keyed cameras: key `location` and `rotation_euler`, set the keys LINEAR for dolly moves, Bezier for pans.

## Shake: Noise F-curve modifier (checked)

```python
for i in range(3):                                             # the modifier needs a curve: two keys at 0
    shake.keyframe_insert("rotation_euler", index=i, frame=1); shake.keyframe_insert("rotation_euler", index=i, frame=120)
for fc in [f for f in channelbag(shake).fcurves if f.data_path == "rotation_euler"]:
    for scale, strength in ((18.0, 0.02), (5.0, 0.008)):       # fine tremor + slow drift
        m = fc.modifiers.new('NOISE'); m.blend_type = 'ADD'
        m.scale = scale; m.strength = strength; m.depth = 0
        m.phase = 3.7 * (fc.array_index + 1) + scale           # a different phase per axis or X, Y, Z move in lockstep
```

Measured: per-axis range 0.012 to 0.014 rad, largest step 0.002 rad per frame. `scale` = frames per wave (bigger = slower), `strength` in radians for rotation. `blend_type`: `REPLACE ADD SUBTRACT MULTIPLY`; 5.x also has `use_legacy_noise`. Two layers read as handheld; keep position noise tiny (near objects swing more). Noise cannot be keyed and is Blender-only: bake before export. Noise in ADD mode is not centred (it lifts a curve by about half its strength, `keyframes-graph.md`): the two layers above lift each axis by roughly 0.016 rad (1 degree, estimated from the measured ranges), and a larger strength drifts the aim further. Camera Shakify (free add-on, recorded real handheld takes) is another route `(not run)`.

## Focus and DoF (checked)

`cam.dof` has `use_dof, focus_object, focus_subtarget, focus_distance, aperture_fstop, aperture_blades, aperture_rotation, aperture_ratio`. Focus Object wins over Focus Distance.

- `focus_object` **cannot be keyed** ("property not animatable"). Rack focus by keying `focus_distance` (6 m at frame 40 to 3 m at 60 read 4.5 at 50), or key the empty that is the focus object.
- Focus on the eyes. f/2.8 for portraits, f/8+ for nearly sharp. Eevee needs `eevee.bokeh_max_size` for big blur.
- DoF does not export: rebuild it in the engine (`blender-export/references/render-vs-game.md`).

## Cuts: markers (checked)

```python
for name, frame, c in (("A", 1, camA), ("B", 61, camB), ("A2", 100, camA)):
    sc.timeline_markers.new(name, frame=frame).camera = c
# scene.camera read: frame 60 -> A, 61 -> B, 99 -> B, 100 -> A
```

UI: select the camera, hover the Timeline, Ctrl+B (Marker > Bind Camera to Markers). Put a marker on the first frame too, and look at frames N-1, N, N+1 of every cut. A cut has no blend: for a smooth change move one camera instead.

## Shot language for trailers and showcases

Starting values, no source: hold a shot 2 to 4 s, cut on a move, vary lens between shots.

| Shot | Lens | Move |
|---|---|---|
| Establishing | 24 mm | high, slow push or crane |
| Hero reveal | 35 mm | low angle, push in over 3 s |
| Detail insert | 85 to 135 mm | still or slow drift, shallow DoF |
| Action | 24 to 35 mm | stronger Noise layer, quick pan |
| Orbit | 35 to 50 mm | Follow Path circle, Track To the subject |
| Character showcase | 50 to 85 mm | turntable 120 frames (24 fps = 5 s), then a push to the face |

Dolly zoom: keep distance/lens constant: `d2 = d1 * f2 / f1` (6 m at 35 mm to 14.57 m at 85 mm kept the subject width at 6.17 m). Key `lens` and the dolly distance together, both LINEAR.

## Add Camera Rigs (extension, free, GPL-3.0+)

Add > Camera > Dolly, Crane or 2D Camera Rig (v1.9.2, min Blender 4.2). Bones: `Root`, `Camera`, `Camera_Offset`, `Aim`; the Crane rig adds height and arm-length sliders that scale bones on Y (the manual names the sliders, not the bones: read the bone names in the rig). The `Camera` bone tracks `Aim`, a "Tracking (Aim Lock)" slider switches that on or off, and focal distance, f-stop and focal length are custom properties on the camera bone, so they animate inside the armature (manual 4.1). Sidebar > Item > Camera Rig: Set DOF to Aim, Dolly Zoom, Shift To Pivot (turntable), Swap Lens, Add Marker and Bind. Loaded outside the extension system, `object.build_camera_rig` failed on a preferences lookup, so the build is `(unverified)` on 5.3; install it normally (`blender-addons/references/install.md`). Without it the constraint rig above does the same.

## Bake and export (checked)

```python
opts = anim_utils.BakeOptions(only_selected=False, do_pose=False, do_object=True, do_visual_keying=True,
    do_constraint_clear=False, do_parents_clear=True, do_clean=False, do_location=True, do_rotation=True,
    do_scale=False, do_bbone=False, do_custom_props=False)
anim_utils.bake_action(cam, action=None, frames=range(1, 121), bake_options=opts).name = "cam-shot"
```

The camera lost its parent and constraints and matched the rig (error 0.000000 at 5 frames). glTF with `export_cameras=True, export_animation_mode='ACTIVE_ACTIONS'` wrote `translation` and `rotation` channels; a keyed `lens` only exported with `export_pointer_animation=True` (`KHR_animation_pointer`, path `/cameras/0/perspective/yfov`), and whether an engine reads it is `(unverified)`. Otherwise key FOV in the engine. Clear the markers before baking one camera.

## Learn more

- *Animate Cameras like a Pro*, CG Boost, https://www.youtube.com/watch?v=COwENnPwWJ8, beginner, free (Follow Path + Track To rig).
- *Take Your Blender Camera Animation to the Next Level*, Florin Flammer, https://www.blendernation.com/2023/09/21/4-methods-to-take-your-blender-camera-animation-to-the-next-level/, beginner, free.
- *Basic Camera Movement & Cinematography*, Blender Studio Motion Graphics, https://studio.blender.org/training/motion-graphics, free intro, paid rest.
