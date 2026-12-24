# Game-ready props: bake, trims, origin, sockets, collision

UV layout, texel density and Cycles bake basics are in `blender-uv-texturing`; this file is what a prop needs on top. Export settings and engine suffixes are in `blender-export`.

## High to low bake (verified, Cycles, 5.3.1)

1. Low mesh: clean, UV unwrapped with no overlaps, a material with an Image Texture node holding the target image, that node set as active (`nt.nodes.active = node`). Target image Non-Color for normals.
2. High mesh: the modifier stack, a sculpt or a multires. Floaters (extra details) live only here.
3. Render engine Cycles. Select the high object(s), then the low object last (active).
4. Run:

```python
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16      # default 4096
sc.render.bake.normal_space = 'TANGENT'
bpy.ops.object.bake(type='NORMAL', use_selected_to_active=True,
                    cage_extrusion=0.02, max_ray_distance=0.0,
                    margin=16, margin_type='EXTEND', use_clear=True)
```

A test bake of a 64-by-64 displaced grid onto a plane returned FINISHED and a normal map spanning R 0.235 to 0.804. Bake types available: `COMBINED, AO, SHADOW, POSITION, NORMAL, UV, ROUGHNESS, EMIT, ENVIRONMENT, DIFFUSE, GLOSSY, TRANSMISSION`. Targets: image textures or vertex colours (`sc.render.bake.target`). Margin types: `ADJACENT_FACES`, `EXTEND`.

5. Cage: if the high mesh pokes outside the low mesh the ray misses; raise `cage_extrusion` (metres) or build a cage object (`use_cage`, `cage_object`). `max_ray_distance` 0 means unlimited.
6. Save the image (`img.save_render` or Image > Save As); a baked image lives only in memory until saved or packed.
7. Triangulate the low mesh the same way before baking and exporting, or the normal map shades differently from the mesh: use a Triangulate modifier (`quad_method='BEAUTY'`, `keep_custom_normals=True`) on both.

Mid-poly props need no bake: tiling materials, a trim sheet, or vertex colours.

## Trim sheets for props

A trim sheet is one texture holding strips (bevel, panel recess, rim) that many meshes sample by UV position. For props: place islands so each face samples exactly one strip; islands slide horizontally along a strip, vertical position picks the surface type; scale along U beyond 0..1 to repeat. Building one: `blender-architecture/references/materials-trims.md`. Strip UV remap through bmesh (verified):

```python
bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
for l in bm.faces[0].loops:
    l[uv].uv = (0.0 if l.vert.co.x < 0 else 1.0, 0.25 if l.vert.co.z < 0 else 0.375)  # strip v 0.25..0.375
bm.to_mesh(o.data); bm.free()
```

## Origin, pivots and sockets

- Stand-up props: origin at the base centre. Hanging props: origin at the top or hinge. Doors: hinge edge. Held items: the grip (hand socket), local axes agreed with the character (`blender-character-pipeline/references/props-keys-checks.md`).
- Origin to base, scripted (scale applied, unparented):

```python
from mathutils import Vector, Matrix
def origin_to_base(o):
    zmin = min(v.co.z for v in o.data.vertices)
    o.data.transform(Matrix.Translation((0, 0, -zmin)))
    o.location += o.matrix_world.to_3x3() @ Vector((0, 0, zmin))
```

- Sockets: empties parented to the prop, named `Socket_<what>` (muzzle, grip, mount), placed where an attachment should snap. Engines read them as child nodes (check `blender-export`).
- Export with location 0,0,0 when the engine places it (VLGE guide); set Z-up, metres.

## Collision

- Simple props: a convex hull of the mesh, kept as `<name>_col` (verified: a 412-tri prop gave an 18-face hull):

```python
def collision_hull(o, name):
    bm = bmesh.new(); bm.from_mesh(o.data)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=list(set(r["geom_unused"] + r["geom_interior"])), context='VERTS')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    h = bpy.data.objects.new(name, me); h.matrix_world = o.matrix_world
    o.users_collection[0].objects.link(h); return h
```

- Concave props (a chair, a table): several convex hulls or boxes; keep them under about 8 pieces.
- Collision meshes: no UVs or materials needed, display as Wire, naming per engine in `blender-export`.

## Final checks

`prop_report` (scale 1, open edges 0, spread near 0), origin check, a render of each LOD, a fresh import test in the engine through `blender-export`'s verify step.
