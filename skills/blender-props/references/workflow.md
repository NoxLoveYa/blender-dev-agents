# Prop workflow: reference to checked model

## Reference sizes (metres)

Real-life US metrics from the Level Design Book: interior wall 6 x 96 in (0.15 x 2.44 m), hall 48 in (1.22 m), door 36 x 80 in (0.91 x 2.03 m), step 7 x 11 in (0.18 x 0.28 m). Game engines drift: Unity 3.0 m walls, 2.5 m doors; Unreal 300 cm walls, 220 cm doors (same source). Decide the game's metrics once; scale props to the player, not to reality, when they disagree.

General reference sizes (common knowledge, check against the project's reference photos): chair seat 0.45, table top 0.75, kitchen counter 0.9, single bed 0.9 x 2.0, crate 0.4 to 1.0, barrel about 0.9 high x 0.6 across, one-handed sword 0.9 to 1.1 long, mug 0.1.

## Order of work

1. Collect 3 to 6 reference images (front, side, detail) and note the real size. Put them as reference images at the right scale (Add > Image > Reference, menu path unverified).
2. Units Metric. Blockout with primitives at real size; check `obj.dimensions`. Apply scale.
3. Silhouette check: render front and 3/4, small (about 256 px). If it does not read at that size, no detail will save it.
4. Primary forms (big volumes), then secondary cuts and chamfers (Boolean, Bevel), then tertiary detail. Tertiary pieces that do not change the silhouette go to a normal map or decals for games.
5. UV the base mesh while it is still simple (`blender-uv-texturing`). Bevel and Boolean modifiers carry UVs along; after bevelling no edge is sharp enough to guess seams from.
6. Run the check below after every stage; keep the number in a log line.
7. Review render with a matcap or a flat light: normals problems show as gradients on flat faces.
8. Game output: LOD copies, collision, origin (`game-ready.md`, `budgets-lods.md`).

## `prop_report` (run in headless or the MCP; verified in 5.3.1)

```python
import bpy, bmesh

def prop_report(o):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    try:
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        biggest = max(p.area for p in me.polygons)
        spread = 0.0
        for p in me.polygons:
            if p.area > 0.25 * biggest:  # large faces that must shade flat
                ns = [me.corner_normals[i].vector for i in p.loop_indices]
                spread = max(spread, max((a - b).length for a in ns for b in ns))
    finally:
        oe.to_mesh_clear()
    bm = bmesh.new(); bm.from_mesh(o.data)
    open_edges = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    base = min(v.co.z for v in o.data.vertices)  # 0 means the origin sits on the base
    return dict(tris=tris, dims=tuple(round(x, 3) for x in o.dimensions), open_edges=open_edges,
                origin_above_base=round(-base, 4), scale=tuple(round(x, 3) for x in o.scale),
                normal_spread=round(spread, 3))
```

Read it like this:

- `tris` against the target range (gap reported, not a failure). Evaluated mesh, so modifiers count.
- `open_edges` > 0 on a prop meant to be closed: a hole or a flipped boolean. Planes and open shells are fine by design.
- `scale` must be (1, 1, 1) before export; `dims` must match the real size.
- `normal_spread` above about 0.05 on a face that should look flat: add Harden Normals or Weighted Normal (`hard-surface.md`).
- `origin_above_base` 0.0 for a prop that stands on the ground.

On a box with a 24-sided hole and a 2-segment bevel the report gave 412 tris, 0 open edges, spread 0.0.

## Traps

- Unapplied scale: the same Bevel width gives different bevels on two objects. `Ctrl+A` > Scale first.
- `bpy.ops.object.transform_apply` applies location, rotation and scale unless you pass `location=False, rotation=False`; the origin jumps to the world origin otherwise.
- Judging shading with the viewport's default matcap hides problems; use a roughness-low material under one light.
- Mirror modifier plus a Boolean: clip and merge on the mirror, model one half only, keep cutters on the correct side of the plane.
- Following a tutorial from before 4.1 for shading: see rule 5 in `SKILL.md`.
