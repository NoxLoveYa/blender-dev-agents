"""Hair as locks that tile a dome: a clean whorl, V valleys between ridges, split tips, layers that flare or tuck.

    sys.path.insert(0, <this folder>); from hair_locks import Dome, lock, fan, cap
    dome = Dome(centre=(0, .01, 1.55), side=.10, front=.105, back=.115, top=.125, whorl=(.01, .015))
    V, F, tag = [], [], []                     # tag[i] = lock index of face i, for UVs and paint
    for spec in fan(dome, 100, 260, 9, length=.27, seed=1): lock(dome, V, F, tag, **spec)

Metres, z up, face at -Y. Azimuth: 0 = front (-Y), 90 = the character's left (+X), 180 = back.
A lock is a closed prism (left edge, ridge, right edge, inner keel) running from the whorl over the dome. Neighbours share
their edges down to `split`, so the crown has no hole and no gap; below it every lock narrows to its own tip.
Demo: blender -b --factory-startup -P hair_locks.py -- demo.blend"""
import math, random


class Dome:
    """The hair surface = skull + 1 to 2.5 cm. `tuck` pulls it in below the widest line (1 = vertical fall, .6 = to the neck)."""
    def __init__(s, centre, side, front, back, top, whorl=(0, 0), tuck=.8):
        s.c, s.side, s.front, s.back, s.top, s.whorl, s.tuck = centre, side, front, back, top, whorl, tuck

    def at(s, az, d, lift=0.0):
        """Point at arc length d (m) from the whorl along azimuth az (deg), and the outward direction there."""
        a = math.radians(az); sx, cy = math.sin(a), -math.cos(a); ry = s.front if cy < 0 else s.back
        R = 1 / math.sqrt((sx / s.side) ** 2 + (cy / ry) ** 2); q = math.pi / 2 * (R + s.top) / 2  # arc to the widest line
        if d <= q:
            p = d / q * math.pi / 2; r, z, n = R * math.sin(p), s.top * math.cos(p), (math.sin(p), math.cos(p))
        else:
            e = d - q; k = 1 - (1 - s.tuck) * min(1, e / .12) ** 1.5; r, z, n = R * k, -e, (1, 0)
        w = max(0, 1 - r / R); r += lift * n[0]; z += lift * n[1]
        return (s.c[0] + s.whorl[0] * w + r * sx, s.c[1] + s.whorl[1] * w + r * cy, s.c[2] + z), (n[0] * sx, n[0] * cy, n[1])


def lock(dome, V, F, tag, az0, az1, length, ridge=.015, lift=0.0, sweep=0.0, flare=0.0, split=.55, rows=7, start=0.0, thick=.014, lean=.5, bend=0.0, over=.12):
    """az0..az1: the slice it covers. sweep: degrees the tip drifts round the head. flare: metres the tip kicks out (+) or
    curls to the skin (-). split: share of the length where it leaves its neighbours. start: arc length where it begins
    (0 = whorl; use > 0 for under-layers). lean: where the ridge sits, 0 left edge .. 1 right edge. bend: tip kick along az. over: how much it
    overlaps its neighbours below the crown, so no slits open between ridges."""
    base, t_id, w = len(V), max(tag, default=-1) + 1, az1 - az0
    for i in range(rows):
        t = i / rows; d = start + (length - start) * t; k = 1 if t <= split else 1 - ((t - split) / (1 - split)) ** 2.4
        mid = (az0 + az1) / 2 + sweep * t ** 1.6 + bend * max(0, t - split) ** 2; hw = w / 2 * k * (1 + over * min(1, t / .4)); g = min(1, d / .05); u = max(0, (t - .45) / .55); o = lift + flare * u * u
        for az, h in ((mid - hw, 0), (mid - hw + 2 * hw * lean, ridge * g * (.35 + .65 * k)), (mid + hw, 0), (mid, -thick * g * (.4 + .6 * k))):
            V.append(dome.at(az, d, o + h)[0])
    d = length; V.append(dome.at((az0 + az1) / 2 + sweep + bend * (1 - split) ** 2, d, lift + flare)[0])
    for i in range(rows - 1):
        for j in range(4):
            a, b = base + 4 * i + j, base + 4 * i + (j + 1) % 4; F.append((a, a + 4, b + 4, b)); tag.append(t_id)
    e, tip = base + 4 * (rows - 1), len(V) - 1
    for j in range(4): F.append((e + j, tip, e + (j + 1) % 4)); tag.append(t_id)
    F.append((base, base + 1, base + 2, base + 3)); tag.append(t_id)


def fan(dome, az0, az1, n, length, seed=0, vary=.12, width_vary=.35, **kw):
    """n locks that tile az0..az1 without gaps: uneven widths, uneven lengths, leaning ridges. Extra keys go to lock()."""
    r = random.Random(seed); ws = [1 + r.uniform(-width_vary, width_vary) for _ in range(n)]; s = (az1 - az0) / sum(ws); a = az0
    for w in ws:
        yield dict(kw, az0=a, az1=a + w * s, length=length * (1 + r.uniform(-vary, vary)), lean=r.uniform(.3, .7), ridge=kw.get("ridge", .015) * r.uniform(.75, 1.25)); a += w * s


def cap(dome, V, F, tag, lift=-.006, reach=.2, n=20, rows=6):
    """Closed inner mass under the locks, so no gap shows skin. Same colour as the darkest hair tone."""
    base, t_id = len(V), max(tag, default=-1) + 1; V.append(dome.at(0, 0, lift)[0])
    for i in range(1, rows + 1): V.extend(dome.at(360 * j / n, reach * i / rows, lift)[0] for j in range(n))
    for j in range(n): F.append((base, base + 1 + j, base + 1 + (j + 1) % n)); tag.append(t_id)
    for i in range(rows - 1):
        for j in range(n): a, b = base + 1 + i * n + j, base + 1 + i * n + (j + 1) % n; F.append((a, a + n, b + n, b)); tag.append(t_id)
    F.append(tuple(base + 1 + (rows - 1) * n + j for j in range(n))); tag.append(t_id)


if __name__ == "__main__":
    import bpy, sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dome = Dome((0, .012, 1.5), .098, .105, .118, .12, whorl=(.012, .02), tuck=.62); V, F, tag = [], [], []
    cap(dome, V, F, tag, reach=.17)
    specs = [*fan(dome, 95, 265, 10, .30, 5, .1, start=.15, lift=-.010, flare=.05, split=.6),  # nape layer, kicks out
             *fan(dome, 62, 298, 13, .245, 2, .08, flare=.004, split=.68),                                            # sides and back
             *fan(dome, -62, 40, 5, .215, 3, .1, sweep=-26, flare=-.012, split=.6, lift=.004),           # swept fringe
             *fan(dome, 36, 64, 1, .29, 4, flare=-.004, lift=.003, split=.6)]
    for s in specs: lock(dome, V, F, tag, **s)
    me = bpy.data.meshes.new("hair"); me.from_pydata(V, [], F); assert not me.validate(), "bad faces"
    import bmesh
    b = bmesh.new(); b.from_mesh(me); vol = b.calc_volume(signed=True); bad = sum(len(e.link_faces) != 2 for e in b.edges); b.free()
    assert bad == 0 and vol > 0, (bad, vol)  # every lock closed, normals out
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("hair", me)); me.calc_loop_triangles(); print("RESULT hair tris", len(me.loop_triangles), "locks", max(tag))
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
