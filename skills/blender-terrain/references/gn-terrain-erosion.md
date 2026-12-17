# Geometry-nodes terrain and erosion approximation

Built and evaluated in Blender 5.3.1 headless. One modifier on an empty mesh object makes a grid terrain with real-metre extent, fake erosion, and a `slope` attribute for texturing and scatter. Helper code (group, nodes, links, `md.properties.inputs`) is in `blender-vegetation/references/procedural-trees-gn.md`.

## Inputs

Size 1000 (m), Vertices 257 per side, Height 120, Frequency 0.0025 (1 / m), Erosion 0..1, Seed. Spacing = Size / (Vertices - 1) = 3.906 m at the defaults (66,049 verts, 65,536 quads).

## Node chain

Base shape:
`Grid(Size X = Size Y = Size, Vertices X = Y = Vertices) -> Set Position(Offset = (0, 0, h))` with
`h = Height x Power(Noise Factor, 1.6)`, where `Noise Texture(3D, noise_type, normalize on, Vector = Position x Frequency + (Seed,0,0), Detail 7, Roughness 0.55)`.

Erosion approximation (thermal-style relaxation, not a physical sim):
`Repeat Input(Iterations 8) -> Set Position(Offset z = (Blur(z) - z) x w) -> Repeat Output`, with
`Blur(z) = Blur Attribute(Value = Separate XYZ(Position).Z, Iterations 2)` and
`w = clamp(|Blur(z) - z| / (Height x 0.02)) x Erosion`.
Steep or sharp places (big difference to the neighbour average) relax most; flat places stay. Create the zone pair in script: `ri = nodes.new("GeometryNodeRepeatInput"); ro = nodes.new("GeometryNodeRepeatOutput"); ri.pair_with_output(ro)`; after pairing, the Geometry state item is socket index 1 on the input node (link in at `ri.inputs[1]`, out at `ri.outputs[1]`) and index 0 on the output node (`ro.inputs[0]`).

Slope and finish:
`... -> Store Named Attribute(POINT, FLOAT, "slope", 1 - Normal.z) -> Set Shade Smooth(domain FACE, on) -> Set Material -> Group Output`.
`slope` is 0 on flat ground and about 1 on a vertical wall. Without `Set Material` the render shows the default grey (see the trap list in the vegetation reference).

## Measured effect of the erosion zone (RIDGED noise, Height 120, Erosion 1.0)

| Iterations | z max (m) | mean slope |
|---|---|---|
| 0 | 50.7 | 0.0350 |
| 4 | 44.9 | 0.0314 |
| 8 | 41.7 | 0.0291 |
| 16 | 37.4 | 0.0257 |

More iterations soften more. Peaks fall first. It does not carve river channels: use ANT Eroder (`ant-landscape.md`) or Gaea / World Machine (`external-generators.md`) for those.

## Noise type changes the landscape most

Same settings, Height 120, 8 erosion iterations:

| `noise_type` | z p5 / p50 / p95 (m) | slope p95 | Use |
|---|---|---|---|
| `FBM` | 28 / 40 / 53 | 0.26 | rolling hills with a raised base: subtract the minimum |
| `RIDGED_MULTIFRACTAL` | 0 / 0.4 / 10 | 0.17 | mostly flat, sharp ridges |
| `HYBRID_MULTIFRACTAL` | 0 / 0.3 / 26 | 0.41 | flat valleys, mountains: the usual terrain |
| `HETERO_TERRAIN` | 0 / 0.3 / 26 | 0.40 | same family, more detail on peaks |
| `MULTIFRACTAL` | 55 / 119 / 215 | 0.82 | **breaks**: with `normalize` it goes far above 1 (max 352 m for Height 120) |

Rendered with `HYBRID_MULTIFRACTAL`, grass-to-rock by slope: round peaks over flat valleys, as expected.

## Traps

1. **`Height` is a multiplier, not the peak.** The ridged result peaked at 50.7 m with Height 120. To land on an exact range, measure min and max (Bounding Box node, or evaluate and read vertices) and rescale in a final Map Range. Do this before exporting a heightmap.
2. **Grid vertex order is x-major** (y changes fastest): the first three vertices were x = -500, y = -500, -496.1, -492.2. Never reshape the vertex array directly into rows: sort with `np.lexsort((x, y))` first.
3. **Frequency is per metre.** 0.0025 gives features of about 400 m. A 100 m tile needs 4 times the frequency for the same look.
4. **Do not change Vertices while a heightmap is exported**: the spacing changes and the engine import no longer matches.
5. Reading the terrain from script needs the evaluated mesh: `ob.evaluated_get(depsgraph).to_mesh()` then `to_mesh_clear()`; `foreach_get("co", buf)`.

## Numbers from written tutorials (not measured here)

- **Layers and grid** (Blender Deluxe, a 5.2 step-by-step): a 100 x 100 m grid with 200 to 300 vertices per side; two or three Noise layers, a low scale (0.01 per metre) for the broad shape and 0.2 or more for fine detail; Map Range with `interpolation_type = 'SMOOTHSTEP'` (enum verified) when remapping noise to height, which avoids spikes; a Color Ramp on the height for sand, rock and snow masks.
- **Detail makes pits** (Eight Engineering, 5.2, scripted measurement, single source): on a 2048 m tile, Noise Detail 8 produced 832 closed pits (cells lower than all their neighbours) at 129 points per side, 2,891 at 257 and 9,962 at 513, against 40 for the source's low-detail baseline. If water, rivers or drainage matter, run an erosion or pit-fill pass first.
- **One noise does not fill a big tile** (same source): with one central mountain only 0.7 % of the tile was flat land. Split a large tile into zones (plains, hills, mountains), each with its own noise settings, and blend them with a mask.

## Extensions of the recipe

- Terraces: `Map Range` with `interpolation_type = STEPPED` on the height (enum exists, not run).
- Domain warp: add a second Noise (lower Scale) to the Position before the main Noise (not run).
- Rivers and roads: Curve to Mesh trenches subtracted from `h`, or a `Proximity` distance field to a curve used as a mask (nodes exist: `GeometryNodeProximity`; not run). Gabbitt's "Procedural Pathways" (https://www.youtube.com/watch?v=MC_MXaGZfqM) covers curve-snap paths.
- Mipmap's finite-difference recipe: sample the noise at +X and +Y, take the gradient magnitude, subtract `magnitude x strength` from the height, accumulate through a Repeat Zone (article, not run): same idea with a different mask.
- Simulation-zone erosion: Sealish Productions "SIMULATE Erosive Terrain in Geo Nodes" and a Blender 5.0 erosion video exist (titles only, not read).

## Check

Print vertex count, bounds (x, y, z), mean slope, p95 slope after every change; render one oblique frame with a slope-coloured material.
