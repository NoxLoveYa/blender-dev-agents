# Look-dev loop and lighting for realistic characters

Blender 5.3. The loop is our process; the lighting ladder is from Gleb Alexandrov's EEVEE character lighting video
(chapter list only, no transcript). Defaults were read in headless 5.3.1.

## 1. The loop (every round)

1. Collect references first: 3 to 6 photos of the real subject type, same lens range and lighting you plan to use.
2. Fix the camera and light for the whole test (same focal length, same crop). Change one thing per round.
3. Render the turnaround views plus one close-up of the hardest area (face, hands, hair edge).
4. Put render and reference side by side at the same scale. List the 3 biggest differences, ranked: form and
   proportion first, then light and colour, then surface detail.
5. Fix those three only, re-render, repeat. Stop for owner review after the sculpt, after the shading pass and before
   hair. Same discipline as `lowpoly-character/references/review-loop.md`.
6. Swap to a neutral grey material to judge form and light; switch back to judge shading.

## 2. Lighting ladder (Gleb Alexandrov)

| Level | Setup | Use |
|---|---|---|
| 1 | one studio key light, SSS on | form and skin check |
| 2 | one HDRI | fast realistic base |
| 3 | HDRI plus a second HDRI through the Light Path node (interior) | indoor scenes |
| 4 | HDRI for mood plus studio lights on top | cinematic final |

Check form with level 1 before anything else. Skin that fails under one soft key will not be saved by an HDRI.

## 3. Light and camera defaults (verified)

- Light types `POINT, SUN, SPOT, AREA`; area shapes `SQUARE, RECTANGLE, DISK, ELLIPSE`. Data API default energy 10 W,
  area size 0.25 m. Soft light needs a big source: key size comparable to the subject, close to it.
- Sun default angular diameter 0.0092 rad (0.526 deg), the real sun. Do not blur it for realistic work.
- Colour temperature on lights: `light.use_temperature = True`, `light.temperature` (Kelvin).
- World: Sky Texture `sky_type` in `SINGLE_SCATTERING, MULTIPLE_SCATTERING (default), PREETHAM, HOSEK_WILKIE`;
  props `sun_elevation, sun_rotation, altitude, air_density, aerosol_density, ozone_density, sun_disc`.
- Camera: `lens` 50 mm and `sensor_width` 36 mm by default. Portrait close-ups: 70 to 105 mm; full body: 35 to 50 mm
  (photography convention, not from our sources). Wide lenses distort a face; do not judge a face at 24 mm.
- DOF: `cam.dof.use_dof`, `focus_object` (the eye), `aperture_fstop`. Focus on the nearest eye.
- Cycles light paths: `blur_glossy` and clamping defaults are in `blender-render/references/cycles.md`.

## 4. What to compare

- Skin: SSS red bleed at the terminator, shine on the nose and forehead, no uniform sheen.
- Eyes: one clean reflection, no grey shadow in the iris (`eyes.md`).
- Hair: separation of strands, rim light, no uniform colour (`hair-curves.md`).
- Edges and silhouettes: lens-matched proportions (a model that is fine at 85 mm can look wrong at 35 mm).
- Colour: render in AgX and compare with the reference; use `Khronos PBR Neutral` to check material colours of products
  (`render-presets.md`).
- Noise: judge after denoising, and at 100 % zoom.

## 5. Traps

- Judging in the viewport shading mode instead of a Cycles or EEVEE render: SSS and hair differ.
- Light setup changed together with the material: you cannot tell which fixed the look.
- Reference photos with different lenses, or heavy grading: match the grade (view transform and look) before the shading.
