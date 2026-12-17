# Matrix: building (shell, interior, modular kit)

How each style changes a building. `(?)` = unverified estimate. Numbers are triangles. Technique: `blender-architecture`
(modular grid, trims); procedural: `blender-geometry-nodes`.

| Style | Geometry and usual range | Texture | Shading, edges, render | Breaks it |
|---|---|---|---|---|
| psx | box shells and modular rooms, under 500 per house (?); big quads are subdivided so affine warp stays small | 128 px modular, Closest; windows painted | vertex AO baked, flat, no real shadow | huge quads near the camera, unsubdivided |
| n64 | boxes with a roof wedge, 100-800 (?); stairs often a flat texture with fake light | 32-128 px Linear, tiling | fog hides the far wall | normal maps; sharp 2K textures |
| ps2 | modular, 1,000-5,000 per room (?) | 256-512 modular, baked light | baked shadow, bloom, fog | PBR trim sheets |
| dc-gc | cel boxes with chamfers | 128-256 | cel step + outline on the shell | outline on every window |
| lowpoly-anime | painted shell, 500-3,000 (?) | 256-512 painted | cel, soft | photoreal brick normals |
| lowpoly | boxes, wedge roofs, 100-2,000 (?); one palette | shared palette, vertex-colour panels | Shade Flat | per-building textures; smoothing |
| voxel | cube blocks, stacked | 16 px tiles | flat | bevels |
| pixel-3d | low-poly 3D box, pixel windows painted in the texture | 256-512 (?) Closest | point light, fog, tilt-shift | smooth textures |
| anime | cel shell with painted detail, 5,000-50,000 (?) | painted tile, hand-painted shadow masses | cel light, environments often more PBR than characters | character-level outline on everything |
| toon | cel shell, outline, bold simple shapes | flat colour | 2-step cel + outline | photo textures |
| ghibli | detailed painted buildings, soft roofs | painted, 1024-2048 | soft diffuse, low specular | clean uniform shading (no paint feel) |
| spiderverse | flat panels, line | flat + halftone | line on silhouette | smooth shading |
| handpainted | painted modular kit, chunky trims | painted 512-1024 (?) | baked AO, low specular | PBR trim sheets; grunge |
| cartoon | warped exaggerated volumes | clean 1-2K | soft Principled | straight realistic walls |
| clay | soft lumps | bump only | matte | sharp corners |
| realistic-game | modular 2-4K, metric sizes, trim sheets; module sizes must match the kit | 2-4K PBR, tiling | AgX, baked light or GI | wrong scale; texel density mismatch between modules |
| photoreal | detailed modular or scanned, real bevels | 4K+, displacement | Cycles, archviz scale, AgX | wrong unit scale; low samples |
