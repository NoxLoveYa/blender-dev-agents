"""Mouth width of every shape key and every animated frame, against the closed mouth. Reads only, unless --fix names a new file to save.
blender -b --factory-startup --disable-autoexec --python-exit-code 1 FILE.blend -P mouth_width.py -- [--object Face] [--open MTH_A] [--limit 1.15] [--stack KEY:VALUE,KEY:VALUE] [--fix NEW.blend]
Face mesh with modelled lips, front = -Y, relative shape keys. Exit code 1 when a key, a stack or a frame is over the limit.
--stack (repeat it) measures keys played together, for mixes that only the engine will make; --fix does not change those.
--fix narrows each wide key around the lips and, on frames where keys stack too wide, lowers the widening keys; the opening stays. A driven key gets
its shape narrowed too, but its value belongs to the driver: if a stack is still too wide because of it, nothing is saved. Then run the check on NEW.blend."""
import bpy, sys, re, argparse, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ap = argparse.ArgumentParser(); ap.add_argument("--object"); ap.add_argument("--open"); ap.add_argument("--limit", type=float, default=1.15); ap.add_argument("--fix"); ap.add_argument("--stack", action="append", default=[])
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
if A.fix and bpy.path.abspath(A.fix).lower().replace('\\', '/') == bpy.data.filepath.lower().replace('\\', '/'): sys.exit('--fix needs a new file name')
obs = [o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys and (not A.object or o.name == A.object)]
if not obs: sys.exit("no mesh with shape keys")
ob = max(obs, key=lambda o: len(o.data.shape_keys.key_blocks)); me = ob.data; K = me.shape_keys.key_blocks; n = len(me.vertices)


def co(k): a = np.empty(n * 3); k.data.foreach_get("co", a); return a.reshape(-1, 3)


def mask(k):  # a key's vertex group scales its movement
    g = ob.vertex_groups.get(k.vertex_group)
    return 1. if g is None else np.array([next((e.weight for e in v.groups if e.group == g.index), 0.) for v in me.vertices])[:, None]


base = co(K[0]); D = {k.name: (co(k) - co(k.relative_key)) * mask(k) for k in K[1:]}; size = np.ptp(base, 0).max()
name = A.open or next((k for p in (r"(^|_)A$", r"jaw_?open", r"mouth_?open", r"^aa$|viseme_aa") for k in D if re.search(p, k, re.I)), None)
if name not in D: sys.exit("name the open-mouth key with --open; keys: " + ", ".join(D))
# lip line = vertices that touch another one while closed, are seen from the front, and part when the mouth opens
tree = KDTree(n); [tree.insert(c, i) for i, c in enumerate(base)]; tree.balance(); dz = D[name][:, 2]; part = np.zeros(n)
for i in np.flatnonzero(np.abs(dz) > 0): part[i] = max((abs(dz[i] - dz[j]) for _, j, _ in tree.find_range(base[i], size * .006)), default=0)
bvh = BVHTree.FromPolygons([Vector(c) for c in base], [tuple(p.vertices) for p in me.polygons])


def seen(c): h = bvh.ray_cast(Vector((c[0], base[:, 1].min() - 1, c[2])), Vector((0, 1, 0)))[0]; return h is not None and abs(h.y - c[1]) < size * .01


lip = np.array([i for i in np.flatnonzero(part > .15 * part.max()) if seen(base[i])])
# the corners are the hinge and never part: walk on along the lip edges that a closed mouth keeps creased together
edge = {}; [(edge.setdefault(a, []).append(b), edge.setdefault(b, []).append(a)) for a, b in (tuple(e.vertices) for e in me.edges)]
if len(lip) > 3:
    for s in (-1, 1):
        i = lip[np.argmax(base[lip, 0] * s)]; near = [j for j in edge[i] if (base[j, 0] - base[i, 0]) * s > abs(base[j, 2] - base[i, 2]) and seen(base[j])]
        if near: lip = np.append(lip, min(near, key=lambda j: abs(base[j, 2] - base[i, 2])))
