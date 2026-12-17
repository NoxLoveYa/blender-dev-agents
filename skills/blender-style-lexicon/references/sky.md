# Matrix: sky (sky, clouds, fog, world lighting)

How each style changes the sky and world light. `(?)` = unverified estimate. Technique: `blender-environment`
(`sky-atmosphere`); HDRI recipes per style: `blender-asset-libraries` (`hdri-lighting`).

| Style | Geometry and usual range | Texture | Shading, edges, render | Breaks it |
|---|---|---|---|---|
| psx | gradient vertex-colour dome; cloud sprites (a few planes) | 64-128 sprites | unlit, flat gradient, fog colour matches the horizon | HDRI; volumetric clouds |
| n64 | skybox, or a painted dome | 128-256 | fog matches the sky | dynamic sky |
| ps2 | skybox 512-1024 | 512-1024 | env map for reflections, bloom | HDRI floating-point detail |
| dc-gc | flat gradient, painted clouds | 256 | flat | physical sky |
| lowpoly-anime | painted dome | 256-512 | flat | physical sky |
| lowpoly | solid colour or gradient dome; low-poly clouds | none | World colour flat, strength 1.0, small-angle Sun for crisp shadows | HDRI; Sky Texture |
| voxel | flat colour; cube clouds | none | flat | smooth gradients |
| pixel-3d | painted skybox, fog | 512+ painted | fog, bloom | physical sky |
| anime | painted gradient, cel clouds | painted | cel step on clouds, one Sun from the camera side | HDRI lighting the character (use it for reflections only) |
| toon | flat gradient, cel clouds | flat | flat | HDRI diffuse light |
| ghibli | painted soft clouds, big cumulus shapes | painted 2048 | soft, warm, bloom | hard physical sky |
| spiderverse | flat gradient, halftone | flat | halftone | smooth |
| handpainted | painted saturated sky, soft bloom | painted | saturated | grey realistic sky |
| cartoon | clean gradient + stylized clouds | clean | soft | HDRI noise |
| clay | soft gradient | none | soft | harsh sun |
| realistic-game | HDRI or Sky Texture, volumetric fog and clouds | 4K-8K HDRI | AgX; Sun lamp matched to the HDRI sun | HDRI not rotated to the sun |
| photoreal | HDRI + Sky Texture + volumetric clouds | 8K+ HDRI | Cycles, AgX | wrong exposure; HDRI not matched to the Sun lamp |

Build notes (verified in 5.3 headless)
- Sky Texture `sky_type` enum: `SINGLE_SCATTERING`, `MULTIPLE_SCATTERING`, `PREETHAM`, `HOSEK_WILKIE`. Properties
  include `sun_disc`, `sun_size`, `sun_intensity`, `sun_elevation`, `sun_rotation`, `altitude`, `air_density`,
  `aerosol_density`, `ozone_density`. One source says the 5.3 sun disc now contributes to light: turn `sun_disc` off
  to get old toon lighting back (single source).
- EEVEE world sun: `world.sun_threshold`, `world.sun_angle`, `world.use_sun_shadow` exist; mist for fog:
  `world.mist_settings` (`start`, `depth`, `falloff`) and `view_layer.use_pass_mist = True`.
- Sun lamp `angle` defaults to 0.00918 rad (0.526 deg): crisp shadows; raise for soft ones.
- Light Path `Is Camera Ray` -> Mix Shader keeps an HDRI for light and a flat colour for the camera.
