# Matrix: rock (rock, boulder, cliff)

How each style changes a rock. `(?)` = unverified estimate. Numbers are triangles. Technique: `blender-environment`
(sculpt, displace, remesh, decimate); scatter on terrain: `blender-terrain`.

| Style | Geometry and usual range | Texture | Shading, edges, render | Breaks it |
|---|---|---|---|---|
| psx | 10-30 tris, ico sphere pushed into a lump | shared 64 px, baked vertex AO | flat shade | smooth normals; detail |
| n64 | low-poly rounded, 30-150 (?) | 32-64 px Linear | smooth Gouraud, fog | per-face shading |
| ps2 | 100-300 (?); cliffs as tiled textured walls | 256-512 tiled | baked shadow | 2K scans |
| dc-gc | cel lumps, 100-400 (?) | none or 128 | cel, outline | gradient shading |
| lowpoly-anime | faceted | 256 | cel | normal maps |
| lowpoly | 100-500 faceted (Decimate Planar or hand-pushed vertices) | palette | Shade Flat, flat colour | smooth shading |
| voxel | cube rock | 16 px | flat | smooth; bevel |
| pixel-3d | low-poly 3D, 256-512 (?) | pixel-style Closest | point light | smooth texture |
| anime | cel + painted AO, 1,000-5,000 (?) | painted | cel, outline | noisy photo rock texture |
| toon | cel, outline | flat | 2-step | specular |
| ghibli | painted gradient | painted | soft | hard specular |
| spiderverse | flat cel, line | flat | line | smooth |
| handpainted | painted, no grunge, chunky planes | painted | low specular | grunge overlays |
| cartoon | rounded clay-like volumes | clean | soft | scanned rock |
| clay | soft lumps | bump | matte | sharp cracks |
| realistic-game | 5,000-20,000 LOD0 (?), sculpt then bake normal + AO; scatter instances | 2-4K tiling + trim | Principled, AgX | repeated identical rocks; no AO |
| photoreal | scanned or high-poly displacement | 4K+ | Cycles, displacement | tiling visible |

Build recipes that exist in 5.3 (property names verified headless)
- Faceted rock: Remesh modifier `mode` is one of `BLOCKS`, `SMOOTH`, `SHARP`, `VOXEL`; `voxel_size`, `octree_depth`,
  `use_smooth_shade`. Then Decimate (`decimate_type` COLLAPSE, UNSUBDIV or DISSOLVE = the Planar mode; `ratio`) and Shade Flat.
- Displaced rock: Displace modifier (`strength`, `mid_level`, `texture`, `texture_coords`).
