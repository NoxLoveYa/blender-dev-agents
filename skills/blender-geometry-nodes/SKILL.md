---
name: blender-geometry-nodes
description: "Geometry nodes in Blender 5.3: fields and attributes, instancing and Realize Instances, distribute and scatter, curves to meshes, procedural modelling recipes (fences, stairs, walls, buildings, rocks, trees), repeat and simulation zones, node groups as reusable assets, baking, and making geometry-nodes output exportable to game engines. Use when a request is procedural, parametric, scattered or needs many variants."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Geometry nodes (Blender 5.3)

Target: render keeps the modifier live; game realizes and applies it, or exports modules (`references/bake-and-export.md`).

Terrain and erosion networks are in `blender-terrain`; tree generators in `blender-vegetation`; export settings per engine in `blender-export`; the general bpy habits in `blender-scripting`.

## Rules

1. **Check the Essentials library first.** Scatter on Surface, Instance on Elements, Array, Randomize Transforms, Curve to Tube, Smooth by Angle ship with Blender (`references/node-assets.md`). Build your own only when they do not fit.
2. **Realize before the geometry leaves Blender.** An output that is only instances breaks `modifier_apply` ("does not contain a mesh"), converts to an empty mesh, and the glTF exporter silently drops the instances. Put Realize Instances last, or bake. Verified in 5.3.
3. **Fields are evaluated where they are plugged in**, on the domain of the node that consumes them (point, edge, face, corner, curve, instance). Wrong domain = wrong values; check in the Spreadsheet or a Viewer.
4. **Expose what the owner will change** (Seed, Density, Count, Size, Object / Collection) as group inputs with names, min / max and defaults. Never hide a magic number in a node.
5. **Modifier inputs are keyed by socket identifier** (`Socket_2`), not by name. Since 5.2: `mod.properties.inputs.Socket_2.value = 5.0`. The old `mod["Socket_2"]` raises TypeError. See `references/script-api.md`.
6. **Count, do not eyeball.** After a build print vertices, faces and instance count; compare with the style's usual range (`blender-style-lexicon`).
7. **Old tutorials lie.** Removed or renamed: Point Distribute (now Distribute Points on Faces), Auto Smooth (Smooth by Angle), Rotate Euler / Align Euler (use Rotate Rotation / Align Rotation to Vector). See `references/changes-5x.md`.
8. **Simulation zones step frame by frame.** `frame_set(25)` straight from frame 1 advanced one step only (z 0.042, not 1.0, in a 1 unit/s test). Step 1..N in order, or bake first.
9. **Heavy results get baked.** Trees, big scatters and sims: Bake node, or apply the modifier to a mesh once the look is approved. Keep the node group as the source.

## Routing

| Task | Load |
|---|---|
| Geometry flow, domains, fields, attributes, Capture / Store, Viewer, sample nodes | `references/fundamentals.md` |
| Distribute, Instance on Points, masks, Poisson, raycast drop, Pick Instance, Scatter on Surface | `references/scatter.md` |
| Curves: primitives, Resample, Curve to Mesh, profiles, Fillet, Construct Curves | `references/curves.md` |
| Recipes with verified numbers: rock, stairs, fence, pipe, wall, grass tuft | `references/recipes.md` |
| Repeat, For Each Element, Simulation, Bake, Closure zones | `references/zones-and-sim.md` |
| Realize, apply, UV and colour attributes, glTF results, bake for export | `references/bake-and-export.md` |
| Node groups as assets, node tools, Essentials list, shared node libraries | `references/node-assets.md` |
| Build and edit trees by script, evaluate, count, modifier inputs | `references/script-api.md` |
| What changed 4.1 to 5.3, deprecated nodes | `references/changes-5x.md` |

## Teach

- **Geometry flows left to right** through nodes; each node returns a new geometry, nothing is edited in place.
- **Fields are recipes, not values**: Position, Index, Noise, Random Value run once per element of whatever domain consumes them.
- **Instances are cheap references** until Realize Instances turns them into real vertices; scatter as instances, realize only for export or booleans.

## Do

1. Get the owner's goal as numbers (count, size range, seed behaviour, target engine and tri range).
2. Check the Essentials library, then build the tree by script (`references/script-api.md`) or hand over a step list for the GUI.
3. Evaluate in headless Blender, print counts and the bounding box, then render a review image.
4. Name the group, expose inputs, mark as asset if reused.
5. For export follow `references/bake-and-export.md`, then check the exported file.

## Learn more

- *Geometry Nodes from Scratch*, Simon Thommes, Blender Studio, https://studio.blender.org/training/geometry-nodes-from-scratch (basics free, rest by membership; built on 3.x, concepts hold).
- *New Geometry Nodes Beginner Course*, Erindale, https://www.youtube.com/watch?v=KhorHnS_jpc (free, beginner, older UI).
- *Master 3D Environments in Blender*, CG Boost, https://cgboost.com/courses/master-3d-environments-in-blender (paid; geometry-nodes grassland and scatter).
