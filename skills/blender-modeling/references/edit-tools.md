# Edit Mode tools (Blender 5.3)

Keys come from the 5.3.1 default keymap. Operator names and parameters were read headless; defaults below are the operator defaults. Menu path form: `3D Viewport > Mesh menu > ...` (Edit Mode header menus Mesh, Vertex, Edge, Face, Select).

## Selection that saves time

| Need | How |
|---|---|
| Edge loop / ring | `Alt+LMB` / `Ctrl+Alt+LMB` on an edge. 5.1+: the redo panel after a loop, ring or face-loop select has delimiters (stop at seams, sharp edges, material borders; boundary loops stop at corners) |
| Between two elements | `Ctrl+LMB` shortest path (`mesh.shortest_path_pick`) |
| Linked island | `L` under cursor, `Ctrl+L` from selection |
| By trait | Select > Select All by Trait: Non Manifold (`mesh.select_non_manifold`; not in face mode), Loose Geometry, Interior Faces, Faces by Sides (`mesh.select_face_by_sides`: `number`, `type` LESS/EQUAL/GREATER/NOTEQUAL), **Poles by Count** (`mesh.select_by_pole_count`: `pole_count` default 4, `type`, `exclude_nonmanifold`), Ungrouped Vertices |
| Similar, mirror, random, checker | Select > Select Similar (`Shift+G`), Select Mirror (`Ctrl+Shift+M`), Select Random, Checker Deselect |
| Through faces | 5.2: selection works through back-face-culled faces |
| Only the visible | Toggle X-ray `Alt+Z` to select hidden geometry too |

## Create and extend geometry

| Tool | Key and path | Settings worth knowing (redo panel) |
|---|---|---|
| Extrude | `E`; Mesh > Extrude; `Alt+E` menu (Region, Individual, Manifold, Along Normals) | `E` extrudes and moves along the normal. Cancelling the move with `Esc` or `RMB` still leaves the extruded copy in place (a zero-length extrude = doubled faces): undo with `Ctrl+Z` instead. Extrude to cursor: `Ctrl+RMB` (`mesh.dupli_extrude_cursor`) |
| Inset | `I`; Face > Inset Faces | `thickness` 0, `depth` 0, Even Offset on, Boundary on, Relative Offset off, Individual (each face alone), Outset |
| Bevel | `Ctrl+B` edges, `Ctrl+Shift+B` vertices; Edge > Bevel Edges | `offset`, `segments` 1, `affect` EDGES/VERTICES, `profile` 0.5, `clamp_overlap` off, `harden_normals`, `miter_outer`, `miter_inner`. While dragging: wheel = segments, `S` / `A` / `P` type the segments / offset / profile, `M` offset mode, `C` clamp overlap, `V` affect, `H` harden normals, `U` mark seam, `K` mark sharp, `O` / `I` miters, `Z` profile type, `Ctrl` snaps and `Shift` is precision (5.1+) |
| Loop Cut and Slide | `Ctrl+R`; Edge > Loop Cut and Slide | wheel = `number_cuts` (1), `smoothness` 0, then slide with the mouse; right-click centres the cut |
| Offset Edge Slide | `Ctrl+Shift+R`; Edge > Offset Edge Slide | two parallel loops either side of a selected loop (`mesh.offset_edge_loops_slide`) |
| Knife | `K`; `Shift+K` cuts only the selected; Mesh > Knife | `use_occlude_geometry` (true with `K`), `only_selected`, `xray`, `angle_snapping`. While cutting: LMB add point, RMB new cut, `Enter` / `Space` confirm, `Esc` cancel, `C` cut through (toggle), `A` angle snap, `S` show distances, `V` depth test, `X` `Y` `Z` constrain, `Shift` snap midpoints, `Ctrl` ignore snap |
| Knife Project | Mesh > Knife Project | cut a shape from another object seen from the view |
| Bridge Edge Loops | Edge > Bridge Edge Loops (`mesh.bridge_edge_loops`) | `number_cuts`, `twist_offset`, `interpolation`, `smoothness`, `profile_shape_factor`, `use_merge` |
| Fill / Grid Fill | `F`; Face > Fill / Grid Fill | Grid Fill (`mesh.fill_grid`): `span`, `offset`; 4.5+ can also replace or correct existing geometry and remove triangles and diamonds |
| Spin / Screw | toolbar Spin tool (`mesh.spin`); Edge > Screw (`mesh.screw`) | `steps`, `angle`, `center`, `axis`, `use_auto_merge`, `dupli` |
| Subdivide | Edge > Subdivide, Edge > Subdivide Edge-Ring | `number_cuts`, `smoothness`; `Un-Subdivide` reverses even grids (`iterations`) |
| Poke Faces | Face > Poke Faces | `offset`, `use_relative_offset`, `center_mode` |
| Poly Build | toolbar tool | click to add a face, `Ctrl+LMB` drag extrude; good for retopo (`retopology.md`) |

## Remove, merge, clean

