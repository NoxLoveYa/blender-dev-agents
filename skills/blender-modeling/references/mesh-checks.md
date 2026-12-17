# Mesh clean-up and checks (by hand and by code)

Run before rigging, unwrapping, baking and export. The script below was run on a default cube (all zeros) and on a broken cube (hole, loose vertices, unapplied scale) in 5.3.1 and reported them correctly.

## Manual checklist

| Check | How | Fix |
|---|---|---|
| Counts | Overlays > Statistics (`overlay.show_stats`) or Status bar > Scene Statistics | |
| Applied transforms | N > Item: Scale must be 1, 1, 1; Rotation 0 for props that export upright | Object > Apply > Scale (`object.transform_apply(scale=True)`; `corrective_flip_normals` default on in 5.1+) |
| Origin | placed where the engine expects (feet for characters, base for props) | Object > Set Origin (`object.origin_set`, `type` ORIGIN_GEOMETRY / ORIGIN_CURSOR / ORIGIN_CENTER_OF_MASS...) |
| Duplicate vertices | Mesh > Clean Up > Merge by Distance (`mesh.remove_doubles`, `threshold` 0.0001) | reports "Removed N vertices" |
| Non-manifold | Select > Select All by Trait > Non Manifold (`mesh.select_non_manifold`; props `use_wire`, `use_boundary`, `use_multi_face`, `use_non_contiguous`, `use_verts`) | close holes (`F`, Grid Fill), delete interior faces, remove loose |
| Loose geometry | Select > Select All by Trait > Loose Geometry, Mesh > Clean Up > Delete Loose | |
| Interior faces | Select All by Trait > Interior Faces | delete |
| Normals | Overlays > Face Orientation; `Shift+N` | `mesh.normals_make_consistent` |
| Ngons, tris | Select All by Trait > Faces by Sides | `topology.md` |
| Zero-area faces | Mesh > Clean Up > Dissolve Degenerate (`mesh.dissolve_degenerate`, `threshold`) | |
| Negative scale | N > Item Scale shows a minus | Apply Scale |
| Overlapping UVs, UV outside 0-1 | UV Editor | `blender-uv-texturing` |
| Modifiers | Modifiers tab; Apply or note them | `modifiers.md` |
| Shape keys, vertex groups | Data tab | names match the rig |

## Report script (headless or MCP)

Counts use bmesh on the original mesh. Use the evaluated mesh (`bpy.data.meshes.new_from_object(ob.evaluated_get(dg))`) for the count after modifiers. Matrix world is stale until `bpy.context.view_layer.update()`, so read `ob.scale` for sign and scale.

```
import bpy, bmesh
def mesh_report(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    r = dict(verts=len(bm.verts), edges=len(bm.edges), faces=len(bm.faces),
        tris_total=sum(len(f.verts) - 2 for f in bm.faces),
        tris=sum(1 for f in bm.faces if len(f.verts) == 3),
        ngons=sum(1 for f in bm.faces if len(f.verts) > 4),
        non_manifold_edges=sum(1 for e in bm.edges if not e.is_manifold),
        boundary_edges=sum(1 for e in bm.edges if e.is_boundary),
        wire_edges=sum(1 for e in bm.edges if e.is_wire),
        loose_verts=sum(1 for v in bm.verts if not v.link_edges),
        poles3=sum(1 for v in bm.verts if len(v.link_edges) == 3 and v.is_manifold),
        poles5plus=sum(1 for v in bm.verts if len(v.link_edges) >= 5 and v.is_manifold),
        zero_area=sum(1 for f in bm.faces if f.calc_area() < 1e-8),
        doubles=len(bmesh.ops.find_doubles(bm, verts=bm.verts, dist=1e-4)["targetmap"]),
        negative_scale=any(s < 0 for s in ob.scale),
        unapplied_scale=any(abs(s - 1) > 1e-6 for s in ob.scale))
    bm.free(); return r
```

Results on the default cube: 8 verts, 12 edges, 6 faces, 12 triangles, 8 3-poles (a cube corner is a 3-pole), 0 problems. On the broken cube: `non_manifold_edges` 4, `boundary_edges` 4, `loose_verts` 2, `unapplied_scale` True.

Rules for the script:

- `bm.faces.ensure_lookup_table()` before indexing (verified error: "outdated internal index table").
- Never edit `bm` and `ob.data` at once. `bm.to_mesh(ob.data)` then `bm.free()`; in Edit Mode use `bmesh.from_edit_mesh`.
- A manifold closed mesh has 0 non-manifold, 0 boundary and 0 wire edges. A mesh with intentional open borders (a plane, a cape) has boundary edges; do not treat them as errors.
- Triangle count after modifiers: `len(me.loop_triangles)` on the evaluated mesh copy (12 for a cube; a cube at Subdivision level 2 evaluates to 96 quads, so 192 triangles).

## Pass criteria (game asset)

- Scale 1, rotation applied, origin set, name set.
- 0 non-manifold edges unless the design is open; 0 loose vertices; 0 doubles; 0 zero-area faces.
- No red in Face Orientation.
- Triangle count printed against the target range in `topology.md` or the style skill (a gap is reported in one line, not a failure).
- UV map present, all faces inside 0 to 1 unless UDIM or tiling (checks in `blender-uv-texturing`).
- Each material slot is used.

## Optional extra checks

- 3D Print Toolbox is a separate extension (not in a factory 5.3.1 listing, unverified): Overhangs, thickness, intersections.
- Intersections between objects: Boolean Intersect or `mesh.intersect` (Mesh > Intersect); self-intersections show in the 3D Print Toolbox.
- A Geometry Nodes asset `Is Edge Boundary`, `Is Edge Manifold`, `Is Edge Loose`, `Face Corner Angle` exists in the Essentials geometry-nodes library (verified by listing the asset file) for visual checks in the viewer.
