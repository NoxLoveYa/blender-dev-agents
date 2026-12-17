---
name: blender-props
description: "Props, hard-surface models and vehicles: blockout to final, bevels and support loops versus the bevel and weighted-normal modifiers, clean booleans, kitbashing, trim sheets, high-to-low baking for game props, LODs, origins and sockets, collision, and usual triangle ranges per style. Use for weapons, furniture, tools, containers, machines, vehicles and any hard-surface object."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Props and hard surface

Target: render needs no LODs or collision; game uses target ranges, LODs and collision (`references/budgets-lods.md`).

Furniture, tools, weapons, containers, machines, vehicles. Style numbers: `blender-style-lexicon`. UVs and bake setup: `blender-uv-texturing`. Engine export: `blender-export`. Modifier basics: `blender-modeling/references/modifiers.md`, `blender-modeling/references/edit-tools.md`; bake: `blender-uv-texturing/references/baking.md`. Everything below was run in Blender 5.3.1 unless marked `(unverified)`.

## Rules

1. Scene Properties > Units > Metric. Model at real size, apply scale (Object > Apply > Scale) before any Bevel, Boolean or Solidify: their widths are in object units.
2. Silhouette first. Block out in primitives, judge from the game's camera distance, add secondary cuts, then tertiary detail (screws, grooves) last or baked.
3. Bevel width about 0.5 to 2% of the part's smallest side (single source), 2 to 3 segments, Limit Method Angle 30 degrees, Clamp Overlap on.
4. Fix shading with normals, not extra loops: Boolean -> Bevel (Harden Normals) -> Weighted Normal (Keep Sharp). Measured corner-normal spread on a large flat face: 0.37 to 0.51 plain smooth, 0.014 with Weighted Normal, 0.0 with Harden Normals.
5. Auto Smooth is gone since 4.1. Smooth by Angle is a modifier (Object > Shade Auto Smooth adds it pinned last). Ignore any tutorial that ticks an Auto Smooth checkbox.
6. Cutters are wire-display, render-hidden objects, pushed past the surface, never coplanar. Exact solver unless it is too slow.
7. Support loops are for subdivision renders only. Games use bevel plus normals ("mid-poly") or bake high to low.
8. Origin where the engine pivots (base centre, hinge, socket). Location, rotation and scale clean before export. Moving parts are separate objects.
9. Target range from the style row (`references/budgets-lods.md`); print tris after each stage and state any gap.

## Routing

| Task | Load |
|---|---|
| Order of work, real-world sizes, the `prop_report` check | `references/workflow.md` |
| Hard-surface stack, bevels, normals, support loops vs subdivision | `references/hard-surface.md` |
| Booleans, cutters, clean-up, kitbash, instances | `references/booleans-kitbash.md` |
| Soft props: sacks, food, cushions, pots | `references/organic-props.md` |
| Triangle and texture target ranges and LODs per style | `references/budgets-lods.md` |
| Game-ready: bake, trim sheet use, origin, sockets, collision | `references/game-ready.md` |
| Vehicles: wheels, pivots, moving parts | `references/vehicles.md` |
| Sword and shield: Curve-modifier blade, NURBS shield, emblem | `references/weapons-and-shields.md` |
| Transparent item icons, one render per prop | `references/icon-renders.md` |

## Teach

- The silhouette reads first; detail that does not change it can be a normal map.
- Bevels exist because real edges catch light; the bevel width is a size, not a style.
- A game prop has a target range: spend triangles on the silhouette, bake or paint the rest.

## Do

1. Ask or read: object, real size, style, tri range, engine. Set units.
2. Blockout at scale; render front and 3/4 views; fix proportions.
3. Build the stack (`hard_surface_stack` in `references/hard-surface.md`), cutters in their own collection.
4. Run `prop_report` (`references/workflow.md`): tris, dimensions, open edges, scale 1, normal spread near 0.
5. Review render; fix the three biggest differences; repeat.
6. Game target: UV, bake or trim, LOD copies, collision hull, origin (`references/game-ready.md`).
7. Apply modifiers on an export copy only; keep the editable source.

## Learn more

- COMPLETE Beginners Guide to Hard Surface Modeling, Josh Gambrell (Blender Bros), https://www.youtube.com/watch?v=1qVbGr_ie30 (beginner, free).
- Blender Guru Academy, hard-surface sci-fi crate lessons, https://www.blenderguru.com/academy (beginner to intermediate, paid, Blender 5.0).
- How to Turn Low Poly Models into AAA Game Assets, Grant Abbitt, https://www.youtube.com/watch?v=LvFilHJfinU (intermediate, free).
