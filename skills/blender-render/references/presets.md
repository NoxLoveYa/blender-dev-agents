# Render presets (5.3)

Every dotted path below was applied to a 5.3.1 scene without error. The Eevee and Workbench values are my starting points, not Blender defaults: `apply()` them, render, open the image, then tune.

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
WORKBENCH_REVIEW = {"render.engine": "BLENDER_WORKBENCH", "display.render_aa": "8", "display.shading.light": "FLAT",
                    "display.shading.color_type": "TEXTURE", "display.shading.show_object_outline": False,
                    "display.shading.show_cavity": False, "display.shading.show_shadows": False,
                    "display.shading.background_type": "VIEWPORT", "display.shading.background_color": (0.5, 0.5, 0.5),
                    "view_settings.view_transform": "Standard", "view_settings.look": "None"}
WORKBENCH_STUDIO = {"render.engine": "BLENDER_WORKBENCH", "display.shading.light": "STUDIO",
                    "display.shading.show_shadows": True, "display.shading.shadow_intensity": 0.5,
                    "display.shading.show_cavity": True, "display.shading.cavity_type": "BOTH",
                    "display.shading.show_object_outline": True}
# Blender's shipped presets "Final" (sampling) and "Default" (light paths), plus GPU denoising, animated seed and persistent data
CYCLES_DEFAULT = {"render.engine": "CYCLES", "cycles.use_adaptive_sampling": True, "cycles.adaptive_threshold": 0.01,
                  "cycles.samples": 4096, "cycles.adaptive_min_samples": 0, "cycles.time_limit": 0.0,
                  "cycles.use_denoising": True, "cycles.denoiser": "OPENIMAGEDENOISE",
                  "cycles.denoising_input_passes": "RGB_ALBEDO_NORMAL", "cycles.denoising_prefilter": "ACCURATE",
                  "cycles.max_bounces": 12, "cycles.diffuse_bounces": 4, "cycles.glossy_bounces": 4,
                  "cycles.transmission_bounces": 12, "cycles.volume_bounces": 0, "cycles.transparent_max_bounces": 8,
                  "cycles.caustics_reflective": True, "cycles.caustics_refractive": True, "cycles.use_fast_gi": False,
                  "cycles.denoising_use_gpu": True, "cycles.use_animated_seed": True, "render.use_persistent_data": True}
CYCLES_FASTER = {**CYCLES_DEFAULT, "cycles.samples": 256, "cycles.adaptive_threshold": 0.05}
CYCLES_LOW_MEMORY = {"cycles.tile_size": 512, "render.use_persistent_data": False,  # only after an out-of-memory error
                     "cycles.debug_use_compact_bvh": True, "cycles.denoising_use_gpu": False}  # compact BVH: not for OptiX

import functools, time
def quick_test(s, presets, frames, out, limit=60, total=600):       # presets: {"default": CYCLES_DEFAULT, ...}
    png = {"render.image_settings.media_type": "IMAGE", "render.image_settings.file_format": "PNG"}   # even for a movie file
    keys = [k for p in presets.values() for k in p] + ["cycles.samples", "cycles.time_limit", "render.filepath", *png,
            "render.image_settings.color_mode", "render.image_settings.color_depth"]
    old = {k: functools.reduce(getattr, k.split("."), s) for k in keys}
    frame, start, done, slowest = s.frame_current, time.time(), [], limit
    try:
        apply(s, {**next(iter(presets.values())), **png, "cycles.samples": 1})
        s.frame_set(frames[0]); bpy.ops.render.render()       # warm-up
        for name, preset in presets.items():
            for f in frames:
                if time.time() - start > total - slowest:
                    return done
                apply(s, preset); s.cycles.time_limit = limit
                s.frame_set(f); s.render.filepath = f"{out}/{name}_{f:04d}"
                t = time.time(); bpy.ops.render.render(write_still=True)
                done.append((name, f, round(time.time() - t, 1)))   # limit or more = unfinished
                slowest = max(slowest, done[-1][2]); print(done[-1], flush=True)
        return done
    finally:
        apply(s, old); s.frame_set(frame)
```

The preset dicts hold the engine first, so `view_settings.*` entries applied afterwards are not reset. **Cycles:** `references/cycles.md` says what to ask and which preset; set the GPU device first. Run `quick_test` in its own process, do not save the file, and stop the process after 10 minutes: Cycles can run well past `limit`, and loading is outside it.

## By purpose

| Purpose | Preset | Resolution | Seen on the test box (RTX 5080, simple scene) |
|---|---|---|---|
| Review sheet, silhouette, wireframe | `WORKBENCH_REVIEW` (+ `references/workbench-and-review.md`) | 512 square | 0.02 s |
| Quick look, lighting check | `EEVEE_PREVIEW` | 50 % | 0.17 s at 480x270 |
| Final still, stylised | `EEVEE_FINAL` | 100 % | 0.5 s at 1080p |
| Final still, photoreal | `CYCLES_DEFAULT`, device GPU | 100 % | see `references/cycles.md` |
| Transparent cut-out, icon | any + `render.film_transparent=True`, PNG RGBA | 512 or 1024 | 0.25 s |
| Turntable, animation | Eevee final with `render.use_persistent_data=True`, or Cycles (`references/cycles.md`) | 1080p | measure one frame, multiply |
| Product shot | `CYCLES_DEFAULT`, `view_transform='Khronos PBR Neutral'`, HDRI + strips | 2K | - |

## By style (apply after the engine preset)

| Style | Engine and extra | `view_settings` | Notes |
|---|---|---|---|
| Realistic / photoreal | `CYCLES_DEFAULT`, or `EEVEE_FINAL` | `AgX`, look `None` (try `'AgX - Base Contrast'`) | HDRI + Sun, DoF f/2.8 to 5.6, subtle Bloom effect |
| Product | `CYCLES_DEFAULT` | `Khronos PBR Neutral` | `film_transparent` for cut-outs |
| Toon / anime | Eevee, `use_raytracing=False`, `shadow_ray_count=1`; outlines: `render.use_freestyle=True` and `view_layer.use_freestyle=True`, `render.line_thickness=1.0` | `Standard` | one Sun, `angle` near 0; Material Lighting nodes for banding (toon skill) |
| Hand-painted / stylised | `EEVEE_FINAL` without raytracing, `shadow_ray_count=2` | `Standard` | painted colours must survive; soft fill, no heavy GI |
| Low-poly flat | Eevee, `use_raytracing=False`, `taa_render_samples=64` | `Standard` | one Sun, world `color` as ambient, flat shading |
| PSX / PS2 | Eevee, `use_shadows=False`, `use_raytracing=False`, `use_fast_gi=False`, `render.filter_size=0.0` | `Standard` | render 320x240 (PS1) or 640x480 (PS2); upscale by an integer factor with nearest sampling |
| Pixel art / voxel | as PSX, ortho camera (`references/camera.md`) | `Standard` | resolution = final pixel size |
| Clay | `CYCLES_DEFAULT`, grey diffuse override | `AgX` | one soft area light + AO feel |

Style-specific looks (shader trees, outline tricks) live in the style skills; this table only fixes engine, colour and sampling. These are starting values: compare the render against target screenshots of the style, not against the numbers.

## Read back and report

After `apply`, print engine, samples, view transform, look, resolution and device, and include them in the report. A preset that silently failed (typo in a path) raises AttributeError: do not wrap `apply` in try/except.
