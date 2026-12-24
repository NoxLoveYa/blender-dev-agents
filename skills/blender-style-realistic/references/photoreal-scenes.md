# Photoreal scenes (film, archviz)

Blender 5.3. Thin research area: nothing here comes from a tutorial transcript. Property names and defaults were read
in headless 5.3.1; photographic rules are general practice (marked). Camera, light and compositor depth:
`blender-render`; sky and HDRIs: `blender-environment`, `blender-asset-libraries`.

## 1. Order

1. Units and scale: Scene > Units metric, scale 1.0. Model at real size (a door about 2.0 m, a table top about 0.75 m).
2. Reference photos and a lens: set `cam.lens` and `cam.sensor_width` (36 mm default) to the photo's values.
3. Light first with a neutral grey material on everything; then add real materials.
4. Materials: Principled BSDF with measured colour, varied roughness, small bumps. Perfect is fake: add dust, smudges,
   edge wear, bevels (`ShaderNodeBevel` exists in 5.3, inputs `Radius, Normal`).
5. Displacement for close-up surfaces: `material.displacement_method = "BOTH"` plus a Displacement node; adaptive
   subdivision is no longer experimental in 5.0 (`mod.use_adaptive_subdivision`, `adaptive_space`, `adaptive_pixel_size`
   and `adaptive_object_edge_length` verified on the Subdivision Surface modifier).
6. Render in Cycles with AgX (`render-presets.md`) and `CYCLES_DEFAULT` or the user's own preset (`blender-render/references/cycles.md`), then adjust exposure, not light power.

## 2. Light

- Daylight: Sky Texture `MULTIPLE_SCATTERING` (default) with `sun_elevation` and `sun_rotation`, plus its own sun disc
  (`sun_disc`, `sun_size` default 0.0095 rad). Sky strength is an HDRI-like background, not a camera exposure.
- Interior: windows are the key. In Cycles mark an area light over the window as a portal
  (`light.cycles.is_portal = True`, property verified, noise effect not measured), or use a bigger area light.
- Real-world sizes and distances beat tweaked strengths. A key light close to a face is soft; the same light far away is hard.
- Colour temperature: `light.use_temperature`, `light.temperature` for tungsten (about 3000 K) versus daylight
  (about 6500 K) (photography values, general).

## 3. Camera

- Depth of field helps scale: `cam.dof.use_dof = True`, `focus_object`, `aperture_fstop`. Close-ups and products need it;
  wide environments do not.
- Keep verticals vertical in archviz: use the camera Shift X/Y (`cam.shift_x`, `shift_y`, verified) instead of tilting.

## 4. Noise and time

- Samples, threshold, denoiser: `blender-render/references/cycles.md` (ask first). Fireflies from small bright lights seen through
  glass: widen the light or raise `blur_glossy`. A light portal helps only at a window or door opening.
- Many 4K textures: Texture Cache (5.2) in render properties.

## 5. Checks

- Overlay the render and a reference photo at 50 % opacity: horizon, perspective, key shadow direction.
- Scale check: a door-frame next to a person-size object; the head of a 1.75 m person is about 0.23 m.
- Compare black levels and highlights in AgX against the photo; adjust the look in `view_settings.look` only after exposure.
