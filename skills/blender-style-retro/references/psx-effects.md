# PS1 vertex snapping and affine warp (Geometry Nodes)

PS1 only. Snapping rounds every vertex to the render's pixel grid in screen space; the affine part makes a texture
interpolate linearly across the screen instead of perspective-correctly. Both run on a mesh through one Geometry Nodes
group. No add-on needed (PSX Retro Tools by Fawkek does this too and works up to 5.2; 5.3 not confirmed).

## How it works

1. Object space -> camera space with `inverse(camera) @ object` (Multiply Matrices), so any object transform works.
2. In camera space: `slope = x / w`, `w = -z` (depth). `pixels = slope / Cell`; round; multiply back by `Cell` and `w`.
   `Cell` = slope per output pixel = `sensor_width / (lens * res_x)` (Auto sensor fit, landscape frame). **Recompute
   it when the lens, sensor or width changes.**
3. Back to object space (inverse matrix), Set Position.
4. Affine: store `psx_uv = UV * w` and `psx_w = w` on face corners. The renderer interpolates them
   perspective-correctly, and `psx_uv / psx_w` equals the **screen-linear** UV (the 1/w factors cancel).

## Script

```python
import bpy

def build_vertex_snap_group(res=(320, 240), lens_mm=50.0, sensor_mm=36.0, affine=True):
    ng = bpy.data.node_groups.new("PSX Vertex Snap", 'GeometryNodeTree')
    S = ng.interface.new_socket
    S("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    S("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    S("Camera", in_out='INPUT', socket_type='NodeSocketObject')
    S("Cell", in_out='INPUT', socket_type='NodeSocketFloat').default_value = sensor_mm / (lens_mm * res[0])
    N, L = ng.nodes, ng.links
    def node(kind, **kw):
        n = N.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n
    def op(name, a, b=None):                      # Math node; numbers or sockets as inputs
        n = node('ShaderNodeMath', operation=name)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            elif v is not None:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    gi, go = node('NodeGroupInput'), node('NodeGroupOutput')
    cam = node('GeometryNodeObjectInfo', transform_space='ORIGINAL')
    me = node('GeometryNodeObjectInfo', transform_space='ORIGINAL')
    L.new(gi.outputs['Camera'], cam.inputs['Object'])
    L.new(node('GeometryNodeSelfObject').outputs[0], me.inputs['Object'])
    inv_cam = node('FunctionNodeInvertMatrix')
    L.new(cam.outputs['Transform'], inv_cam.inputs[0])
    to_cam = node('FunctionNodeMatrixMultiply')   # object space -> camera space
    L.new(inv_cam.outputs[0], to_cam.inputs[0])
    L.new(me.outputs['Transform'], to_cam.inputs[1])
    from_cam = node('FunctionNodeInvertMatrix')
    L.new(to_cam.outputs[0], from_cam.inputs[0])
    p = node('FunctionNodeTransformPoint')
    L.new(node('GeometryNodeInputPosition').outputs[0], p.inputs['Vector'])
    L.new(to_cam.outputs[0], p.inputs['Transform'])
    sep = node('ShaderNodeSeparateXYZ')
    L.new(p.outputs[0], sep.inputs[0])
    w = op('MAXIMUM', op('MULTIPLY', sep.outputs['Z'], -1.0), 1e-4)   # depth in front of the camera
    comb = node('ShaderNodeCombineXYZ')
    cell = gi.outputs['Cell']
    for ax in 'XY':                               # slope -> pixels -> round -> slope -> back
        pixels = op('DIVIDE', op('DIVIDE', sep.outputs[ax], w), cell)
        L.new(op('MULTIPLY', op('MULTIPLY', op('ROUND', pixels), cell), w), comb.inputs[ax])
    L.new(sep.outputs['Z'], comb.inputs['Z'])
    back = node('FunctionNodeTransformPoint')
    L.new(comb.outputs[0], back.inputs['Vector'])
    L.new(from_cam.outputs[0], back.inputs['Transform'])
    setp = node('GeometryNodeSetPosition')
    L.new(gi.outputs['Geometry'], setp.inputs['Geometry'])
    L.new(back.outputs[0], setp.inputs['Position'])
    last = setp.outputs[0]
    if affine:
        uv = node('GeometryNodeInputNamedAttribute', data_type='FLOAT_VECTOR')
        uv.inputs['Name'].default_value = "UVMap"
        uvw = node('ShaderNodeVectorMath', operation='SCALE')
        L.new(uv.outputs['Attribute'], uvw.inputs[0])
        L.new(w, uvw.inputs['Scale'])
        for name, kind, val in (("psx_uv", 'FLOAT_VECTOR', uvw.outputs[0]), ("psx_w", 'FLOAT', w)):
            st = node('GeometryNodeStoreNamedAttribute', data_type=kind, domain='CORNER')
            st.inputs['Name'].default_value = name
            L.new(last, st.inputs['Geometry'])
            L.new(val, st.inputs['Value'])
            last = st.outputs[0]
    L.new(last, go.inputs['Geometry'])
    return ng

def add_snap_modifier(obj, camera, ng):
    m = obj.modifiers.new("PSX Snap", 'NODES')
    m.node_group = ng
    ident = next(i.identifier for i in ng.interface.items_tree if i.name == "Camera")
    getattr(m.properties.inputs, ident).value = camera   # 5.3: m[ident] no longer works
    m.use_pin_to_last = True                             # run after every other modifier
    return m

def affine_uv_nodes(mat, tex=None):
    """Node whose 'Vector' output is the affine UV; wired into tex.inputs['Vector'] if tex is given."""
    nt = mat.node_tree
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_type, a.attribute_name = 'GEOMETRY', "psx_uv"
    b = nt.nodes.new('ShaderNodeAttribute'); b.attribute_type, b.attribute_name = 'GEOMETRY', "psx_w"
    d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'SCALE'
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'POWER'; inv.inputs[1].default_value = -1.0
    nt.links.new(b.outputs['Fac'], inv.inputs[0])
    nt.links.new(a.outputs['Vector'], d.inputs[0])
    nt.links.new(inv.outputs['Value'], d.inputs['Scale'])
    if tex is not None:
        nt.links.new(d.outputs['Vector'], tex.inputs['Vector'])
    return d
```

