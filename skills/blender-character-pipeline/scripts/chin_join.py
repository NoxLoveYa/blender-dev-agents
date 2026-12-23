"""Join the jaw ring to the top neck ring, directly or through extra under-chin rings. Import it, or run the self-check:
blender -b --factory-startup --python-exit-code 1 -P chin_join.py

join_rings(V, neck, jaw, at=(.5,), even=2) -> (V, tris)
  at: where the extra rings sit, 0 = neck, 1 = jaw; () joins directly, for hard styles with few faces.
  even: smoothing passes on the new rings' heights; 0 keeps the slant between your two rings.
The shape stays yours: both input rings are never moved. V: (n, 3) array; neck, jaw: vertex ids, same count, same start column and direction.
crease(V, tris)          -> mean angle in degrees between neighbouring triangles; lower is smoother, which is not always what the style wants.
Delete the old faces between the two rings first, and recalculate normals after.
"""
import math
import numpy as np


def _normal(V, f):
    n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); return n / max(np.linalg.norm(n), 1e-12)


def split_flat(V, a, b, c, d):
    """Cut a quad along the diagonal that leaves the two halves flattest; the shorter one makes a fan of creases here."""
    one, two = [(a, b, c), (a, c, d)], [(a, b, d), (b, c, d)]
    return one if _normal(V, one[0]) @ _normal(V, one[1]) >= _normal(V, two[0]) @ _normal(V, two[1]) - 1e-6 else two


def join_rings(V, neck, jaw, at=(.5,), even=2):
    V = np.asarray(V, float); n = len(neck); assert n == len(jaw), "rings need the same vertex count"
    A, B, P, F = V[neck], V[jaw], [list(neck)], []
    for t in at:
        M = A * (1 - t) + B * t
        for _ in range(even): M[:, 2] = (np.roll(M[:, 2], 1) + 2 * M[:, 2] + np.roll(M[:, 2], -1)) / 4
        P.append(list(range(len(V), len(V) + n))); V = np.vstack([V, M])
    P.append(list(jaw))
    for low, up in zip(P, P[1:]):
        for i in range(n):
            j = (i + 1) % n; F += split_flat(V, low[i], low[j], up[j], up[i])
    return V, F


def crease(V, tris):
    V = np.asarray(V, float); e = {}
    for f in tris:
        for a, b in zip(f, f[1:] + f[:1]): e.setdefault(frozenset((a, b)), []).append(f)
    return float(np.mean([math.degrees(math.acos(max(-1, min(1, _normal(V, x[0]) @ _normal(V, x[1]))))) for x in e.values() if len(x) == 2]))


if __name__ == "__main__":
    n = 20; a = np.arange(n) * 2 * math.pi / n; s, c = np.sin(a), np.cos(a); back = (1 - c) / 2       # column 0 = front (-Y)
    neck = np.stack([.021 * s, .0095 - .022 * c, .8405 + .0125 * back], 1)
    jaw = np.stack([.030 * s, -.004 - .040 * c, .8364 + .030 * np.minimum(1, back * 3)], 1)
    V0 = np.vstack([neck, jaw]); ids = list(range(n)), list(range(n, 2 * n)); V, F = join_rings(V0, *ids)
    for at in ((), (.35, .7)):
        W, G = join_rings(V0, *ids, at=at, even=0); assert len(G) == 2 * n * (len(at) + 1) and np.array_equal(W[:2 * n], V0)
    direct = [t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))]
    edges = {}
    for f in F:
        for p, q in zip(f, f[1:] + f[:1]): edges[frozenset((p, q))] = edges.get(frozenset((p, q)), 0) + 1
    assert len(F) == 4 * n and sorted(edges.values()).count(1) == 2 * n and max(edges.values()) == 2         # only the two rims are open
    assert crease(V, F) < crease(V, direct), (crease(V, F), crease(V, direct))
    print("RESULT chin_join ok: crease %.1f deg, direct join %.1f deg" % (crease(V, F), crease(V, direct)))
