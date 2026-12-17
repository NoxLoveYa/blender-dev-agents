# LODs and collision meshes

Scripts run on 5.3.1 (LOD chain 960 -> 480 / 240 / 96 triangles; convex hull of the lowest LOD). Engine rules from the Godot docs, Epic's FBX static mesh page and the Unity manual.

## LOD chain (script)

```python
import bpy

def make_lod(src, ratio, level):
    m = src.modifiers.new("LOD", 'DECIMATE'); m.ratio = ratio        # decimate_type COLLAPSE (default), UNSUBDIV, DISSOLVE
    dg = bpy.context.evaluated_depsgraph_get()                      # get it AFTER adding the modifier
    mesh = bpy.data.meshes.new_from_object(src.evaluated_get(dg))
    src.modifiers.remove(m)
    lod = bpy.data.objects.new(f"{src.name}_LOD{level}", mesh)
    for c in src.users_collection: c.objects.link(lod)
    lod.matrix_world = src.matrix_world
    return lod

lods = [make_lod(rock, r, i + 1) for i, r in enumerate((0.5, 0.25, 0.1))]
```

A depsgraph fetched before the modifier existed returned the full 960 triangles (the first run did exactly that). Materials and the UV layer were kept on all LODs. Collapse decimation damages UV seams and hard edges on stylised meshes: for low-poly art hand-model LOD1 or use `UNSUBDIV` or `DISSOLVE` (planar, angle limit).

Targets (starting values, ours; recommendations, not caps): LOD0 100 percent, LOD1 50, LOD2 25, LOD3 10 or an impostor. Characters: LOD0 as designed, LOD1 about 50 percent with fewer weights and no face detail.

## Engines

| Engine | LOD naming and use |
|---|---|
| Godot | Import option generates LODs automatically for meshes `(from memory, 4.x import dock)`; no suffix needed |
| Unity | `Name_LOD0`, `Name_LOD1` ... in one FBX builds a LOD Group on import (engine limit: 8 levels), or Generate Mesh LODs in the Model tab (Unity 6) |
| Unreal | Align all LODs at the same pivot, import with Import LODs on; skeletal LODs import in Persona > LOD Settings > LOD Import. Each LOD may use fewer materials. UE also auto-generates LODs |
| Roblox | Studio generates render LODs from `RenderFidelity` `(from memory)`; engine limit: 20,000 triangles per mesh |
| Web | One glb per LOD or load by distance in code; aim LOD0 at the target range |

## Collision meshes

Build a simple convex hull from the lowest LOD:

```python
import bmesh
def convex_collider(hull_src, target, prefix="UCX_", index=0):
    """Hull of hull_src named for the render mesh `target`: UCX_<target>_00 (Unreal naming)."""
    bm = bmesh.new(); bm.from_mesh(hull_src.data)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    name = f"{prefix}{target.name}_{index:02d}"
    mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
    o = bpy.data.objects.new(name, mesh)
    for c in target.users_collection: c.objects.link(o)
    o.matrix_world = target.matrix_world
    return o
col = convex_collider(lods[-1], rock)   # hull of the lowest LOD: the hull of the full 960-triangle sphere had 1,408 faces
```

Keep each hull under about 64 triangles `(our target)`; split a concave object into several convex pieces with gaps between them (Epic: hulls should not intersect).

| Engine | Naming | Notes |
|---|---|---|
| Godot | `Name-col`, `-convcol` on the mesh itself, or a separate `Name-colonly` / `-convcolonly` mesh | `-colonly` removes the mesh and makes a StaticBody3D; prefer primitive shapes in the editor for dynamic bodies |
| Unreal | `UBX_Name_00`, `UCP_`, `USP_`, `UCX_` in the same FBX | `Name` equals the render mesh name; primitives stay un-deformed; single-mesh FBX for sockets |
| Unity | no suffixes | Generate Colliders for static meshes, or add collider components; Read/Write is required on meshes used as Mesh Colliders |
| Roblox | none | `CollisionFidelity` property in Studio |
| glTF generic | none | Export a separate low-poly mesh and wire it in code |

## Pivots and origins

- The object origin is the engine pivot (Unreal pivots at the origin; skeletal meshes at the root bone). Set it deliberately: `bpy.ops.object.origin_set(type='ORIGIN_CURSOR')` after placing the 3D cursor, or `type='ORIGIN_GEOMETRY'`, `center='BOUNDS'`; apply transforms with `bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`.
- Props held by a character: origin at the grip (`blender-character-pipeline/references/props-keys-checks.md`).
- Modular kit pieces: origin at a corner or the centre of the snapping edge so pieces snap on the grid.

## Checks

1. Triangle counts per LOD printed next to the target ranges (a gap is stated, not a failure); engine limits (Roblox 20,000 per mesh) respected.
2. Colliders hidden from render (keep them in an excluded collection or name them so the engine strips them); do not export them for engines that ignore the naming.
3. Re-import and compare (`verify.md`).
