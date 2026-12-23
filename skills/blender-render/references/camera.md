# Cameras (5.3)

Properties ran in headless 5.3.1. `scene.camera` must be set or nothing renders (`bpy.ops.render.render` raises "Cannot render, no camera").

## Lens, sensor, field of view

Default sensor is 36 mm wide, `sensor_fit='AUTO'` (the sensor size applies to the longer image side). Horizontal field of view = 2 x atan(36 / (2 x lens)); set it either way (`cam.lens` in mm or `cam.angle` in radians, `lens_unit='FOV'` shows degrees).

| `cam.lens` | Horizontal FOV | Use |
|---|---|---|
| 14 | 104.3 deg | interiors, extreme wide (distorts edges) |
| 24 | 73.7 deg | environments, rooms |
| 35 | 54.4 deg | game-like scene shots, general |
| 50 | 39.6 deg | neutral, full-body character |
| 85 | 23.9 deg | portraits, character busts, flattering faces |
| 135 | 15.2 deg | product close-ups, compressed perspective |

Close and wide stretches faces and props; long and far flattens them. For a game mock-up, copy the project's in-game FOV instead of choosing a lens.

## Orthographic and isometric

`cam.type = 'ORTHO'`, `cam.ortho_scale` (width in metres of the larger image side). No perspective: used for review sheets, tile and pixel-art renders, UI icons.

- True isometric: rotation X 54.736 deg (atan of sqrt 2), Y 0, Z 45 deg.
- Game 2:1 pixel isometric: elevation 26.565 deg, so rotation X = 63.435 deg, Z = 45 deg (computed, so a tile edge climbs 1 px per 2 px across).
- Pixel-exact output: resolution a whole multiple of the target, `render.filter_size = 0.0`, texture interpolation `'Closest'`, view `Standard`.

## Panoramic

`cam.type = 'PANO'` with `cam.panorama_type` (`EQUIRECTANGULAR`, `FISHEYE_EQUISOLID`, `MIRRORBALL`, `CENTRAL_CYLINDRICAL`, ...). Eevee supports it from 5.3 without DoF or raytracing (5.3 notes); Cycles has always supported it.

## Aiming and framing

```python
import bpy
subject = bpy.data.objects["Suzanne"]                # whatever the camera should look at
cam_obj = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.scene.collection.objects.link(cam_obj)
cam_obj.location = (0, -6, 2.5)
c = cam_obj.constraints.new("TRACK_TO")          # keeps the subject centred
c.target = subject; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
bpy.context.scene.camera = cam_obj
```

- A Track To constraint does not change `rotation_euler`: read `matrix_world` (after `view_layer.update()`) if you need the real rotation.
- `cam_obj.camera_fit_coords(depsgraph, [x, y, z, x, y, z, ...])` returns `(location, scale)` that fits flat world coordinates in frame: assign `location` for a perspective camera, `scale` to `ortho_scale` for an ortho one. Check with a small render before trusting.
- `bpy_extras.object_utils.world_to_camera_view(scene, cam_obj, point)` gives (x, y, depth) in 0..1 frame coordinates: use it to assert a subject is inside the frame (`0 < x < 1`).
- Rule of thumb (not tested here): characters fill 70 to 85 % of the frame height with headroom; a three-quarter view sits 30 to 45 deg off front, camera near chest height.
- Clipping: `cam.clip_start` (0.1), `clip_end` (1000). Tiny props need `clip_start` 0.01; huge terrains need a larger `clip_end`.
- Shift: `cam.shift_x`, `shift_y` frame without tilting (architecture). Guides: `show_composition_thirds`, `show_passepartout`, `passepartout_alpha`.
- Several cameras: `scene.timeline_markers.new("A", frame=1).camera = cam_obj` switches camera at that frame.

## Depth of field

```python
cam = bpy.context.scene.camera.data
cam.dof.use_dof = True
cam.dof.focus_object = subject          # or focus_distance in metres
cam.dof.aperture_fstop = 2.8            # lower = blurrier; 8+ is nearly sharp
cam.dof.aperture_blades = 6             # bokeh shape; 0 = round
```

Eevee also needs `eevee.bokeh_max_size` for large blur. Stylised and low-poly renders usually keep DoF off; product and portrait renders use f/2.8 to f/5.6. Focus on the eyes, not the chest.

## Resolution and aspect

`render.resolution_x`, `resolution_y`, `resolution_percentage` (50 for previews), `pixel_aspect_x/y` (1). Common: 1920x1080 stills, 1080x1080 icons and thumbnails, 512x512 asset previews, 320x240 or 640x480 for PSX looks. Preview at 50 %, final at 100 %: the framing stays identical, only the pixel count changes.

## Traps

- Camera inside geometry, or `clip_start` larger than the subject distance: blank render.
- Scripted moves leave `matrix_world` stale until `bpy.context.view_layer.update()`.
- Before a long render, check the framing with a Workbench render at `resolution_percentage = 25` through `scene.camera`.

Moving cameras (rigs, shake, focus pulls, cuts, turntables, baking a camera for export): `blender-animation/references/camera-animation.md`.
