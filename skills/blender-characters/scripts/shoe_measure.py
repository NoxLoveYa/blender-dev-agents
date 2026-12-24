"""Length, width and side profile of one shoe or foot, against the body. Reads only.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 FILE.blend -P shoe_measure.py -- --objects Outfit --height 1.75 --head 0.24 [--groups LeftFoot,LeftToes] [--max-z 0.13] [--side 1]
--objects: meshes that hold the shoe. --height: floor to crown without hair, metres. --head: chin to crown. --groups: keep points with more than half their weight on these bones (needed when the
shoe is part of a bigger mesh). --max-z: leave out the shaft above this height. --side: 1 = the shoe at x > 0, -1 = the other. Front = -Y, rest pose, feet pointing forward: a turned-out foot reads short and wide.
Profile: s = 0 at the toe tip, 1 at the heel; top and under = highest and lowest surface there, in shoe lengths."""
import bpy, sys, argparse, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser(); ap.add_argument("--objects", required=True); ap.add_argument("--height", type=float, required=True); ap.add_argument("--head", type=float, required=True)
ap.add_argument("--groups", default=""); ap.add_argument("--max-z", type=float, default=1e9); ap.add_argument("--side", type=int, default=1, choices=(1, -1))
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []); want = {g for g in A.groups.split(",") if g}
if A.height <= 0 or A.head <= 0: sys.exit("--height and --head must be above 0")

V, F = [], []
for name in A.objects.split(","):
    ob = bpy.data.objects.get(name)
    if ob is None or ob.type != "MESH": sys.exit("no mesh named %s; meshes: %s" % (name, ", ".join(o.name for o in bpy.data.objects if o.type == "MESH")))
    ids = {g.index for g in ob.vertex_groups if g.name in want}
    if want and not ids: sys.exit("%s has none of the groups %s" % (name, A.groups))
    P = [ob.matrix_world @ v.co for v in ob.data.vertices]
    ok = [p.x * A.side > 0 and p.z < A.max_z and (not want or sum(g.weight for g in v.groups if g.group in ids) > .5) for p, v in zip(P, ob.data.vertices)]
    b = len(V); V += P; F += [[b + i for i in p.vertices] for p in ob.data.polygons if all(ok[i] for i in p.vertices)]
if not F: sys.exit("no faces left: check --groups, --max-z and --side")
Q = np.array([V[i] for i in sorted({i for f in F for i in f})]); lo, hi = Q.min(0), Q.max(0); W, L, _ = hi - lo; T = BVHTree.FromPolygons(V, F)
print("SHOE length %.1f cm, width %.1f cm, lowest point %.4f m" % (100 * L, 100 * W, lo[2]))
print("SHOE length / height %.1f%%   length / head %.2f   length / width %.2f" % (100 * L / A.height, L / A.head, L / W)); print("SHOE    s    top   under")
for s in (.05, .10, .20, .30, .40, .50, .60, .75, .90):
    y = lo[1] + s * L; up, dn = [], []
    for x in np.linspace(lo[0], hi[0], 41):
        a, b = T.ray_cast(Vector((x, y, hi[2] + 1)), Vector((0, 0, -1)))[0], T.ray_cast(Vector((x, y, lo[2] - 1)), Vector((0, 0, 1)))[0]
        if a: up.append(a.z)
        if b: dn.append(b.z)
    print("SHOE %.2f  %5.3f  %5.3f" % (s, (max(up) - lo[2]) / L, (min(dn) - lo[2]) / L) if up and dn else "SHOE %.2f  nothing here" % s)
