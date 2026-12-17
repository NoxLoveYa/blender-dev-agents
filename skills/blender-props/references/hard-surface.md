# Hard surface: stack, bevels, normals

## Pick the route first

| Route | Use for | Result |
|---|---|---|
| Mid-poly (Boolean + Bevel + Weighted Normal, no bake) | modern game props seen up close, fast iteration | game mesh directly, tiling materials or trims |
| High to low (high via booleans and bevels or subdivision, low baked) | hero props, unique textures, tight budgets | `_high` and `_low`, see `game-ready.md` |
| Subdivision (support loops or creases + Subdivision Surface) | renders, product shots, films, smooth curved forms | smooth surface, edges held by loops |

Boolean modelling suits weapons and machines with simple shapes and many cuts; subdivision suits cars, aircraft and organic-hard shapes (CGbox, summarising Josh Gambrell and others).

## Stack order

Mirror -> Boolean cutters -> Bevel -> Weighted Normal -> (Smooth by Angle pinned last; it adds no sharp edges Weighted Normal can see, so mark sharp edges first: `blender-modeling/references/shading-and-normals.md`) -> Triangulate only on the export copy.

Each modifier reads the one above. A Bevel before a Boolean leaves the cut edges razor sharp (right for panel gaps and screws); a Bevel after it chamfers the cut edges too (right when the cut defines the silhouette). With Subdivision on top: Boolean, Bevel, then Subdivision (QuickPoly).

```python
from math import radians

def hard_surface_stack(o, cutters=(), width=0.005, angle=30):
    for c in cutters:
        m = o.modifiers.new("Cut_" + c.name, 'BOOLEAN')
        m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
        c.display_type = 'WIRE'; c.hide_render = True
    b = o.modifiers.new("Bevel", 'BEVEL')
    b.limit_method = 'ANGLE'; b.angle_limit = radians(angle); b.width = width; b.segments = 2
    b.use_clamp_overlap = True; b.harden_normals = True
    w = o.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    w.mode = 'FACE_AREA'; w.keep_sharp = True
    o.data.shade_smooth()
```

Run on a 0.6 x 0.4 x 0.3 m box with a 24-sided hole: 412 tris, normal spread 0.0 (verified, 5.3.1).

## Bevel modifier settings (5.3 identifiers)

| Setting | Property | Values |
|---|---|---|
| Limit Method | `limit_method` | `NONE`, `ANGLE`, `WEIGHT`, `VGROUP` |
| Angle | `angle_limit` (radians) | 30 degrees to start |
| Width | `width` (metres) with `offset_type` | `OFFSET`, `WIDTH`, `DEPTH`, `PERCENT`, `ABSOLUTE` |
| Segments | `segments` | 1 hard chamfer, 2 to 3 for light catch, more for round |
| Affect | `affect` | `EDGES` (default), `VERTICES` |
| Clamp Overlap | `use_clamp_overlap` | on |
| Harden Normals | `harden_normals` | on; fixes dirty highlights at corners |
| Face Strength | `face_strength_mode` | `FSTR_NONE`, `FSTR_NEW`, `FSTR_AFFECTED`, `FSTR_ALL`; pair with Weighted Normal `use_face_influence` |
| Miter outer | `miter_outer` | `MITER_SHARP`, `MITER_PATCH`, `MITER_ARC` |
| Weight source | `edge_weight` | attribute name, default `'bevel_weight_edge'` |

Bevel only chosen edges: in Edit Mode select edges, Edge > Edge Bevel Weight (menu path unverified, headless run), set Limit Method to Weight. Scripted: a float EDGE attribute named `bevel_weight_edge` (bmesh: `bm.edges.layers.float.new("bevel_weight_edge")`). A cube with 3 weighted edges and 2 segments gave 28 tris; all 12 edges gave 108.

A large absolute Width on a small object eats the part. Bevel widths in object units: apply scale first, then 0.002 to 0.005 m for handheld props, 0.01 to 0.02 m for furniture and large machines.

## Normals: measured in 5.3.1

Spread = largest difference between corner normals on a big flat face (0 is perfect).

| Stack | Spread |
|---|---|
| Shade smooth + Bevel only | 0.37 to 0.51 |
| + Weighted Normal (Keep Sharp) | 0.014 to 0.017 |
| Bevel with Harden Normals | 0.0 |
| Harden Normals + Weighted Normal | 0.0 |
| Smooth by Angle after Weighted Normal | unchanged from Weighted Normal alone |

- Smooth by Angle alone does not fix the gradient: it only marks sharp edges. Add Weighted Normal or Harden Normals.
- Object > Shade Auto Smooth (`bpy.ops.object.shade_auto_smooth(use_auto_smooth=True, angle=...)`) adds a Geometry Nodes modifier "Smooth by Angle" with `use_pin_to_last` on; its inputs are Angle and Ignore Sharpness. Destructive version: `bpy.ops.object.shade_smooth_by_angle(angle=..., keep_sharp_edges=...)` or `mesh.set_sharp_from_angle(angle=...)`, which writes the `sharp_edge` attribute.
- `bpy.ops.object.modifier_add_node_group(asset_library_type='ESSENTIALS', ...)` returned CANCELLED in a headless run ("asset loading unfinished"). Headless alternative: append the group from `<Blender>/5.3/datafiles/assets/nodes/geometry_nodes_essentials.blend` with `bpy.data.libraries.load`.
- Shade Flat adds `sharp_face`; Weighted Normal on flat-shaded faces shows nothing. Shade smooth first.
- The Triangulate modifier has `keep_custom_normals`: turn it on or the normals reset at export.
- Decimate and Weld after Weighted Normal change topology: re-check shading on LOD copies (unverified for custom normals).

## Support loops and subdivision route

- Place a support loop close to the edge (1 to 5% of the face width, single source) to keep it tight under Subdivision; or use creases: float EDGE attribute `crease_edge` 0 to 1 (attribute creation verified). Creases do not survive export to engines.
- Subdivision levels 1 to 2 in the viewport, `use_limit_surface` on. Tricky transitions (cylinder meeting a flat): Josh Gambrell's subd videos cover them.
- Hard-surface subd is for renders; for games, Apply, decimate or retopo, or bake to a low mesh.

## Panel lines, floaters, add-ons

- Panel gaps: a Boolean cut (wide, shallow) then a small Bevel, or Inset + Extrude in Edit Mode.
- Floaters: small detail meshes sitting on the surface (bolts, plates) kept in the high mesh for baking; not in the low mesh.
- Hard Ops, Boxcutter, Bool Tool: Blender 5.3 compatibility not confirmed (research: Hard Ops/Boxcutter list 5.2, Bool Tool 4.5 LTS+). Check the product page before using; the stock stack above needs none.

## Traps

- Coplanar cutter faces: z-fighting and failed booleans. Extend cutters 1 to 5 mm past the surface.
- Bevel before a Boolean when the cut should be chamfered: reorder.
- Flipped normals: Edit Mode > Mesh > Normals > Recalculate Outside (Shift+N).
- Edges marked Sharp that should not be: Ignore Sharpness on Smooth by Angle, or clear sharp.
