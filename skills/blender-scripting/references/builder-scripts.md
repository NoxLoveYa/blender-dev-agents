# Builder scripts

The script is the source; the .blend and the exports are its output. A fresh run must rebuild the same thing, so the owner can change a number and re-run. The skeleton below was extracted from this file and run twice in headless 5.3.1 (once from a factory scene, once on top of its own saved output): both printed `RESULT {'tris': 12, 'digest': 'aad3beeed770'}` and one `Crate` object remained.

## Skeleton (one asset, one file)

```python
# build_crate.py   run: blender -b --factory-startup --python-exit-code 1 -P build_crate.py -- --out ./crate.blend
import bpy, bmesh, sys, hashlib, argparse
P = dict(width=1.0, depth=2.0, height=3.0, name="Crate", collection="GEN_Crate")   # numbers live here

def clean(col_name):                          # remove what the last run made, nothing else
    col = bpy.data.collections.get(col_name)
    if col:
        for ob in list(col.objects):
            me = ob.data
            bpy.data.objects.remove(ob)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
        bpy.data.collections.remove(col)

def build(p):
    clean(p["collection"])
    col = bpy.data.collections.new(p["collection"]); bpy.context.scene.collection.children.link(col)
    me = bpy.data.meshes.new(p["name"])
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(p["width"], p["depth"], p["height"]), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(p["name"], me); col.objects.link(ob)
    return ob

def digest(ob):                               # same numbers -> same hash
    h = hashlib.sha1()
    for v in ob.data.vertices: h.update(("%.5f,%.5f,%.5f;" % tuple(v.co)).encode())
    for f in ob.data.polygons: h.update((",".join(map(str, f.vertices)) + ";").encode())
    return h.hexdigest()[:12]

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(); ap.add_argument("--out"); a = ap.parse_args(argv)
    ob = build(P)
    print("RESULT", {"tris": len(ob.data.loop_triangles), "digest": digest(ob)})
    if a.out:
        bpy.ops.wm.save_as_mainfile(filepath=a.out)
```

## Rules

1. **Numbers at the top** in named tables (sizes in metres, ring tables, palettes as hex, target ranges). Never magic numbers in the middle.
2. **Generated objects live in a `GEN_<asset>` collection**; `clean()` removes only that collection. Hand-made objects, cameras and lights stay.
3. **Deterministic:** iterate sorted data, `random.Random(seed)` with a seed from the table (never the global `random`, never `time`), no timestamps in meshes or textures. Check by hashing vertices and faces twice (above); for images compare pixels, not bytes (Blender writes date and time metadata into PNGs).
4. **One entry point** (`rebuild_all()`) that runs the steps in order and prints one `RESULT` line with the numbers that matter (tris, size, bounds, gaps to the target ranges). The agent reads that line, not the log.
5. **Check inside the script:** `assert` what must be right (size within 1 cm of the plan, engine limits such as Roblox's 20,000 tris per mesh, non-manifold count); a failed assert exits with the `--python-exit-code` number. A style target range (e.g. `tris` 300-800) is only printed in `RESULT` with its gap, never asserted.
6. **Save numbered copies** per step (`<name>_<NN>_<step>.blend`) next to the working file; the build script writes a new copy, never over the owner's file.
7. **No operators when data will do**; if an operator is needed, wrap it in `temp_override` and check its result set.
8. **The generated .blend is disposable**: tell the owner that re-running the script overwrites hand edits to generated objects (put hand-made work in other collections).
9. **A saved scene from an earlier step is reused only when it is newer than the model and the script** (`os.path.getmtime`). A film script that reused it whenever it existed rendered 288 frames of the old model and exited 0. After a run, check the date of every output file.

## Shared kit

Put reusable helpers (ring-table builder, material factory, camera and review-render helpers, measuring functions) in a package next to the scripts:

```
tools/
  kit/__init__.py  kit/mesh_kit.py  kit/measure.py
  build_crate.py   build_barrel.py
```

```python
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # __file__ exists under -P
from kit import mesh_kit
```

Checked headless. Each run is a fresh process, so an edited kit module is always read again: no `importlib.reload`.

Follow the project's own layout if it has one (`tools/`, `scripts/`, `blender/`); the folders above are the default for a new project. Character builders (ring tables, hair shells, rigs) are in `blender-character-pipeline`.

## Rebuild loop

1. Edit the table, not the mesh.
2. Re-run the script: a `RESULT` line with the new numbers.
3. Measure, render the review views and open them (`references/measure-and-check.md`).
4. Keep the digest in the report; if two runs with the same numbers differ, the script is not deterministic: find the cause before building on it.
