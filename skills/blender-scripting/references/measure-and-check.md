# Measure and check

A picture misses hidden faults. After every build step print numbers and compare them with the plan: triangles, size, bounds, non-manifold edges, crossings, texel density, hashes. All functions below ran in headless 5.3.1.

## The kit (put in `kit/measure.py`)

```python
import bpy, bmesh, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def tris(ob):                                  # triangles after triangulation, no modifiers
    return len(ob.data.loop_triangles)

def tris_evaluated(ob):                        # with modifiers applied
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
    n = len(me.loop_triangles); ev.to_mesh_clear(); return n

def bounds(ob):                                # world-space min and max (call view_layer.update() first)
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (Vector((min(p[i] for p in pts) for i in range(3))), Vector((max(p[i] for p in pts) for i in range(3))))

def non_manifold(ob):                          # (non-manifold edges, boundary edges, loose vertices)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    r = (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary),
         sum(1 for v in bm.verts if not v.link_edges))
    bm.free(); return r

def crossings(a, b):                           # overlapping triangle pairs between two objects
    def tree(ob):
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world)
        t = BVHTree.FromBMesh(bm); bm.free(); return t
    return len(tree(a).overlap(tree(b)))

def texel_density(ob, tex_px):                 # (min, mean, max) pixels per metre over faces
    me = ob.data; uv = me.uv_layers.active.data
    sx = sum(ob.matrix_world.to_scale()) / 3; out = []
    for p in me.polygons:
        pts = [uv[i].uv for i in p.loop_indices]
        ua = abs(sum(pts[i].x * pts[(i + 1) % len(pts)].y - pts[(i + 1) % len(pts)].x * pts[i].y
                     for i in range(len(pts)))) / 2
        wa = p.area * sx * sx
        out.append((ua ** 0.5 * tex_px) / (wa ** 0.5) if wa > 1e-12 else 0)
    return round(min(out), 2), round(sum(out) / len(out), 2), round(max(out), 2)

def mesh_hash(ob):                             # same geometry -> same 12 hex digits
    h = hashlib.sha1()
    for v in ob.data.vertices: h.update(("%.5f,%.5f,%.5f;" % tuple(v.co)).encode())
    for p in ob.data.polygons: h.update((",".join(map(str, p.vertices)) + ";").encode())
    return h.hexdigest()[:12]

def rig_check(mesh, arm):                      # weights that reach a deform bone; bones no vertex of this mesh uses
    deform = {b.name for b in arm.data.bones if b.use_deform}; names = {g.index: g.name for g in mesh.vertex_groups}
    infl = [[names[g.group] for g in v.groups if g.weight > 0 and names[g.group] in deform] for v in mesh.data.vertices]
    return {"bones": len(arm.data.bones), "unweighted": sum(not i for i in infl), "max_influences": max(map(len, infl), default=0),
            "unused_deform_bones": sorted(deform - {n for i in infl for n in i})}
```

Results seen: a 1 m cube: 12 tris, bounds (-0.5..0.5), non_manifold `(0, 0, 0)`; the same cube with one face deleted: `(4, 4, 0)`; two cubes 0.5 m apart on X: 5 overlapping triangle pairs, cubes 4 m apart: 0; `bm.calc_volume(signed=True)` of a unit cube 1.0 (negative = inverted normals).

## What to check, and the limits

| Check | Pass for a game asset | Notes |
|---|---|---|
| Triangles | at or under the plan, per object and per material slot | count per `material_index`: `sum(1 for p in me.polygons if p.material_index == i)` (that counts faces: multiply quads by 2 for tris) |
| Size | within 1 cm of the plan; units metric, scale 1 | `ob.dimensions` is local-scale; use `bounds()` for world size |
| Origin and pose | where the plan says (feet at Z = 0, facing -Y) | bounds min Z near 0 |
| Non-manifold | 0 for solid props; boundary edges only where open by design | loose vertices 0 |
| Crossings | 0 between neighbours that must not intersect; check the shape-key states and poses too | `overlap` returns triangle pairs; objects that only touch may also report pairs (not tested): compare against the plan |
| Degenerate faces | 0 (`f.calc_area() < 1e-8` in bmesh) | |
| N-gons | 0 for game meshes (`len(p.vertices) > 4`) | quads are fine, the exporter triangulates |
| Texel density | within 20 % across the asset | pixels per metre; compare to the style's usual range |
| Normals | volume positive (`bm.calc_volume(signed=True) > 0`) | negative = flipped |
| Rig | 0 unweighted vertices, influences within the engine limit (usually 4) | `rig_check(mesh, armature)`; a separate garment leaves many bones unused, that is normal |
| Determinism | two runs, same `mesh_hash` | |

Two traps seen while testing: (1) after scripted moves `matrix_world` stays at identity until `bpy.context.view_layer.update()`: bounds and crossings came out wrong until it was added; (2) `BVHTree.overlap` counts triangle pairs, not objects.

## Renders as checks

- Review sheet (front, back, left, right, top, three-quarter, wire) with `review_render()` from `blender-render/references/workbench-and-review.md`.
- Compare two renders by pixels, never by bytes (PNG metadata differs per run):

```python
def px(path):
    im = bpy.data.images.load(path, check_existing=False); d = list(im.pixels); bpy.data.images.remove(im); return d
def diff(a, b): return sum(abs(x - y) for x, y in zip(a, b)) / max(1, len(a))     # 0.0 = identical
```

  Identical renders gave 0.0 (effect disabled vs none); real changes gave 0.008 (a pixelate pass) to 0.4 (view from the top). Pick a threshold per project and say it.
- Always judge both: the picture (shape, colour, style) and the numbers. State what the picture cannot show (hidden crossings, back faces, UV seams).

## Report format

One block per step: object, tris, size (m), bounds, non-manifold, crossings, texel density, hash, plus the render paths. Say which checks were skipped and why.
