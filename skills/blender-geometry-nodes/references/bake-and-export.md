# Making geometry-nodes output export-ready

Checked in Blender 5.3.1 headless with the glTF 2.0 exporter bundled in 5.3. Settings per engine: `blender-export`.

## What happens to instances (verified)

Test: a plane with 20 instanced ico spheres, tree = Distribute Points on Faces -> Instance on Points -> Join with the ground.

| Step | Result |
|---|---|
| Evaluated object, instances not realized | 4 vertices (the ground only) + 20 instances in the depsgraph |
| `bpy.ops.object.modifier_apply(modifier='GN')` on an instances-only result | Error: "Evaluated geometry from modifier does not contain a mesh" |
| `bpy.ops.object.convert(target='MESH')` on an instances-only result | FINISHED, 0 vertices (silent empty mesh) |
| glTF export, `export_apply=True`, instances left in | 1 mesh, 4 positions: the instances are dropped, no error |
| Same tree with Realize Instances last, `export_apply=True` | 1 mesh, 1,204 position entries in the file (244 vertices in Blender; glTF splits at hard edges) |
| Same, `export_apply=False` | The base mesh only; the modifier is ignored |

Rule: Realize Instances as the last geometry node, or apply a realized copy. Set `export_apply=True` (glTF "Apply Modifiers") or apply the modifier first.

## Freeze the result safely

```python
bpy.context.view_layer.objects.active = ob            # modifier_apply works on the active object
bpy.ops.object.modifier_apply(modifier='GN')          # params: modifier, report, merge_customdata, single_user, all_keyframes, use_selected_objects
```

- Apply on a **duplicate**; keep the original with its modifier as the source of truth (rebuild by re-running the build script).
- A mesh shared by several objects needs `single_user=True` (parameter exists; sharing case not tested).
- `modifier_apply` removes the modifier (`len(ob.modifiers) == 0` after) and keeps the attributes below.

## Attributes become UVs and colours (verified)

| Store Named Attribute | After Apply | In glTF |
|---|---|---|
| `UVMap`, FLOAT2, CORNER (Value from a Combine XYZ of two coordinates) | `mesh.uv_layers['UVMap']` | `TEXCOORD_0` |
| `Col`, FLOAT_COLOR, POINT | `mesh.color_attributes['Col']` | `COLOR_0` with `export_vertex_color='ACTIVE'` |
| same, `export_vertex_color='NONE'` | unchanged | no `COLOR_0` |

`export_vertex_color` values (5.3): `MATERIAL, ACTIVE, NAME, NONE`; companions `export_vertex_color_name`, `export_all_vertex_colors`, `export_active_vertex_color_when_no_material`. Generic custom attributes: `export_attributes` (not tested).

UV recipes inside the tree: planar box UVs from Position (Store FLOAT2 with `(Position.x, Position.y)` on CORNER), the `UV Unwrap` node (inputs Selection, Seam, Margin, Fill Holes, Method incl. minimum stretch since 5.1, No Flip) followed by `Pack UV Islands`, or the cube primitive's own `UV Map` output (Cube, Grid, Cylinder, Ico Sphere all have one). Curve to Mesh outputs no UV map (checked).

## Materials, normals, scale

- Set Material (or Set Material Index plus slots on the object) in the tree; instances keep their source materials through Realize Instances (standard behaviour, not re-tested).
- Flat shading: Set Shade Smooth off; smooth with an angle limit: the `Smooth by Angle` Essentials asset after Realize. Auto Smooth no longer exists (4.1 and later).
- Apply scale in the tree (Transform Geometry) so the exported object has scale 1 (clean engine import; `blender-export` has the per-engine scale rules).
- Check the final triangle count with `len(mesh.loop_triangles)` after `mesh.calc_loop_triangles()`; compare with the style's usual range.

## When the engine should do the scattering

Millions of grass blades or trees are better as engine-side instancing (Godot MultiMesh, Unity GPU instancing) than as one realized mesh. Export the one blade or tree mesh, plus the transforms:

```python
dg = bpy.context.evaluated_depsgraph_get()
for inst in dg.object_instances:
    if inst.is_instance and inst.parent and inst.parent.original == ob:
        m = inst.matrix_world          # location, rotation, scale per instance
```

Verified on the 20-instance test: `matrix_world` gives each location, rotation and scale. The instance-to-variant mapping is not reliable from `inst.object` (it named the parent); store a `variant` attribute on the points (Store Named Attribute, INT, POINT) and export the points as a vertex mesh through Points to Vertices instead. glTF also has a GPU-instancing extension: exporter parameter `export_gpu_instances` exists (unverified in use).

## Bake for scrubbing and for heavy trees

- A **Bake node** or modifier bake stores the result so it does not recompute; export still needs real geometry, so the export copy goes through Realize and Apply as above.
- Simulation results: bake first (`zones-and-sim.md`), then apply at the frame you want with the frame set.

## Checks after export

1. Re-import the file in a clean scene (`bpy.ops.import_scene.gltf`) or parse the JSON: mesh count, triangle count, attribute names.
2. Compare against the numbers printed after the build; flag a drop (instances lost) or a rise (double realize).
3. Look at a render of the re-imported file, not only the original scene.
