# Verify after export

Re-import the exported file in a fresh headless Blender and compare numbers with the source. Ran on 5.3.1 against a skinned test export (`Body`, 4 bones, 892 triangles, clip 1 to 24).

## Run

```powershell
& $B -b --factory-startup --python-exit-code 1 --python verify_export.py -- path\to\asset.glb
```

`$B` is the Blender executable (`BLENDER_EXE`, `blender` on PATH, or the OS default: `blender-scripting/references/headless.md`).

The script lives in your own temp or tools folder, never in the repo. For FBX swap the import operator (`bpy.ops.import_scene.fbx`).

## `verify_export.py` (tested)

```python
import bpy, sys, mathutils
path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)                       # FBX: bpy.ops.import_scene.fbx(filepath=path)
skip = lambda o: any(c.name == "glTF_not_exported" for c in o.users_collection)   # importer's bone-shape helper
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not skip(o)]
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
for a in arms: a.data.pose_position = 'REST'                    # bounds of the bind pose, not of frame 1
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
tris, lo, hi = 0, mathutils.Vector((1e9,) * 3), mathutils.Vector((-1e9,) * 3)
for m in meshes:
    me = m.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles)
    for v in me.vertices:
        w = m.matrix_world @ v.co
        lo = mathutils.Vector(map(min, lo, w)); hi = mathutils.Vector(map(max, hi, w))
    m.evaluated_get(dg).to_mesh_clear()
print("VERIFY meshes", [m.name for m in meshes], "tris", tris)
print("VERIFY bounds", tuple(round(x, 3) for x in lo), tuple(round(x, 3) for x in hi), "(Blender Z-up)")
for a in arms:
    print("VERIFY armature", a.name, "bones", len(a.data.bones), "roots", [b.name for b in a.data.bones if b.parent is None],
          "scale", tuple(round(s, 3) for s in a.matrix_world.to_scale()))
for m in meshes:
    worst = max((len([g for g in v.groups if g.weight > 1e-4]) for v in m.data.vertices), default=0)
    loose = sum(not any(g.weight > 1e-4 for g in v.groups) for v in m.data.vertices) if arms else 0
    print("VERIFY", m.name, "groups", len(m.vertex_groups), "max influences", worst, "unweighted", loose,
          "shape keys", [k.name for k in m.data.shape_keys.key_blocks] if m.data.shape_keys else [])
fps = bpy.context.scene.render.fps
for act in bpy.data.actions:
    print("VERIFY action", act.name, tuple(act.frame_range), round((act.frame_range[1] - act.frame_range[0]) / fps, 3), "s",
          [s.identifier for s in act.slots])
```

Output from the test: `meshes ['Body'] tris 892`, bounds `(-0.3, -0.3, 0.0)` to `(0.3, 0.3, 1.6)`, armature `bones 4 roots ['hips']`, `max influences 4`, action `walk-loop (1.0, 24.0) 0.958 s`. glTF stores seconds, not a frame rate: the fresh scene's fps (24) turns frames into the seconds printed, so set `scene.render.fps` to your game's rate before reading them.

## What to compare

| Check | Source | Pass |
|---|---|---|
| Triangle count | Blender before export (`Triangulate` evaluated) | equal or within vertex-split noise (count triangles, not vertices: seams and hard edges split vertices) |
| Bounds | Source dimensions | height and width equal within 1 mm; feet at z = 0 |
| Bones | Deform bones only (`export_def_bones`) | count equals deform count (plus root if kept); no `ik_`, `pole_`, `MCH-` |
| Influences | `check_rig` | at most 4 per vertex (engine limit); 0 unweighted on skinned meshes |
| Clips | Action list | every expected name present, ranges and seconds as set |
| Shape keys | Source key names | all present |
| Materials | material names and texture sizes | as expected; no placeholder materials |
| Root | armature scale 1, root at origin | yes |

Write the numbers to a reference JSON next to the export (bone heads in Y-up, tris per object) so the **engine-side** check can compare the same file: `blender-character-pipeline/references/export.md`, `character-to-godot` for the Godot runtime check.

## Traps

- Importing into the authoring scene: always start from `read_factory_settings(use_empty=True)`.
- The glTF importer adds `glTF_not_exported` with an `Icosphere`; `bpy.ops.import_scene.gltf(filepath=..., disable_bone_shape=True)` skips it.
- A rig imported at a frame other than 1 reports a posed mesh: set `pose_position = 'REST'` first, as above.
- FBX takes are named `<object>|<action>` after import; strip the prefix before comparing names.
- Vertex counts are never equal after export; compare triangles.
