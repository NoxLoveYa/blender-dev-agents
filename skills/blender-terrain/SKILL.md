---
name: blender-terrain
description: "Terrain in Blender 5.3: A.N.T. Landscape, geometry-nodes terrain and erosion approximations, displacement and heightmaps (16-bit images, height scale, adaptive subdivision), sculpted terrain, round trips with Gaea and World Machine, terrain texturing (slope and height blends, triplanar, splat maps), rocks and scatter on terrain, and terrain for game engines: chunking, LODs, heightmap export for Godot, Unity, Unreal and Roblox, collision. Use for landscapes, mountains, islands, canyons and any ground surface."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Terrain

Target: render may displace a dense mesh; game exports heightmaps and masks (`references/game-export.md`).

What a style changes on terrain is in `blender-style-lexicon/references/terrain.md`; rocks, water and sky are in `blender-environment`; plants in `blender-vegetation`. Everything here was run in Blender 5.3.1 headless unless marked `(unverified)`.

## Rules

1. **Fix the real numbers first:** width and depth in m, height range in m, vertex spacing in m (`size / (verts - 1)`), 1 Blender unit = 1 m (Scene > Units Metric, Meters, scale 1.0). 
2. **Heights are 32-bit EXR or 16-bit.** 8-bit PNG gave 215 levels (0.16 m steps) against 13,360 for 16-bit. Godot reads PNG as 8-bit only: give it EXR (RGB) or R16. Write a sidecar with min, max, size: R16 and PNG keep none.
3. **A noise "Height" is a multiplier, not the peak** (Height 120 peaked at 50.7 m). A.N.T. clamps at `maximum` (default 1.0): `height=100` gave 1.0. Measure z min and max, then rescale.
4. **Displace modifier `mid_level` defaults to 0.5:** set 0.0 or the terrain sinks by half its range. Material displacement defaults to `BUMP` (no movement): set `mat.displacement_method = "DISPLACEMENT"`.
5. **Geometry-nodes terrain needs a `Set Material` node** (a slot on the object showed white); modifier inputs are `md.properties.inputs.Socket_N.value`; `Grid` vertices are x-major (sort with `np.lexsort` before reshaping).
6. **Adaptive subdivision (Cycles) is a modifier setting** (`use_adaptive_subdivision`, on Subdivision Surface, last in the stack); `ob.cycles.use_adaptive_subdivision` and the Experimental feature set are gone.
7. **Chunks share their border row** (129-vertex tiles of a 257 grid matched); LOD by halving samples (129, 65, 33, 17). Roblox's engine limit is 20,000 tris per mesh: 65 to 97 verts per side.
8. **Texture by slope and height:** slope = `1 - normal.z` (30 degrees = 0.134), height from world Z; triplanar Image Texture (`projection = "BOX"`) on cliffs; export masks, not the procedural material.
9. **A.N.T. scripts need `refresh=True`**; the Eroder only runs on a square A.N.T. grid.

## Routing

| Task | Load |
|---|---|
| A.N.T. Landscape: install, operator settings, presets, Eroder, slope map | `references/ant-landscape.md` |
| Geometry-nodes terrain, erosion approximation, noise types, slope attribute | `references/gn-terrain-erosion.md` |
| Heightmaps: bit depth, writing PNG16 / EXR / R16, Displace modifier, Cycles displacement, adaptive subdivision, units | `references/displacement-heightmaps.md` |
| Sculpted terrain: base mesh, voxel remesh, Multires, brushes, sculpt to heightmap | `references/sculpted.md` |
| Gaea and World Machine round trips | `references/external-generators.md` |
| Texturing: slope / height blend, triplanar, splat maps, styles, scatter on terrain | `references/texturing.md` |
| Game export: Godot Terrain3D, Unity, Unreal, Roblox, chunks, LODs, collision | `references/game-export.md` |

## Teach

- A heightmap is a grey image of height: pixel = height, so size in metres, range in metres and bit depth are the whole contract.
- Resolution and vertex spacing trade detail for cost: 1 km at 257 verts is 3.9 m between points; halve the spacing, quadruple the vertices.
- Render terrain (displacement, adaptive, one image) and game terrain (chunks, LODs, heightfield collision) are different builds of the same height data.

## Do

1. Ask the style, extent, engine and whether the owner will sculpt; take the numbers for Rule 1.
2. Generate: A.N.T. for a quick look, geometry nodes for parametric or game extents, Gaea / World Machine for real erosion.
3. Evaluate by script: vertex count, bounds, z min and max, slope percentiles; fix the range.
4. Write the heightmap(s) and sidecar; read them back and print the error in metres.
5. Material by slope and height; scatter with masks; render three angles and look.
6. For a game: chunk with shared borders, LOD, export, re-read the file, and report size, range, spacing to the engine side.

## Learn more

- "This Free Blender Add-on Builds Entire Landscapes" (My Quick Path, 2026-09) https://www.youtube.com/watch?v=tq7RUAokDVM: A.N.T. and Eroder; free, beginner.
- "How To Create Terrain and Landscapes" (ChuckCG) https://www.youtube.com/watch?v=FOMmvspCcQk: erosion, materials, scatter; free, beginner (4.2/4.3).
- Gaea, "Import a Gaea terrain into Blender" https://docs.gaea.app/guides/use-in/apps/blender.html: displacement setup; free, intermediate.
