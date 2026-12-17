# Camera details: DoF settings, cuts, fix to camera, world-space copy

Property and operator names checked on Blender 5.3.1 headless. UI behaviour and keys come from the 5.3 manual and release notes and were not run. Rigs, shake, rack focus and baking: `camera-animation.md`; lens table: `blender-render/references/camera.md`.

## Depth of field

| Setting | Property | Notes |
|---|---|---|
| Focus object | `cam.dof.focus_object` and `focus_subtarget` (a bone of an armature focus object) | When set, the UI turns Focus Distance off. Cannot be keyed: key the target's motion instead (`camera-animation.md`) |
| Focus distance | `cam.dof.focus_distance` | Depth Picker: hover the field, press E, click a point in the 3D Viewport (manual) |
| Aperture | `aperture_fstop`, `aperture_blades`, `aperture_rotation`, `aperture_ratio` | Blades: 3 is the lowest that makes a polygon bokeh; ratio below 1 stretches the bokeh one way (anamorphic), above 1 the other (manual) |
| EEVEE sampling | `scene.eevee.bokeh_max_size`, `bokeh_overblur`, `use_bokeh_jittered` (label Jitter Camera), `bokeh_neighbor_max`, `bokeh_threshold` | Max Size is in pixels and lower is faster; 0 turns off the post-process blur only, not the sample-based path. Jitter Camera can change the sample count (manual) |

DoF does not export to engines (`camera-animation.md`).

## Cuts with markers

- `bpy.ops.marker.camera_bind` binds the selected camera to the marker at the current frame (Timeline: Ctrl+B, manual). Scripted binding: `scene.timeline_markers.new(name, frame=f).camera = cam`.
- 5.2 and 5.3 notes: `[` and `]` in the marker region select markers left or right of the playhead; "Make Markers Local" became "Convert to Pose Markers" (operator `action.markers_make_local` exists, new label not checked); local markers are now "pose markers". Markers can be batch-renamed in 5.3 (release note).

## Fix to Camera

`bpy.ops.object.fix_to_camera(use_location, use_rotation, use_scale)` keys the object so it stays fixed relative to the camera (a lens flare card, an HUD plane); `bpy.ops.object.delete_fix_to_camera_keys` removes those keys. The 5.3 notes say it now also covers focal length, field of view and shift X and Y, and that Fix to Scene adds extra keys so a stepped scene looks smooth from the camera; the extra keys can be deleted later `(release note, not run)`.

## Copy and paste world-space animation (5.3)

3D Viewport sidebar > Animation tab: copy a selection's world-space motion and paste it onto other objects or bones, for several at once. Operators `bpy.ops.anim.world_space_copy(range_mode, start, end)` and `anim.world_space_paste`. The preview range is the copy range, falling back to the scene range. Constrained objects and bones are not supported yet: bake first (`props-on-characters.md`). Copy Global Transform is built in since 5.0 (`object.copy_global_transform`, `object.paste_transform(method, bake_step, use_mirror, mirror_axis_loc, mirror_axis_rot, use_relative)`; the add-on is gone).
