# Shading and normals (Blender 5.3)

Auto Smooth was removed in 4.1. Old tutorials with an "Auto Smooth" checkbox under Object Data > Normals no longer apply. Everything below was run headless in 5.3.1.

## What is stored

- Per edge: attribute `sharp_edge` (boolean, edge domain). Per face: `sharp_face` (boolean, face domain; true = flat face). Both are created when needed (verified: Shade Flat adds `sharp_face`; Shade Smooth by Angle adds `sharp_edge`).
- A mesh with no `sharp_*` attributes and no custom normals shades fully smooth. Blender picks vertex, face or face-corner normals automatically (`Mesh.normals_domain`: `POINT`, `FACE`, `CORNER`; read-only result). Since 4.1 a mesh behaves like "auto smooth at 180 degrees".
- Seams, creases and bevel weights are separate; sharp is not seam.
- Custom normals are stored per face corner (`Mesh.has_custom_normals`); 4.5 added a faster "free" storage format.

## The four ways to get hard edges on a smooth mesh

| Way | Where | Effect |
|---|---|---|
| Shade Smooth by Angle | `F3` > Shade Smooth by Angle (`object.shade_smooth_by_angle`, `angle`, `keep_sharp_edges`) | sets `sharp_edge` where the face angle exceeds the limit; no modifier |
| Set Sharpness by Angle | Edit Mode: Edge > Set Sharpness by Angle (`mesh.set_sharpness_by_angle`, `angle`, `extend`) | same, on selected edges |
| Shade Auto Smooth (modifier) | Object > Shade Auto Smooth (`object.shade_auto_smooth`, `use_auto_smooth`, `angle`) | adds the **Smooth by Angle** geometry-nodes modifier, pinned last (verified: name `Smooth by Angle`, inputs `Angle` 30 degrees and `Ignore Sharpness`) |
| Mark Sharp | Edit Mode: Edge > Mark Sharp (`mesh.mark_sharp`, `clear`, `use_verts`) | manual, per edge; `Clear Sharp` removes |

Pick the attribute route (first two) for game assets: it survives export and works before any Bevel or Weighted Normal. Use the modifier route when the mesh is still changing shape: it re-evaluates as geometry changes, and Ignore Sharpness keeps hand-marked edges.

Also: Object > Shade Smooth (`keep_sharp_edges` keeps marked edges), Shade Flat, Shade Auto Smooth, and Edit Mode face menu Shade Smooth / Flat faces (`mesh.faces_shade_smooth`).

## Recommended recipes

| Case | Recipe |
|---|---|
| Hard-surface prop | Shade Smooth by Angle (30 degrees) > Bevel (width 0.002 to 0.01 m, 2 segments, Harden Normals) > Weighted Normal (Keep Sharp). Check with Face Orientation and Normals overlays |
| Low-poly flat look | Shade Flat (adds `sharp_face`); export flat. Vertex colour or palette gives the shading |
| Organic mesh | Shade Smooth; sculpt detail; no sharp edges unless asked |
| Faceted gem or stylised rock | Shade Flat |
| Game export | do the above before export; Smooth-by-Angle result is stored as `sharp_edge`; glTF stores split normals. Apply a Smooth by Angle modifier if the exporter ignores modifiers |

## Weighted Normal and Normal Edit

- **Weighted Normal** modifier: mode FACE_AREA (default) / CORNER_ANGLE / FACE_AREA_WITH_ANGLE, weight 50, `keep_sharp` off, `thresh` 0.01, `use_face_influence`. Makes large flat faces shade flat even with bevels. Keep Sharp needs sharp edges defined first; when it does nothing, the edges are not marked sharp.
- **Weight and mode, measured (5.3.1).** Test: 2 m cube, Bevel 0.1 m, 2 segments, Limit Angle 30 degrees, smooth shaded; error = largest angle between a big face's corner normals and its face normal. A third-party test on a bevelled cube (Yoshikawa Studio) shows the same ordering.

| Stack | Error |
|---|---|
| Bevel only | 14.7 deg |
| Face Area, weight 1 | 27.4 deg (worse than nothing) |
| Face Area, weight 25 / 50 / 75 / 100 | 2.4 / 1.3 / 0.11 / 0.0 deg |
| Face Area With Angle, weight 50 | 1.3 deg |
| Corner Angle, weight 50 / 100 | 14.7 (same as nothing) / 10.8 deg |
| Bevel with Harden Normals, no Weighted Normal | 0.0 deg |

  Corner Angle weights by the angle at each corner, which a bevel does not make large: use Face Area (or Face Area With Angle) and weight 50 to 100 for flat panels. A thinner bevel gives smaller errors at every setting.
- **Normal Edit** modifier: `mode` RADIAL (normals point away from a centre or object: sphere-like volumes) or DIRECTIONAL (all point at a target), `mix_mode` COPY / ADD / SUB / MUL, `mix_factor`. Cheap way to shade a head or a cloud of leaves as a sphere.
- **Data Transfer** modifier: `use_loop_data`, `data_types_loops` CUSTOM_NORMAL, `loop_mapping` NEAREST_POLYNOR (or TOPOLOGY if the meshes match): copies shading from a proxy mesh. Used for foliage and stylised faces. Face normals: `blender-npr/references/face-normals.md`.
- Edit-mode normal tools (Mesh > Normals, `Alt+N`): Point Normals (`mesh.point_normals`, modes COORDINATES / MOUSE, `Alt+L`), Average Normals (`average_type` CUSTOM_NORMAL / FACE_AREA / CORNER_ANGLE), Smooth Normals, Set From Faces, Merge, Split, Copy / Paste / Add / Multiply / Reset (`mesh.normals_tools`). Clear custom normals: `mesh.customdata_custom_splitnormals_clear`.

## Recalculate and flip

- Shift+N recalculates outside, Ctrl+Shift+N inside (`mesh.normals_make_consistent`, `inside`). Do it after joining or mirroring.
- Flip a selection: Mesh > Normals > Flip (`mesh.flip_normals`).
- Negative object scale mirrors faces inside out; Apply Scale with Corrective Flip Normals on (5.1+, default on in `object.transform_apply`).
- Overlays popover > Mesh Edit Mode > Normals (vertex, split, face; length `normals_length`) and Viewport Overlays > Face Orientation (`show_face_orientation`): blue is the front, red is the back. Any red on a closed mesh is a bug.

## Shading artifacts: causes in order

1. Normals inverted: Face Orientation red; Shift+N.
2. Ngons or non-planar quads: triangulate or flatten (`mesh.face_make_planar`).
3. Non-uniform or unapplied scale: Apply Scale.
4. Doubled vertices at a seam: Merge by Distance.
5. Wrong stack order: Weighted Normal must sit below modifiers that change geometry (Bevel, Mirror). With a pinned Smooth by Angle modifier at the bottom, Weighted Normal above it does not see the new sharp edges: use the attribute route (Shade Smooth by Angle) instead.
6. Subdivision Surface pinching: topology (`topology.md`).
7. Tangent-space baked normal map looks off: bake and render use the same triangulation (`blender-uv-texturing` baking).

Note: render Simplify has an option to skip custom normal calculation in the viewport (4.1); if normals look flat in the viewport only, check it.
