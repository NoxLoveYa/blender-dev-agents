# Modifier stack (Blender 5.3)

Add: Properties editor > Modifiers tab > Add Modifier, or `Shift+A` while hovering the tab. While hovering a modifier panel: `Ctrl+A` apply, `X` remove, `Shift+D` duplicate. Defaults below were read from 5.3.1; "default" means a fresh modifier.

## Stack rules

1. The stack runs top to bottom: each modifier gets the output of the one above. Order changes the result.
2. Keep modifiers until the end. Apply when: sculpting needs a real base, the exporter ignores modifiers, a Boolean must be cleaned by hand, a second Boolean needs the result.
3. **Apply only the first modifier**: applying a lower one applies it to the base mesh and skips those above (verified: applying Bevel under Mirror + Subsurf gave a 24-vertex mesh). Move it to the top first (drag, or `object.modifier_move_to_index`).
4. **Shape keys block Apply**: "Modifier cannot be applied to a mesh with shape keys". Use Apply as Shape Key (`object.modifier_apply_as_shapekey`) or remove the keys.
5. Pin to last: `modifier.use_pin_to_last` (Smooth by Angle uses it, 4.2+). Everything added later goes above.
6. Evaluated mesh in a script: `bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph))` returns the post-modifier mesh without touching the original (verified).
7. Scale first: apply `Ctrl+A > Scale` before Bevel, Solidify, Displace, Mirror with offsets, Boolean. Unapplied scale makes widths wrong.

## Common stacks

| Goal | Stack, top to bottom |
|---|---|
| Organic or character half | Mirror (Clipping on) > Subdivision Surface |
| Hard-surface panel | Mirror > Solidify > Bevel (Limit: Angle) > Weighted Normal (Keep Sharp) |
| Cut shapes | Boolean (operand object hidden or Wire) > Weld / Limited Dissolve cleanup > Bevel |
| Low-poly final | Mirror > Bevel (1 segment) > Triangulate last, or let the exporter triangulate |
| Retopo shell | Shrinkwrap (Nearest Surface Point or Project) > Mirror |
| Pre-export check | all of the above visible, then Apply in order, or export with Apply Modifiers on |

## Modifiers that matter

