# Cycles (5.3)

Engine id `CYCLES`. Paths are on `scene.cycles` unless noted; checked in headless 5.3.1 (RTX 5080, OptiX).

## Ask the user

There is no house preset: the user decides. First read what the .blend holds (samples, threshold, denoiser, bounces, resolution, fps); values that differ from the defaults below are theirs: show them. Then ask once, in one message:

> Before I render this in Cycles:
> 1. A still or an animation (which frames)?
> 2. Your render preset: samples, noise threshold, denoiser, bounces? Or "as saved in the .blend" (it has: ...)?
> 3. Which resolution, and fps for an animation?
> 4. How long may it take, and on which machines?
> 5. Anything you already dislike: grain, shimmer, soft detail?
>
> No preset, or not sure? I can help you choose with a short test.

- Skip what they already said. A preset given once in a project is reused, not asked again: write it in the project's notes.
- **Cannot ask (working from a brief):** use the brief's settings, else the scene's own; look-checks in Eevee or Workbench; report the open choice. A fresh scene has Cycles' default of 4096 samples: never just render a film with that, report it instead.

## Help the user choose

For no preset, noise, flicker or "too slow". Measured on **one scene**, so examples, never defaults: a dark close-up with over a hundred small coloured lights under translucent plastic, two glowing screens, slow camera, no volumes, 2560x1440, RTX 5080 shared with other programs.

| Samples, threshold, denoiser | Seconds per frame (3 views) | Seen |
|---|---|---|
| 512, .003, OIDN on GPU | 63 / 59 / 39 | cleanest |
| 128, .003, OIDN on GPU | 16 / 11 / 9 | stills nearly the same |
| 128, .05, OIDN on GPU | 15 / 8 / 7 | stills nearly the same |
| 128, .05, OptiX | 5.7 (third view, average) | faint scratches in stills |
| 1 sample | 1.2 to 1.6 | the fixed cost of a frame |

**Test before any render over 30 minutes:**

1. Take the three hardest moments (darkest, smallest lights, fastest change). Render one second of each, in motion, at final size and fps.
2. Two or three candidates beside a clean reference, all with the post work (filter, glow, grade). Stills hide shimmer.
3. Time every step, not only rendering: denoise, filter, copy between machines, export. Multiply by the frames and say the total. Other programs on the card distort it (same scene: one frame took 5 s or 12 s).
4. Show the clips side by side; the user picks.

| Lever | Gain (same scene) | Cost to the picture |
|---|---|---|
| Fewer samples | biggest: 512 to 128 was 4 to 5 times faster | grain, then smears and shimmer |
| Higher threshold | .003 to .05: 0 to 28 % faster | more noise in calm areas |
| More samples or lower threshold? | samples: against 128 at .05, 256 at .05 cut blotches 17 % (75 samples per pixel on average), 128 at .01 only 7 % (121) | - |
| Fewer bounces, caustics off | faster, less noise (manual) | darker corners, black stacked glass; light patterns gone |
| Fast GI | about 10 % | the look changes |

**Flicker.** Each frame has its own grain, and the denoiser turns it into slightly different edges: invisible in a still, shimmer in motion.

- First check `use_animated_seed` is True (a fixed seed leaves grain stuck to the lens) and `time_limit` is 0.
- Then more samples, or a filter over neighbouring frames afterwards (needs multilayer EXR with Depth, `view_layer.use_pass_z`: decide before the long render).
- `bpy.ops.cycles.denoise_animation()` (untested): OptiX denoising with memory of earlier frames, for a finished sequence. Needs denoiser `OPTIX`, multilayer EXR, Denoising Data and Vector passes, no motion blur. Light that changes on a still surface has no motion vector, so it may smear (theory). It returns FINISHED even after an error: check the files.
- DLSS is for the viewport only.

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
| `adaptive_min_samples` | 0 = automatic | 16 / threshold^0.3 (source): 32 at .1, 40 at .05, 64 at .01, 92 at .003. A very low threshold under a low cap is just a fixed count |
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

- Very light scene (one mesh, 1080p, 256 samples): 1.5 s without denoising, 4.0 with OIDN on the CPU, 1.6 on the GPU, 1.5 with OptiX. Only there does the denoiser weigh as much as the samples.
- Light through a window: an area light with `light.cycles.is_portal` over the opening cuts noise (general practice).
- Film: `filter_width` 1.5; `render.film_transparent` gives alpha (glass stays opaque without `film_transparent_glass`).

## Memory and speed

- `render.use_persistent_data` (False): keeps render data in memory between frames; faster animations, more memory.
- Out of VRAM, in this order: `texture_limit_render` (with `render.use_simplify`), smaller `tile_size` (2048), persistent data off, GPU denoising off, `render.simplify_subdivision_render`, CPU last.
- Texture cache (5.2+): `render.use_texture_cache` (True). Volumes: step settings count only with `volume_biased` (5.0).
