# Realistic render presets (Blender 5.3)

Defaults were read in headless 5.3.1. Deeper render topics live in
`blender-render`.

## 1. Cycles (character or scene)

Samples, threshold, denoiser and bounces: `CYCLES_DEFAULT`, then offer the user faster or better
(`blender-render/references/cycles.md`, which also lists every default). The script sets only the look and the file.

```python
import bpy
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles_curves.shape = "THICK"      # close-up hair; "RIBBONS" for distance
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"
sc.display_settings.display_device = "sRGB"
im = sc.render.image_settings
im.media_type = "IMAGE"               # 5.0: before file_format
im.file_format = "PNG"; im.color_depth = "16"
```

- 5.2: Render > Performance > Texture Cache and Auto Generate (`scene.render.use_texture_cache`,
  `use_auto_generate_texture_cache`) write `.tx` files into a `blender_tx/` folder: lower load time and memory with many
  4K to 8K textures. In Simplify, `cycles.texture_limit_render` caps textures in renders (`texture_limit`: viewport only).
- 5.3: DLSS denoises the viewport only (NVIDIA, driver 620 or newer). Final renders use OIDN or OptiX.
- Hair and eyes need more samples than skin: test a close-up of the strands and the cornea before the user settles on a
  preset.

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

- An untouched scene has 4096 samples and can run very long: time one frame and tell the user the total first.
- OptiX needs an NVIDIA GPU. Device selection (OptiX, HIP, oneAPI, Metal) is in `blender-render`.
- Normal or roughness image left on sRGB: the look changes with the view transform too.
