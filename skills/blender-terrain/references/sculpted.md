# Sculpted terrain

Sculpting is hand work: the agent builds the base, sets the tools, then checks numbers; the owner sculpts. Properties and operators below were run in Blender 5.3.1 headless; sculpt strokes cannot be tested headless.

## When to sculpt

Hero shots, a specific cliff, a mountain pass the owner described, or fixing a generated terrain. For anything repeatable or large, generate (`ant-landscape.md`, `gn-terrain-erosion.md`) and sculpt only the last 10 %: sculpt edits on a modifier-generated terrain need a real mesh first (apply the modifier or use `bpy.data.meshes.new_from_object(evaluated)`).

## Base mesh options

| Base | How | Good for | Cost |
|---|---|---|---|
| Subdivided grid + Multires | Add > Mesh > Grid, Multires modifier, Subdivide | keeps a regular grid, bakes to a heightmap cleanly | `bpy.ops.object.modifier_add(type="MULTIRES")` then `bpy.ops.object.multires_subdivide(modifier="Multires", mode="CATMULL_CLARK")`: 1 level made |
| Voxel remesh | Object Data > Remesh > Voxel Size, Remesh (hotkey `Ctrl+R` in sculpt mode `(unverified)`) | big shape changes, overhangs | `me.remesh_voxel_size`, `bpy.ops.object.voxel_remesh()`: a 32 x 32 grid at 1.0 voxel gave 20,808 verts |
| Dyntopo | Sculpt mode > header Dyntopo | detail only where you paint | `bpy.ops.sculpt.dynamic_topology_toggle()`; sculpt tool settings `detail_size` (12.0), `detail_percent`, `constant_detail_resolution`, `detail_type_method` (`RELATIVE`, `CONSTANT`, `BRUSH`, `MANUAL`), `detail_refine_method` |
| Quad remesh | Object > Quad Remesh | clean topology for retopo | `bpy.ops.object.quadriflow_remesh` exists |

Voxel size = real scale: a 1 km terrain at 0.5 m voxels is millions of verts. Sculpt the big forms at 5 to 20 m, add detail with displacement textures (`displacement-heightmaps.md`) or a second pass.

## Tools and settings

- Sculpt mode: Tab menu or `bpy.ops.object.mode_set(mode="SCULPT")` (worked). Brushes are assets in 5.x (file `essentials_brushes-mesh_sculpt.blend`): Draw, Clay, Clay Strips, Clay Thumb, Grab, Snake Hook, Smooth, Relax Slide, Pinch/Magnify, Crease, Flatten/Contrast, Fill/Deepen, Scrape/Fill, Plateau, Layer, Inflate/Deflate, Mask, Blob, Pose, Boundary, Density, Trim and more (about 60 in the file, cloth and paint brushes included). Pick from the tool shelf or the brush selector (Shift+Space in the viewport is the quick access `(unverified)`).
- Symmetry off for terrain: set `tool_settings.sculpt.use_symmetry_x/y/z` to False (properties exist; the defaults were not checked).
- Form order: Grab and Clay Strips for mountains and valleys; Layer for plateaus and benches; Flatten for roads and pads; Smooth to remove noise; Crease for ravines; Pinch for ridge lines. Strength low, many strokes.
- Stylized terrain: Plateau and Flatten with Smooth; low-poly styles: voxel remesh at a big voxel, then Decimate or Planar dissolve for facets.
- Scale reference: place a 1.8 m human or a 3 m tree proxy before sculpting.

## From sculpt to heightmap (any mesh, not only a grid)

Ray cast down on a regular grid; this reads any terrain mesh, sculpted or not:

```python
ok, loc, nrm, idx = real.ray_cast(Vector((x, y, 1000.0)), Vector((0, 0, -1)))   # object space, apply scale first
```

Verified: a 33 x 33 grid on the 1 km terrain; **the samples on the max-x column and max-y row missed (65 of 1,089)**, because a ray on the open boundary hits nothing: inset the outer samples by 1e-3 m. Expect misses over holes or overhangs: record them and fill (nearest or the minimum). The ray cast needs the evaluated mesh as a real object (`new_from_object(evaluated)`), and a `view_layer.update()` before casting. It is slow in pure Python: 1,089 casts is fine, 1025 x 1025 needs a numpy-based method or a top-down ortho render (`blender-vegetation/references/game-ready.md` has the ortho setup; the value channel needs an Emission material of Position Z, Standard view transform, 32-bit EXR, not run for height).

## Multires to texture

Sculpt at Multires level 3 to 5, then bake displacement / normals to the base (Multires Bake). Multires brushes `Smear Multires Displacement` and `Erase Multires Displacement` exist among the assets. The bake workflow itself was not run `(unverified)`.

## Owner hand-off

Say which object is the sculpt mesh, that re-running a generator overwrites it, and save a numbered copy first. Keep the generator script and its parameters next to the file.

## Checks

Vertex count per level, bounds in metres, z min and max, symmetry flags off, slope percentiles against the game's walkable-slope limit (as in `gn-terrain-erosion.md`).
