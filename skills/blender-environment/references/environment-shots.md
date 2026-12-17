# Environment shots: camera, depth, light, grade

Render engines, presets, denoising, compositor: `blender-render`. Style looks: `blender-style-lexicon`.

## Camera (5.3.1 identifiers)

```python
cam = bpy.data.cameras.new("EnvCam")
cam.lens = 35; cam.sensor_width = 36.0; cam.clip_start = 0.1; cam.clip_end = 1000
cam.dof.use_dof = True; cam.dof.focus_distance = 12.0; cam.dof.aperture_fstop = 8.0   # also focus_object
```

Defaults: `lens` 50, `sensor_width` 36, `clip_end` 1000, `dof.aperture_fstop` 2.8, `focus_distance` 10. `type` `PERSP`, `ORTHO`, `PANO`; `sensor_fit` `AUTO`, `HORIZONTAL`, `VERTICAL`.

| Look | Lens (mm, starting values) | Eye height |
|---|---|---|
| Wide landscape, environment showcase | 18 to 28 | 1.6 m or a low angle 0.5 m |
| Natural, game-like | 30 to 40 | 1.7 m |
| Compressed distant layers (mountains, fog) | 70 to 135 | any |
| Isometric / HD-2D diorama | orthographic or 85+ with tilt-shift | high angle |
| PS1 / N64 | 30 to 45 on a low resolution render | game eye height |

Camera shift (`shift_y`) keeps verticals straight for architecture instead of tilting up.

## Composition

- Rule of thirds for the focal object and the horizon (horizon on the upper or lower third, not the middle).
- Three depth layers: foreground frame (rock, branch, a close-up prop, slightly out of focus), mid-ground subject, background (mountains, sky) with haze.
- Leading lines (paths, rivers, walls) to the focal point; a scale cue (a figure or door) near the subject.
- Value structure: three or four tones read at a glance; test by desaturating the render (compositor Hue Saturation Value with Saturation 0, or an image editor).
- Silhouettes against the sky for rocks and ruins; keep the sky quiet behind a busy subject.
- Check at the final aspect ratio (`scene.render.resolution_x/y`, default 1920 x 1080); game screenshots 16:9; cinematic 2.39:1 by cropping.
- Retro styles: render small (PS1 320 x 240) and upscale with nearest; do not use depth of field.

## Light and mood

- Time of day first (`sky-atmosphere.md`): sun elevation and colour set everything else.
- One key (sun), one fill (sky), optional rim. Add a fake bounce (a large dim area light from below) for EEVEE.
- Shadows define form: grazing sun (low elevation) shows relief on rocks and terrain.
- Atmospheric perspective via fog or mist: 3 to 4 distance bands read as depth.
- Overcast: no sun disc (`sun_disc False`), strong sky, soft shadows; moody, good for toon and painted looks.

## Depth of field

Use sparingly for stylised looks; macro or diorama scenes benefit. `cam.dof.focus_object` follows a target; `aperture_fstop` lower = blurrier. Focus on the subject, not the horizon. Cycles and EEVEE both support it; EEVEE's quality depends on samples.

## Colour management and grade (verified settable values)

```python
vs = scene.view_settings
vs.view_transform = 'AgX'        # also 'Standard', 'Khronos PBR Neutral', 'Filmic', 'Raw'
vs.look = 'AgX - Punchy'         # also 'None'
vs.exposure = 0.0; vs.gamma = 1.0
```

- AgX is the default since 4.0: it desaturates very bright colours and can shift hues; use Standard for flat or cel styles and anything where exact palette colours matter (lexicon, forum opinion; test a frame).
- Khronos PBR Neutral keeps product and game-asset colours; Filmic is the older look.
- Look names depend on the OCIO view transform; `'AgX - Base contrast'` was rejected in 5.3.1 while `'AgX - Punchy'` and `'None'` were accepted. Read the valid looks with `vs.bl_rna.properties['look'].enum_items` after setting `view_transform` (a headless session listed only `NONE` before that, so check in the live session).
- Grade in the compositor (Glare, Color Balance, and the bundled essentials node groups Bloom, Vignette, Film Grain, Chromatic Aberration, present in the 5.3.1 asset files); `blender-render` covers it.
- Film Transparent (`scene.render.film_transparent`) for renders over a painted sky.

## Review loop

1. Render at 25% size, EEVEE, 32 samples (or Cycles with 64 and denoise).
2. Compare with the reference: horizon, value structure, colour temperature, scale cue.
3. List the three biggest differences, fix, re-render. Final: full resolution, correct engine, saved with a version number.
4. Check the numbers against the target ranges: tris, instance count, materials, render time (gaps reported).

## Traps

- Horizon in the middle with nothing in the foreground: flat.
- Lens too wide on a close subject: distortion; step back and zoom.
- Fog applied to everything equally: no depth. Use distance falloff.
- Mixed colour temperatures (a blue sky and an orange sun, but orange shadows).
- Grading in AgX for a flat-colour style: washed out; use Standard.
- Judging a shot in the viewport: render it.
