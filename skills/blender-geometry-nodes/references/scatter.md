# Scatter: distribute, instance, mask, drop

Chains checked in Blender 5.3.1 headless (counts are from the evaluated object).

## Base chain

```
Group Input(Geometry) -> Distribute Points on Faces(Random, Density 20, Seed) -> Points
Ico Sphere(Radius 0.05, Subdivisions 1) -> Instance on Points(Instance)
Distribute.Rotation -> Instance on Points(Rotation)
Instance on Points -> Realize Instances -> Group Output
```

On a 2 m x 2 m plane: 80 points. Instanced: 80 instances, 0 vertices. Realized: 960 vertices, 1600 faces (80 x 12 / 20). Count before you realize; the vertex cost is points x instance size.

- Output `Rotation` of Distribute Points on Faces turns the instance Z axis to the surface normal; leave it unplugged for upright instances.
- `distribute_method` enum: `RANDOM` (inputs Density, Seed) or `POISSON` (Distance Min, Density Max, Density Factor, Seed). Set the method first, then read the inputs: hidden sockets cannot be addressed by name.
- Other distributors: `GeometryNodeDistributePointsInVolume`, `GeometryNodeDistributePointsInGrid`; points from vertices: `GeometryNodeMeshToPoints`; from curves: `GeometryNodeCurveToPoints`.

## Random size and turn

```
Random Value(FLOAT, Min 0.8, Max 1.3, ID = Index) -> Combine XYZ(X, Y, Z all same) -> Instance on Points(Scale)
Random Value(FLOAT, Min 0, Max 6.283, Seed 5) -> Combine XYZ(Z) -> Euler to Rotation -> Rotate Rotation (Rotation = Distribute.Rotation, Rotate By = this) -> Instance on Points(Rotation)
```

Same Seed gives the same layout; expose Seed as a group input. (Node names and sockets verified; this exact chain not evaluated.)

## Masks (all verified on an Ico Sphere, subdivisions 4)

- **Slope**: `Normal -> Vector Math(DOT_PRODUCT with (0,0,1)) -> Map Range(From Min 0.6, From Max 0.8, To Max 300) -> Distribute(Density)` on RANDOM gave 559 points, lowest z 0.61 (no points on the steep part). On POISSON feed the Map Range result (To Max 1) into `Density Factor`: 57 points.
- **Painted mask**: Named Attribute (a vertex group or colour attribute name, FLOAT) into `Density` (Random) or `Density Factor` (Poisson). Paint it in Weight Paint, mask 0 = none.
- **Height**: `Position -> Separate XYZ(Z) -> Map Range` into the same input.
- **Near something**: `Geometry Proximity(Target = other geometry)` gives `Distance`; Compare (LESS_THAN) into Distribute `Selection`. `target_element` enum `POINTS, EDGES, FACES`.
- **Selection socket** hides points entirely; **Density** fields give a gradient. Use Selection for hard borders.

## Spacing and overlap

- Poisson `Distance Min 0.15` gave a measured minimum pair distance of 0.151. Set it to about twice the largest instance radius to avoid overlaps; Blender does not test instance collisions.
- Poisson needs Density Max high enough to reach the spacing; a low Density Max leaves holes.

## Drop onto another surface

```
Object Info(Object = terrain, As Instance off) -> Raycast(Target Geometry)
Position -> Raycast(Source Position); Ray Direction (0,0,-1), Ray Length 100
Raycast.Hit Position -> Switch(VECTOR, Switch = Raycast.Is Hit, True = Hit Position, False = Position) -> Set Position(Position)
```

12 scattered points all landed at z = -1.0 on a plane at z = -1. Misses keep their old position through the Switch; Delete Geometry with `Is Hit` negated removes them instead. `Object Info` has `transform_space` (default RELATIVE).

## Several variants (Pick Instance)

```
Collection Info(Collection, Separate Children on, Reset Children on) -> Instance on Points(Instance, Pick Instance on)
Random Value(INT, Min 0, Max 2) -> Instance on Points(Instance Index)
```

Three children, indices 0 to 2: 40 points gave 21 / 12 / 7 per variant. Use Index or a stored ID instead of Random Value for ordered patterns.

## Scatter on Surface (Essentials asset, 5.3)

Node group `Scatter on Surface` in `datafiles/assets/nodes/geometry_nodes_essentials.blend`. Main inputs (names verified): Mesh, Selection, Density Method (Density or Amount), Distribution Method (Random or Poisson), Amount (default 1000), Density (1.0), Distribution Mask, Minimum Distance, Keep Surface, Seed, Instance Type (Object or Collection), Object, Collection, Instance, Viewport Visibility (1.0), Realize Instances (off), Pick Instance, Reset Transform, Surface Offset, Align Rotation (on), Alignment Axis, Scale, Randomize (Offset, Rotation, Scale, Flipping, Seed), Masking with Image Mask and UV Map.

GUI: select the ground, Add Modifier, search Scatter on Surface (menu path not re-checked in 5.3), pick the Object, set Density, tick Randomize. `Viewport Visibility` thins the viewport only. Sibling asset `Instance on Elements` puts instances on points, edges, faces or corners (input `Instance On`).

In headless Blender, `bpy.ops.object.modifier_add_node_group(asset_library_type='ESSENTIALS', ...)` returned CANCELLED with "Asset loading is unfinished". Append the group from the file instead (`bpy.data.libraries.load(path)`), then assign it to a modifier; see `node-assets.md`.

## Budget and traps

- A million realized vertices makes the viewport crawl. Keep scatter as instances, thin it in the viewport, realize at export. Instances export to glTF only if realized (see `bake-and-export.md`).
- Density is per m2 of surface (80 points on 4 m2 at density 20), independent of mesh resolution. Subdivide the ground only when a painted mask needs the detail.
- Grass cards and blades: `blender-vegetation/references/grass-groundcover.md`.
