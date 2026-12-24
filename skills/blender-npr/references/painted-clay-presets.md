# Render settings for painted, cartoon and clay renders

Names and values read or measured in Blender 5.3.1 headless; settings marked "start" are starting values, not measured targets. The general render pipeline (GPU, denoise, output, batch) is `blender-render`; cel and outline settings and the measured view-transform table are in `render-presets.md`.

## Colour management

- `Standard`: painted textures stay as painted.
- `Khronos PBR Neutral`: closest to Standard, still rolls off highlights. Good when AgX is too grey.
- `AgX` (default): handles bright light best, desaturates saturated colour.

Khronos PBR Neutral compresses highlights only and leaves most base colours near unchanged (constants and source: `blender-render/references/colour-management.md`). Compare on a real test frame; do not judge on a flat colour square. `bpy` exposes the view transforms as `Standard`, `ACES 1.3`, `ACES 2.0`, `Khronos PBR Neutral`, `AgX`, `Filmic`, `Filmic Log`, `False Color`, `Raw`.

## Presets

| Setup | Engine | View | Lights | Settings (start) |
|---|---|---|---|---|
| Hand-painted | `BLENDER_EEVEE`, `eevee.taa_render_samples` 32 | Standard | One Sun key, strength 2 to 3, plus a coloured world fill; or unlit Emission | `eevee.use_raytracing` off; shadows on; Roughness 1 materials |
| Cartoon 3D, game preview | `BLENDER_EEVEE`, 64 samples | AgX or Khronos PBR Neutral | Key, rim and soft fill (area lights), coloured world | Raytracing on for contact shadows, soft shadows |
| Cartoon 3D, film | `CYCLES`, `CYCLES_DEFAULT` (`blender-render/references/cycles.md`) | AgX | Key, rim, fill; HDRI as ambient | DOF mild; bright, saturated base colours |
| Clay | `CYCLES_DEFAULT` | AgX | One large softbox area light, soft bounce | Subsurface on; shallow DOF; bump from noise |

Engine ids: `BLENDER_EEVEE`, `BLENDER_WORKBENCH`, `CYCLES` (there is no separate Eevee Next id in 5.3).

## Settings that matter

| Setting | Value | Why |
|---|---|---|
| `scene.eevee.use_raytracing` | off for hand-painted, on for cartoon previews | Flat painted looks do not want reflections; cartoon previews want soft contact shadows |
| `scene.eevee.use_shadows` | on | Painted light plus soft real shadow grounds objects |
| `light.shadow_soft_size`, Sun `light.angle` | Large for soft clay and cartoon light | Soft shadows (clay: big softbox) |
| `material.use_backface_culling` | off for painted double-sided cards | Foliage, flags |
| `scene.render.filter_size` | 1.5 default | Pixel filter width |
| `scene.render.film_transparent` | on for compositing over painted backgrounds | |
| Texture interpolation | `Linear` for painted, `Closest` for pixel-style | Painted textures need smoothing; check mipmaps for fine lines |
| `camera.dof.use_dof`, `aperture_fstop` | On for clay (about f/2 to f/4) and film cartoon; off for hand-painted games | Miniature or cinematic feel |
| Sun Disc in the Sky Texture | Off if you do not want the sun to light the scene | 5.3 change |

## Bake light into the diffuse (hand-painted)

When the paint should hold the lighting: Cycles, Bake type Diffuse with `pass_filter={"DIRECT", "INDIRECT", "COLOR"}` to include light (verified enums and the vertex-colour bake ran), or type AO for an AO layer (`bpy.ops.object.bake(type="AO", target="IMAGE_TEXTURES")`). Save the image. Paint the final grading on top; see `painted-textures.md`.

## Pre-render checklist

1. View transform set deliberately (Standard for paint, AgX or Neutral for PBR looks).
2. Test frame at final size; no stair-stepped edges (samples), no fireflies (clamp or denoise).
3. Stepped modifier and noise driver in step for clay and stop-motion shots.
