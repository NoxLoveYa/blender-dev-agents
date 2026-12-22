"""Colour for the texels no picture shows, when screenshots are projected onto the atlas. numpy only.

    sys.path.insert(0, <this folder>); from fill_unseen import shade_fill, strays
    col[h] = shade_fill(X[h], N[h], col[h], facing[h])      # h = all hair texels, after the pictures are blended
    print(strays(col, cls))                                 # share of texels per class that wear another class's colour

X: 3D point per texel, z up. N: unit normal. col: colour from the pictures (any value where unseen).
facing: best cosine between the normal and the direction to a camera that really sees the texel; 0 = no picture sees it.
Set facing to 0 yourself where the picture is wrong for this surface: a lock's edge or shadow printed on the dome behind it.

Why not the nearest seen colour: at the crown and the sides the nearest seen texels are the dark roots and shadows beside the
fringe. Blending those left a dark smudge on the crown in most test rebuilds; this fit did not.
Self-check: python fill_unseen.py"""
import numpy as np


def shade_fill(X, N, col, facing, lo=.25, hi=.58):
    """Keep the picture where it is seen well (facing > hi), use smooth shading fitted on the well-seen texels below lo, blend between."""
    X, N, col, facing = np.asarray(X, float), np.asarray(N, float), np.asarray(col, float), np.asarray(facing, float)
    lum = col.mean(1); good = facing > .6
    if good.sum() < 200: raise ValueError(f"only {good.sum()} well-seen texels: give this part a flat base colour instead")
    good &= lum > np.percentile(lum[good], 30)                          # leave the painted shadows out of the fit
    A = np.c_[np.ones(len(X)), N, N ** 2, X[:, 2]]
    fit = A @ np.linalg.lstsq(A[good], col[good], rcond=None)[0]
    u = np.clip((facing - lo) / (hi - lo), 0, 1)[:, None]; u = u * u * (3 - 2 * u)
    return col * u + np.clip(fit, *np.percentile(col[good], (3, 97), 0)) * (1 - u)


def strays(col, cls):
    """{class: share of its texels whose colour is closer to another class's median}. Skin on hair or hair on skin: aim for < 0.02."""
    col, cls = np.asarray(col, float), np.asarray(cls); names = sorted(set(cls.tolist()))
    d = np.stack([np.linalg.norm(col - np.median(col[cls == n], 0), axis=1) for n in names], 1); near = np.array(names)[d.argmin(1)]
    return {n: round(float((near[cls == n] != n).mean()), 3) for n in names}


if __name__ == "__main__":
    r = np.random.default_rng(0); N = r.normal(size=(20000, 3)); N /= np.linalg.norm(N, axis=1)[:, None]
    true = np.array([150, 60, 20]) * (.8 + .2 * N[:, 2:]); facing = np.abs(N[:, 1]); facing[facing < .2] = 0; col = true.copy()  # front and back picture
    col[(N[:, 2] > .7) & (N[:, 1] < 0)] *= .4                           # dark roots at the top of the front
    out = shade_fill(N * .1, N, np.where(facing[:, None] > 0, col, 0), facing); err = np.abs(out - true)[(facing == 0) & (N[:, 2] > 0)].max()  # upper half; undersides are clipped lighter on purpose
    assert err < 12, err
    assert np.allclose(out[facing > .6], col[facing > .6])
    assert strays([[9, 9, 9]] * 9 + [[200] * 3] + [[200] * 3] * 10, ["a"] * 10 + ["b"] * 10) == {"a": .1, "b": 0.0}
    print("ok")
