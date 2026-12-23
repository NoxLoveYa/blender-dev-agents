# Render presets (5.3)

Every dotted path below was applied to a 5.3.1 scene without error. Values are my starting points: `apply()` them, render, open the image, then tune. They are not Blender defaults; where a default is kept it is omitted.

```python
import bpy

def setp(root, dotted, value):
    *path, last = dotted.split(".")
    o = root
    for p in path:
        o = getattr(o, p)
    setattr(o, last, value)

def apply(scene, preset):                       # dict order matters: engine first
    for k, v in preset.items():
        setp(scene, k, v)

EEVEE_PREVIEW = {"render.engine": "BLENDER_EEVEE", "eevee.taa_samples": 16, "eevee.use_raytracing": False,
                 "eevee.use_shadows": True, "eevee.shadow_ray_count": 1, "eevee.shadow_step_count": 6}
EEVEE_FINAL = {"render.engine": "BLENDER_EEVEE", "eevee.taa_render_samples": 128, "eevee.use_raytracing": True,
               "eevee.ray_tracing_method": "SCREEN", "eevee.ray_tracing_options.resolution_scale": "1",
               "eevee.ray_tracing_options.screen_trace_quality": 0.5, "eevee.ray_tracing_options.use_denoise": True,
               "eevee.use_fast_gi": True, "eevee.fast_gi_method": "GLOBAL_ILLUMINATION", "eevee.fast_gi_resolution": "2",
               "eevee.shadow_ray_count": 2, "eevee.shadow_step_count": 8, "eevee.shadow_resolution_scale": 1.0,
               "eevee.use_volumetric_shadows": False, "eevee.volumetric_samples": 64,
               "eevee.clamp_surface_indirect": 10.0, "render.use_motion_blur": False}
CYCLES_PREVIEW = {"render.engine": "CYCLES", "cycles.preview_samples": 32, "cycles.use_preview_adaptive_sampling": True,
                  "cycles.preview_adaptive_threshold": 0.1, "cycles.use_preview_denoising": True,
                  "cycles.preview_denoiser": "AUTO", "cycles.max_bounces": 4, "cycles.use_light_tree": True}
CYCLES_FINAL = {"render.engine": "CYCLES", "cycles.samples": 256, "cycles.use_adaptive_sampling": True,
                "cycles.adaptive_threshold": 0.01, "cycles.use_denoising": True, "cycles.denoiser": "OPENIMAGEDENOISE",
                "cycles.denoising_input_passes": "RGB_ALBEDO_NORMAL", "cycles.denoising_prefilter": "ACCURATE",
                "cycles.denoising_quality": "HIGH", "cycles.max_bounces": 12, "cycles.diffuse_bounces": 4,
                "cycles.glossy_bounces": 4, "cycles.transmission_bounces": 12, "cycles.transparent_max_bounces": 8,
                "cycles.sample_clamp_indirect": 10.0, "cycles.blur_glossy": 1.0, "cycles.caustics_reflective": False,
                "cycles.caustics_refractive": False, "cycles.use_light_tree": True, "cycles.sampling_pattern": "AUTOMATIC",
                "cycles.pixel_filter_type": "BLACKMAN_HARRIS", "cycles.filter_width": 1.5, "cycles.time_limit": 0.0,
                "render.use_persistent_data": False}      # also set cycles.denoising_use_gpu = True when a GPU is on
WORKBENCH_REVIEW = {"render.engine": "BLENDER_WORKBENCH", "display.render_aa": "8", "display.shading.light": "FLAT",
                    "display.shading.color_type": "TEXTURE", "display.shading.show_object_outline": False,
                    "display.shading.show_cavity": False, "display.shading.show_shadows": False,
                    "display.shading.background_type": "VIEWPORT", "display.shading.background_color": (0.5, 0.5, 0.5),
                    "view_settings.view_transform": "Standard", "view_settings.look": "None"}
WORKBENCH_STUDIO = {"render.engine": "BLENDER_WORKBENCH", "display.shading.light": "STUDIO",
                    "display.shading.show_shadows": True, "display.shading.shadow_intensity": 0.5,
                    "display.shading.show_cavity": True, "display.shading.cavity_type": "BOTH",
                    "display.shading.show_object_outline": True}
```

The preset dicts hold the engine first, so `view_settings.*` entries applied afterwards are not reset. Set `cycles.denoising_use_gpu = True` together with the GPU setup (`references/cycles.md`), not here.

## By purpose

| Purpose | Preset | Resolution | Seen on the test box (RTX 5080, simple scene) |
|---|---|---|---|
| Review sheet, silhouette, wireframe | `WORKBENCH_REVIEW` (+ `references/workbench-and-review.md`) | 512 square | 0.02 s |
| Quick look, lighting check | `EEVEE_PREVIEW` | 50 % | 0.17 s at 480x270 |
| Final still, stylised | `EEVEE_FINAL` | 100 % | 0.5 s at 1080p |
| Final still, photoreal | `CYCLES_FINAL`, device GPU | 100 % | 1.5 s at 1080p, 256 samples |
| Transparent cut-out, icon | any + `render.film_transparent=True`, PNG RGBA | 512 or 1024 | 0.25 s |
| Turntable, animation | Eevee final or Cycles final + `render.use_persistent_data=True`, `cycles.time_limit` | 1080p | measure one frame, multiply |
| Product shot | Cycles final, `view_transform='Khronos PBR Neutral'`, HDRI + strips | 2K | - |

## By style (apply after the engine preset)

| Style | Engine and extra | `view_settings` | Notes |
|---|---|---|---|
| Realistic / photoreal | `CYCLES_FINAL` or `EEVEE_FINAL` | `AgX`, look `None` (try `'AgX - Base Contrast'`) | HDRI + Sun, DoF f/2.8 to 5.6, subtle Bloom effect |
| Product | `CYCLES_FINAL` | `Khronos PBR Neutral` | `film_transparent` for cut-outs |
| Toon / anime | Eevee, `use_raytracing=False`, `shadow_ray_count=1`; outlines: `render.use_freestyle=True` and `view_layer.use_freestyle=True`, `render.line_thickness=1.0` | `Standard` | one Sun, `angle` near 0; Material Lighting nodes for banding (toon skill) |
| Hand-painted / stylised | `EEVEE_FINAL` without raytracing, `shadow_ray_count=2` | `Standard` | painted colours must survive; soft fill, no heavy GI |
| Low-poly flat | Eevee, `use_raytracing=False`, `taa_render_samples=64` | `Standard` | one Sun, world `color` as ambient, flat shading |
| PSX / PS2 | Eevee, `use_shadows=False`, `use_raytracing=False`, `use_fast_gi=False`, `render.filter_size=0.0` | `Standard` | render 320x240 (PS1) or 640x480 (PS2); upscale by an integer factor with nearest sampling |
| Pixel art / voxel | as PSX, ortho camera (`references/camera.md`) | `Standard` | resolution = final pixel size |
| Clay | `CYCLES_FINAL`, grey diffuse override | `AgX` | one soft area light + AO feel |

Style-specific looks (shader trees, outline tricks) live in the style skills; this table only fixes engine, colour and sampling. These are starting values: compare the render against target screenshots of the style, not against the numbers.

## Read back and report

After `apply`, print engine, samples, view transform, look, resolution and device, and include them in the report. A preset that silently failed (typo in a path) raises AttributeError: do not wrap `apply` in try/except.
