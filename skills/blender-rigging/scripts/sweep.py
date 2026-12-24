"""Headless Blender: inspect the current evaluated mesh and mixed relative keys. No save."""
import argparse
import itertools
import json
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def measure(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.data
    mesh.calc_loop_triangles()
    if not mesh.loop_triangles:
        raise ValueError("No evaluated triangles")
    points = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get("co", points.ravel())
    if not np.isfinite(points).all():
        raise ValueError("Non-finite mesh coordinates")
    faces = np.empty((len(mesh.loop_triangles), 3), np.int32)
    mesh.loop_triangles.foreach_get("vertices", faces.ravel())
    a, b, c = points[faces].transpose(1, 0, 2).astype(np.float64)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    # Dimensionless: twice area divided by squared longest edge.
    longest = np.maximum.reduce([np.sum(e * e, axis=1) for e in (b-a, c-b, a-c)])
    quality = np.divide(area, longest, out=np.zeros_like(area), where=longest > 0)
    bad = np.flatnonzero(quality < 1e-6)
    triangles = faces.tolist()
    tree = BVHTree.FromPolygons(points.tolist(), triangles, all_triangles=True)
    hits = [(i, j) for i, j in tree.overlap(tree)
            if i < j and set(triangles[i]).isdisjoint(triangles[j])]
    # Quad triangulation can flip between poses without changing vertex order.
    corners = np.empty(len(mesh.loops), np.int32)
    starts = np.empty(len(mesh.polygons), np.int32)
    mesh.loops.foreach_get("vertex_index", corners)
    mesh.polygons.foreach_get("loop_start", starts)
    topology = (corners.tobytes(), starts.tobytes())
    return points, topology, dict(triangles=len(faces), min_quality=float(quality.min()),
                                  thin=len(bad), examples=bad[:4].tolist(),
                                  overlaps=len(hits), pairs=hits[:4])


def run(name, names, steps):
    obj = bpy.context.view_layer.objects[name]
    if obj.type != 'MESH' or obj.mode != 'OBJECT' or not obj.visible_get():
        raise ValueError("Use a visible mesh in Object mode")
    keys = obj.data.shape_keys
    if not keys or not keys.use_relative or obj.show_only_shape_key:
        raise ValueError("Use relative keys with Show Only Shape Key off")
    if not names or len(set(names)) != len(names) or not 2 <= steps <= 9 or steps**len(names) > 4096:
        raise ValueError("Choose distinct keys, 2–9 stops and at most 4096 grid points")
    controls = [keys.key_blocks[n] for n in names]
    if any(k == keys.reference_key or k.mute or k.slider_min >= k.slider_max for k in controls):
        raise ValueError("Choose unmuted, non-Basis controls with a range")
    anim = keys.animation_data
    if anim and (anim.action or len(anim.nla_tracks)):
        raise ValueError("Use a static copy without key actions or NLA tracks")
    driven = {}
    if anim:
        paths = {k.path_from_id("value"): k for k in keys.key_blocks}
        for curve in anim.drivers:
            output = paths.get(curve.data_path)
            if not output or output in controls or output.mute or curve.mute:
                raise ValueError("Only active drivers on unselected key values are supported")
            driven[output.name] = curve
    initial = tuple(k.value for k in controls)
    stops = [np.linspace(k.slider_min, k.slider_max, steps).tolist() for k in controls]
    # First vary each control alone, then run all mixed cases.
    singles = [initial[:i]+(v,)+initial[i+1:] for i, axis in enumerate(stops)
               for v in (axis[0], axis[-1])]
    cases = dict.fromkeys([initial, *singles, *itertools.product(*stops)])
    print("SWEEP", json.dumps(dict(object=name, keys=names, cases=len(cases),
                                   frame=bpy.context.scene.frame_current)))
    response = dict.fromkeys(names, 0.0)
    signatures = {}
    warnings = 0
    try:
        for i, values in enumerate(cases):
            for key, v in zip(controls, values):
                key.value = v
            bpy.context.view_layer.update()
            if not np.allclose([k.value for k in controls], values, atol=1e-6, rtol=1e-6):
                raise ValueError(f"Controls changed during evaluation: {values}")
            points, topology, report = measure(obj)
            if driven:
                if any(not curve.is_valid or not curve.driver.is_valid for curve in driven.values()):
                    raise ValueError(f"Invalid driver at {values}")
                evaluated = keys.evaluated_get(bpy.context.evaluated_depsgraph_get())
                report["driven"] = {n: evaluated.key_blocks[n].value for n in driven}
            if i == 0:
                base, connectivity = points, topology
            if points.shape != base.shape or topology != connectivity:
                raise ValueError(f"Evaluated mesh connectivity changed: {values}")
            # Keep one small signature per sample instead of thousands of full meshes.
            signatures[values] = hash(points.tobytes())
            changed = [n for n, x, y in zip(names, initial, values) if x != y]
            if len(changed) == 1:
                distance = float(np.linalg.norm(points-base, axis=1).max())
                response[changed[0]] = max(response[changed[0]], distance)
            warnings += int(bool(report["thin"] or report["overlaps"]))
            print("CASE", json.dumps(dict(values=values, **report)))
    finally:
        for key, v in zip(controls, initial):
            key.value = v
        bpy.context.view_layer.update()
    # A corrective may cancel a control at the saved preset, yet leave other rows active.
    inactive = []
    for i, name in enumerate(names):
        if response[name]:
            continue
        if all(signatures[v] == signatures[v[:i] + (stops[i][0],) + v[i+1:]]
               for v in itertools.product(*stops)):
            inactive.append(name)
    print("SUMMARY", json.dumps(dict(flagged=warnings, max_single_displacement=response,
                                     inactive=inactive)))
    if warnings or inactive:
        raise ValueError("Inspect flagged cases or an unresponsive control; see CASE and SUMMARY")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("object")
    parser.add_argument("keys", nargs="+")
    parser.add_argument("--steps", type=int, default=3)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    run(args.object, args.keys, args.steps)
