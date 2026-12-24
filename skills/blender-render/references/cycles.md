# Cycles (5.3)

Engine id `CYCLES`. Paths are on `scene.cycles` unless noted; checked in headless 5.3.1 (RTX 5080, OptiX).

## Preset: start from Blender's own, then ask

1. **Start:** a preset the user gave, else values in the .blend that differ from the defaults below (theirs: keep them), else `CYCLES_DEFAULT` (`references/presets.md`): the "Final" sampling and "Default" light path presets that ship with Blender, plus three switches the manual advises: denoise on the GPU, animated seed, persistent data.
2. **Measure:** render the hardest frame at final size and time it. Total = seconds per frame x frames.
3. **Ask once**, in one message, with those numbers:

> I will render with Blender's documented default: up to 4096 samples, noise threshold 0.01, OIDN, [size], [fps]. Measured: [s] per frame x [frames] = about [total].
> - **Keep it**
> - **Faster, or for a weaker PC:** a little more noise for less time, about [total]
> - **Better:** larger size or lower threshold, about [total]
> - **Your own preset**

- A preset chosen once in a project is reused, not asked again: write it in the project's notes.
- **Cannot ask (working from a brief):** the brief's settings, else step 1. Over 30 minutes: render test frames only, report the time and the choices.

## Let the length decide

The total counts, not the frame. 90 frames at 60 s are 1.5 h; 1,800 frames at 60 s are 30 h.

| Total with the default | Offer |
|---|---|
| Under 30 min (stills, short clips) | go **up**: larger size first (1440p to 4K is 2.25 times the pixels, about that much more time), then threshold .005 or .003 |
| 30 min to one night | keep it; mention Faster |
| Longer, or a weak PC | go **down** in the order below, one step at a time |

1. `CYCLES_FASTER` (256 samples, .05), then 128 samples.
2. Light paths: Blender's "Limited Global Illumination" values, caustics off. Changes the light: show it.
3. `render.resolution_percentage` 75, or 24 fps for 30 (a fifth fewer frames).
4. Little VRAM: add `CYCLES_LOW_MEMORY` (slower, but fits).

## What each step costs

Measured on **one scene**, so examples: a dark close-up, over a hundred small coloured lights under translucent plastic, slow camera, 2560x1440, RTX 5080 shared with other programs.

| Samples, threshold, denoiser | Seconds per frame (3 views) | Seen |
|---|---|---|
| 512, .003, OIDN on GPU | 63 / 59 / 39 | cleanest |
| 128, .003, OIDN on GPU | 16 / 11 / 9 | stills nearly the same |
| 128, .05, OIDN on GPU | 15 / 8 / 7 | stills nearly the same |
| 128, .05, OptiX | 5.7 (third view) | faint scratches |
| 1 sample | 1.2 to 1.6 | the fixed cost of a frame |

Against 128 at .05, 256 at .05 cut blotches 17 %; 128 at .01 only 7 %. Fast GI: 10 % faster, changes the look.

**Test before any render over 30 minutes:** the three hardest moments (darkest, smallest lights, fastest change), one second each, in motion, at final size, two or three candidates with the post work. Stills hide shimmer. Time every step; the user picks.

## Flicker

Each frame has its own grain, and the denoiser turns it into slightly different edges: shimmer in motion. Fewer samples make it worse. Check `use_animated_seed` is True and `time_limit` 0, then either:

- **More samples** or a lower threshold: no extra tool, longer render.
- **Fewer samples plus a flicker filter**, the substitute for a long film: https://github.com/NoxLoveYa/cycles-deflicker averages neighbouring frames, aligned by depth and camera. Blender 5.2+; tested on one machine only (5.3, Windows). It follows the camera only: sparks, rain and other small moving things can vanish, moving texture softens. Decide **before** the long render: it needs multilayer EXR with Depth (`view_layer.use_pass_z`) and the .blend for the cameras. Test it on one second first, with the fastest light change.
- `bpy.ops.cycles.denoise_animation()` (untested): OptiX with memory of earlier frames. Needs denoiser `OPTIX`, multilayer EXR, Denoising Data and Vector passes, no motion blur. Returns FINISHED even after an error: check the files.

