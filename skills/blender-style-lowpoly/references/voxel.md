# Voxel and blocky (id `voxel`)

Worlds and characters from cubes: hard edges, flat colour, 16 px block tiles (Minecraft), or palette colours
(MagicaVoxel, Crossy Road). A cube is 12 triangles; only the faces you can see are built.

## Numbers

| Item | Value | Source |
|---|---|---|
| Tris per cube | 12 (6 faces); exposed faces only: 2 tris each | arithmetic |
| Block texture | 16x16 px per tile (Minecraft) | lexicon (unverified) |
| Character | 1,000-3,000 tris | lexicon (unverified) |
| Minecraft-style person | head 8x8x8, body 8x12x4, each arm and leg 4x12x4 texels (32 high) on a 64x64 skin | widely documented; not re-checked |
| Voxel size | usually one unit (0.1 m for characters, 1 m for blocks); mixed sizes only when planned | |

## Route A: model in MagicaVoxel, import

1. Model and paint in MagicaVoxel (free, external). Export `.vox` (or `.obj` / `.ply`).
2. `.vox`: install the extension **MagicaVoxel VOX format** (AstrorEnales, free, Blender 4.2 LTS and newer; Edit >
   Preferences > Get Extensions, path unverified). Then File > Import > MagicaVoxel (.vox). Options: meshing (cubes, quads, greedy,
   greedy watertight), materials (vertex colour, material per colour, 256x1 texture, textured UV unwrap), voxel size
   in metres, Join Models, Center Origins, voxel hull. Blender has **no built-in .vox importer** (checked: no such
   operator). Not run here (extension not installed): (unverified).
3. `.obj` / `.ply`: `bpy.ops.wm.obj_import(filepath=..., forward_axis=..., up_axis=...)` (parameter names verified;
   the old `import_scene.obj` is the removed 3.x route). `bpy.ops.wm.ply_import(import_attributes=True)` keeps colours.
4. After import: Triangulate, count, set Image Texture to `Closest` if a texture came along.

## Route B: voxels from code (verified)

A 3D array in, an exposed-face mesh out, one palette cell per colour index (use `palette_image` and
`palette_material` from `palette-texturing.md`).

```python
import bpy, bmesh
import numpy as np

def voxels_to_mesh(name, grid, hex_colors, size=1.0):
    """grid: 3D int array [x][y][z]; 0 = empty, k>0 = colour hex_colors[k-1]."""
    g = np.pad(np.asarray(grid), 1)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    verts = {}
    def v(p):
        if p not in verts:
            verts[p] = bm.verts.new(tuple(c * size for c in p))
        return verts[p]
    dirs = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),     # neighbour, 4 corners (outward)
            ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]),
            ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]),
            ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
            ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
            ((0, 0, -1), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)])]
    for x, y, z in zip(*np.nonzero(g)):
        k = int(g[x, y, z])
        for (dx, dy, dz), corners in dirs:
            if g[x + dx, y + dy, z + dz] == 0:
                f = bm.faces.new([v((x - 1 + cx, y - 1 + cy, z - 1 + cz)) for cx, cy, cz in corners])
                for l in f.loops:
                    l[uv].uv = ((k - 0.5) / len(hex_colors), 0.5)
    bm.to_mesh(me)
    bm.free()
    me.shade_flat()
    return me

r = 4
x, y, z = np.mgrid[-r:r + 1, -r:r + 1, -r:r + 1]
sphere = ((x**2 + y**2 + z**2) <= r * r).astype(int)           # colour index 1
me = voxels_to_mesh("ball", sphere, ['#e63946'], size=0.1)
```

Measured: a 6x5x4 solid box gives 148 faces (the formula `2(ab+ac+bc)`), all facing outward, shared vertices; the
r = 4 voxel sphere gives 294 faces and no non-manifold edges. Arrays index `[x][y][z]`; the mesh origin is the
corner of voxel (0,0,0).

## Route C: blocks from a smooth model (Remesh)

Modifier > Remesh, `mode = 'BLOCKS'`, `octree_depth` 4-6 (resolution doubles per step), `scale` 0.9 (fits the
bounds), `use_remove_disconnected = False`, `use_smooth_shade = False`. A UV sphere at depth 4 became 966 axis-aligned
quads. `mode = 'VOXEL'` with `voxel_size` gives a smoother, denser shell (1,842 faces at 0.1) - not blocky. Apply the
modifier, then colour by painting vertex colours or by `assign_palette`.

## Merge flat faces (greedy meshing by hand)

Edit mode, select all, `Mesh > Clean Up > Limited Dissolve` (menu path unverified; the operator is verified) with a **small angle (1 degree)** and **Delimit = UV** (or
Material). Faces of one colour (one UV cell) merge into big rectangles; colour borders stay. Test: a 6x4x3 box in
two colours went from 108 to 10 faces. Script form:

```python
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.dissolve_limited(angle_limit=0.0175, delimit={'UV'})
bpy.ops.object.mode_set(mode='OBJECT')
```

The result has n-gons and T-junction vertices; Triangulate before export. For a game with chunked terrain use the
importer's greedy mode or the engine's own mesher.

## Textures

- Palette colours: `palette-texturing.md` (cell centre UVs).
- Painted 16x16 tiles: make an atlas of tiles with `Closest`; UVs span a tile's four corners instead of its centre;
  that is a small change to the UV loop (unverified).
- Never `Linear` or mipmapped on blocks at a distance: the tiles smear; set Closest in the engine as well.

## Render

`render-presets.md`: Standard view, one sun, shadows on, optional vertex AO for the soft Minecraft corner shading.

## Traps

- **Bevels and smooth normals** on cubes read as a different style.
- **Interior faces:** building every face of every cube multiplies tris by 6 and shows z-fighting; the script skips them.
- **Mixed voxel sizes** in one scene break the grid; scale whole objects, not single voxels.
- **Remesh on thin parts** (swords, hair) drops voxels; model thin parts by hand.
- **Origin offsets:** the importer's Center Origins option and the script's corner origin differ; fix before export.
