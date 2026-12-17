# Matrix: water (lake, river, sea, pool)

How each style changes water. `(?)` = unverified estimate. Technique: `blender-environment` (`water`).

| Style | Geometry and usual range | Texture | Shading, edges, render | Breaks it |
|---|---|---|---|---|
| psx | flat quad, 2-50 tris; UV scrolled, blended | 32-64 px, scrolled | flat, vertex colour, semi-transparent | refraction; smooth waves |
| n64 | scrolling-texture plane, blended | 32-64 px Linear | fog, vertex alpha | reflections |
| ps2 | translucent plane with environment map | 128-256, env map | specular glint, bloom | ray-traced reflection |
| dc-gc | cel ripples on a flat plane | painted ripple | cel highlight | gradient water |
| lowpoly-anime | plane + painted ripples | 256 | cel | foam normal detail |
| lowpoly | flat colour plane, faceted waves (low subdivision + Shade Flat) | none, palette | Shade Flat, 1 colour + alpha | smooth waves; texture |
| voxel | flat block colour | none | flat | ripples; transparency |
| pixel-3d | animated 3D plane, pixel tiles | 16-32 frames (?) | point light glints | smooth gradient |
| anime | cel highlight band, painted foam | painted foam | cel + shore line | PBR reflection |
| toon | flat colour + cel ripple | flat | 2-step | realistic reflection |
| ghibli | painted reflection and sky colour, soft | painted | soft | physical waves |
| spiderverse | stylized flat, line | flat | line, halftone | smooth |
| handpainted | painted foam blended with the water texture; foam changes with calm and stormy states (Sea of Thieves) | painted | saturated, soft bloom | photo normals |
| cartoon | thick glossy-soft water | clean | soft Principled | white caps noise |
| clay | glossy-soft clay | bump | matte-glossy | transparency |
| realistic-game | Ocean modifier or flat plane with a water shader, screen-space reflections, foam | normal maps, foam texture | Principled (transmission), AgX | no depth fade; mirror-flat |
| photoreal | Ocean modifier + Cycles, caustics, foam, path-traced | HDRI + 4K+ | Cycles, transmission bounces | low samples; no volume absorption |

Build notes
- Ocean modifier (`type 'OCEAN'`, verified properties): `geometry_mode`, `resolution`, `spatial_size`, `wave_scale`,
  `choppiness`, `use_foam`, `foam_coverage`, `wind_velocity`, `time`.
- Material alpha: `surface_render_method` `'DITHERED'` (default) or `'BLENDED'` (verified). Blended water sorts as one
  transparent surface; set per-material, not per-object.
- Cycles caustics and refraction: Principled `Transmission Weight` (5.x socket name, verified), IOR 1.33 (?).