Long jobs, pause and resume: `output-and-batch.md`.

## GPU device setup (every script, every run)

```python
import bpy
def gpu_setup(kind="OPTIX", with_cpu=False):
    cp = bpy.context.preferences.addons["cycles"].preferences
    cp.compute_device_type = kind          # NONE CUDA OPTIX HIP ONEAPI (METAL on macOS)
    cp.refresh_devices()
    for d in cp.devices:
        d.use = d.type == kind or (with_cpu and d.type == "CPU")
    bpy.context.scene.cycles.device = "GPU"
    return [(d.name, d.type, d.use) for d in cp.devices]
```

- A card has one row per API (CUDA and OPTIX): enable only `kind`. Report which devices are on. `cp.get_devices_for_type("OPTIX")` shows what exists.
- `--factory-startup` drops preferences, so set this in the script; never call `bpy.ops.wm.save_userpref()`.
- CLI: `blender -b f.blend -f 1 -- --cycles-device OPTIX` (CPU CUDA OPTIX HIP ONEAPI METAL; `OPTIX+CPU` adds the CPU).
- HIP, oneAPI and Metal use the same code (unverified). OptiX wants driver 575+ (single source); NVIDIA needs sm_50 or newer.

## Settings: default and effect

| Property | Default | Effect |
|---|---|---|
| `samples` / `preview_samples` | 4096 / 1024 | cap per pixel; headless renders use `samples` |
| `adaptive_threshold` | 0.01 | a pixel stops once this clean; manual range 0.1 to 0.001 |
| `adaptive_min_samples` | 0 = automatic | 16 / threshold^0.3 (source): 40 at .05, 64 at .01, 92 at .003. A very low threshold under a low cap is just a fixed count |
| `time_limit` (s) | 0 | stops on the clock, so noise varies between frames: one-off stills only |
| `denoiser` | `OPENIMAGEDENOISE` | OIDN: usually best quality (manual); `OPTIX`: NVIDIA only |
| `denoising_input_passes` | `RGB_ALBEDO_NORMAL` | fewer passes can blur detail |
| `denoising_prefilter`, `denoising_quality` | `ACCURATE`, `HIGH` | `NONE`: fastest, needs clean passes; `FAST`: blurrier |
| `denoising_use_gpu` | **False** | True: much faster, more VRAM |
| `use_animated_seed` | **False** | True for every animation |
| `max_bounces` | 12 | more adds noise (manual): raise only when stacked glass goes black or corners stay too dark |
| `diffuse_`, `glossy_`, `transmission_`, `volume_bounces` | 4, 4, 12, 0 | limits per kind |
| `transparent_max_bounces` | 8 | layers of alpha cards |
| `sample_clamp_indirect`, `_direct` | 10, 0 | lower: fewer fireflies, dimmer light |
| `blur_glossy` | 1.0 | higher: fewer fireflies, softer reflections |
| `caustics_reflective`, `_refractive` | True | a common source of noise |
| `use_light_tree` | True | many lights: less noise, slower samples |
| `use_fast_gi` | False | reduced quality (manual) |
| `use_guiding` | False | CPU only; light through small openings |

- Very light scene (one mesh, 1080p, 256 samples): 1.5 s without denoising, 4.0 with OIDN on the CPU, 1.6 on the GPU, 1.5 with OptiX.
- Light through a window: an area light with `light.cycles.is_portal` over the opening cuts noise (general practice).
- Film: `filter_width` 1.5; `render.film_transparent` gives alpha (glass stays opaque without `film_transparent_glass`).

## Memory and speed

- `render.use_persistent_data` (False): keeps render data in memory between frames; faster animations, more memory.
- Out of VRAM, in this order: `texture_limit_render` (with `render.use_simplify`), smaller `tile_size` (2048), persistent data off, GPU denoising off, `render.simplify_subdivision_render`, CPU last.
- Texture cache (5.2+): `render.use_texture_cache` (True). Volumes: step settings count only with `volume_biased` (5.0).
