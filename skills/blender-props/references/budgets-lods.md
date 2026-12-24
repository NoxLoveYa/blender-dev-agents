# Target ranges and LODs

Numbers come from polycount guides and counts of shipped assets (many unverified), never caps: a model over a range gets one line stating the gap, not a refusal. The game's own budget wins. Triangles unless stated.

## Triangle ranges

| Level of detail | Hard-surface prop or weapon | Organic prop | Vehicle |
|---|---|---|---|
| PS1 level | under 200 | 20 to 80 | 300 to 800, 128 to 256 px |
| N64, Dreamcast, GameCube level | 200 to 800 | 100 to 400 | about 500 |
| PS2 level | 1 to 3k | 500 to 2k | 2 to 5k (Gran Turismo 3 and 4) |
| Flat-colour low-poly kits | 300 to 1,500, hero 2,000 to 5,000 | same | same |
| Current game, normal-mapped | 5 to 20k | 10 to 50k | 100k+ hero |
| Film or still | no target | no target | no target |

General guides for a modern game: small props (bottles, small furniture) 100 to 1,000; medium (sofas, sculptures) 1,000 to 5,000; architecture and large objects 5,000 to 50,000; hero vehicle 15 to 30k (forum). Curved shapes need about double the count of a boxy design. Budget the scene, not each asset: aim under about 100,000 viewed triangles per frame, and remember draw calls and overdraw often cost more than triangles. Vendor figures differ widely.

Texture density: about 512 px per metre for general props and environment, 1,024 px per metre for hero and close-up (secondary quotes; consistency matters more than the exact number). Size = density x object length: a 2 m prop at 512 px/m needs 1,024 px.

## Where triangles go

- Silhouette and anything at the player's eye level first: handles, grips, rims.
- Flat or hidden parts last: undersides, backs, parts against walls.
- Round shapes: segments by screen size (8 for a distant barrel, 16 to 24 for a hand-held cylinder; 6 to 8 at PS1 level).

## LODs

- LOD0 full, then roughly halve per level; check the silhouette from the distance where that level swaps in (halving is a first pass, not a law).
- Measured on a UV sphere (960 tris), Decimate Collapse ratios 0.5 / 0.25 / 0.125 gave 480 / 240 / 120.
- Distant buildings: drop small details (roof tiles) and bake their shading.
- Assets under a few hundred triangles usually need no LODs.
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

## Waste to look for

- Bevels or a normal map that nobody sees at the real camera distance.
- Two materials where one palette atlas would do: extra draw calls.
