# Cycles (5.3)

Engine id `CYCLES`. Paths are on `scene` unless noted; all ran in headless 5.3.1 on an RTX 5080 (OptiX) + Ryzen 9800X3D.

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

- `cp.devices` lists one row per device **and per API**: an RTX card shows as CUDA and as OPTIX. Enable only the rows of `kind`, or the card is listed twice. Read the return value and say which devices are on.
- Valid kinds depend on the build and cannot be read from `bl_rna` (empty list). Assign a bad value and read the TypeError text (this Windows build: NONE CUDA OPTIX HIP ONEAPI), or call `cp.get_devices_for_type("OPTIX")` to see what exists.
- `--factory-startup` drops preferences, so the owner's GPU choice is not inherited. In the live Blender (MCP) setting `compute_device_type` changes the owner's preferences: say so, or avoid it and render headless.
- CLI shortcut: `blender -b f.blend -f 1 -- --cycles-device OPTIX` (CPU CUDA OPTIX HIP ONEAPI METAL; `OPTIX+CPU` adds the CPU). Verified with OPTIX.
- HIP (AMD), oneAPI (Intel) and Metal setups use the same code; not run here (unverified). `cp.use_hiprt` (HIP-RT, default True), `cp.use_oneapirt`, `cp.metalrt` exist. OptiX wants a recent driver (575+, 5.2 notes, single source).
- 5.0 dropped NVIDIA GPUs below compute capability sm_50 (5.0 release notes).

## Samples and denoising

| Property | Default | Preview / final start |
|---|---|---|
| `cycles.preview_samples` / `cycles.samples` | 1024 / **4096** | 32 / 256 (up to 1024 for interiors, glass) |
| `use_adaptive_sampling`, `adaptive_threshold`, `adaptive_min_samples` | True, 0.01, 0 | final: 0.01 (0.005 cleaner); preview: `preview_adaptive_threshold` 0.1 |
| `cycles.time_limit` (s) | 0 | cap batch renders instead of guessing samples |
| `use_denoising`, `denoiser` | True, `OPENIMAGEDENOISE` | final: OIDN or `OPTIX` |
| `denoising_input_passes` | `RGB_ALBEDO_NORMAL` | keep (sharpest detail) |
| `denoising_prefilter`, `denoising_quality` | `ACCURATE`, `HIGH` | keep (OIDN) |
| `denoising_use_gpu` | **False** | **True** |
| `use_preview_denoising`, `preview_denoiser` | False, `AUTO` | True, `AUTO` (`DLSS` on RTX, viewport only) |
| `sampling_pattern` | `AUTOMATIC` | keep (`BLUE_NOISE`, `TABULATED_SOBOL` exist) |

What the 5.3 manual adds (enum names verified in 5.3.1):

- Noise Threshold (`adaptive_threshold`): typical values run from 0.1 down to 0.001; 0 lets Cycles pick one from the sample count. Min Samples (`adaptive_min_samples`) 0 also picks automatically. Time Limit leaves out pre-render processing time, so a capped frame can take longer than the cap.
- Denoiser: `OPENIMAGEDENOISE` (OIDN) is typically the best quality; `OPTIX` covers some older NVIDIA GPUs where OIDN is not available on the GPU. Viewport `preview_denoiser` `AUTO` prefers OIDN over OptiX and does not pick DLSS by itself; `DLSS` (viewport only, NVIDIA) has `preview_denoising_upscale_quality` `NONE`, `QUALITY`, `BALANCED`, `PERFORMANCE`, `ULTRA_PERFORMANCE`.
- Input passes (`denoising_input_passes`): `RGB` (none), `RGB_ALBEDO`, `RGB_ALBEDO_NORMAL`. The manual recommends at least Albedo, because none can blur detail. OIDN prefilter: `NONE` is fastest and assumes noise-free passes, `FAST` is blurrier, `ACCURATE` is the default choice.
- Light paths: a Transparent BSDF lets rays pass straight through; other transmission shaders count as opaque for alpha-over (Film Transparent). With minimum bounces below maximum, paths are stopped at random: still unbiased, but noisier.
- 5.3: viewport renders pause while a final render runs; baking improved on thin triangles and near margins; Principled BSDF gains Dispersion (inputs `Transmission Dispersion Scale` and `Transmission Dispersion Abbe Number`, verified) and glass roughness anisotropy.

Measured, 1080p, 256 samples, a simple scene (Suzanne, plane, sun): no denoise 1.4 to 1.6 s; OIDN on CPU 4.0 to 4.1 s; OIDN on GPU 1.6 s; OptiX denoiser 1.5 s. Same scene on CPU at 64 samples with OIDN: 13.3 s. The denoiser matters as much as the sample count. Check that `denoising_use_gpu` took effect by timing, not by trusting the checkbox.

Animation: keep `RGB_ALBEDO_NORMAL` input passes; `use_animated_seed` changes the noise pattern per frame, a fixed `seed` keeps it static (pick one, check a few frames side by side).

## Light paths

| Property | Default | Start (final) |
|---|---|---|
| `max_bounces` | 12 | 12 (4 for previews; 16+ for dense glass, interiors) |
| `diffuse_bounces`, `glossy_bounces` | 4, 4 | 4, 4 |
| `transmission_bounces`, `transparent_max_bounces` | 12, 8 | 12, 8 (lower for flat or stylised) |
| `volume_bounces` | 0 | 0 to 2 |
| `sample_clamp_indirect`, `sample_clamp_direct` | 10, 0 | 10, 0: clamp indirect first, fireflies only |
| `blur_glossy` | 1.0 | 1.0 |
| `caustics_reflective`, `caustics_refractive` | **True** | **False** unless caustics are the subject |
| `use_light_tree`, `light_sampling_threshold` | True, 0.01 | keep |
| `use_fast_gi`, `fast_gi_method` (`REPLACE`/`ADD`), `ao_bounces` | False | True for fast interior previews |
| `use_guiding` | False | CPU only; light through small openings |

Fireflies: clamp indirect to 10, turn caustics off, raise `blur_glossy`, then raise samples. Interior lit through a window: an area light with `light.cycles.is_portal` over the opening cuts noise (general practice, not timed here).

## Film and output

`cycles.film_exposure` (1.0), `film_transparent_glass`, `film_transparent_roughness`, `pixel_filter_type` (`BLACKMAN_HARRIS`, `BOX`, `GAUSSIAN`) with `filter_width` (1.5; `BOX` + small width for crisp pixel art). `render.film_transparent` gives an alpha background. `render.use_persistent_data` (default False) keeps BVH between frames in animations: True for animation batches.

Tiling: `cycles.use_auto_tile` (True) and `tile_size` (2048) still exist in 5.3; leave them.

## Memory and speed

- Texture cache (5.2+): `render.use_texture_cache` (True), `use_auto_generate_texture_cache`, `cycles.texture_limit_render` (`'OFF'`, `'128'` .. `'8192'`) cap texture size when VRAM runs out; `render.use_simplify` + `simplify_subdivision_render` caps subdivision.
- Volumes: 5.0 switched to unbiased null scattering. The old step-rate settings are only used when `cycles.volume_biased` is True.
- Subsurface Random Walk in pre-5.2 files converts to "Random Walk (Legacy)".
- Out of VRAM: lower `texture_limit_render`, simplify, or render with CPU (`d.use = d.type == "CPU"`).

## Rules of thumb for budgets

Preview 32 samples + denoise; look at the result at 50 % size. Final stills: 256 adaptive, then raise only if the denoised result shows blotches. Animation: measure one frame, multiply by frames, and cap with `time_limit` per frame. Report seconds per frame.