Use: `ng = build_vertex_snap_group((320, 240), cam.data.lens, cam.data.sensor_width)`,
`add_snap_modifier(obj, cam, ng)` per object, and in the material `affine_uv_nodes(mat, tex_node)` (the mesh needs a UV
map named `UVMap`). The same group serves every object; the camera must be perspective.

## What was measured (Blender 5.3.1)

- Cube and a rotated, offset triangle at 320x240: vertex screen positions lie on whole pixels to within 0.0001 px
  (unsnapped: up to 0.35 px off).
- Affine UV in a rendered triangle matches the screen-space barycentric prediction to 0.0005 (the ordinary
  perspective-correct UV is off by up to 0.26 in the same test).

## Notes and traps

- **5.3 API:** a Nodes modifier no longer takes `m["Socket_2"] = value`; use `m.properties.inputs.Socket_N.value`.
  Other modifier fields are unchanged.
- Snapping is a render effect: the viewport shows it only with the camera view and the same resolution.
- Apply order: rigging and Subdivision first, snap last (`use_pin_to_last`).
- Quads: the renderer triangulates them, so the affine result depends on the diagonal. Triangulate the mesh first for
  predictable warp.
- Large warped faces on faces and signs look broken: subdivide those, or switch affine off (`affine=False`).
- Exports: this is a Blender-only look (the effect lives in a modifier and a material). In a game engine use that
  engine's own PS1 shader (not researched here).
- Jitter is only visible in animation; stills show only the snapped silhouette.
