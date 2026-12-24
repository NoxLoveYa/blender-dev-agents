"""Front outline and profile of a bald head in head heights, beside a target. Reads only.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 FILE.blend -P head_compare.py -- --objects Face,Body --chin 1.468 --crown 1.711 [--skip Lash,Ear] [--target none|anime] [--limit 0.03]
--objects: skin meshes only, no hair. --chin / --crown: heights in metres. --skip: material names to leave out. Front = -Y, rest pose, closed mouth.
t = height above the chin. half = half width without ears. behind = how far the midline lies behind the forehead (minus = in front). depth = midline front to back.
The anime target is one measured modern anime head (blender-characters/references/measured-anime-head.md): a check for that look, not a rule for other faces."""
import bpy, sys, argparse, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser(); ap.add_argument("--objects", required=True); ap.add_argument("--chin", type=float, required=True); ap.add_argument("--crown", type=float, required=True)
ap.add_argument("--skip", default=""); ap.add_argument("--target", default="none", choices=("anime", "none")); ap.add_argument("--limit", type=float, default=.03)
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []); H = A.crown - A.chin
if H <= 0: sys.exit("--crown must be above --chin")
FOREHEAD = .60
#          t     half  behind depth
ANIME = ((.05, .096, .089, None), (.10, .177, .072, None), (.146, .223, .049, None), (.20, .255, .018, None), (.25, .276, -.011, None), (.285, .290, -.036, None), (.35, .313, .012, .709), (.398, .329, .034, .719),
         (.45, .346, .027, .751), (.50, .359, .011, .784), (.55, .367, .001, .803), (.60, .370, 0, .806), (.70, .361, .015, .779), (.80, .328, .054, .704), (.90, .255, .138, .545))

V, F, skip = [], [], [s for s in A.skip.split(",") if s]
for name in A.objects.split(","):
    ob = bpy.data.objects.get(name)
    if ob is None or ob.type != "MESH": sys.exit("no mesh named %s; meshes: %s" % (name, ", ".join(o.name for o in bpy.data.objects if o.type == "MESH")))
    me, b = ob.data, len(V); V += [ob.matrix_world @ v.co for v in me.vertices]; mats = [m.name if m else "" for m in me.materials] or [""]
    F += [[b + i for i in p.vertices] for p in me.polygons if mats[min(p.material_index, len(mats) - 1)] not in skip]
T = BVHTree.FromPolygons(V, F); far = 10 * H; xm = float(np.mean([v.x for v in V]))


def hit(p, d): h = T.ray_cast(Vector(p), Vector(d))[0]; return h


def mid(t, s):
    """Midline y from the front (s = 1) or the back (s = -1)."""
    h = hit((xm + 1e-4, -s * far, A.chin + t * H), (0, s, 0)); return h.y / H if h else np.nan


def half(t, y0):
    """Widest x from the front of the face backwards, up to just before the ear; low down it stops before the neck."""
    X = [hit((xm + far, y * H, A.chin + t * H), (-1, 0, 0)) for y in np.arange(y0 - .06, y0 + (.33 if t < .16 else .42 if t < .50 else .55), .008)]
    return max(((h.x - xm) / H for h in X if h), default=0.)


y0 = mid(FOREHEAD, 1)
if np.isnan(y0): sys.exit("no skin on the midline at the forehead: check --objects, --chin and --crown")
ts = np.linspace(.18, .38, 81); tip = ts[np.nanargmin([mid(t, 1) for t in ts])]
print("HEAD height %.3f m, nose tip at %.3f (anime %.3f)" % (H, tip, .285)); print("HEAD    t   half  (target)  behind (target)  depth (target)"); worst = []
for t, w, b, d in ANIME:
    got = half(t, y0), mid(t, 1) - y0, mid(t, -1) - mid(t, 1); cells = []
    for n, g, q in zip(("half", "behind", "depth"), got, (w, b, d)):
        off = None if q is None or A.target == "none" else g - q; cells.append("%6.3f %s" % (g, " " * 8 if off is None else "(%+.3f)" % off))
        if off is not None and not abs(off) <= A.limit: worst.append((abs(off), "%s at %.2f: %.3f, target %.3f" % (n, t, g, q)))
    print("HEAD %.3f  %s" % (t, "  ".join(cells)))
for _, s in sorted(worst, reverse=True): print("HEAD OFF", s)
print("HEAD RESULT", "measured only" if A.target == "none" else "%d of %d values further than %.3f from the target" % (len(worst), sum(q is not None for r in ANIME for q in r[1:]), A.limit))
