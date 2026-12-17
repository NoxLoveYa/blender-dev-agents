---
name: blender-modeling
description: "Polygon modelling, sculpting and topology in Blender 5.3: edit-mode tools, the modifier stack (mirror, subdivision, bevel, solidify, array, boolean, weighted normal), box, poly, curve and sculpt-first workflows, clean quad topology and edge flow for deformation, poles and support loops, shading (smooth by angle, custom normals), sculpt brushes, remesh and multires, retopology, mesh clean-up and checks (non-manifold, n-gons, applied scale). Use for any how-do-I-model question or topology question, and before building a mesh by hand or by code."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Modelling, sculpting and topology

Target: render keeps modifiers live (Subdivision, Mirror, Bevel); game applies them, then checks tris, normals and non-manifold.

Style-neutral technique, verified in Blender 5.3.1. Hard-surface workflow is in `blender-props`; what a style changes is in `blender-style-lexicon`; characters in `blender-characters` and `lowpoly-character`.

## Rules

1. Apply scale (`Ctrl+A` > Scale) so it reads 1, 1, 1 before Bevel, Solidify, Boolean, Mirror offsets, baking or export.
2. Quads wherever the mesh deforms or subdivides; ngons only on flat static faces; never under Subdivision Surface.
3. Poles (valence 3 or 5) sit on flat or hidden areas, never on a joint, lip, eyelid or silhouette edge.
4. Subdivision Surface: viewport level 1 to 2, render 2 to 3, each level x4 faces. Never apply it to a game mesh just to get smoothness.
5. Mirror: Clipping on, Merge on (0.001 m), centre-line vertices exactly at x = 0. Merge by Distance (0.0001 m) before applying.
6. Apply a modifier only from the top of the stack; shape keys block Apply (`object.modifier_apply_as_shapekey` instead).
7. Bevel width is 0.1 m by default: set 0.002 to 0.01 m on props, 1 to 2 segments for low-poly.
8. Smoothing: Shade Smooth by Angle at 30 degrees (`sharp_edge` attribute), then Weighted Normal. Auto Smooth no longer exists (4.1+).
9. Silhouette first, density second: keep faces of similar size for even texel density; add loops only where bending or silhouette needs them.
10. Run `references/mesh-checks.md` before rig, bake or export: 0 non-manifold edges (unless intended), 0 doubles, no red in Face Orientation.

## Routing

| Task | Load |
|---|---|
| Pick a workflow, start a model, reference images, scale and origin | `references/workflows.md` |
| Edit-mode tools: extrude, inset, bevel, loop cut, knife, bridge, merge, dissolve, Loop Tools | `references/edit-tools.md` |
| Modifier stack, order, apply or keep, per-modifier settings and defaults | `references/modifiers.md` |
| Topology: quads, poles, edge flow, deformation loops, subdivision, target ranges | `references/topology.md` |
| Smooth by Angle, sharp edges, custom normals, Weighted Normal, artifacts | `references/shading-and-normals.md` |
| Sculpt brushes, symmetry, voxel remesh, dyntopo, multires, masks | `references/sculpting.md` |
| Retopology: snapping, Poly Build, Shrinkwrap, QuadriFlow, density | `references/retopology.md` |
| Clean-up and checks by hand and by code (non-manifold, ngons, doubles, scale, tris) | `references/mesh-checks.md` |

## Teach

- Modes: Object mode moves things; Edit mode changes vertices, edges, faces (`Tab`).
- Modifiers are non-destructive recipes stacked top to bottom; keep them until the end.
- Topology follows deformation: loops where it bends, quads where it moves.

## Do

1. Choose a workflow (`workflows.md`), set units and scale, block out with primitives, mirror from the first vertex.
2. Refine: extrude, loop cut, bevel; keep to the quad range in `topology.md`.
3. Measure: run `mesh_report(ob)` from `mesh-checks.md` after every scripted or hand step; the numbers (tris, ngons, non-manifold, doubles, unapplied scale) replace guessing.
4. Look: MCP `look` from front, side, three-quarter, with Face Orientation and Wireframe overlays; compare against references.
5. Shade (`shading-and-normals.md`), then hand off to `blender-uv-texturing`. Save a numbered copy.
6. For scripts: use `bmesh` and the data API; call `bm.faces.ensure_lookup_table()` before indexing; operators need an active object and mode.

## Learn more

- Blender Donut Tutorial (2025) parts 2 and 3 (modelling, organic modelling, Shrinkwrap, Inflate brush), Blender Guru, free, beginner: `https://www.youtube.com/playlist?list=PLjEaoINr3zgGUwGwXlj9kBe7TrVWNjkyv`
- Blender Fundamentals 4.5 LTS, modelling and sculpting chapters (Basic Sculpting, Detailed Sculpting free), Blender Studio, beginner: `https://studio.blender.org/training/blender-fundamentals-45-lts/`
- Create a 3D Low Poly Character, Crashsune Academy, 3 h 31 min+, free, beginner to intermediate: `https://www.youtube.com/watch?v=EQHdi5rX5fs`
