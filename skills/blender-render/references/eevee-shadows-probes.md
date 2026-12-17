# EEVEE ray tracing choices, shadows, light probes (5.3)

Property names below were read in Blender 5.3.1. Behaviour notes come from the 5.2 and 5.3 manual pages and release notes linked at the end. Defaults and starting values are in `eevee.md`.

## Ray tracing methods and options

- `scene.eevee.ray_tracing_method`: `PROBE` shows as "Light Probe", `SCREEN` as "Screen-Trace" (enum verified). Screen-Trace traces against the screen depth buffer and falls back to light probes when a ray leaves the view; Light Probe needs probes you place yourself.
- Screen Tracing: precision (`screen_trace_quality`), thickness (`screen_trace_thickness`), Backface (`use_backface_hit`: back-face hits count as valid, which cuts light leaks in screen-space GI) and Radiance Scale (`backface_radiance_scale`, how much front-face light is reused for back-face hits). All on `scene.eevee.ray_tracing_options`.
- Denoising: Spatial Reuse (`denoise_spatial`), Temporal Accumulation (`denoise_temporal`: removes fireflies but biases colour), Bilateral Filter (`denoise_bilateral`).
- Fast GI Approximation is the cheaper, less noisy fallback for high-roughness surfaces; `trace_max_roughness` decides which surfaces use real tracing.
- 5.2 overhaul: Far Thickness was removed and the AO and Fast GI looks changed, so re-tune thickness on older scenes that look wrong.

## Shadows (virtual shadow maps)

- EEVEE uses Virtual Shadow Mapping together with Shadow Map Raytracing; the scene controls are `shadow_ray_count`, `shadow_step_count`, `shadow_resolution_scale`, `shadow_pool_size` and `use_shadow_jitter_viewport`.
- Per light: `use_shadow_jitter` gives soft shadows by jittering; it is expensive, cannot be cached and cuts the light leaks large lights cause. `shadow_jitter_overblur` blurs further and is not physically correct. `shadow_filter_radius` is a PCF blur: values above 1 px raise leak risk. `shadow_maximum_resolution` and `use_absolute_resolution` set the shadow detail limit.
- "Shadow buffer full": raise the Shadow Pool Size (`shadow_pool_size`) or a light's resolution limit, or turn shadow casting off on some lights.

## Light probes

- Types (`bpy.data.lightprobes.new(name, type)`): `SPHERE`, `PLANE`, `VOLUME` (verified). They are EEVEE only and supply lighting when ray tracing is off.
- A **Volume** probe (irradiance volume) stores diffuse light only, is static, and must be baked (`bpy.ops.object.lightprobe_cache_bake`; free with `lightprobe_cache_free`). The bake lives in the object data. Objects outside a baked volume take the world's diffuse light.
- Volume probe properties (verified): `intensity`, `resolution_x/y/z`, `capture_distance`, `bake_samples`, `normal_bias`, `view_bias`, `facing_bias`, `surface_bias`, `escape_bias`, `capture_world`, `capture_indirect`, `capture_emission`, `clamp_direct`, `clamp_indirect`. Normal Bias and Facing Bias reduce leaks; an Intensity other than 1 is not physically correct. In larger scenes use several volumes at different detail and align them with room shapes; avoid resolution in empty space.
- Light camera visibility: a light can be hidden from camera rays (`object.visible_camera`, 5.2).

Sources: https://docs.blender.org/manual/en/latest/render/eevee/render_settings/raytracing.html , https://docs.blender.org/manual/en/dev/render/eevee/light_settings.html , https://docs.blender.org/manual/en/5.2/render/eevee/light_probes/volume.html , https://developer.blender.org/docs/release_notes/5.2/eevee/ .
