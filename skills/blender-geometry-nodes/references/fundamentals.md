# Fundamentals: geometry, domains, fields, attributes

Checked in Blender 5.3.1 headless unless marked (unverified).

## Components and domains

A Geometry socket carries up to six components: mesh, curves, point cloud, volume, instances, grease pencil. A node acts on the component it understands and passes the rest through (Join Geometry keeps all of them).

Domain enum values, verified on Store Named Attribute, Capture Attribute and Viewer: `POINT, EDGE, FACE, CORNER, CURVE, INSTANCE, LAYER` (Viewer adds `AUTO`).

| Component | Domains in use |
|---|---|
| Mesh | POINT (vertex), EDGE, FACE, CORNER (face corner) |
| Curves | POINT (control point), CURVE (one spline) |
| Point cloud | POINT |
| Instances | INSTANCE |
| Grease pencil | LAYER and the stroke domains |

## Attributes

- **Built-in**: `position`, `radius`, `id`, `material_index`, `sharp_face`, `resolution`, `cyclic`.
- **Named**: made by Store Named Attribute, read by Named Attribute. Vertex groups are float POINT attributes; a UV map is FLOAT2 on CORNER; a colour is FLOAT_COLOR or BYTE_COLOR on POINT or CORNER.
- **Anonymous**: made by Capture Attribute, live only inside the tree.
- Store Named Attribute `data_type` enum (5.3): `FLOAT, INT, BOOLEAN, FLOAT_VECTOR, FLOAT_COLOR, QUATERNION, FLOAT4X4, STRING, INT8, INT16_2D, INT32_2D, FLOAT2, FLOAT4, BYTE_COLOR`. Its Value socket shows as Vector for FLOAT2.
- Verified: Store Named Attribute `UVMap`, FLOAT2, CORNER becomes `mesh.uv_layers['UVMap']`; `Col`, FLOAT_COLOR, POINT becomes `mesh.color_attributes['Col']`. Both survive Apply.
- String attributes are not supported yet (5.2 notes); string fields are.

## Fields

- A field is a small program evaluated once per element of the domain that consumes it. Socket shapes: circle = single value, diamond = field, dotted diamond = either.
- Field inputs: Position, Normal, Index, ID, Named Attribute, Random Value, Edge Angle, Face Area, Mesh Island, Curve Tangent, Spline Parameter, Is Face Smooth, Scene Time, textures fed by Position.
- Field consumers: Set Position (Selection, Position, Offset), Store Named Attribute, every `Selection` input, Instance on Points (Rotation, Scale, Pick Instance, Instance Index), Delete Geometry, Extrude Mesh.
- Noise Texture 3D outputs `Factor` (identifier `Fac`) centred near 0.5 (z range 0.32 to 0.72 on a 2 m grid at Scale 2). Subtract 0.5 for a centred displacement.
- Bridges between domains: Evaluate on Domain (interpolate), Evaluate at Index (read another element), Accumulate Field (running sum), Sample Index and Sample Nearest (read another geometry), Attribute Statistic (mean, min, max over a geometry), Blur Attribute, Transfer Attributes (5.2, many attributes at once).

## Capture Attribute

Use it when a field must keep its value after the geometry changes (original Index or Position after an extrude, a mask before a delete).

```
Group Input(Geometry) -> Capture Attribute(domain POINT; item "Idx" <- Index) -> ... later: use output "Idx"
```

Script: `cap.capture_items.new('FLOAT', 'Idx')` adds an item. Since 5.2 the node also has a Selection input to capture on a subset only; others get 0.

## Group inputs as fields

Interface socket properties (5.3): `structure_type` in `AUTO, DYNAMIC, FIELD, GRID, LIST, SINGLE`; `default_input` in `VALUE, INDEX, ID_OR_INDEX, NORMAL, POSITION, INSTANCE_TRANSFORM, HANDLE_LEFT, HANDLE_RIGHT, SCENE_FRAME, UNIFORM_IMAGE_COORDINATES, SELF_OBJECT`; `attribute_domain`, `hide_in_modifier`, `hide_value`, `subtype`. A modifier input can switch to an attribute: `mod.properties.inputs.Socket_2.type = 'ATTRIBUTE'` plus `.attribute_name`.

## Looking inside

- **Spreadsheet** editor: pick the object, the evaluated state and the domain tab; instances and bundles show too.
- **Viewer node**: Ctrl+Shift+LMB on a node links it to the Viewer; the viewport shows the field as colour on the chosen domain. Not allowed in tool trees. Since 5.0 the shortcut toggles, and unlinking removes the socket.
- **Warnings** appear on the node and in the modifier panel; a red link means a field is plugged into a single-value input.
- Headless: evaluate the object and read `len(mesh.vertices)`, instance count and the bounding box (see `script-api.md`).

## Node ids used most (verified in 5.3)

| Label | idname | Notes |
|---|---|---|
| Position / Normal / Index / ID | `GeometryNodeInputPosition` / `InputNormal` (out Normal, True Normal) / `InputIndex` / `InputID` | |
| Named Attribute | `GeometryNodeInputNamedAttribute` | outs Attribute, Exists; `data_type` |
| Set Position | `GeometryNodeSetPosition` | Geometry, Selection, Position, Offset |
| Transform Geometry | `GeometryNodeTransform` | Mode menu, Translation, Rotation, Scale, Transform |
| Join / Delete / Separate | `GeometryNodeJoinGeometry` / `DeleteGeometry` / `SeparateGeometry` | Delete takes Selection |
| Math / Vector Math / Map Range | `ShaderNodeMath` / `ShaderNodeVectorMath` / `ShaderNodeMapRange` | Map Range ins Value, From Min, From Max, To Min, To Max |
| Compare / Switch | `FunctionNodeCompare` (A, B) / `GeometryNodeSwitch` (`input_type`) | 5.2 changed the Compare and Random Value socket identifiers: address sockets by name or index, not `Socket_n` |
| Random Value | `FunctionNodeRandomValue` (`data_type`) | ins Min, Max, ID, Seed |
| Noise / Voronoi | `ShaderNodeTexNoise` / `ShaderNodeTexVoronoi` | Noise ins Vector, Scale, Detail, Roughness, Lacunarity, Distortion |
| Combine / Separate XYZ | `ShaderNodeCombineXYZ` / `ShaderNodeSeparateXYZ` | |
| Set Shade Smooth | `GeometryNodeSetShadeSmooth` | ins Mesh, Selection, Shade Smooth |
| Set Material / Material Index | `GeometryNodeSetMaterial` / `SetMaterialIndex` | |

## Traps

- A field on the wrong domain gives plausible but wrong values (Index of points used on faces). Fix: Evaluate on Domain, or capture on the right domain.
- Random Value without an ID input changes when elements are deleted; feed `ID` or a stored attribute for stable looks.
- Instances have their own domain (INSTANCE): mesh attributes of the instanced geometry are not visible to fields until Realize Instances.
