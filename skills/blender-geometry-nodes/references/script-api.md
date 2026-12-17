# Building and checking geometry-nodes trees from Python (Blender 5.3)

Every call here ran in `blender.exe -b --factory-startup --python script.py` on 5.3.1. General bpy rules (data API first, headless runs, quoting): `blender-scripting`.

## Helper set

```python
import bpy, bmesh

def new_tree(name):
    t = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    t.interface.new_socket('Geometry', in_out='INPUT',  socket_type='NodeSocketGeometry')   # identifier Socket_0
    t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')   # identifier Socket_1
    return t, t.nodes.new('NodeGroupInput'), t.nodes.new('NodeGroupOutput')

def N(t, idname, **settings):                 # settings = node properties (domain, data_type, mode, operation ...)
    n = t.nodes.new(idname)
    for k, v in settings.items(): setattr(n, k, v)
    return n

def link(t, a, b): t.links.new(a, b)          # output socket -> input socket

def add_modifier(ob, tree):
    m = ob.modifiers.new('GN', 'NODES'); m.node_group = tree; return m
```

Empty scene first: `bpy.ops.wm.read_factory_settings(use_empty=True)`. Make a mesh object without operators: `bmesh.new()`, `bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)` (a 2 x 2 m plane), `bm.to_mesh(me)`, `bpy.data.objects.new(...)`, `scene.collection.objects.link(ob)`.

## Sockets

- Find nodes by **idname** (`GeometryNodeSetPosition`), never by the displayed name or the node's `name` (localised, renamed on copy).
- Index vs name: `node.outputs['Mesh']` works by name; duplicates need an index (For Each Element has two outputs called Geometry; Menu Switch, Repeat items add more). Disabled sockets cannot be found by name: set the mode first (Distribute Points on Faces `distribute_method`, Resample `Mode`), then read `[s.name for s in node.inputs if s.enabled]`.
- Menu sockets take their option as a string: `node.inputs['Mode'].default_value = 'Length'`.
- Enum-like node properties: read them before setting, e.g. `[e.identifier for e in node.bl_rna.properties['data_type'].enum_items]`.
- Output names are labels; an identifier can differ (Noise Texture shows `Factor`, identifier `Fac`; `outputs['Fac']` and `outputs['Factor']` both resolved in 5.3).
- 5.2 changed socket identifiers on the Compare and Random Value nodes; address them by name or position.

## Interface (the modifier panel)

```python
s = t.interface.new_socket('Density', in_out='INPUT', socket_type='NodeSocketFloat')
s.default_value, s.min_value, s.max_value = 20.0, 0.0, 1000.0
t.interface.new_socket('Seed', in_out='INPUT', socket_type='NodeSocketInt')
t.interface.new_panel('Look')
ids = {i.name: i.identifier for i in t.interface.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT'}
```

Identifiers count up in creation order across inputs and outputs (`Socket_0` geometry in, `Socket_1` geometry out, `Socket_2` Density). Other socket types seen: `NodeSocketObject`, `NodeSocketVector`, `NodeSocketGeometry`; menu inputs exist in asset groups. Interface socket flags: `structure_type`, `default_input`, `hide_in_modifier` (`fundamentals.md`).

## Modifier inputs (changed in 5.2)

```python
m = add_modifier(ob, t)
m.properties.inputs.Socket_2.value = 55.0            # Density
m.properties.inputs.Socket_3.value = other_object    # an object input
m.properties.inputs.Socket_2.type = 'ATTRIBUTE'      # 'VALUE' or 'ATTRIBUTE'
m.properties.inputs.Socket_2.attribute_name = 'mask'
m.properties.outputs.Socket_4.attribute_name = 'out' # output attribute name
```

`m["Socket_2"]` raises `TypeError: this type doesn't support IDProperties`. Keys are identifiers; look them up from the interface list. Attribute objects hold `name`, `type`, `value`, `attribute_name`.

## Evaluate and count

```python
def evaluated(ob):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return ob.evaluated_get(dg), dg

def counts(ob):
    eo, dg = evaluated(ob)
    me = eo.to_mesh(); r = (len(me.vertices), len(me.polygons)); eo.to_mesh_clear()
    n_inst = sum(1 for i in dg.object_instances if i.is_instance and i.parent and i.parent.original == ob)
    return r, n_inst            # ((verts, faces), instance count)
```

Use it after every build: realized scatter 960 verts / 1600 faces and 0 instances; the same tree unrealized 0 verts / 80 instances. Bounding box: `min`/`max` over `me.vertices[i].co` after `to_mesh()`. Evaluated meshes carry the stored attributes: `me.uv_layers`, `me.color_attributes`, `me.attributes`.

## Zones, frames, bake

Pairing and item APIs are in `zones-and-sim.md`. For simulation zones call `scene.frame_set(f)` for each frame in order before reading results.

## Run

```powershell
& $B -b --factory-startup --python-exit-code 1 --python build.py -- <args>
```

`$B` is the Blender executable (`BLENDER_EXE`, `blender` on PATH, or the OS default: `blender-scripting/references/headless.md`).

Scripts live outside the repo; print compact lines (counts, bounding box) and grep them. Never load the user's file for a throwaway test. The Blender MCP works for the same API but keep builds in files so they replay.

## Traps

- Operators like `bpy.ops.object.modifier_apply` need the object active (`view_layer.objects.active = ob`); `modifier_add_node_group` for assets returned CANCELLED headless.
- `tree.nodes.new` of a removed idname raises; check the 5.x list in `changes-5x.md`.
- Node positions are cosmetic: set `node.location = (x, y)` in columns of 200 so a person can read the tree later.
