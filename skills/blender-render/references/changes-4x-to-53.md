# Render changes 4.2 to 5.3 (what breaks old tutorials and scripts)

"Checked" = reproduced in headless 5.3.1. "Notes" = from the Blender release notes only (4.2 eevee and eevee_migration, 5.0 eevee / cycles / color_management / python_api / compositor, 5.1 to 5.3 rendering, eevee, cycles, compositor, python_api at developer.blender.org/docs/release_notes), not re-run here.

## Eevee

| Version | Change | Status |
|---|---|---|
| 4.2 | EEVEE Next replaces the old engine. Bloom, soft-shadow, SSR, GTAO, shadow-cube-size settings are gone; Blend Mode became Render Method; shadow mode moved to object ray visibility; contact shadows removed (Virtual Shadow Maps) | gone attributes checked: `use_ssr`, `use_bloom`, `shadow_cube_size`, `use_soft_shadows`, `use_gtao` absent |
| 5.0 | Engine id `BLENDER_EEVEE_NEXT` -> `BLENDER_EEVEE` | checked: the old id raises TypeError; the 5.3 enum offers `BLENDER_EEVEE`, `BLENDER_WORKBENCH`, `CYCLES` |
| 5.0 | `scene.eevee.gtao_distance` -> `view_layer.eevee.ambient_occlusion_distance`; `gtao_quality`, `use_gtao` removed | checked |
| 5.0 | Passes renamed: `Z` -> `Depth`, `DiffCol` -> `Diffuse Color`, `IndexMA` -> `Material Index` | checked (Render Layers socket names) |
| 5.0 | Light probe volume baking honours BackFace Culling (it was inverted since 4.2): re-bake old files | Notes |
| 5.1 | Raycast shader node; Light Path intensity controls; planar reflections gain glossy and refraction | `ShaderNodeRaycast` exists (checked) |
| 5.2 | Screen-space raytracing overhaul: `Far Thickness` removed, Backface and Radiance Scale options, Fast GI changes (also AO pass and node); shadow pool 1.5 / 2 GB; Blended materials work with probe planes | options checked: `use_backface_hit`, `backface_radiance_scale`, `trace_max_roughness` |
| 5.2 | Lights can be hidden from camera rays in EEVEE | `object.visible_camera` exists (checked); see `eevee-shadows-probes.md` |
| 5.3 | Vulkan default backend (Windows x64, Linux); Material Lighting nodes; panoramic camera; Sky sun disc lights the scene; Workbench hardware shadows on Metal and Vulkan | Vulkan: `gpu.init()` + `backend_type_get()` returned `VULKAN`; nodes exist (checked) |
| 5.3 | Vector Transform gains a Light Space conversion (Material Lighting set) | `convert_from` / `convert_to` accept `'LIGHT'` (checked) |

Defaults to remember in 5.3: `eevee.use_raytracing` is **False**; `ray_tracing_options.resolution_scale` is `'2'` (half resolution); shadow rays 1, steps 6; `taa_render_samples` 64.

## Cycles

| Version | Change | Status |
|---|---|---|
| 4.0 | Principled subsurface method Random Walk (Skin) added (the 3.6 Random Walk behaviour) | enum `RANDOM_WALK_SKIN` checked |
| 5.0 | Volumes use unbiased null scattering; step settings only used with `cycles.volume_biased`. Adaptive subdivision always on. Normal Map node can use undisplaced normal. Render Time pass. Minimum GPU sm_50 | `volume_biased` exists (checked); rest Notes |
| 5.0 | "Use Tiling" removed from the UI | `cycles.use_auto_tile` and `tile_size` **still exist** (checked): leave them alone |
| 5.1 | HIP-RT on by default for AMD; GPU 5 to 10 % faster | `cp.use_hiprt` default True (checked) |
| 5.2 | Texture cache (`maketx`), Random Walk SSS converted to "Legacy" in old files, OptiX needs driver 575+, OIDN not GPU-accelerated on RDNA2 | `render.use_texture_cache` default True (checked); rest Notes |
| 5.2 | Principled BSDF gains a boolean Thin Wall input; Random Walk radius scaling changed, so old files use Random Walk (Legacy), which the manual says will be removed | `inputs["Thin Wall"]`, `RANDOM_WALK_LEGACY` checked |
| 5.3 | DLSS (Ray Reconstruction) as a viewport denoiser | `cycles.preview_denoiser` accepts `'DLSS'` (checked on RTX) |

Denoiser enums in 5.3: `denoiser` OPTIX / OPENIMAGEDENOISE; `preview_denoiser` AUTO / OPTIX / OPENIMAGEDENOISE / DLSS; `sampling_pattern` AUTOMATIC / TABULATED_SOBOL / BLUE_NOISE (checked).

## Colour

| Version | Change | Status |
|---|---|---|
| 4.0 | AgX default, Filmic deprecated | checked: `Filmic` still assignable, AgX default |
| 4.2 | Khronos PBR Neutral view | checked |
| 5.0 | Working space (`Linear Rec.709`, `Linear Rec.2020`, `ACEScg`), ACES 1.3 / 2.0, AgX HDR, Rec.2100 and Display P3 displays | enums checked; working space read-only property, changed by an operator |
| 5.3 | `colorspace_settings.interop_id`; per-project OCIO | `interop_id` checked |

## Compositor

| Version | Change | Status |
|---|---|---|
| 5.0 | `scene.node_tree` removed -> `scene.compositing_node_group`; `scene.use_nodes` deprecated; no Composite node; File Output uses `directory`, `file_name`, `file_output_items`; deprecated nodes removed. In 5.3.1 reading `compositing_node_group` prints "expected to be removed in Blender 6.0": prefer `compositor_effects` | checked |
| 5.3 | Effects stack `scene.compositor_effects`; Bloom asset; Group Output as viewer | checked |
| 6.0 | `compositing_node_group`, `use_nodes` to be removed | DeprecationWarning seen in 5.3 |

## Corrections to older notes (paths that were guessed wrong)

- Raytracing method: `scene.eevee.ray_tracing_method` (`PROBE`/`SCREEN`), not `ray_tracing_options.method`; resolution is `ray_tracing_options.resolution_scale` (string `'1'`..`'16'`, default `'2'`).
- Motion blur: `render.use_motion_blur`, `render.motion_blur_shutter`, `render.motion_blur_position`; Eevee adds `eevee.motion_blur_steps`, `motion_blur_max`.
- Cycles caustics default to **True**; `preview_denoiser` value is `'AUTO'`, not "Automatic"; `render.filter_size` accepts 0.0; `render.use_persistent_data` and `render.use_freestyle` are on `render`.
- Pixelate node: `CompositorNodePixelate`, inputs `Color`, `Size`. Bloom is a Glare menu value plus a built-in asset, not a node type.

## Python API breakers that hit render scripts

Script-level breakers (`scene["cycles"]`, `media_type` before `file_format`, `Action.fcurves`, Sky `NISHITA`, `use_nodes`, `gpu.init()`, `bgl`, Python 3.13) are listed once in `blender-scripting/references/api-changes.md`.
