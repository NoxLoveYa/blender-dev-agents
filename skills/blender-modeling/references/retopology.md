# Retopology (Blender 5.3)

Retopology = a clean low mesh over a dense one (sculpt, scan, remesh). Needed when the dense mesh must animate, unwrap, or ship in a game. Skip it when the high mesh is only a bake source for a hard-surface prop that you build directly low-poly.

## Choose a method

| Method | Quality | Speed | Use |
|---|---|---|---|
| **Manual**: snapped edit-mode drawing, Poly Build, Shrinkwrap | best control, lowest count | slow | characters, faces, game assets |
| **QuadriFlow Remesh** (built in) | even quads, ignores your flow | seconds | props, bases to sculpt, blockouts; poor for faces |
| **Voxel / Remesh modifier** | even but not edge-flow aware | seconds | prep for sculpt, not final |
| **Decimate** | triangles, breaks UVs | seconds | LODs, static rocks |
| **Quad Remesher add-on, Instant Meshes, ZRemesher** | good quads with guides | seconds | outside Blender; Quad Remesher is paid and compatibility with 5.3 is unverified; Instant Meshes is a free standalone tool (unverified for 5.3) |

## Manual workflow (the one that always works)

1. Keep the dense mesh (name it `*_high`), duplicate nothing. Apply scale, set the origin.
2. Add a new object: Add > Mesh > Plane (or a Quad Sphere, 5.3), name `*_low`. In Edit Mode delete all but one vertex or one quad.
3. Snapping: `Shift+Tab` on, Snap To = **Face Project** (`ts.snap_elements = {'FACE_PROJECT'}`), Backface Culling on (`ts.use_snap_backface_culling`), target the high mesh only. For full surface tracking use **Face Nearest** instead (`'FACE_NEAREST'`, 5.3 enum list verified: `INCREMENT, GRID, ORIGIN, VERTEX, EDGE, FACE, VOLUME, EDGE_MIDPOINT, EDGE_PERPENDICULAR, FACE_MIDPOINT, FACE_PROJECT, FACE_NEAREST`).
4. Overlays: turn on **Retopology** (`overlay.show_retopology`, offset `overlay.retopology_offset`; default 0.01 m since 4.5, was 0.2 m): shows the new mesh in front of the dense one. X-ray `Alt+Z` helps.
5. Tools: **Poly Build** (toolbar) builds faces by clicking: `Ctrl+LMB` adds a face or vertex at the cursor, `LMB` drag from a boundary edge extrudes it, `Shift+LMB` deletes (keymap verified). Or extrude edges (`E`) and click-extrude with `Ctrl+RMB`. Fill gaps with `F`; use Grid Fill (`mesh.fill_grid`) for rectangular holes.
6. Symmetry: add Mirror (Clipping on) before drawing; model one half.
7. Fit: add a Shrinkwrap modifier (Project or Nearest Surface Point, offset 0.001 to 0.005 m, `wrap_method`, `use_negative_direction`) so the low mesh hugs the high mesh when you relax or move vertices. Shrinkwrap is live; apply when finished.
8. Relax: Mesh > Transform > Relax Edge Loops (5.3), Space Edge Loops Evenly, or the Smooth brush in Sculpt Mode with the low mesh.
9. Draw flow guides first: Annotate tool on the surface, then Mesh > Transform > Fit Edge Loops To Annotation (5.3) to snap loops to your strokes.
10. Clean: Merge by Distance, Recalculate Normals, check poles (`topology.md`), apply scale.
11. UV unwrap the low mesh (`blender-uv-texturing`), bake normal and AO from high to low (`blender-uv-texturing/references/baking.md`).

## Density targets

- Faces and joints from `topology.md` (loops at joints, rings at eyes and mouth).
- Silhouette first: count vertices needed to keep the outline at the planned camera distance, then fill the interior.
- Target ranges by style: see `blender-style-lexicon`. Game props 100 to 5,000 triangles; characters PS1 300 to 1,500, PS2 2,000 to 5,000 (`blender-style-retro/references/ps2.md`), modern game 20,000 to 50,000 (vendor figures, weak).
- A QuadriFlow `target_faces` of 4000 is the operator default, not a recommendation.

## QuadriFlow in a script

```
bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=2000, use_mesh_symmetry=True,
                                 use_preserve_sharp=True, use_preserve_boundary=False)
```
Needs the target as active object; the mesh must be manifold; run in Object Mode. Result drops UVs and custom data (`preserve_attributes` keeps some).

## Hard-surface shortcuts

- Decimate modifier `DISSOLVE` with `angle_limit` 5 degrees (default) removes coplanar edges.
- Un-Subdivide (Edge > Un-Subdivide, `mesh.unsubdivide`, `iterations`) reverses a Subdivision pass on grid meshes.
- Remesh (Voxel) then Shrinkwrap to the original brings back volume on a lower count.

## Traps

- Snapping to the wrong target: set Snap With, target selection `Selectable` / `Active`; the new mesh itself must not be a snap target (`ts.use_snap_self` False).
- Quads that fold: turn on Face Orientation overlay and check red faces.
- Mirror seam gap: Merge on, vertices on the centre line exactly at x = 0, Clipping on.
- Doing UVs on the high mesh: retopology drops them. Unwrap the low mesh.
- Loops that do not match deformation: test with a pose or a Simple Deform before the rig (`blender-rigging`).
- After retopology, bake normals; a normal map carries the sculpt detail.
