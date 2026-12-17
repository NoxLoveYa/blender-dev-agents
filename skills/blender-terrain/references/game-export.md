# Terrain for game engines

Engine facts are from each engine's docs (read 2026-12-17); Blender numbers were measured in 5.3.1 headless. No engine was run here: the owner or the engine skill confirms the import.

## Decide first

| Route | Engines | You deliver |
|---|---|---|
| Heightmap + masks | Godot Terrain3D, Unity Terrain, Unreal Landscape, Roblox Terrain | height image, splat masks, sidecar JSON (`displacement-heightmaps.md`, `texturing.md`) |
| Mesh chunks | any, and Roblox MeshParts | glb or fbx tiles with LODs and collision |

Heightmap route when the terrain is large, editable in engine, or needs the engine's streaming and painting. Mesh route for hand-shaped, small, stylized or flat-shaded levels.

## Per engine (heightmaps)

| Engine | Format | Size and scale | Gotchas |
|---|---|---|---|
| Godot 4 + Terrain3D | `.exr` real heights, RGB, 16 or 32-bit float; or `.r16` normalised 0..65535; `.raw` is read as r16 | any size; set `vertex_spacing` = m per pixel; import with `addons/terrain_3d/tools/importer.tscn`; region size 256 default, 1024 regions max; `import_scale`, `height_offset` | PNG is 8-bit only in Godot: terraced, do not use. r16 stores no size or range: enter `r16_size` and `r16_range` (min, max m). Normalised EXR needs `height_scale` = range and `height_offset` = min. `save_16_bit` off by default (precision above 256 m) |
| Unity Terrain | RAW 16-bit (`.raw` or `.r16`) | Terrain Settings > Texture Resolutions > Import Raw: Depth, Resolution, Byte Order, Flip Vertically, Terrain Size. Heightmap resolution is normally 2^n + 1: 257, 513, 1025, 2049, 4097 `(unverified)` | byte order **Windows** (little-endian) for what numpy wrote with `"<u2"`; the origin can come in flipped on Y: use Flip Vertically |
| Unreal Landscape | 16-bit grayscale PNG, 8-bit `.r8`, 16-bit `.r16`, RAW with JSON sidecar | Z scale = max height (m) x 100 x 0.001953125: 41.66 m gives 8.14. Landscape quad sizes 127, 253, 505, 1009 (default), 2017, 4033 px (one secondary source). X/Y scale is in cm per sample: 3.906 m spacing = 390.6 `(derived, check)` | the 16-bit PNG must be grayscale; tiled names `name_x0_y0.png` import as tiles; Flip Y Axis option exists |
| Roblox Terrain | `.png` or `.jpg`, up to 4096 x 4096 | Studio stretches the image over the selected region; 1 pixel per voxel (4 studs) gives full detail, a warning shows past 2 voxels per pixel; height comes from the region's size Y | bit depth is not stated in the docs: assume 8 bits and expect terraces on tall maps. Colormap: exact RGB key with hard edges (Water 12,84,92; Snow 195,199,218; Air 255,255,255), no anti-aliasing |

Orientation: Blender row 0 is the south edge in the image; R16 files are written top row first (flip with `np.flipud`). If the engine shows the terrain mirrored, flip and re-import; do not rotate the Blender scene.

## Mesh route

- Export: `bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_apply=True, export_yup=True)`; `export_apply` bakes the geometry-nodes modifier. The result is Y-up: bounds were (-500, 0, -500) to (500, 44.3, 500) for the 1 km terrain (Blender y became -z). Attribute names starting with `_` can be exported with `export_attributes=True`.
- **Shade smooth before export**: the flat-shaded 66,049-vertex terrain exported 260,668 vertices (4 per face); smooth shading shares them (smooth count not measured). Use `Set Shade Smooth` in the nodes.
- Tile size: n x n vertices make `(n-1)^2 x 2` tris. 129 verts (2^7 + 1) = 32,768 tris, 65 = 8,192. **Roblox limits a MeshPart to 20,000 tris (engine limit)** (Creator Hub specifications): use 65 or 97 vertices per side (97 = 18,432 tris) and split the terrain into tiles.
- Chunk a 257 x 257 height grid into 129 x 129 tiles: 4 tiles; **the neighbouring tiles must share their border row**: tile edge rows compared equal (`np.array_equal`). A tile with its own noise sample on the border cracks the seam.
- LOD levels: take every 2nd sample: 129, 65, 33, 17, 9 vertices per side. Higher LOD neighbours next to a lower one crack: let the lower LOD take its border from the higher level, or hide cracks with skirts `(not run)`.
- Mesh LODs by Decimate on the 65,536-face terrain: `DISSOLVE` with `angle_limit = 0.05` rad gave 19,114 faces; `COLLAPSE` ratio 0.1 gave 11,808. Planar dissolve keeps flat plains cheap; collapse keeps the silhouette but triangulates.
- Vertex spacing, starting values (not sourced): render terrain 0.5 to 2 m near the camera, game terrain 1 to 4 m, far chunks 16 m or more.

## Collision

Use the heightfield data, not the render mesh, where the engine offers it (Godot `HeightMapShape3D`, Unity and Unreal terrain colliders `(unverified)`). For a mesh route build collision from LOD1 or LOD2 (a quarter or less of the render tris) and exclude decoration. Rocks and trees get their own simple shapes.

## Sidecar and checks

```python
json.dump({"size_m": 1000, "px": 257, "spacing_m": 3.906, "min_m": zmin, "max_m": zmax,
           "format": "r16 little-endian, row 0 = north", "tool": "blender 5.3.1"}, open("terrain.json", "w"))
```

Then: re-read the image and print the max error in metres; print z min and max; confirm vertices per tile and the seam rows; keep the numbers the engine will be asked for (size, range, spacing) in the final report.

## Learn

Terrain3D "Importing & Exporting Data" https://terrain3d.readthedocs.io/en/latest/docs/import_export.html (read in full); Unreal "Importing and Exporting Landscape Heightmaps" https://dev.epicgames.com/documentation/unreal-engine/importing-and-exporting-landscape-heightmaps-in-unreal-engine; Unity "Working with Heightmaps" https://docs.unity3d.com/6000.2/Documentation/Manual/terrain-Heightmaps.html; Roblox "Environmental terrain" https://create.roblox.com/docs/parts/terrain and "Terrain Editor" https://create.roblox.com/docs/studio/terrain-editor.
