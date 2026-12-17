# Node groups as assets, node tools, shared libraries

Checked in Blender 5.3.1 headless unless marked. Asset Browser and library setup: `blender-asset-libraries`.

## Essentials node groups (ship with Blender)

File `<Blender>/5.3/datafiles/assets/nodes/geometry_nodes_essentials.blend`, 28 groups (names as listed in the file):

- Scatter and arrays: `Scatter on Surface`, `Instance on Elements`, `Array`, `Randomize Transforms`, `Random Rotation`.
- Mesh and curve tools: `Curve to Tube`, `Displace Geometry`, `Smooth by Angle`, `Smooth Geometry`, `Capture Rest Geometry`, `Geometry Input`.
- Selection helpers: `Box Selection`, `Sphere Selection`, `Normal Selection`, `Is Edge Boundary`, `Is Edge Loose`, `Is Edge Manifold`, `Is UV Split`, `Edge Length`, `Face Corner Angle`, `Separate Spherical`, `Separate Cylindrical`, `Combine Spherical`, `Combine Cylindrical`.
- Camera and projection: `3D to Screen Space`, `Screen to 3D Space`, `Transform and Project`, `Project with Depth`.

Other bundled files: `procedural_hair_node_assets.blend` (26 hair groups: Generate Hair Curves, Clump, Curl, Braid, Frizz and more) and `geometry_nodes_dynamics_assets.blend` (Collider, Custom Force, Custom Effector, Set Effector, Hair Dynamics, Cloth Dynamics (Experimental)).

Use in the GUI: the Add Modifier menu (search by name) or the Asset Browser; for a tool group, the menu named by its catalog (menu paths not re-checked in 5.3). Use in a script (the operator `modifier_add_node_group(asset_library_type='ESSENTIALS', ...)` was CANCELLED headless with "Asset loading is unfinished"):

```python
import bpy, os
f = os.path.join(bpy.utils.system_resource('DATAFILES'), 'assets', 'nodes', 'geometry_nodes_essentials.blend')
with bpy.data.libraries.load(f, link=False) as (src, dst):
    dst.node_groups = ['Scatter on Surface']
mod = ob.modifiers.new('Scatter', 'NODES'); mod.node_group = bpy.data.node_groups['Scatter on Surface']
```

List inputs by name and identifier before setting values: `[(i.name, i.identifier) for i in g.interface.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT']`; then `mod.properties.inputs.<identifier>.value = ...`. Menu inputs (Density Method, Instance Type) take their option names as strings.

## Making your own group reusable

1. One recipe per group; name it for what it does (`Fence_Linear`, `Rock_Lowpoly`).
2. Interface: inputs with default, min, max, description (tooltip); group related inputs with panels (`tree.interface.new_panel('Look')`); keep Geometry first.
3. Mark as asset: `tree.asset_mark()`, then fill `tree.asset_data`: `description`, `author`, `license`, `copyright`, `tags.new('scatter')`; `catalog_id` needs an existing catalog (create it in the Asset Browser first). In the GUI: right-click the group name in the node editor header > Mark as Asset.
4. Keep it alive in the file with `tree.use_fake_user = True`.
5. Save into a library folder: `bpy.data.libraries.write(path, {tree}, fake_user=True)` wrote a blend whose `libraries.load(path, assets_only=True)` listed `['Scatter_Rocks']` (verified).
6. Add the folder as a library (`bpy.context.preferences.filepaths.asset_libraries.new(name='Mine', directory=...)`; props: `import_method` in `LINK, APPEND, APPEND_REUSE, PACK`, default `PACK`; `use_relative_path` default True).

Link keeps the group read-only and in sync with the library; Append copies it (use Append or Pack for a file that ships on its own). `bpy.ops.object.geometry_node_tree_copy_assign` makes a local editable copy for one modifier.

## Node tools (run from the 3D Viewport menus)

A tool is a node group with Tool usage, not a modifier. Properties verified on `GeometryNodeTree`: `is_tool`, `is_modifier`, `is_mode_object`, `is_mode_edit`, `is_mode_sculpt`, `is_mode_paint`, `is_type_mesh`, `is_type_curve`, `is_type_pointcloud`, `is_type_grease_pencil`, `node_tool_idname` (empty until the tool is registered).

- Create: Geometry Node Editor header, switch the sub-type to **Tool**; a new group made there has Tool usage on. To convert a modifier group, enable Tool Usage in the sidebar, set Supported Modes and Object Types, then switch the editor to Tool (5.3 manual).
- Tool-only nodes (verified idnames): `GeometryNodeTool3DCursor`, `GeometryNodeToolMousePosition`, `GeometryNodeViewportTransform`, `GeometryNodeToolActiveElement`, `GeometryNodeToolSelection`, `GeometryNodeToolSetSelection`, `GeometryNodeToolFaceSet`, `GeometryNodeToolSetFaceSet`. Not allowed in tools: Simulation zone and Viewer.
- Group inputs appear in the Adjust Last Operation panel. Mark as asset, put in a catalog named after a menu to land in that menu, save the blend into a library.
- 5.1: each tool registers its own operator, name editable under Options; **tools saved in older versions must be opened and saved once in 5.1 or later**. 5.2: inputs can be set from Python and are remembered between runs (the call signature was not checked). Running a tool on a mesh keeps shape keys since 5.0 (the 5.3 manual still says they are removed; trust the release notes, test on your file).
- Running a tool headless was not verified; use a modifier and Apply for scripted work.

## Shared node libraries on the Extensions platform (5.3)

The platform now hosts CC0 **asset library** extensions that are downloaded on demand. Ones with node groups: *Cartesian Caramel's Everyday Nodes* (`cartesian_caramel_everyday_nodes`), *Bradley Node Presets* (`bradley_nodes_presets`, motion graphics and VFX), *Charge Open Movie Library* (`charge`, Blender Studio; hard-surface objects, materials and geometry-nodes FX). Install and enable as in `blender-asset-libraries/references/asset-browser.md`.

## Traps

- Files link a group by name; version a changed interface as a new group (`Fence_Linear_v2`) instead of renaming (general behaviour).
- Interface sockets keep their `Socket_N` identifier; reorder them in the interface. Deleting and re-adding a socket creates a new identifier, so saved modifier values and scripts that use the old one stop matching.
