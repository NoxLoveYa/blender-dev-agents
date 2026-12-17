# Modelling workflows: pick one per object

| Workflow | Use for | Core steps | Check |
|---|---|---|---|
| **Box (block-out + subdivide)** | characters, organic props, low-poly characters | primitive or cube > Mirror > loop cuts and extrusions > Subdivision Surface | silhouette from front, side, top |
| **Poly (vertex-by-vertex / extrude)** | low-poly props, PS1 and PS2 assets, game characters | extrude edges and faces by hand, keep quads, small count | tris in the style's range, UV ready |
| **Hard-surface (bevel, boolean, kit)** | machines, weapons, vehicles | blockout > Booleans / Bevel > Weighted Normal > clean | `blender-props` for the full workflow |
| **Sculpt first, then retopo** | creatures, faces, anything where form matters more than count | block with Quad Sphere or voxel remesh > sculpt > retopologise > bake | `sculpting.md`, `retopology.md` |
| **Curve / Skin** | tubes, cables, branches, tentacles, rails | Curve with bevel > convert to mesh; or Skin modifier on a vertex chain (`Ctrl+A` sizes each vertex) | `object.convert(target='MESH')` |
| **Procedural** | repeated pieces, scattering, modular kits | geometry nodes | `blender-geometry-nodes` |

Rule: choose by the final triangle range. A game asset under about 2,000 triangles is poly-modelled; above that, sculpt or box-plus-subdivide then decimate or retopologise.

## Start every model

1. Scene Units: Metric, Unit Scale 1.0 (default). Model real size (human 1.7 m, door 2.0 m).
2. Reference images: Add > Image > Reference (front and side views, `Numpad 1` and `3`; aligned by edit mode scale). Set opacity low. Lock selection (Object > Properties > Selectable off) so you do not grab them.
3. Origin at the point the game will place the object (feet, base centre). Cursor to world origin: `Shift+C`.
4. Blockout with primitives at the final scale. Use Quad Sphere (5.3) for heads, shoulders, rounded blocks.
5. Mirror modifier with Clipping on from the first vertex.
6. Name objects: `Hero_body`, `Hero_head`, `Hero_hair`, never `Cube.001`.
7. Save a numbered copy per stage (`Ctrl+Alt+S`).

## Box modelling a character (outline)

Cube > Mirror X > extrude torso, arms, legs by `E` and `S` > loop cuts for joints (`Ctrl+R`) > Subdivision Surface level 1 to see the form > add detail loops only where bending or detail needs them > head as separate object or joined > check proportions with a reference (`lowpoly-character` has heads-tall tables for low-poly styles) > Shade Smooth by Angle > UV > rig.

## Low-poly prop (outline)

Primitive (Cube, Cylinder with 6 to 12 sides) > extrude and scale to shape > bevel only where the silhouette needs it > keep faces similar in size > Shade Flat or Shade Smooth by Angle 30 > palette or atlas texture (`blender-uv-texturing/references/trims-atlases-vertex-colour.md`) > triangle count against the target range (`mesh-checks.md`).

## Sculpt-first (outline)

Add > Mesh > Quad Sphere (5.3) or UV Sphere > Subdivide a few levels or Voxel Remesh at about 1/50 of the height > Grab and Clay Strips for large forms > Voxel Remesh finer > secondary forms > duplicate the sculpt as `*_high` > retopology to `*_low` > UV > bake normal and AO.

## Scripts: build meshes by code

- Prefer `bmesh` and the data API (`bpy.data.meshes.new`, `mesh.from_pydata(verts, edges, faces)`, `mesh.update()`, `mesh.validate()`) for headless work; operators need context.
- Sort faces and use fixed seeds so rebuilds are deterministic.
- Builder structure for characters from tables: `blender-character-pipeline/references/builder.md`.
- Always run `mesh-checks.md` after a scripted build.

## Traps

- Starting detailed before the silhouette is right: redo cost.
- Modelling at the wrong scale (1 unit = 1 mm by accident): physics, lights and bevels all misbehave. Fix: scale and Apply.
- Hidden or unapplied mirrors: Apply Mirror only after Merge by Distance on the centre line; remove the Subdivision Surface stack before sculpting if you applied it.
- A reference image left selectable and moved: lock it.
