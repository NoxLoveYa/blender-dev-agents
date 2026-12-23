"""Clay review sheet + side-profile numbers for a character (.blend, .glb or .fbx). Changes nothing.

blender -b --factory-startup --python-exit-code 1 -P clay_sheet.py -- <model> <out.png> [chin=0.82] [hide=hair,collar]

chin = chin height / total height: frames the head, so set it for chibi or tall designs. hide = parts of object names to leave out of
the pictures and numbers. Model must face -Y. Rows: body (front, 3/4, side, back), head (front, 3/4, side, back, top) and the jaw / neck
join from low cameras (front, 3/4, side, 3/4 back, straight up). Judge them beside the reference: the numbers do not know your design. Untextured grey shows what paint hides: tube legs, comb hair, holes at the crown, a visor fringe.
Numbers are in 0.001 of the height H; "fwd" is positive toward the face."""
import bpy, sys, os, math, tempfile
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:]
src, out = os.path.abspath(a[0]), os.path.abspath(a[1])
opt = dict(x.split("=", 1) for x in a[2:]); chin = float(opt.get("chin", .82)); hide = [h for h in opt.get("hide", "").lower().split(",") if h]
assert 0 < chin < 1 and set(opt) <= {"chin", "hide"}, opt


def load(p):
    if p.endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=p)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        (bpy.ops.import_scene.gltf if p.endswith((".glb", ".gltf")) else bpy.ops.import_scene.fbx)(filepath=p)
    dg, V, F, n, zs = bpy.context.evaluated_depsgraph_get(), [], [], 0, []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render or (len(o.data.vertices) == 42 and o.name.startswith("Icosphere")):  # the glTF importer's bone shape
            continue
        m = o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); co = np.array([o.matrix_world @ v.co for v in m.vertices]); zs += [co[:, 2].min(), co[:, 2].max()]
        if any(h in o.name.lower() for h in hide): print("RESULT hidden", o.name); continue
        V.append(co); F.append(np.array([t.vertices for t in m.loop_triangles]) + n); n += len(m.vertices)
    V = np.concatenate(V); lo, hi = min(zs), max(zs)
    return (V - [0, 0, lo]) / (hi - lo), np.concatenate(F)


V, F = load(src)
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("clay"); me.from_pydata(V.tolist(), [], F.tolist()); ob = bpy.data.objects.new("clay", me)
sc = bpy.context.scene; sc.collection.objects.link(ob)
tree = BVHTree.FromPolygons(V.tolist(), F.tolist())


def span(x, z, d):
    """First hit from the front and from the back at (x, z), as forward distances."""
    f = tree.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))[0]; b = tree.ray_cast(Vector((x, 2, z)), Vector((0, -1, 0)))[0]
    return None if f is None else (-f.y, -b.y)


def row(z, x0, x1):
    """Front, back and centre (forward) over a band of columns: the outline of that part from the side."""
    s = [r for r in (span(x, z, 0) for x in np.linspace(x0, x1, 25)) if r]
    return None if not s else (max(r[0] for r in s), min(r[1] for r in s))


print("RESULT height 1.0 = %d tris" % len(F))
print("RESULT side outline (0.001 H, forward +): z, front, back, centre, depth")
for name, x0, x1, zs in (("leg", .015, .085, np.arange(.12, .47, .03)), ("torso", 0, .03, np.arange(.52, .80, .03)), ("head", 0, .012, np.linspace(chin - .02, .99, 13))):
    c = []
    for z in zs:
        r = row(float(z), x0, x1)
        if r:
            c.append((z, *r)); print("RESULT  %-5s %.3f  %5d %5d  %5d  %4d" % (name, z, 1000 * r[0], 1000 * r[1], 500 * (r[0] + r[1]), 1000 * (r[0] - r[1])))
    if name == "leg" and c:
        mid = {round(float(z), 2): 500 * (f + b) for z, f, b in c}
        thigh = np.mean([v for z, v in mid.items() if .35 <= z <= .45]); calf = np.mean([v for z, v in mid.items() if .22 <= z <= .31])
        print("RESULT CHECK calf centre is %.0f behind the thigh centre (natural standing adult: 12 to 28; under 8 reads as a tube; ignore it for chibi, blocky or tube-leg designs)" % (thigh - calf))

# ---------- renders ----------
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"
sc.render.image_settings.media_type = "IMAGE"; sc.render.image_settings.file_format = "PNG"
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.16, .16, .18, 1)
mt = bpy.data.materials.new("clay"); mt.use_nodes = True; t = mt.node_tree; t.nodes.clear()
d = t.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (.55, .55, .55, 1); t.links.new(d.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); me.materials.append(mt)
sun = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN")); sun.data.energy = 3; sc.collection.objects.link(sun)
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.sensor_fit = "VERTICAL"
tmp = tempfile.mkdtemp()


def shot(tz, scale, az, el, wpx, hpx, near=.01):
    A, E = math.radians(az), math.radians(el); v = Vector((math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E)))
    cam.location = Vector((0, 0, tz)) + v * 3; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); cam.data.ortho_scale = scale; cam.data.clip_start = near
    sun.rotation_euler = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(-35), 3, "X") @ Matrix.Rotation(math.radians(-30), 3, "Y")).to_euler()
    sc.render.resolution_x, sc.render.resolution_y = wpx, hpx; p = os.path.join(tmp, "s%d_%d_%d.png" % (tz * 1000, az, el)); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p); px = np.empty(wpx * hpx * 4, "f"); im.pixels.foreach_get(px); return px.reshape(hpx, wpx, 4)


wide = max(1.04, 4.2 * np.abs(V[:, :2]).max())  # wide designs and T-poses still fit
body = np.concatenate([shot(.5, wide, az, 0, 500, 1000) for az in (0, 35, 90, 180)], 1)
h = 1 - chin; up = V[V[:, 2] > chin]; size = max(h * 1.28, 2.1 * np.abs(up[:, :2]).max())  # wide heads and hats still fit
head = np.concatenate([shot((1 + chin) / 2, size, az, el, 400, 400) for az, el in ((0, 0), (35, 0), (90, 0), (180, 0), (0, 89))], 1)
join = np.concatenate([shot(chin + .1 * h, size * .8, az, el, 400, 400, near) for az, el, near in ((0, -30, .01), (35, -40, .01), (90, -30, .01), (145, -25, .01), (0, -75, 3 - .4 * h))], 1)  # the last one cuts the body away
s = np.concatenate([join, head, body], 0)  # image rows run bottom-up, so the body ends on top
im = bpy.data.images.new("sheet", s.shape[1], s.shape[0]); im.pixels.foreach_set(s.astype("f").ravel()); im.filepath_raw = out; im.file_format = "PNG"; im.save()
print("RESULT sheet", out)
