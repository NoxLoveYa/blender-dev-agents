# Bake cage rules, Multires bake, Pointiness (Blender 5.3)

Extra detail for `baking.md`. Numbers below were measured by us in Blender 5.3.1 headless, Cycles, 4 samples, 256 px, tangent normals, selected to active.

## Cage rules

- The manual pairs the controls with the mode: **Max Ray Distance when you do not use a cage, Extrusion when you do**. The 5.3 Bake panel still draws both fields in both modes (read from the add-on's UI script); with a Cage Object set, the extrusion field is greyed out because the object defines the cage.
- No cage: rays follow the low mesh normals. This glitches at hard edges but is the better choice for baking onto planes, because the low mesh needs no extra loops.
- Rays start from a copy of the active (low) mesh with Edge Split off, so hard-split edges on the low mesh give non-smooth normals. Smooth the low mesh or bake from a smooth cage.
- A Cage Object must have the same face count and face order as the low mesh.
- Every object you bake from has a fixed CPU memory cost: join the high-poly parts first.
- The Cycles samples and bounces of the scene apply, so bake quality equals render quality.
- Bake target Active Color Attribute (`bake.target = 'VERTEX_COLORS'`) writes into the mesh's colour attribute instead of an image; the active object must be a mesh.

Measured on a 0.1 m sphere (low = icosphere level 2, high = level 6 plus up to 4 mm of random bump above it):

| use_cage | extrusion | max ray distance | result (B channel mean, min) |
|---|---|---|---|
| off | 0 | 0 | 0.39, 0.00: holes where the high mesh sits above the low |
| off | 0 | 0.02 | 1.00, 1.00: flat map, no usable hits |
| off | 0.02 | 0 | 0.99, 0.87: clean |
| off | 0.02 | 0.04 | 0.99, 0.87: identical to the row above |
| on | 0.02 | 0 or 0.04 | 0.99, 0.86: clean, ray distance changed nothing |
| on | 0.005 | 0 | 0.52, 0.00: too small, holes |

So in this test extrusion decided the result in both modes and Max Ray Distance changed nothing once extrusion was large enough. The manual's pairing is the documented rule; the measurement is a single scene, so test both fields on your own asset and keep whichever setting removes holes without grabbing the wrong part.

## Multires bake (`use_multires`, `bpy.ops.object.bake_image`)

- Setup: the low mesh carries a Multiresolution modifier with the sculpt stored in its levels; Viewport Levels = the low base (0; a higher level already applies part of the displacement, per the manual), Render Levels = the detail level. Bake type `NORMALS`, `DISPLACEMENT` or `VECTOR_DISPLACEMENT`; `use_lores_mesh` measures heights against the unsubdivided base; active image node and UVs as in `baking.md`. The object must be the only one selected and active, or the operator says it needs a multires object.
- Blender Studio (2022, Einar) called baking displacement straight from Multires inaccurate and unstable. We re-tested in 5.3.1 on a flat plane (4 x 4 base, 4 levels reshaped from a 64 x 64 grid whose height was a ramp plus a sine; the evaluated Multires mesh matched that height exactly): both bakes returned FINISHED, but the baked displacement did not follow the known height (fit slope -0.05, residual twice the signal spread, values centred near 0.5). Treat Multires displacement baking as unreliable here; use a selected-to-active bake from the sculpt to a base mesh at the same level, as in `blender-style-realistic/references/retopo-bake.md`. One scene only, so re-test on your asset.

## Pointiness (Cycles only)

`Geometry.Pointiness -> Emission(Color) -> Material Output`, bake `EMIT` to a float, Non-Color image: finished in 5.3.1, values centred on 0.5 (0.45 to 0.56 on a bumpy sphere; flat areas sit at 0.5). By the manual lighter is convex and darker is concave. Pointiness is a per-vertex estimate, so it needs dense geometry to look clean (single source for that detail).

Sources: https://docs.blender.org/manual/en/latest/render/cycles/baking.html , https://docs.blender.org/manual/en/latest/render/shader_nodes/input/geometry.html , https://studio.blender.org/blog/layered-sculpting-for-einar .
