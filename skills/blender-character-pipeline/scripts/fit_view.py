"""Solve the camera of one reference picture from its silhouette, then list where the model is too wide or too narrow.

blender -b --factory-startup --python-exit-code 1 -P fit_view.py -- <model> <mask.png> <az> [el=0] [fov=35] [out=overlay.png]

mask.png: white figure on black, cropped or not, any size (make it by hand-tuned threshold or polygon; check it by eye).
az in degrees: 0 front, 90 = the camera on the character's left (+X) side, 180 back. Model on z = 0, facing -Y.
Use it on EVERY reference view, 3/4 above all: that view is the only depth evidence when there is no side picture.
Overlay: yellow both, red only the reference, green only the model."""
import bpy, sys, os
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
opt = dict(x.split("=") for x in a[2:] if "=" in x); pos = [x for x in a[2:] if "=" not in x]
src = os.path.abspath(a[0])
if src.endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); (bpy.ops.import_scene.gltf if src.endswith((".glb", ".gltf")) else bpy.ops.import_scene.fbx)(filepath=src)
dg, T = bpy.context.evaluated_depsgraph_get(), []
for o in bpy.context.scene.objects:
    if o.type == "MESH" and not o.hide_render and len(o.data.vertices) > 42:
        m = o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); v = np.array([o.matrix_world @ x.co for x in m.vertices]); T.append(v[np.array([t.vertices for t in m.loop_triangles])])
T = np.concatenate(T); lo, hi = T[..., 2].min(), T[..., 2].max(); T = (T - [0, 0, lo]) / (hi - lo)
ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); rng = np.random.default_rng(0)
i = rng.choice(len(T), 260000, p=ar / ar.sum()); r = np.sqrt(rng.random(len(i))); s = rng.random(len(i))
P = T[i, 0] * (1 - r)[:, None] + T[i, 1] * (r * (1 - s))[:, None] + T[i, 2] * (r * s)[:, None]

im = bpy.data.images.load(os.path.abspath(a[1])); W, H = im.size; px = np.empty(W * H * 4, "f"); im.pixels.foreach_get(px)
M = px.reshape(H, W, 4)[::-1, :, 0] > .5
k = max(1, round(H / 340)); M = M[k // 2::k, k // 2::k]; h, w = M.shape; ys = np.where(M.any(1))[0]; xs = np.where(M.any(0))[0]
cut = ys[-1] >= h - 2  # the figure runs out of the picture at the bottom


def project(q):
    az, el, fov, zc, scale, cx = q; A, E = np.radians(az), np.radians(el); f = np.array([-np.sin(A) * np.cos(E), np.cos(A) * np.cos(E), -np.sin(E)]); R = np.array([np.cos(A), np.sin(A), 0]); U = np.cross(R, f)
    d = .5 / np.tan(np.radians(max(fov, 3)) / 2) / scale; c = np.array([0, 0, zc]) - f * d; v = P - c; z = v @ f; g = h / 2 / np.tan(np.radians(max(fov, 3)) / 2)
    return cx + (v @ R) / z * g, h / 2 - (v @ U) / z * g


def mask(q):
    x, y = project(q); x, y = np.floor(x).astype(int), np.floor(y).astype(int); ok = (x >= 0) & (x < w) & (y >= 0) & (y < h); m = np.zeros((h, w), bool); m[y[ok], x[ok]] = True; return m


def iou(q):
    m = mask(q); return (m & M).sum() / max(1, (m | M).sum())


q = np.array([float(pos[0]), float(pos[1]) if len(pos) > 1 else 0, float(opt.get("fov", 35)), .5, 1.0, (xs[0] + xs[-1]) / 2])
if not cut:
    q[4] = (ys[-1] - ys[0]) / h; q[3] = .5 + ((ys[0] + ys[-1]) / 2 - h / 2) / h / q[4]
else:  # match the head instead: try a few scales with the crown pinned
    q = max((np.array([q[0], q[1], q[2], 1 - (h / 2 - ys[0]) / h / s_, s_, q[5]]) for s_ in np.arange(.6, 3, .1)), key=iou)
step = np.array([8, 5, 6, .03, .05, 4.0]); best = iou(q)
while step[0] > .4:
    moved = False
    for n in range(6):
        for sg in (1, -1):
            t = q.copy(); t[n] += sg * step[n]
            if n == 2 and not 5 <= t[2] <= 70 or n == 1 and abs(t[1]) > 40 or n == 0 and abs(t[0] - float(pos[0])) > 30: continue
            e = iou(t)
            if e > best + 1e-5: q, best, moved = t, e, True
    if not moved: step /= 2
m = mask(q); print("RESULT IoU %.3f  az %.1f el %.1f fov %.1f  look-at z %.3f H, frame height %.3f H" % (best, *q[:4], 1 / q[4]))
print("RESULT rows: height (H, at the character's axis) | left edge error, right edge error in 0.001 H (+ = model sticks out)")
for y in range(ys[0] + 4, min(ys[-1], h - 2), max(6, h // 28)):
    r0, r1 = np.where(M[y])[0], np.where(m[y])[0]
    if len(r0) and len(r1): u = 1000 / (h * q[4]); print("RESULT  %.3f | %5d %5d" % (q[3] + (h / 2 - y) / h / q[4], (r0[0] - r1[0]) * u, (r1[-1] - r0[-1]) * u))
if "out" in opt:
    o = np.zeros((h, w, 4), "f"); o[..., 0] = M; o[..., 1] = m; o[..., 3] = 1; o = np.repeat(np.repeat(o, 3, 0), 3, 1)[::-1]
    g = bpy.data.images.new("o", w * 3, h * 3); g.pixels.foreach_set(o.astype("f").ravel()); g.filepath_raw = os.path.abspath(opt["out"]); g.file_format = "PNG"; g.save()
