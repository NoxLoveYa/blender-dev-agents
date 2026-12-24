---
name: blender-vegetation
description: "Trees, bushes, grass and flowers: the Sapling Tree Gen add-on, geometry-nodes trees, hand-modelled stylized trees, leaf cards and alpha atlases, clumped stylized canopies with normal transfer, grass and ground cover, wind data in vertex colours, LODs and billboards for games, and triangle counts per build. Use for any plant or vegetation request."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Vegetation

Target: render may use real geometry and live scatter; game uses cards, LODs and baked instances (`references/game-ready.md`).

Scatter basics are in `blender-geometry-nodes`; export is in `blender-export`. Sapling Tree Gen is no longer bundled with 5.3: it is a platform extension (min 5.2). All facts below were run in Blender 5.3.1 unless marked `(unverified)`.

## Rules

Blender and engine facts are fixed. Counts, sizes and ranges are starting points: the owner's words, their reference and the engine decide.

1. **Silhouette and canopy mass first.** Leaf detail is usually texture or cards; leaves modelled one by one suit realistic LOD0, close-ups, or a design built on big leaves.
2. **Counts per build** (tris, trunk + canopy): 3 crossed cards on a 6-sided trunk 26 (built); icosphere clusters 100 to 600; card or cluster canopy 500 to 5,000; realistic LOD0 5,000 to 20,000 plus LODs. Grass blade 2 to 16, pivot at the root. Print tris after every build.
3. **Cutout, not blend, for cards.** Alpha -> Math `ROUND` -> Principled Alpha, `mat.surface_render_method = 'DITHERED'`. The glTF exporter reads that chain as `MASK` (cutoff 0.5). `BLENDED` sorts wrongly and costs overdraw.
4. **Smooth light over a lumpy canopy comes from normals**, not lights: transfer custom normals from a big proxy sphere (Data Transfer, Face Corner Data > Custom Normals) or set them in geometry nodes. Check: mean dot of normal and radial direction about 0.99. No auto smooth exists since 4.1.
5. **Blender 5.3 traps:** (a) `Set Curve Radius` does nothing until `Radius` -> `Curve to Mesh` input `Scale`; (b) geometry-nodes output has no material until a `Set Material` node; (c) modifier inputs are `md.properties.inputs.Socket_N.value`, and `md["Socket_N"]` raises TypeError.
6. **Keep scatter as instances.** Realizing grass turned about 1,000 tris into more than 100,000 in one course example. Mask with a baked texture, not a realized colour attribute.
7. **Wind is data on the mesh** (height weight, phase), baked per vertex; the engine shader moves it. Export it as a `_wind` attribute with `export_attributes=True`.
8. **LOD:** halve tris per level, replace with a billboard at distance. Check the silhouette from the gameplay camera, not the viewport.

## Routing

| Task | Load |
|---|---|
| Trunks and branches: bevelled curve, Skin modifier, Sapling Tree Gen, other tree add-ons | `references/trunks-branches.md` |
| Leaves and canopy: cards, atlases, clusters, normal transfer, stepped material | `references/leaves-canopy.md` |
| Grass, flowers, ground cover, Scatter on Surface, wind in nodes | `references/grass-groundcover.md` |
| Procedural tree in geometry nodes (node chain, sockets, traps) | `references/procedural-trees-gn.md` |
| Game-ready: LODs, billboards, wind attributes, alpha export, overdraw | `references/game-ready.md` |

## Learn more

- "Anime Grass Tutorial / 2026 Update" (Trung Duy Nguyen) https://www.youtube.com/watch?v=3F5qaLC8TRY: Blender 5 Scatter on Surface, wind and masks; free, intermediate.
- "Geometry Nodes from Scratch" (Simon Thommes, Blender Studio) https://studio.blender.org/training/geometry-nodes-from-scratch: includes a tree generator and grass tuft; basics free, rest membership.
- "3D Trees with Blender Geometry Nodes" (3D Tudor) https://www.udemy.com/course/3d-trees-with-blender-geometry-nodes/: paid, intermediate.
