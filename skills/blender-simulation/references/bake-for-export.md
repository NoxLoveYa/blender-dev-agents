# Bake every simulation for export

Checked headless on 5.3.1 unless marked. glTF carries object transforms, pose bones and shape-key values only: physics, cloth, modifiers and live simulation zones are not exported (`blender-export/references/render-vs-game.md`). Render target: nothing to bake.

| What | Bake to | Cost | Engine |
|---|---|---|---|
| Spring or jiggle bones, tails | keys on the bones (`spring-bones.md`) | tiny | any |
| Rigid bodies | keys on the objects (`rigid-body.md`) | tiny | any |
| Small cloth, soft body (up to about 100 vertices, 30 frames) | one shape key per frame | morph targets: 96 vertices x 24 frames = 197 KB glb | glTF engines |
| Larger cloth or fluid mesh, fixed topology | Alembic | big file | Unreal Geometry Cache |
| Large cloth, flags, vertex-heavy effects | vertex animation texture (VAT) | one float image | engine vertex shader |
| Particles, fire, smoke | flipbook sprite sheet `(not run)` | image | sprite shader |
| Geometry-nodes simulation zone | bake the zone, then per frame: realize, apply a copy, then one of the rows above `(not run)` | varies | |

## Shape key per frame (checked)

Evaluate the live cloth each frame into a copy of the mesh without the modifier, then key each shape for its frame:

```python
def evaluated_points(ob):
    dg = bpy.context.evaluated_depsgraph_get(); m = ob.evaluated_get(dg).to_mesh()
    pts = [v.co.copy() for v in m.vertices]; ob.evaluated_get(dg).to_mesh_clear(); return pts

frames = list(range(1, 25)); pts = {}
for f in frames:
    sc.frame_set(f); bpy.context.view_layer.update(); pts[f] = evaluated_points(cape)
exp = bpy.data.objects.new("CapeBaked", cape.data.copy()); sc.collection.objects.link(exp)     # no Cloth modifier on the copy
exp.shape_key_add(name="Basis", from_mix=False)
for f in frames:
    k = exp.shape_key_add(name="f%02d" % f, from_mix=False)
    for i, p in enumerate(pts[f]): k.data[i].co = p
    kb = exp.data.shape_keys.key_blocks["f%02d" % f]
    for fr, val in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
        if 1 <= fr <= 24: kb.value = val; kb.keyframe_insert("value", frame=fr)
```

The copy equalled the cloth at frame 5 (difference 0.000000 m) and frame 5 read one key at 1.0. The three-key triangle cross-fades neighbouring frames. Parent the copy like the original. glTF with `export_morph=True` wrote 24 morph targets and a `weights` channel. Many targets cost memory fast: beyond a small mesh use Alembic or VAT.

## Alembic (checked)

```python
bpy.ops.wm.alembic_export(filepath=abc, start=1, end=24, selected=True, flatten=True, export_hair=False)
bpy.ops.wm.alembic_import(filepath=abc, set_frame_range=False)    # adds a mesh with a MESH_SEQUENCE_CACHE modifier
```

The re-imported frame 12 matched the cloth (world difference 0.00000 m). Select only the simulated object and keep its topology fixed. Keep `global_scale` at 1.0 on export; on import `always_add_cache_reader=True` also adds the cache modifier to static objects so a later reload updates them (manual 5.3; both parameters checked). Caches written with the pre-5.0 LZO or LZMA compression need a re-bake (`cloth-on-characters.md`). Unreal reads it as a Geometry Cache `(Epic and a third-party tutorial, not run here)`. The `MeshCacheModifier` formats are `MDD` and `PC2`, but 5.3 has no MDD or PC2 export operator (`bpy.ops.export_shape` is empty): use Alembic.

## Vertex animation texture (own writer, checked)

One row per frame, one pixel per vertex, RGB = offset from the rest position in metres. A float EXR keeps it exactly; an 8-bit PNG needs the range stored as a scale.

```python
nv, nf = len(rest), len(frames)
img = bpy.data.images.new("cape_vat", width=nv, height=nf, alpha=True, float_buffer=True)
img.colorspace_settings.name = 'Non-Color'
px = []
for f in frames:
    for i in range(nv):
        d = pts[f][i] - rest[i]; px += [d.x, d.y, d.z, 1.0]
img.pixels.foreach_set(px); img.file_format = 'OPEN_EXR'; img.filepath_raw = exr; img.save()
```

Read back: vertex 40 at frame 12 differed by 0.000000 m; the offsets ranged x -0.218 to 0.045, y -0.135 to 0.594, z -0.006 to 0.208. The vertex shader that reads the texture is engine work `(unverified)`: sample row = frame / fps x speed, column = vertex index (store it in UV2 or read `VERTEX_ID`), add the offset to the vertex. Normals need their own texture for correct light. Ready-made add-ons exist (OpenVAT, Game Tools, Niagara baker: names from research, `(not run)`); they require the dynamics baked first.

## Order and checks

1. Bake the cache (`ptcache.bake`) or run the spring baker; confirm a jump replays the same numbers.
2. Convert with one row above; name the action or file after the clip (`blender-animation` rule 2).
3. Remove the live modifiers from the export copy; export; re-import and compare one frame (`blender-export/references/verify.md`).
4. Test in the engine at the target frame rate; judge the loop there.

## Learn more

- *Baking Physics*, Blender manual, https://docs.blender.org/manual/en/latest/physics/baking.html, reference, free.
- *Simulation Zone*, Blender manual, https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/simulation/simulation_zone.html, reference, free.