if len(lip) < 4: sys.exit("lip line not found (painted mouth, or lips modelled open): measure it on front renders instead")
w = lambda c: np.ptp(c[lip, 0]); h = lambda c: np.ptp(c[lip, 2]); W = w(base); bad = []
tree_lip = KDTree(len(lip)); [tree_lip.insert(base[i], i) for i in lip]; tree_lip.balance()
print("MOUTH %s: %d lip vertices, closed width %.1f mm, open key %s, limit %.2f" % (ob.name, len(lip), W * 1000, name, A.limit))
for k, d in D.items():
    r = w(base + d) / W
    if np.abs(d[lip]).max() > size * .002: print("MOUTH key %-22s width %.2f  height %5.1f mm%s" % (k, r, h(base + d) * 1000, "  TOO WIDE" if r > A.limit else ""))
    if r > A.limit: bad.append(k)
    if r > A.limit and A.fix:
        dep = [q.name for q in K if q.relative_key == K[k] and q != K[k]]
        if dep: sys.exit("--fix: %s is the reference of %s, narrowing it would change them; nothing saved, fix it in the build script" % (k, ", ".join(dep)))
        c = base + d; g = np.array([tree_lip.find(q)[2] for q in base]); m = 1 - np.clip(g / (.6 * W), 0, 1); m = m * m * (3 - 2 * m); x0 = (c[lip, 0].max() + c[lip, 0].min()) / 2
        s = (A.limit - .01) / r; dx = (c[:, 0] - x0) * (s - 1) * m; d[:, 0] += dx; a = co(K[k].relative_key) + d; K[k].vertex_group = ""; K[k].data.foreach_set("co", a.ravel()); print("MOUTH fixed key", k, "-> %.2f" % (w(base + d) / W))
for t in A.stack:
    v = {}
    for k, c, x in (p.partition(":") for p in t.split(",")):
        if k not in D or k in v: sys.exit("--stack %s: %s key '%s'" % (t, "repeated" if k in v else "no", k))
        try: v[k] = float(x) if c else 1.
        except ValueError: v[k] = np.nan
        if not np.isfinite(v[k]): sys.exit("--stack %s: '%s' needs a number" % (t, k))
    r = w(base + sum(D[k] * x for k, x in v.items())) / W; print("MOUTH stack %s  width %.2f%s" % (t, r, "  TOO WIDE" if r > A.limit else ""))
    if r > A.limit: bad.append(t)
ad = me.shape_keys.animation_data
driven = [k for k in D if ad and any(f.data_path == 'key_blocks["%s"].value' % bpy.utils.escape_identifier(k) for f in ad.drivers)]
if driven and bpy.app.autoexec_fail: sys.exit("a Python driver was blocked (%s): bake the keys, or open a file you trust with --enable-autoexec" % bpy.app.autoexec_fail_message)
if ad and (ad.action or ad.nla_tracks or driven):
    sc = bpy.context.scene; f0, f1 = map(int, ad.action.frame_range) if ad.action else (sc.frame_start, sc.frame_end); R = []
    if ad.action and (driven or ad.nla_tracks): f0, f1 = min(f0, sc.frame_start), max(f1, sc.frame_end)  # strips and driving bones play on the scene range
    for f in range(f0, f1 + 1):
        sc.frame_set(f); E = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.shape_keys or me.shape_keys
        v = {k.name: k.value for k in E.key_blocks if k.name in D and abs(k.value) > 1e-4}; R.append((w(base + sum((D[k] * x for k, x in v.items()), np.zeros_like(base))) / W, f, v))
    over = [r for r in R if r[0] > A.limit]; r, f, v = max(R, key=lambda t: t[0])
    print("MOUTH frames %d-%d: widest %.2f at %d %s, %d frames over the limit" % (f0, f1, r, f, {k: round(x, 2) for k, x in v.items() if np.abs(D[k][lip]).max() > size * .002}, len(over))); bad += ["frame %d" % t[1] for t in over]
    if A.fix:
        mix = lambda v: w(base + sum((D[k] * x for k, x in v.items()), np.zeros_like(base))) / W; wide = [k for k in D if w(base + D[k]) > W * 1.01]
        stuck = sorted({k for _, _, v in over for k in v if k in wide and k in driven})
        if stuck: sys.exit("--fix cannot key driven shape keys, nothing saved; lower them in the driver: " + ", ".join(stuck))
        for _, f, v in over:
            lo, hi = 0., 1.
            for _ in range(20): m = (lo + hi) / 2; lo, hi = (m, hi) if mix({k: x * (m if k in wide else 1) for k, x in v.items()}) <= A.limit - .01 else (lo, m)
            for k in v:
                if k in wide: K[k].value = v[k] * lo; K[k].keyframe_insert("value", frame=f)
        print("MOUTH fixed", len(over), "frames")
if A.fix:
    me.vertices.foreach_set("co", base.ravel()); bpy.ops.wm.save_as_mainfile(filepath=A.fix, copy=True); print("MOUTH saved", A.fix, "- check it again"); sys.exit(0)
print("MOUTH RESULT", "FAIL %d" % len(bad) if bad else "ok"); sys.stdout.flush()
if bad: sys.exit(1)
