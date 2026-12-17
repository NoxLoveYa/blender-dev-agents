# Recipes (built and counted in Blender 5.3.1)

Every recipe below was built by script and evaluated; the numbers are what came out. Tune sizes per style: low-poly style keeps the lowest counts, realistic adds subdivisions and bevels.

## Rock

```
Ico Sphere(Radius 1, Subdivisions 3) -> Set Position(Geometry)
Position -> Noise Texture(Scale 1.5, Detail 3).Factor -> Math(SUBTRACT 0.5) -> Math(MULTIPLY 0.8) -> Vector Math(SCALE).Scale
Normal -> Vector Math(SCALE).Vector -> Set Position(Offset)
Set Position -> Set Shade Smooth(Shade Smooth off) -> Group Output
```

162 vertices; bounding box about -1.0 to 1.1 on x, -1.04 to 1.06 on y, -1.07 to 0.94 on z. Subdivisions 1 gives 12 vertices, 2 gives 42, 3 gives 162.

- Low-poly: Subdivisions 1 or 2, flat shading, amplitude 0.3 to 0.5, no Noise detail.
- Realistic: Subdivisions 5 or more, smooth shading, two noise layers (large Scale 1.5, small Scale 8 at lower weight), or hand the surface to a displacement material.
- Variants: expose Seed (add `Seed * 10.7` to Position on the way into the noise, so each seed samples a new region) and Scale XYZ; scatter the group with Pick Instance (see `scatter.md`). Not evaluated.
- Flat bottom for ground contact: Set Position with Selection `Position.z < -0.6`, z forced to -0.6 (not evaluated).

## Stairs

```
Mesh Line(Count 8, Offset (0.3, 0, 0.18)) -> Mesh to Points -> Instance on Points(Points)
Cube(Size (0.3, 1.0, 0.18)) -> Instance on Points(Instance)
Instance on Points -> Realize Instances -> Group Output
```

64 vertices (8 x 8); x -0.15 to 2.25, z -0.09 to 1.35. Mesh Line `mode` `OFFSET` (Count, Offset) or `END_POINTS`; `count_mode` `TOTAL` or `RESOLUTION`. Expose Step Count, Run, Rise and Width as inputs and derive the Offset from them. Common building practice (rule of thumb, not sourced): rise 0.16 to 0.19 m, run 0.25 to 0.32 m. Solid stringers (each block reaching the floor) need a taller cube per step (not evaluated).

## Fence

```
Curve Line(Start (0,0,0), End (6,0,0)) -> Resample Curve(Length, 1.5) -> Instance on Points(Points)
Cube(Size (0.1, 0.1, 1.2)) -> Transform Geometry(Translation (0,0,0.6)) -> Instance on Points(Instance)
Curve Line -> Curve to Mesh(Curve); Quadrilateral(Width 0.05, Height 0.08) -> Curve to Mesh(Profile Curve)
Curve to Mesh -> Transform Geometry(Translation (0,0,0.9))
Join Geometry(posts, rail) -> Realize Instances -> Group Output
```

48 vertices: five posts at x = 0, 1.5, 3, 4.5, 6 (8 each) plus one rail (8); x -0.05 to 6.05, z 0 to 1.2. Add a second rail with another Transform (z 0.4). A curved fence: replace the Curve Line with the owner's curve through an Object Info node and Instance Rotation from `Curve to Points`. Put posts on terrain with the raycast drop in `scatter.md`.

## Pipe or cable

Curve Line (or Quadratic Bezier for a sag) -> Resample Curve -> Curve to Mesh with a Curve Circle profile. Verified numbers: Count 10 and Resolution 8 give 80 vertices and 74 faces with Fill Caps on. Details in `curves.md`.

## Brick wall

```
Mesh Grid(Size X 2.0, Size Y 0.6, Vertices X 6, Vertices Y 4) -> Mesh to Points -> Set Position(Geometry)
Position -> Separate XYZ(Y) -> Math(DIVIDE 0.2) -> Math(FLOOR) -> Math(FLOORED_MODULO 2) -> Math(MULTIPLY 0.2) -> Combine XYZ(X) -> Set Position(Offset)
Set Position -> Instance on Points(Points); Cube(Size (0.38, 0.15, 0.18)) -> Instance on Points(Instance) -> Realize Instances
```

24 bricks, 192 vertices, every second row shifted by half a brick (checked: row start x -1.0 and -0.8 alternating). The grid lies in XY; rotate with Transform Geometry (X 90 degrees) to stand it up.

Trap: derive the row from `Position`, not `Index`. With Index / columns on a Mesh Grid every row started at the same x (no stagger), because the grid's vertex order is not row by row.

Bricks as separate objects cost a lot: 24 bricks x 8 vertices here, 5,000 bricks for a house. For games, make one wall panel with a texture, or merge the bricks into one mesh with a trim sheet.

## Buildings and modules

Build from modules: one wall panel, corner, window, door, roof piece, each with the same width and height as the kit (module width and height must match the wall kit exactly, one source on a commercial building generator). Chain: footprint curve or grid -> Instance on Points per floor and per bay -> Pick Instance among panel variants -> Realize. The `Array` Essentials asset covers repeated bays and rings (inputs Shape, Count, Offset, Transform Object, Randomize). See `blender-architecture` for style and target ranges.

## Grass tuft and vegetation

Described, not evaluated. A blade is a few triangles with a bend: Mesh Line of 4 points, Set Position x by a curve of Spline-style factor, instanced many times with random scale and rotation, wind through Noise Texture driven by `Position` and Scene Time into Set Position offset. Card and blade styles per art style: `blender-vegetation`. The 2026 anime grass video by trungduyng (https://www.youtube.com/watch?v=3F5qaLC8TRY, free) builds a 5.x version on the Scatter on Surface asset with two-layer wind.
