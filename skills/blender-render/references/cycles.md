# Cycles (5.3)

Engine id `CYCLES`. Paths are on `scene.cycles` unless noted; checked in headless 5.3.1 (RTX 5080, OptiX).

## Start: ask once, before the first render

For a final render in Cycles; not for Eevee, review views, bakes or icons. One message, in the user's language:

> How shall I choose the render settings?
> 1. **Optimise for this project:** I test a few single frames on your computer, 10 minutes at most, and show you the pictures and times. By when do you need the result?
> 2. **Your preset:** give me the values or a file; I use them as they are.
> 3. **Guide me:** three easy questions, then I choose.
>
> No preference: I use Blender's own high-quality preset.

- Values in the .blend that differ from the defaults below: name them and offer them as choice 2.
- **Their preset:** change nothing; time one frame, say the total and any problem (an animation without animated seed).
- **No preference, "just render it":** `CYCLES_DEFAULT` (`references/presets.md`): render one frame for real and time it; total = seconds x frames. Over 30 minutes: say the total and start. Over 8 hours: first offer the quick test.
- Write the choice in the project's notes and do not ask again there.
- **Cannot ask (working from a brief):** the brief's settings, else `CYCLES_DEFAULT`. Total over 30 minutes: render the test frames only, report the time and the choices.

## Guide

Read still or animation, frames, size and graphics card yourself. Ask the rest in one message:

> 1. What is it for? a) my best work, a big screen or print, b) the web or a phone, c) a draft
> 2. How long may it render? a) an hour, b) a night, c) days
> 3. Will you use the computer meanwhile? (That makes it slower.)

1a: 1440p or 4K. 1b: 1080p. 1c: `CYCLES_FASTER` at 50 % size, no test. Then the quick test with the time from 2 (3 yes: low process priority, a third of the time spare); say the choice and the total in one plain sentence.

## Quick test

**At most 10 minutes**, all steps together. Under about 300 frames, one test frame is enough.

1. Seconds allowed per frame = time available / frames (a night, 8 h, for 3,600 frames: 8 s). No time given: a night.
2. Frames, at final size: the hardest (dark, small lights, glass, hair) and a usual one.
3. Run `quick_test` (`references/presets.md`) with `CYCLES_FASTER`, then `CYCLES_DEFAULT`; `total` = what is left of the 10 minutes. A picture of 60 s or more is unfinished: count that preset as over 60 s, do not judge it. More than 60 s allowed (a still, a short clip): time one real default frame.
4. Take the best that fits the seconds allowed:
   - Default fits: keep it. Time left: larger size, then threshold .005.
   - Only Faster fits: use it. Time left: 512, then 1024 samples, or for a film the flicker filter below.
   - Neither: 128 samples, then `render.resolution_percentage` 75, then the shipped "Limited Global Illumination" light paths (they change the light: show it).
5. Test the changed preset once. Show the same 100 % crop of each, with seconds and total. No visible difference: the faster one.
6. Animation, two still close: 12 frames of each in motion, only if they fit in what is left. Stills hide shimmer.

## Hints: try first, never trust

From **one** dark scene with many small lights. Use one only once the quick test shows it.

| Change | Seen there |
|---|---|
| Denoise on the GPU, not the CPU | 8 s a frame less, same picture |
| Persistent data, animation | 0.2 s a frame less |
| Threshold .01, not .05 (128 samples) | 51 % longer, 4 to 9 % less error |
| 256, not 128 samples | small gain in a blind look |
| 256 samples at .05, not 4096 at .01 | 9 s, not 44 to 112 s on hard frames |
| OIDN, not OptiX | 0.1 s more, about 11 % less error |
| Indirect clamp 10 (default) | removed real light: compare with 0 |
| Not worth it | light tree off (no faster, much worse), bounces 6/2/2/6 (no gain), threshold .1 (dark patches) |

## Flicker

The denoiser turns each frame's grain into slightly different edges: shimmer in motion. Check `use_animated_seed` is True and `time_limit` 0, then either:

- **More samples** or a lower threshold: longer render.
- **About 256 samples plus a flicker filter**, for a long film: https://github.com/NoxLoveYa/cycles-deflicker averages neighbouring frames. Blender 5.2+, tested on one machine (5.3, Windows). Moving things need the Vector pass (`use_pass_vector`, motion blur off), else they smear or vanish; they keep most of their grain (little gain on a turntable). Not followed: reflections, glass, shadows, fluids. Perspective camera only; drops compositing (glow and grade after) and all passes but colour and alpha. Set **before** the long render: multilayer EXR, Depth (`view_layer.use_pass_z`); keep the .blend.
- `bpy.ops.cycles.denoise_animation()` (untested): OptiX using earlier frames. Needs denoiser `OPTIX`, multilayer EXR, Denoising Data and Vector passes, no motion blur. Returns FINISHED even after an error: check the files.

## GPU device setup (every script, every run)

```python
import bpy
def gpu_setup(with_cpu=False):
    cp = bpy.context.preferences.addons["cycles"].preferences
    cp.refresh_devices()
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        if any(d.type == kind for d in cp.devices):
            cp.compute_device_type = kind
            for d in cp.devices:
                d.use = d.type == kind or (with_cpu and d.type == "CPU")
            bpy.context.scene.cycles.device = "GPU"
            return kind, [d.name for d in cp.devices if d.use]
    bpy.context.scene.cycles.device = "CPU"
    return "CPU", []
```

- Report what it returns. `CPU` means many times slower: say so before the render.
- `--factory-startup` drops preferences, so set this in the script; never call `bpy.ops.wm.save_userpref()`.
- CLI: `-- --cycles-device OPTIX` (CPU CUDA HIP ONEAPI METAL; `OPTIX+CPU` adds the CPU).
- HIP, oneAPI and Metal use the same code (unverified). OptiX wants driver 575+ (single source).

## Settings: default and effect

| Property | Default | Effect |
|---|---|---|
| `samples` / `preview_samples` | 4096 / 1024 | cap per pixel; headless renders use `samples` |
| `adaptive_threshold` | 0.01 | a pixel stops once this clean; manual range 0.1 to 0.001 |
| `adaptive_min_samples` | 0 = automatic | 16 / threshold^0.3 (source): 40 at .05, 64 at .01, 92 at .003. A very low threshold under a low cap is just a fixed count |
| `time_limit` (s) | 0 | stops on the clock, so noise varies between frames: tests only |
| `denoiser` | `OPENIMAGEDENOISE` | OIDN: usually best quality (manual); `OPTIX`: NVIDIA only |
| `denoising_input_passes` | `RGB_ALBEDO_NORMAL` | fewer passes can blur detail |
| `denoising_prefilter`, `denoising_quality` | `ACCURATE`, `HIGH` | `NONE`: fastest, needs clean passes; `FAST`: blurrier |
| `denoising_use_gpu` | **False** | True: much faster, more VRAM |
| `use_animated_seed` | **False** | True for every animation |
| `max_bounces` | 12 | more adds noise (manual): raise only when stacked glass goes black or corners stay too dark |
| `diffuse_`, `glossy_`, `transmission_`, `volume_bounces` | 4, 4, 12, 0 | limits per kind |
| `transparent_max_bounces` | 8 | layers of alpha cards |
| `sample_clamp_indirect`, `_direct` | 10, 0 | lower: fewer fireflies, dimmer light; 0 = off |
| `blur_glossy` | 1.0 | higher: fewer fireflies, softer reflections |
| `caustics_reflective`, `_refractive` | True | a common source of noise |
| `use_light_tree` | True | many lights: less noise, slower samples |
| `use_fast_gi` | False | reduced quality (manual) |
| `use_guiding` | False | CPU only; light through small openings |

- Film: `filter_width` 1.5; `render.film_transparent` gives alpha (glass stays opaque without `film_transparent_glass`).

## Memory and speed

- `render.use_persistent_data` (False): keeps data between frames: faster animations, more memory.
- Out of memory error (not before one): `render.use_simplify` with `texture_limit_render`, then `CYCLES_LOW_MEMORY` one key at a time in its order, `render.simplify_subdivision_render`, CPU last.
- Texture cache (5.2+): `render.use_texture_cache` (True). Volumes: step settings count only with `volume_biased` (5.0).
