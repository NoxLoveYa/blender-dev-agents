# Eevee (5.3)

Engine id `BLENDER_EEVEE`. All paths below are on `scene` and ran in headless 5.3.1. Panel names are the manual's (Properties > Render tab). Values marked "start" are my starting points, tuned on a test scene, not rules.

## Settings map

| Panel (Render tab) | Property | Default | Start: preview / final |
|---|---|---|---|
| Sampling > Viewport > Samples | `eevee.taa_samples` | 16 | 16 / - |
| Sampling > Render > Samples | `eevee.taa_render_samples` | 64 | - / 128 |
| Sampling > Viewport > Temporal Reprojection | `eevee.use_taa_reprojection` | True | True |
| Sampling > Render > Time Limit | `eevee.time_limit` (s, 0 = off) | 0 | 0 |
| Sampling > Shadows > Rays | `eevee.shadow_ray_count` | 1 | 1 / 2 |
| Sampling > Shadows > Steps | `eevee.shadow_step_count` | 6 | 6 / 8 |
| Sampling > Shadows > Resolution | `eevee.shadow_resolution_scale` | 1.0 | 0.5 to 1 / 1 |
| Sampling > Advanced > Light Threshold | `eevee.light_threshold` | 0.01 | keep; lower only if far lights clip |
| Raytracing (checkbox) | `eevee.use_raytracing` | **False** | False / True |
| Raytracing > Method | `eevee.ray_tracing_method` = `PROBE` or `SCREEN` | SCREEN | SCREEN |
| Raytracing > Resolution | `eevee.ray_tracing_options.resolution_scale` (string `'1','2','4','8','16'`) | `'2'` | `'2'` / `'1'` |
| Screen Tracing > Precision | `ray_tracing_options.screen_trace_quality` | 0.25 | 0.25 / 0.5 |
| Screen Tracing > Thickness | `ray_tracing_options.screen_trace_thickness` | 0.1 | raise if reflections miss thin walls |
| Screen Tracing > Backface | `ray_tracing_options.use_backface_hit`, `backface_radiance_scale` | True, 0.25 | keep (5.2+) |
| Denoising | `ray_tracing_options.use_denoise`, `denoise_spatial`, `denoise_temporal`, `denoise_bilateral` | all True | keep |
| Fast GI > Threshold | `ray_tracing_options.trace_max_roughness` | 0.5 | 1.0 = no Fast GI |
| Fast GI > Method | `eevee.fast_gi_method` = `AMBIENT_OCCLUSION_ONLY` or `GLOBAL_ILLUMINATION` | GI | GI |
| Fast GI > quality | `eevee.use_fast_gi`, `fast_gi_resolution` (`'1','2','4',...`), `fast_gi_ray_count`, `fast_gi_step_count`, `fast_gi_distance` | True, `'2'`, 2, 8, 0 | keep |
| Clamping | `eevee.clamp_surface_indirect` (direct 0 = off) | 10 | 10 |

Without raytracing Eevee falls back to light probes: stable and fast, less accurate. Fireflies from raytracing: raise samples, keep Denoising on, clamp indirect.

## Gone since 4.1

`use_gtao`, `gtao_distance`, `gtao_quality`, `use_ssr`, `use_bloom`, `shadow_cube_size`, `use_soft_shadows` no longer exist on `scene.eevee` (attribute error). AO distance lives on the view layer: `view_layer.eevee.ambient_occlusion_distance`. Lights have no `use_contact_shadow` any more (4.2 moved to Virtual Shadow Maps).

## Materials and transparency

- `material.surface_render_method` = `'DITHERED'` (default, sorts correctly, noisy until sampled) or `'BLENDED'` (smooth, wrong sorting for overlapping layers). Pixel and toon looks keep DITHERED.
- `material.blend_method` still exists on the material; 4.2 renamed the UI to Render Method.
- Alpha clip has no direct setting: use Math (Greater Than) into Alpha.

## Volumes, motion blur, DoF

- Volumes: `eevee.volumetric_samples` (64), `volumetric_tile_size` (`'8'`), `volumetric_start/end`. `use_volumetric_shadows` is very expensive; leave False.
- Motion blur: `render.use_motion_blur`, `render.motion_blur_shutter` (0.5), `eevee.motion_blur_steps` (1), `eevee.motion_blur_max` (32 px).
- DoF: `camera.dof.use_dof`, `focus_object` or `focus_distance`, `aperture_fstop`, `aperture_blades`. Cost caps: `eevee.bokeh_max_size` (100 px), `bokeh_overblur`.
- Bloom is not an Eevee setting any more: use the Bloom scene effect (`references/compositor.md`).

## World and sun

`world.sun_threshold` (10), `world.sun_angle`, `world.use_sun_shadow`: Eevee extracts the brightest HDRI region as a sun. For a manual sun lamp set the threshold above the HDRI peak. `world.probe_resolution` (`'1024'`). Details in `references/lighting.md`.

## Backend (5.3)

Vulkan is the default GPU backend on Windows (x64) and Linux. Force one: `blender --gpu-backend opengl|vulkan ...`. Headless renders ran on both (a trivial 1080p frame: 0.34 s without raytracing, 0.5 s with). In `-b` scripts call `gpu.init()` (5.2+) before `gpu.platform.backend_type_get()`. A shader-compile stall on the first frame of a new scene is normal; time the second frame.

## Passes

Eevee render pass names changed in 5.0 (`Z` is `Depth`, `DiffCol` is `Diffuse Color`, `IndexMA` is `Material Index`). Transparent pass: `view_layer.eevee.use_pass_transparent`. Enabled sockets on a Render Layers node in 5.3: Image, Alpha, Depth, Normal, Diffuse Color.

## Shader nodes new in 5.x for toon and NPR

`ShaderNodeRaycast` (5.1), `ShaderNodeLightAccumulation`, `ShaderNodeLightEvaluation`, `ShaderNodeLightInfo`, `ShaderNodeShadowRaycast` (5.3 Material Lighting nodes). The toon skills use them.
