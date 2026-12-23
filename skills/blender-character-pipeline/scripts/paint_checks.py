"""Two helpers for texture painting by code. Import them, or run the self-check:
blender -b --factory-startup --python-exit-code 1 -P paint_checks.py

uv_overlap(ob)             share of used texels claimed by more than one triangle; a painted atlas needs 0.000 (rounding gives up to 0.0001).
nearest_facing(bvh, p, n)  nearest surface that faces the same way as n, so thin cloth never takes its inside colour.
"""
import bpy
import numpy as np


def uv_overlap(ob, size=1024):
    """shortcut: a Python loop per triangle, fine up to about 50k triangles; above that use uv.select_overlap."""
    me = ob.data; me.calc_loop_triangles()
    uv = np.empty(len(me.loops) * 2, "f"); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2) * size
    hits = np.zeros((size, size), int)
    for t in me.loop_triangles:
        a, b, c = uv[list(t.loops)]
        lo = np.floor(np.minimum(np.minimum(a, b), c)).astype(int).clip(0, size - 1)
        hi = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int).clip(0, size)
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)      # texel centres
        side = [(q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) for p, q in ((a, b), (b, c), (c, a))]
        inside = np.all([s > 1e-3 for s in side], 0) | np.all([s < -1e-3 for s in side], 0)
        hits[lo[1]:hi[1], lo[0]:hi[0]] += inside
    return float((hits > 1).sum() / max((hits > 0).sum(), 1))


def nearest_facing(bvh, p, n, reach=.03, min_dot=.2):
    """(location, normal, face index, distance) or None when nothing within reach (metres) faces n."""
    hits = [h for h in bvh.find_nearest_range(p, reach) if h[1].dot(n) > min_dot]
    return min(hits, key=lambda h: h[3]) if hits else None


if __name__ == "__main__":
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_uv_sphere_add(); s = bpy.context.object
    assert uv_overlap(s) == 0
    for l in s.data.uv_layers.active.data: l.uv.x = min(l.uv.x, 1 - l.uv.x)                 # fold the layout in half
    assert uv_overlap(s) > .9
    V = [(x, y, z) for z in (0, -.004) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]
    cloth = BVHTree.FromPolygons(V, [(0, 1, 2, 3), (7, 6, 5, 4)])                           # outside up, inside down
    p = Vector((.5, .5, -.003))
    assert cloth.find_nearest(p)[2] == 1 and nearest_facing(cloth, p, Vector((0, 0, 1)))[2] == 0
    assert nearest_facing(cloth, p, Vector((1, 0, 0))) is None
    print("RESULT paint_checks ok")