| Modifier | Defaults | Key settings and traps |
|---|---|---|
| **Mirror** | Axis X on, Clipping off, Merge on at 0.001, Bisect off | `use_clip` stops vertices crossing the mirror plane (turn on before editing the centre line). `mirror_object` mirrors around another object's origin. `use_mirror_u/v` mirror UVs (see `blender-uv-texturing`). Merge distance too large welds details |
| **Subdivision Surface** | Catmull-Clark, viewport level 1, render level 2, quality 3, UV Smooth Preserve Boundaries, Boundary Smooth All, Use Creases on | `Ctrl+1` ... `Ctrl+5` set the viewport level. Each level multiplies quads by 4 (6 quads at level 2 gave 96, verified). Viewport 1 to 2, render 2 to 3 for characters. `use_creases` honours edge crease (attribute `crease_edge`; 1.0 makes the edge fully sharp, verified). Simple type only subdivides, no smoothing. Ngons and poles produce pinching |
| **Bevel** | width 0.1 m, segments 1, Limit: Angle 30 degrees, offset type Offset, clamp overlap on, loop slide on, harden normals off | width 0.1 m is huge on a prop: set 0.002 to 0.01 m. `limit_method` NONE / ANGLE / WEIGHT / VGROUP. `affect` EDGES or VERTICES. `profile` 0.5 round, 1.0 square. 4.3+ reads bevel weights from an attribute: `edge_weight` / `vertex_weight` hold the attribute names (default `bevel_weight_edge` / `bevel_weight_vert`, verified). Low-poly: 1 or 2 segments. `harden_normals` needs consistent normals and adds a `custom_normal` attribute if missing (unverified); `face_strength_mode` (`FSTR_NONE` / `NEW` / `AFFECTED` / `ALL`) feeds Weighted Normal's `use_face_influence`. Edge bevel needs edges with exactly two faces; vertex bevel does not |
| **Solidify** | thickness 0.01, offset -1, Even Thickness off, Rim on | Turn Even Thickness on for walls. Negative thickness flips inside/outside. `solidify_mode` NON_MANIFOLD for non-manifold shells; `nonmanifold_thickness_mode` FIXED / EVEN / CONSTRAINTS. Vertex group varies thickness. Donut icing: Solidify then Shrinkwrap |
| **Boolean** | Difference, solver **Exact**, operand Object | Solvers: `FLOAT` (labelled Fast up to 4.4, Float from 4.5; the Python identifier was `FAST` until 5.0), `EXACT` (default, slower, robust), `MANIFOLD` (4.5+; as fast as Float or faster, needs every operand closed with each edge on exactly two faces, except subtracting a plane). `use_self`, `use_hole_tolerant` for tricky meshes, `double_threshold` 1e-6. Cutter: closed mesh, normals outward, hide with Object Properties > Viewport Display > Display As Wire / Bounds. Clean afterwards: Limited Dissolve, Merge by Distance |
| **Array** | legacy type `ARRAY` | `fit_type` FIXED_COUNT / FIT_LENGTH / FIT_CURVE, `count`, relative / constant / object offset, merge with caps. 5.0 added a Geometry-Nodes **Array** under Add Modifier > Generate (line, circle, curve, transform, gizmos); `modifier_add(type='ARRAY')` still adds the legacy one |
| **Weighted Normal** | mode Face Area, weight 50, Keep Sharp off, threshold 0.01 | Sets custom normals by face area so big flat faces shade flat. Turn Keep Sharp on when edges are sharp; set sharpness first (`shading-and-normals.md`). Put after Bevel. Since 4.1 no Auto Smooth needed |
| **Triangulate** | quad Beauty, ngon Beauty, min vertices 4 | Last in the stack. `keep_custom_normals`. Exporters have their own triangulate switch; do not triangulate twice |
| **Decimate** | Collapse ratio 1.0 | `COLLAPSE` (ratio), `UNSUBDIV` (iterations, even grids), `DISSOLVE` (`angle_limit` default 5 degrees; planar dissolve for hard-surface). `use_symmetry`. Cannot be applied with shape keys. Keep ratio consistent across a prop set so density matches |
| **Shrinkwrap** | Nearest Surface Point, On Surface, offset 0 | `wrap_method`: NEAREST_SURFACEPOINT, PROJECT (with axis and `use_negative_direction`), NEAREST_VERTEX, TARGET_PROJECT. `wrap_mode`: ON_SURFACE, INSIDE, OUTSIDE, OUTSIDE_SURFACE, ABOVE_SURFACE. Used for icing, clothing fit, retopo |
| **Weld** | mode All, 0.001 | Cheap non-destructive Merge by Distance |
| **Remesh** | mode Voxel, voxel size 0.1 m | modes BLOCKS, SMOOTH, SHARP, VOXEL. For sculpting use the voxel remesh operator (`sculpting.md`) |
| **Multires** | levels 0, quality 4 | Subdivide (Catmull-Clark, Simple, Linear) then sculpt; see `sculpting.md`. Multires blocks other topology edits |
| **Displace** | | texture + coordinates; a vertex group masks it; needs enough geometry |
| **Edge Split** | | splits geometry along sharp edges so normals break (adds vertices); only for exports that cannot store sharp edges |
| **Data Transfer** | | `data_types_loops` CUSTOM_NORMAL / COLOR_CORNER / UV. Foliage trick: transfer normals from a sphere to leaf clusters (mapping `NEAREST_POLYNOR`) |
| **Lattice, Simple Deform, Corrective Smooth, Wireframe, Screw, Skin** | | deform and generate tools; Skin makes tube meshes from vertices with radius (Ctrl+A in Skin) |

## Geometry-Nodes modifier assets (5.0+ Essentials)

From Add Modifier menus: Array, Scatter on Surface, Instance on Elements, Randomize Instances, Curve to Tube, Geometry Input, Displace Geometry, Smooth Geometry, **Smooth by Angle** (4.1+; inputs `Angle` 30 degrees default, `Ignore Sharpness` off). Details of the nodes: `blender-geometry-nodes`.

## Scripts

```
m = ob.modifiers.new("Bevel", 'BEVEL'); m.width = 0.01; m.segments = 2; m.limit_method = 'ANGLE'
ob.modifiers.move(from_index, to_index)                       # reorder
bpy.ops.object.modifier_apply(modifier="Bevel")               # active object, must be first for a faithful result
```

`modifier_add` needs an active object; `modifiers.new` does not. Both verified headless.

## Traps

- Bevel widths scale with object scale: unapplied scale 2 doubles the bevel.
- Boolean with a non-manifold cutter gives holes or nothing: select it, Select All by Trait > Non Manifold.
- Subdivision on triangles and ngons shows creases and lumps: see `topology.md`.
- A Mirror with Merge off leaves a visible seam; with Merge too high it collapses small features.
- Apply on a linked-duplicate mesh fails: Object > Relations > Make Single User first, or `single_user=True`.
