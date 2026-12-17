# Curves in geometry nodes

Node ids and sockets verified in Blender 5.3.1; chains marked (not evaluated) were not built end to end.

## Make and shape

| Need | Node (idname) | Key sockets |
|---|---|---|
| Straight line | Curve Line (`GeometryNodeCurvePrimitiveLine`) | `mode` POINTS: Start, End. Other mode: Direction, Length |
| Circle / ring | Curve Circle (`GeometryNodeCurvePrimitiveCircle`) | `mode` RADIUS: Resolution, Radius |
| Rectangle profile | Quadrilateral (`GeometryNodeCurvePrimitiveQuadrilateral`) | `mode` RECTANGLE: Width, Height |
| Arc, hanging cable | Quadratic Bezier (`GeometryNodeCurveQuadraticBezier`) | Resolution, Start, Middle, End |
| Coil, spring | Spiral (`GeometryNodeCurveSpiral`) | Resolution, Rotations, Start Radius, End Radius, Height |
| From mesh edges | Mesh to Curve (`GeometryNodeMeshToCurve`) | Mesh, Selection |
| From points and offsets | Construct Curves (`GeometryNodeConstructCurves`, 5.3) | Positions, Curve Offsets |
| Even points | Resample Curve (`GeometryNodeResampleCurve`) | Mode menu: `Count`, `Length`, `Evaluated`; Count; Length |
| Round corners | Fillet Curve (`GeometryNodeFilletCurve`) | Radius, Limit Radius, Mode, Count |
| Cut a piece | Trim Curve (`GeometryNodeTrimCurve`) | Start, End |
| Thickness | Set Curve Radius (`GeometryNodeSetCurveRadius`) | Radius (field) |
| Flat fill | Fill Curve (`GeometryNodeFillCurve`) | Mode, Fill Rule |

Set the Resample mode from script as a string: `node.inputs['Mode'].default_value = 'Length'` (verified for all three values).

Construct Curves: offsets are start indices with one extra end index, so `[0, 3, 10, 12]` is three curves of 3, 7 and 2 points (5.3 release notes).

## Curve to Mesh (pipes, rails, cables, roads)

```
Curve Line(Start (0,0,0), End (0,0,3)) -> Resample Curve(Count, 10) -> Curve to Mesh(Curve)
Curve Circle(Resolution 8, Radius 0.1) -> Curve to Mesh(Profile Curve)
Curve to Mesh(Fill Caps on) -> Group Output
```

Result, verified: 80 vertices, 74 faces (9 rings x 8 sides plus two cap faces), x range -0.1 to 0.1, z range 0 to 3.

- Without a Profile Curve the node outputs a wire mesh (edges only).
- Curve radius scales the profile at each point (Set Curve Radius); the node's `Scale` input scales all.
- Sharp corners pinch the profile; 5.3 added `Miter Scale` and `Miter Scale Limit` inputs to keep the thickness even. The `Curve to Tube` Essentials asset has them too (the asset is a node group, not a built-in node).
- Rectangular rail: Quadrilateral profile (Width 0.05, Height 0.08), then Transform Geometry to lift it (fence recipe, `recipes.md`: 8 vertices per rail).
- Road or path: Curve to Mesh with a flat rectangle profile (Height near 0), then `Set Position` to snap to terrain with the Raycast chain in `scatter.md`.

## Points and samples along a curve

- `Curve to Points` (Count or Length mode) gives Points plus `Tangent`, `Normal`, `Rotation` outputs; feed Rotation to Instance on Points so posts or lamps face along the curve.
- `Sample Curve` reads a value, Position, Tangent and Normal at a Factor (0 to 1) or Length along the curve.
- `Spline Parameter` outputs `Factor`, `Length`, `Index` per point: Factor into a Float Curve or Map Range tapers thickness (Factor -> Float Curve -> Set Curve Radius).
- Resample first when the source curve has few control points; fields like Spline Parameter evaluate per point.

## Tilt and normals

Set Curve Tilt rotates the profile around the tangent; Set Curve Normal picks the normal mode (Z-up, minimum twist, free). Use Z-up for fences and rails, minimum twist for ropes and cables (names unverified beyond the node existing).

## Legacy curve objects and hair

A legacy Bezier, NURBS or Poly curve object evaluates to a curves component in the modifier, so the same nodes work (Add > Curve). Hair Curves objects are the new `Curves` type; Blender ships procedural hair node groups (Generate, Clump, Curl, Braid and more) in `datafiles/assets/nodes/procedural_hair_node_assets.blend`.

## Traps

- `Curve to Mesh` result has no UV map (checked: `uv_layers` empty); add UVs in the tree (UV Unwrap node, or Store Named Attribute FLOAT2 on CORNER) before export.
- A circle profile with Resolution 4 gives a square tube; use 6 or 8 for round on low-poly, 12 or more for realistic.
- Cyclic curves need `Set Spline Cyclic` before Curve to Mesh if the loop should close.
