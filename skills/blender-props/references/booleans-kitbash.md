# Booleans, clean-up and kitbashing

## Boolean modifier (5.3.1 identifiers)

| Setting | Property | Values |
|---|---|---|
| Operation | `operation` | `DIFFERENCE`, `UNION`, `INTERSECT` |
| Operand | `operand_type`, `object` / `collection` | `OBJECT`, `COLLECTION` |
| Solver | `solver` | `EXACT` (default), `FLOAT`, `MANIFOLD` |
| Exact options | `use_self`, `use_hole_tolerant` | both off by default |
| Float tolerance | `double_threshold` | 1e-6 default |
| Material | `material_mode` | read the enum before use |

The old "Fast" solver is called `FLOAT` now: tutorials that say Fast mean it. `MANIFOLD` is quick but wants closed, manifold operands (open meshes give holes or nothing). `EXACT` handles most input and is the safe default; turn on Self Intersection for operands that cross themselves, Hole Tolerant for slightly open meshes. `FLOAT` is fragile with coplanar faces. On a closed box cut by a noisy closed cutter all three solvers gave the same result (354 tris); speed was not measured.

A Difference with a collection operand cuts with every object in it: use one collection `Cutters` for a whole prop.

## Cutter habits

- Cutter objects: Object Properties > Viewport Display > Display As > Wire; `hide_render = True`. Name them `Cut_<what>`; parent them to the prop so they move with it.
- Extend cutters past the surface so no cutter face is coplanar with a target face.
- Repeats: Array modifier on the cutter (`count`, `use_constant_offset`, `constant_offset_displace`; verified: count 5, offset 2 m gives 5 copies). Radial repeats: Array with `use_object_offset` and `offset_object` set to an Empty rotated about the centre.
- Mirror the target, not each cutter, when the part is symmetric.
- Chain: Intersect and Difference together build solid mechanical forms (Blender Bros' boolean workflow); the stack order is Mirror, Boolean, Bevel, Weighted Normal.
- Edit-mode alternative: `bpy.ops.mesh.intersect_boolean(operation=..., use_swap=..., use_self=..., threshold=..., solver=...)` works on selected faces of one mesh.

## Applying and cleaning

Keep the stack live while designing. Apply (`bpy.ops.object.modifier_apply(modifier=name)`) only on an export copy, from the top of the stack down.

After an Apply, in Edit Mode (select all first; menu paths such as Mesh > Clean Up are unverified, operators verified):

| Problem | Fix | Operator |
|---|---|---|
| Doubled verts at cuts | Mesh > Clean Up > Merge by Distance | `mesh.remove_doubles(threshold=0.0001)` |
| Coplanar sliver faces | Limited Dissolve | `mesh.dissolve_limited(angle_limit=radians(1), use_dissolve_boundaries=False)` |
| Triangles on flat areas | Triangles to Quads | `mesh.tris_convert_to_quads(face_threshold, shape_threshold)` |
| Inside-out faces | Recalculate Outside | `mesh.normals_make_consistent(inside=False)` |
| Holes or stray edges | Select non-manifold, then Fill or delete | `mesh.select_non_manifold(extend=False, use_boundary=True, use_wire=True)` |

(Operator and parameter names verified by listing; none of them is guaranteed to give a clean result on every mesh: look at it.) N-gons are fine on flat parts of a mid-poly prop; they triangulate on export. Not fine where the surface curves or deforms.

## Kitbashing

Reusable bolts, vents, handles, plates built once:

1. Model each part with its origin at the mounting point, real size, scale applied. Keep them in one collection `Kit_<set>`.
2. Place copies as collection instances: `e = bpy.data.objects.new("Bolt_0", None); e.instance_type = 'COLLECTION'; e.instance_collection = kit_col` and link `e` to the scene (verified). Edit the kit once, every copy updates.
3. Or Shift+D-link (Alt+D) copies of one mesh to share data.
4. For the final single mesh: join or apply, merge by distance, re-run `prop_report`.
5. Match bevel width and texel density across parts; one bevel width per asset family.
6. Material per prop family, not per bolt. Colour ID with a Vertex Colour or a palette texture for low-poly styles.

Licence: CC0 kits (Kenney, Poly Haven) can be kitbashed freely; check `blender-asset-libraries` before using anything else. Never trace or import a reference mesh into the deliverable.

## Traps

- Exact solver slow with many cutters or dense meshes: lower the target's density, use Manifold on clean parts, or apply stepwise on a copy.
- Boolean result missing: wrong operand type, cutter at the wrong collection, solver Manifold on an open mesh.
- Unapplied scale on a cutter: it cuts the wrong size.
- After applying a Bevel with Harden Normals the custom normals stay in the mesh; do not Smooth-by-angle on top of an applied result without checking.
