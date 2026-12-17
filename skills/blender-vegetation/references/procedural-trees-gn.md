# Procedural trees in geometry nodes

Built and evaluated in Blender 5.3.1 headless (node ids and socket names below were created by script). General geometry-nodes teaching is in `blender-geometry-nodes`.

## Script helpers (keep them small)

```python
ng = bpy.data.node_groups.new("LeafCardTree", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
s = ng.interface.new_socket("Height", in_out="INPUT", socket_type="NodeSocketFloat")
s.default_value, s.min_value, s.max_value = 3.0, 0.5, 30
n = ng.nodes.new("GeometryNodeCurvePrimitiveLine"); n.mode = "DIRECTION"
ng.links.new(a.outputs["Curve"], b.inputs["Curve"])      # look sockets up by name, only enabled ones
ob.modifiers.new("Tree", "NODES").node_group = ng
inp = md.properties.inputs                               # 5.3: struct, not md["Socket_1"]
ident = next(i.identifier for i in ng.interface.items_tree
             if i.item_type == "SOCKET" and i.in_out == "INPUT" and i.name == "Height")
getattr(inp, ident).value = 5.0                          # Socket_1, Socket_2 ... by interface order
```

Pitfalls: sockets with the same name exist for several data types (Random Value `Min`, `Max`, Math `Value`): link by index or pick the enabled one. Evaluate with `ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()`, then `to_mesh_clear()` on the evaluated object.

## The tree (leaf cards on a sphere)

Inputs: Height 3.0, Trunk Radius 0.15, Canopy Radius 1.4, Leaf Density 12 (cards per m2), Leaf Size 0.8, Seed.

Trunk:
`Curve Line(DIRECTION, Direction 0,0,1, Length = Height) -> Resample Curve(Count 6) -> Set Curve Radius(Radius = Map Range(Spline Parameter.Factor, to 1.0 .. 0.35) x Trunk Radius) -> Curve to Mesh(Profile Curve = Curve Circle(Resolution 6), Fill Caps on, Scale = Radius node)`

Canopy:
`Ico Sphere(Radius = Canopy Radius, Subdivisions 2) -> Transform Geometry(Translation 0,0,Height) -> Distribute Points on Faces(Random, Density, Seed) -> Instance on Points(Instance = Grid(Size = Leaf Size, Vertices 2 x 2), Rotation = Distribute.Rotation, Scale = Random Value(FLOAT 0.6 .. 1.2)) -> Realize Instances -> Set Mesh Normal(mode FREE, domain CORNER, Custom Normal = Normalize(Position - (0,0,Height))) -> Set Material(leaf)`

`Join Geometry` both (trunk gets its own `Set Material`). Result at the defaults: 1,136 verts, 307 polys, 618 tris, z 0 to 4.5 m, custom normals present; Height 5 gave z max 6.5. Card count is about `density x sphere area`: area 4 pi 1.4^2 = 24.6 m2, so 12 per m2 gives about 295 cards. Budget by density, not by guessing.

## Node ids used (all created without error)

`GeometryNodeCurvePrimitiveLine`, `GeometryNodeResampleCurve`, `GeometryNodeSetCurveRadius`, `GeometryNodeCurvePrimitiveCircle`, `GeometryNodeCurveToMesh`, `GeometryNodeInputRadius`, `GeometryNodeSplineParameter`, `GeometryNodeMeshIcoSphere`, `GeometryNodeTransform`, `GeometryNodeDistributePointsOnFaces` (`distribute_method` `RANDOM` | `POISSON`; outputs `Points`, `Normal`, `Rotation`), `GeometryNodeInstanceOnPoints`, `GeometryNodeMeshGrid`, `GeometryNodeRealizeInstances`, `GeometryNodeSetMeshNormal`, `GeometryNodeSetMaterial`, `GeometryNodeJoinGeometry`, `FunctionNodeRandomValue` (`data_type`), `ShaderNodeMapRange`, `ShaderNodeMath`, `ShaderNodeVectorMath`, `ShaderNodeCombineXYZ`, `ShaderNodeSeparateXYZ`, `GeometryNodeInputPosition`, `GeometryNodeInputSceneTime`, `ShaderNodeTexNoise`, `GeometryNodeSetPosition`, `NodeGroupInput`, `NodeGroupOutput`.

## Blender 5.3 traps found here

1. `Curve to Mesh` ignores the curve radius: with Set Curve Radius 0.2 the trunk stayed at radius 1.0 (profile radius) until `Radius` (`GeometryNodeInputRadius`) was linked to the `Scale` input; then it was 0.2. Older tutorials link nothing.
2. Geometry made in nodes carries no material: add `Set Material`. A material put on the object's slots did not show on a grid terrain (white render) until the node existed.
3. `Set Mesh Normal` has `mode` and `domain` properties; in `FREE` mode the sockets are `Mesh` and `Custom Normal`.
4. `Noise Texture` has `noise_type` `MULTIFRACTAL`, `RIDGED_MULTIFRACTAL`, `HYBRID_MULTIFRACTAL`, `FBM`, `HETERO_TERRAIN` and a `normalize` flag; `Offset` and `Gain` sockets appear for the ridged type.
5. `Realize Instances` has inputs `Realize All`, `Depth`, `Preserve Normals`: normals carried by instances stay only with `Preserve Normals` (not tested).

## Variations

- Low-poly: Instance = an icosphere (Subdivisions 1, 20 tris) through `Object Info` with `As Instance`; canopy radius 1.0; Density 0.6; remove the `Set Mesh Normal` and use flat shading.
- Toon: keep the normals node; cards 0.8 to 1.2 m; Density 6 to 10.
- Conifer: replace the Ico Sphere by a Cone mesh primitive and align Rotation to the surface; fewer, longer cards (not run).
- Many trees: scatter a collection of 3 to 5 variants (different Seed) with `Scatter on Surface` (`Instance Type = Collection`, Pick Instance) on terrain; see `grass-groundcover.md`.
- Add wind: `grass-groundcover.md` chain; for trees weight by `(z / Height)^2` so the trunk base stays still.

## Other sources

"Anime Stylized Trees" (3DArt, Emanuele Serra): cube base, `Rotate Instances` to the camera, normal-based colour ramp, wind from noise into `Set Position`; uses a free third-party Geo Trees package for trunk and branches (article, not run). "Geometry Nodes from Scratch" (Blender Studio) has a tree generator chapter built in 3.x (outline only).
