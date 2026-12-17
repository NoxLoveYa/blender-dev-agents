# Target ranges and LODs per style

Numbers are recommended ranges from the style research and polycount guides (many unverified), never caps: a model over a range gets one line stating the gap, not a refusal. The game's own budget wins. Triangles unless stated.

## Prop ranges by style

| Style | Hard-surface prop or weapon | Organic prop | Vehicle |
|---|---|---|---|
| PS1 | under 200, flat shading, 64 px, vertex colour | 20 to 80 blob, vertex colour | 300 to 800, 128 to 256 px |
| N64 | 200 to 800, Gouraud | 100 to 400 smooth | about 500 |
| PS2 | 1 to 3k, env-mapped metal | 500 to 2k | 2 to 5k (Gran Turismo 3 and 4) |
| Dreamcast / GameCube | 200 to 800, cel ramp, outline | 100 to 400 | cel, outline |
| Flat low-poly | faceted, flat colour; props 300 to 1500, hero 2000 to 5000 | low faceted | faceted |
| Hand-painted | painted, low specular | painted, saturated | painted, clean edges |
| Realistic game (PBR) | 5 to 20k, normal-mapped metal | 10 to 50k | 100k+ hero |
| Photoreal / film | high-poly, PBR | scanned or sculpted | high-poly |

General guides for a modern game: small props (bottles, small furniture) 100 to 1,000; medium (sofas, sculptures) 1,000 to 5,000; architecture and large objects 5,000 to 50,000; hero vehicle 15 to 30k (forum). Curved shapes need about double the count of a boxy design. Budget the scene, not each asset: aim under about 100,000 viewed triangles per frame, and remember draw calls and overdraw often cost more than triangles. (Sources in `research/assets-trees-hardsurface.md` §3; vendor figures differ widely.)

Texture density: about 512 px per metre for general props and environment, 1,024 px per metre for hero and close-up (secondary quotes; consistency matters more than the exact number). Size = density x object length: a 2 m prop at 512 px/m needs 1,024 px.

## Where triangles go

- Silhouette and anything at the player's eye level first: handles, grips, rims.
- Flat or hidden parts last: undersides, backs, parts against walls.
- Round shapes: segments by screen size (8 for a distant barrel, 16 to 24 for a hand-held cylinder; 6 to 8 in PS1 styles).
- Style rules that conflict with a range: faceted looks keep tris low by design; smooth normals on PS1 or low-poly flat break the style.

## LODs

- LOD0 full, then roughly halve per level; check the silhouette from the distance where that level swaps in (halving is a first pass, not a law).
- Measured on a UV sphere (960 tris), Decimate Collapse ratios 0.5 / 0.25 / 0.125 gave 480 / 240 / 120.
- Distant buildings: drop small details (roof tiles) and bake their shading.
- Retro styles (PS1, N64) usually ship no LODs: the range is already minimal.
- Modern low-poly: LOD1 at 50% is often enough; hero props 3 to 4 levels; foliage and vegetation LODs live in `blender-vegetation`.
- Environments: occlusion culling can replace many LOD levels (forum).

```python
def lod_copy(o, ratio, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))   # bakes the whole stack
    c = bpy.data.objects.new(name, me)
    c.matrix_world = o.matrix_world
    o.users_collection[0].objects.link(c)
    d = c.modifiers.new("LOD", 'DECIMATE')
    d.ratio = ratio; d.use_collapse_triangulate = True
    return c
```

Verified: a 412-tri prop gave LOD1 206 and LOD2 102 tris at ratios 0.5 and 0.25. Decimate Collapse ignores the art, so protect silhouettes by hand on hero props: for flat, boxy designs use `decimate_type = 'DISSOLVE'` with `angle_limit` (merges coplanar faces; weak on curved shapes: a sphere only halved in a PolyMason test).

Naming (`_LOD0`, `_LOD1`) and how each engine picks them up: `blender-export` (`lods-collision`).

## Style checks that drift out of range silently

- Bevels everywhere on a PS1 prop: adds tris and breaks the faceted look; do not bevel voxel or PS1.
- Normal map on a style that is flat-lit: wasted texture memory.
- Two materials where one palette atlas would do: extra draw calls.
