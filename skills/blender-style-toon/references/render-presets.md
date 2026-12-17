# Render presets for toon and NPR looks

Values read or measured in Blender 5.3.1 headless (`t3.py`, `t9.py`, `t15.py`); the shared render pipeline (Cycles, output, batch) is in `blender-render`. Apply with the Python below, then render a flat-colour test frame.

## Colour management: Standard against AgX

Same linear emission colour `(0.8, 0.12, 0.12)` rendered through each view transform (sRGB display, look None, red / green channel):

| View Transform | Pixel (R, G, B) | Reading |
|---|---|---|
| Standard | 0.906, 0.380, 0.380 | Colour as authored |
| Khronos PBR Neutral | 0.882, 0.314, 0.314 | Closest to Standard of the tone mappers; keeps saturation |
| AgX (default) | 0.784, 0.427, 0.404 | Red drops, green and blue rise: washed, less saturated |
| Filmic | 0.773, 0.420, 0.420 | Same wash |
| Raw | 0.796, 0.118, 0.118 | Not display-encoded; dark and wrong for finals |

Rules:
- **Standard for cel, anime, Spider-Verse and painted looks.** Colour is chosen in the ramp and texture; a tone mapper changes the hue and flattens the contrast between tones. The default view is AgX, so set it in every new scene or a toon will look grey.
- AgX or Khronos PBR Neutral suit stylized-PBR (`blender-style-stylized` cartoon and clay) and anything with bright highlights.
- Look under Standard: None, or one of the contrast looks (`Very High Contrast` ... `Very Low Contrast`). A High Contrast look is common for toon (Motion Slickness). Under AgX the looks are `AgX - Punchy`, `AgX - High Contrast` and so on.
- Display device: sRGB. Keep Exposure 0 and Gamma 1.

```python
sc.view_settings.view_transform = "Standard"     # also "AgX", "Khronos PBR Neutral", "ACES 1.3", "ACES 2.0", "Filmic", "Raw"
sc.view_settings.look = "None"
sc.display_settings.display_device = "sRGB"
```

## Presets

Common to all: `sc.render.engine = "BLENDER_EEVEE"` (the engine list is Eevee, Workbench, Cycles; there is no separate Eevee Next id), Standard view, `sc.eevee.use_raytracing = False` for flat looks, hard-stepped shading, no AgX.

Samples, strengths and widths below are starting values, not measured targets.

| Look | Engine and samples | Lights | Outline | Compositor and extras |
|---|---|---|---|---|
| Anime game (Genshin-like) | Eevee, `taa_render_samples` 32 | One Sun key from the camera side, strength about 3, small angle; weak coloured world | Hull, thickness 0.01 to 0.03 | Optional rim and Glare |
| Guilty Gear Xrd-like | Eevee, 32 | One fixed key per character, not the scene light | Hull with vertex-group width | Limited animation (on twos) |
| Anime render, Ghibli-like | Eevee, 64 | Sun plus coloured fill world | Thin hull or none | Glare for glow, optional Kuwahara on backgrounds |
| Wind Waker-like toon | Eevee, 16 | Sun, two tones | Soft, thicker hull | None |
| Spider-Verse-like | Eevee, 32 | Sun plus coloured rims | Line Art with Noise | Mist-weighted colour offset, halftone, on twos |
| Cycles toon (rare) | Cycles with Toon BSDF | Any | Line Art or Freestyle (the hull does not work) | AgX is fine here |

## Settings that matter

| Setting | Value | Why |
|---|---|---|
| `scene.eevee.taa_render_samples` | 16 to 64 | Hard step edges need anti-aliasing; low counts show stair-steps |
| `scene.render.filter_size` | 1.5 default; try 1.0 for crisper lines (not measured) | Pixel filter width |
| `scene.eevee.use_shadows` | on for environments; per-light `light.use_shadow` off for characters | Character self-shadow is usually off |
| `scene.eevee.use_raytracing` | off | Raytracing adds soft reflections that fight a flat look |
| `light.angle` (Sun) | a few degrees | Small angle = crisp cast shadows |
| `light.shadow_soft_size` (point, spot, area) | 0 for hard shadows | |
| `scene.render.film_transparent` | on when compositing characters over painted backgrounds | |
| `scene.render.use_freestyle` | on only if Freestyle lines are wanted | Final render only |
| `material.use_backface_culling` | on for the outline material | Hull trick |
| Sun Disc in the Sky Texture | off for toon scenes | 5.3: the sun disc now lights the scene |

## Pre-render checklist

1. Standard view transform, Look None.
2. Shade Smooth plus custom normals on faces; no visible blotches when the light turns 360 degrees.
3. Outline culling on, hull flip on, material offset set; no black body.
4. Flat tones are flat: one ramp, no Linear interpolation.
5. Stepped modifier applied if the 2D look is wanted, camera not stepped.
6. A turntable of the light (every 45 degrees) renders without ugly flicker on the face.