| Tool | Key and path | Notes |
|---|---|---|
| Delete / Dissolve | `X` menu; `Ctrl+X` = Dissolve (`mesh.dissolve_mode`) | Dissolve keeps the surface. Options: `use_verts`, `angle_threshold`, `use_preserve_quads`, `use_face_split`, `use_boundary_tear`. 4.4: dissolving an edge may dissolve extra edges to keep the mesh valid |
| Limited Dissolve | Mesh > Clean Up > Limited Dissolve (`mesh.dissolve_limited`) | `angle_limit` removes coplanar loops after booleans; set Delimit to keep materials, seams |
| Merge | `M`: At Center, At Cursor, Collapse, First, Last, By Distance | `mesh.merge(type=CENTER / CURSOR / COLLAPSE / FIRST / LAST)` |
| Merge by Distance | Mesh > Clean Up > Merge by Distance | `threshold` 0.0001 m, `use_centroid` on (5.0 new; deterministic target vertex), `use_unselected` off |
| Delete Loose | Mesh > Clean Up > Delete Loose | verts, edges, faces |
| Decimate, Planar, Make Planar | Mesh > Clean Up | `mesh.decimate` (`ratio`), `mesh.face_make_planar` (`factor`, `repeat`), `mesh.dissolve_degenerate` |
| Rip / Split / Separate | `V` / `Y` / `P` | Separate by Selection / Material / Loose Parts |
| Triangulate / Tris to Quads | `Ctrl+T` / `Alt+J` | `mesh.tris_convert_to_quads`: `face_threshold`, `shape_threshold`, `topology_influence` (4.4+ quad-grid bias), `seam`, `sharp`, `materials` |

## Move and shape

| Tool | Key and path | Notes |
|---|---|---|
| Edge Slide / Vertex Slide | `G G` / `Shift+V` | `Alt` navigates the viewport while sliding; 5.1: Vertex Slide has settings |
| Shrink/Fatten | `Alt+S`; Mesh > Transform | moves along normals |
| Push/Pull, Shear, Bend, To Sphere | Mesh > Transform | `Shift+Alt+S` To Sphere, `Shift+W` Bend |
| Proportional editing | `O`, `Alt+O` connected only, wheel changes radius, `Shift+O` falloff pie | falloff SMOOTH, SPHERE, ROOT, INVERSE_SQUARE, SHARP, LINEAR, CONSTANT, RANDOM |
| Snapping | `Shift+Tab`; `Ctrl` while moving | targets vertex, edge, face, face center (5.1), face project, face nearest, edge midpoint, origin (5.3), volume |
| Dimensions | N > Item > Transform in Edit Mode (5.3) | shows and edits the selection's dimensions around the pivot |
| Auto Merge | header > Options > Auto Merge Vertices (`ts.use_mesh_automerge`), also with Bevel and Symmetrize since 5.0 | `ts.double_threshold` |
| X-Mirror | header > Mesh Symmetry X, or `mesh.use_mirror_x`; Topology Mirror `use_mirror_topology` | edits both halves; works without a Mirror modifier |

## Loop Tools (native: 3 tools in 5.2, 3 in 5.3)

5.2: To Circle, Space Edge Loops Evenly, Flatten. 5.3: Relax Edge Loops, Curve Edge Loops Between Selected, Fit Edge Loops To Annotation (release notes; all six exist in 5.3.1). Menu: **Mesh > Transform**. To Circle (`mesh.circularize`: `fit_method`, `regular`, `flatten`), Flatten (`mesh.flatten`), Space Edge Loops Evenly (`mesh.space_edge_loops_evenly`), Relax Edge Loops (`mesh.relax_edge_loops`: `iterations`, `even_spacing`, `interpolation`), Curve Edge Loops Between Selected (`mesh.curve_edge_loops_between_selected`), Fit Edge Loops To Annotation (`mesh.fit_edge_loops_to_annotation`; draw with the Annotate tool first). Each has `factor` and `lock`; the add-on is not needed.

## Symmetry and mirroring in practice

1. Delete half, add a Mirror modifier (Axis X, Clipping on, Merge on). Edit the half; seam stays welded.
2. To make a mesh symmetric after edits: Mesh > Symmetrize (`mesh.symmetrize`, `direction`, `threshold`) or Mesh > Snap > Symmetry Snap (`mesh.symmetry_snap`).
3. Before applying a Mirror modifier: Merge by Distance on the centre line; check no vertex sits exactly on the axis twice.

## Traps

- Extruding twice by mistake leaves doubled geometry: Select > All by Trait > Interior Faces, or Merge by Distance.
- `Ctrl+R` shows nothing: cursor not over a face of the edited mesh, or Object Mode.
- Bevel does nothing visible: the edge is a boundary of a single face, or `offset` is smaller than the redo panel's display precision.
- Inset on faces that share edges makes overlapping faces: use Individual.
- Delete (`X`) vs Dissolve (`Ctrl+X`): delete leaves holes, dissolve leaves a surface.
