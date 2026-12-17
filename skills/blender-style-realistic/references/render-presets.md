# Realistic render presets (Blender 5.3)

Defaults were read in headless 5.3.1. The preset below was applied in 5.3.1 without error (our script). Our starting
values are marked; deeper render topics live in `blender-render`.

## 1. Cycles final (character or scene)

```python
import bpy
sc = bpy.context.scene
sc.render.engine = "CYCLES"
c = sc.cycles
c.samples = 512                       # our start; Blender default is 4096
c.use_adaptive_sampling = True; c.adaptive_threshold = 0.01
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"   # or "OPTIX" on NVIDIA
c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"
c.sample_clamp_indirect = 10.0; c.blur_glossy = 1.0
sc.cycles_curves.shape = "THICK"      # close-up hair; "RIBBONS" for distance
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"
sc.display_settings.display_device = "sRGB"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "16"
```

| Setting | Property | Default | Note |
|---|---|---|---|
| Final samples | `cycles.samples` | 4096 | 256 to 1024 plus denoise is the usual range (ours) |
| Preview samples | `cycles.preview_samples` | 1024 | |
| Adaptive threshold | `cycles.adaptive_threshold` | 0.01 | lower = cleaner, slower |
| Denoiser | `cycles.denoiser` | `OPENIMAGEDENOISE` | enum: `OPTIX`, `OPENIMAGEDENOISE` |
| Denoise inputs | `denoising_input_passes` | `RGB_ALBEDO_NORMAL` | enum `RGB, RGB_ALBEDO, RGB_ALBEDO_NORMAL` |
| Bounces | `max_bounces` | 12 | diffuse 4, glossy 4, transmission 12, transparent 8, volume 0 |
| Clamp | `sample_clamp_direct / indirect` | 0 / 10 | indirect 10 kills fireflies; do not clamp direct |
| Filter glossy | `blur_glossy` | 1.0 | caustics `caustics_reflective / refractive` on |
| Pixel filter | `filter_width` | 1.5 | `pixel_filter_type` BLACKMAN_HARRIS |
| Light tree | `use_light_tree` | exists | helps many lights `(effect unverified)` |

- 5.2: Render > Performance > Texture Cache and Auto Generate (`scene.render.use_texture_cache`,
  `use_auto_generate_texture_cache`) write `.tx` files into a `blender_tx/` folder: lower load time and memory with many
  4K to 8K textures. Also `cycles.texture_limit` and `texture_resolution` in Simplify.
- 5.3: DLSS viewport denoiser on NVIDIA (driver 620 or newer). Final renders use OIDN or OptiX.
- Hair and eyes need more samples than skin: raise to 1024 if strands or the cornea stay noisy after denoising.

## 2. Colour management

- View transform (`view_settings.view_transform`): `Standard, ACES 1.3, ACES 2.0, Khronos PBR Neutral, AgX, Filmic,
  Filmic Log, False Color, Raw`. Default is AgX with look `None`. Filmic is still listed but is the old default.
- AgX looks (`view_settings.look`): `None, AgX - Punchy, Greyscale, Very High Contrast, High Contrast, Medium High
  Contrast, Base Contrast, Medium Low Contrast, Low Contrast, Very Low Contrast`.
- Use AgX for photoreal light, `Khronos PBR Neutral` to keep product and asset colours true, `Standard` for data and
  flat looks. Display devices: `sRGB, Display P3, Rec.1886, Rec.2020, Rec.2100-PQ, Rec.2100-HLG`.
- Exposure and gamma live in `view_settings.exposure` (0.0) and `gamma` (1.0); change exposure, not light power, to
  re-expose a finished render.
- Data maps (normal, roughness, displacement, height) use image colour space Non-Color; colour maps use sRGB.

## 3. EEVEE preview (engine id `BLENDER_EEVEE`)

- `scene.eevee.use_raytracing` default False; method `ray_tracing_method` in `PROBE, SCREEN` (default SCREEN);
  `taa_render_samples` 64; `fast_gi_method` in `AMBIENT_OCCLUSION_ONLY, GLOBAL_ILLUMINATION` (default GI);
  `use_shadows`, `shadow_ray_count`, `shadow_step_count`.
- Use EEVEE for look-dev speed and Cycles for the final: Random Walk subsurface and curve shapes differ between them.
- The old 2.8 to 4.1 EEVEE checkboxes (SSR, GTAO, Bloom, Soft Shadows) are gone; follow only 5.x tutorials.

## 4. Game realistic preview

- Eevee with `AgX` or `Khronos PBR Neutral`, Cycles for the baked maps only. Match the engine's tone mapper when you
  judge albedo and roughness. Details: `pbr-game-assets.md`.

## Traps

- 4096 samples with a denoiser off left running for a still: very long renders. Cap samples and check the time budget.
- OptiX needs an NVIDIA GPU. Device selection (OptiX, HIP, oneAPI, Metal) is in `blender-render`.
- Normal or roughness image left on sRGB: the look changes with the view transform too.
