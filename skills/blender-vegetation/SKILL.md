---
name: blender-vegetation
description: "Trees, bushes, grass and flowers: the Sapling Tree Gen add-on, geometry-nodes trees, hand-modelled stylized trees, leaf cards and alpha atlases, clumped stylized canopies with normal transfer, grass and ground cover, wind data in vertex colours, LODs and billboards for games, and usual ranges per style. Use for any plant or vegetation request."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Vegetation

Target: render may use real geometry and live scatter; game uses cards, LODs and baked instances (`references/game-ready.md`).

What a style changes on a tree is in `blender-style-lexicon/references/vegetation.md`; scatter basics are in `blender-geometry-nodes`; export is in `blender-export`. Sapling Tree Gen is no longer bundled with 5.3: it is a platform extension (min 5.2). All facts below were run in Blender 5.3.1 unless marked `(unverified)`.

## Rules

1. **Silhouette and canopy mass first.** Leaf detail is texture or cards, never modelled leaf by leaf (except realistic LOD0).
2. **Usual range per tree by style (tris, trunk + canopy; recommendations, never caps):** PS1 20 to 60 (6-sided trunk, 3 to 5 crossed cards, 32 to 64 px, Closest); flat low-poly 100 to 600 (icosphere clusters, flat colour); toon / Ghibli 500 to 3,000; hand-painted 1,000 to 5,000; realistic game 5,000 to 20,000 at LOD0 plus LODs. Grass blade 2 to 16 tris, pivot at the root. Print tris after every build.
3. **Cutout, not blend, for cards.** Alpha -> Math `ROUND` -> Principled Alpha, `mat.surface_render_method = 'DITHERED'`. The glTF exporter reads that chain as `MASK` (cutoff 0.5). `BLENDED` sorts wrongly and costs overdraw.
4. **Stylized shading comes from normals**, not lights: transfer custom normals from a big proxy sphere (Data Transfer, Face Corner Data > Custom Normals) or set them in geometry nodes. No auto smooth exists since 4.1.
5. **Blender 5.3 traps:** (a) `Set Curve Radius` does nothing until `Radius` -> `Curve to Mesh` input `Scale`; (b) geometry-nodes output has no material until a `Set Material` node; (c) modifier inputs are `md.properties.inputs.Socket_N.value`, and `md["Socket_N"]` raises TypeError.
6. **Keep scatter as instances.** Realizing grass turned about 1,000 tris into more than 100,000 in one course example. Mask with a baked texture, not a realized colour attribute.
7. **Wind is data on the mesh** (height weight, phase), baked per vertex; the engine shader moves it. Export it as a `_wind` attribute with `export_attributes=True`.
8. **LOD:** halve tris per level, replace with a billboard at distance. Check the silhouette from the gameplay camera, not the viewport.

## Routing

| Task | Load |
|---|---|
| Trunks and branches: bevelled curve, Skin modifier, Sapling Tree Gen, other tree add-ons | `references/trunks-branches.md` |
| Leaves and canopy: cards, atlases, clusters, normal transfer, toon material, per style | `references/leaves-canopy.md` |
| Grass, flowers, ground cover, Scatter on Surface, wind in nodes | `references/grass-groundcover.md` |
| Procedural tree in geometry nodes (node chain, sockets, traps) | `references/procedural-trees-gn.md` |
| Game-ready: LODs, billboards, wind attributes, alpha export, overdraw | `references/game-ready.md` |

## Teach

- A tree is a trunk silhouette plus a few big canopy masses; cards and textures fake the leaf detail.
- Soft stylized canopies are lit by the normals you give them: point every normal away from the canopy centre.
- Game trees are cost items: tris, card overlap (overdraw) and alpha mode matter more than looks in the viewport.

## Do

1. Ask the style and engine; load `blender-style-lexicon` for the look, take the range from Rules.
2. Build the trunk, then the canopy (cards or clusters), as a script that rebuilds from numbers.
3. Apply the style's normals and material; set the render method to cutout.
4. Check by number: tris per object, card count, bounds (height in m), normals mean dot with radial direction (about 0.99 when transferred), alpha mode on export.
5. Render one ortho front view with a transparent film and look at it; export a glb and re-read it.

## Learn more

- "Anime Grass Tutorial / 2026 Update" (Trung Duy Nguyen) https://www.youtube.com/watch?v=3F5qaLC8TRY: Blender 5 Scatter on Surface, wind and masks; free, intermediate.
- "Geometry Nodes from Scratch" (Simon Thommes, Blender Studio) https://studio.blender.org/training/geometry-nodes-from-scratch: includes a tree generator and grass tuft; basics free, rest membership.
- "3D Trees with Blender Geometry Nodes" (3D Tudor) https://www.udemy.com/course/3d-trees-with-blender-geometry-nodes/: paid, intermediate.
