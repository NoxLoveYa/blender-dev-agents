# bpy patterns for 5.3

Every snippet ran in headless 5.3.1. Python 3.13.

## Data API first, operators last

| | Data API (`bpy.data`, properties, `bmesh`) | Operators (`bpy.ops`) |
|---|---|---|
| Context | none | selection, mode, area; `poll()` fails otherwise |
| Speed | fast | slow in loops |
| Returns | the object | `{'FINISHED'}` |
| Use for | creating and editing data | importers, exporters, render, a few modelling tools |

```python
import bpy, bmesh
s = bpy.context.scene
col = bpy.data.collections.new("GEN_crate"); s.collection.children.link(col)
me = bpy.data.meshes.new("crate")
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()   # always free
ob = bpy.data.objects.new("crate", me); col.objects.link(ob)
ob.location = (1, 2, 3)
bpy.context.view_layer.update()        # matrix_world and bounds are stale until this runs
```

- `me.from_pydata(verts, edges, faces)` then `me.update()` (and `me.validate()` returns True when it repaired something).
- `bpy.context` is read-only: `bpy.context.active_object = o` raises; use `bpy.context.view_layer.objects.active = o` and `o.select_set(True)`.
- `me.loop_triangles` is available without a call (12 for a cube): triangle count = `len(me.loop_triangles)`.
- Modifiers: `ob.modifiers.new("sub", "SUBSURF")`; read the result with `ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()` and call `to_mesh_clear()` on the evaluated object afterwards.
- Remove data: `bpy.data.objects.remove(ob)`, then `bpy.data.meshes.remove(me)` when `me.users == 0`; `bpy.data.batch_remove([...])` for many. `bpy.ops.outliner.orphans_purge` purges unused data.

## Context overrides (`temp_override`)

```python
import bpy
objs = [bpy.data.objects["a"], bpy.data.objects["b"]]
with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
    bpy.ops.object.join()                      # {'FINISHED'}: one object with the merged vertices
```

- The old `bpy.ops.X(override_dict, ...)` form (dict as first argument) was removed in 4.0 (single source: Zach Simms' scripting page): use `temp_override`.
- Headless there is a window object but no areas: `bpy.ops.view3d.view_selected()` raises "poll() Expected a view3d region". Use the data API, `camera_fit_coords`, or bmesh instead.
- A script the owner runs in their own Blender (Text Editor) can borrow a real area: `win = bpy.context.window_manager.windows[0]; area = next(a for a in win.screen.areas if a.type == "VIEW_3D")`, then `with bpy.context.temp_override(window=win, area=area, region=next(r for r in area.regions if r.type == "WINDOW")):` (unverified).
- Mode switches need an active object: `bpy.ops.object.mode_set(mode="EDIT")` then `"OBJECT"` worked headless. Prefer `bmesh.from_edit_mesh` only when the owner's selection matters.

## Nodes and materials

- New materials, worlds and lights already have a node tree: `mat.node_tree`. Drop `mat.use_nodes = True` (deprecated, see `api-changes.md`).
- Look nodes up **by type**, never by name (names are localised): `next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")`, `"OUTPUT_MATERIAL"`, `"BACKGROUND"`, `"OUTPUT_WORLD"`.
- Principled BSDF inputs in 5.3: `Base Color, Metallic, Roughness, IOR, Alpha, Thin Wall, Normal, Weight, Diffuse Roughness, Subsurface Weight/Radius/Scale/IOR/Anisotropy, Specular IOR Level, Specular Tint, Anisotropic, Anisotropic Rotation, Tangent, Transmission Weight, Transmission Dispersion Scale/Abbe Number, Coat Weight/Roughness/IOR/Tint/Normal, Sheen Weight/Roughness/Tint, Emission Color, Emission Strength, Thin Film Thickness, Thin Film IOR`. Properties: `distribution` (`GGX`, `MULTI_GGX`), `subsurface_method` (`BURLEY`, `RANDOM_WALK`, `RANDOM_WALK_SKIN`, `RANDOM_WALK_LEGACY`). Old names (`Specular`, `Emission`, `Subsurface`) are gone.
- Mix and math nodes are `ShaderNodeMix` (data_type FLOAT / VECTOR / RGBA), `ShaderNodeMath`, `ShaderNodeValToRGB`. `ShaderNodeMixRGB` still exists; `ShaderNodeSeparateRGB` is gone (use `ShaderNodeSeparateColor` / `CombineColor`; the Combine side was not tested).
- Image Texture node: `interpolation` `Linear Closest Cubic Smart`; `extension` `REPEAT EXTEND CLIP MIRROR`; `projection` `FLAT BOX SPHERE TUBE`. Colour space on the image: `img.colorspace_settings.name` (`'sRGB'`, `'Non-Color'`); 5.3 adds `interop_id`.
- Link by socket name: `nt.links.new(a.outputs["Color"], b.inputs["Base Color"])`. Duplicate socket names exist (some nodes have two `Gamma`): index when needed.

## Enums

- Static enums: `[i.identifier for i in bpy.types.Object.bl_rna.properties["type"].enum_items]`.
- **Dynamic enums** (view transforms, looks, display devices, render engines, Cycles device kinds) return an empty or short list from `bl_rna`. Assign a bad value and read the TypeError: `enum "__x__" not found in (...)` lists the real options for this build (engine list: `BLENDER_EEVEE`, `BLENDER_WORKBENCH`, `CYCLES`).
- Never hardcode an identifier from an old tutorial: `BLENDER_EEVEE_NEXT`, `NISHITA`, `Filmic` defaults are wrong in 5.3.

## Custom properties and add-on settings

- `scene["cycles"]` raises KeyError since 5.0: settings of registered `bpy.props` are not stored as IDProperties. Use `scene.cycles.samples`. Your own ID props (`ob["tag"] = "x"`) still work.
- Geometry Nodes modifier inputs (5.2+): `getattr(mod.properties.inputs, ident).value = 2.5` (also `.type`, `.attribute_name`); `mod["Socket_2"]` raises TypeError (`api-changes.md`). Identifiers come from `group.interface.items_tree[i].identifier` (e.g. `Socket_2`).

## Units and scale

`s.unit_settings.system = 'METRIC'`, `scale_length = 1.0` (1 BU = 1 m), `length_unit = 'METERS'`. Check them first in a supplied scene: scaled units change measured sizes.

## Libraries and files

- Append from another .blend: `with bpy.data.libraries.load(path, link=False, assets_only=False) as (src, dst): dst.materials = ["m"]`; names collide as `m.001`. Link (`link=True`) for read-only references.
- Save a copy without changing the open file's path: `bpy.ops.wm.save_as_mainfile(filepath=p, copy=True)`.
- `bpy.ops.wm.open_mainfile(filepath=p, load_ui=False)` replaces the whole session: headless only.
- Add-ons and extensions: `addon_utils.check("io_scene_gltf2")` returns `(enabled, loaded)`. Install and enable steps belong to `blender-addons`. 5.3 also ships asset libraries as extensions (`poly_haven`, `ambientCG`, `rileyb3d`): `blender-asset-libraries/references/libraries.md`.
