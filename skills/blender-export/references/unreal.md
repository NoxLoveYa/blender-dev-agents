# Unreal Engine 5 (Blender side)

From Epic's FBX Static Mesh and FBX Skeletal Mesh pipeline pages (read 2026-12) and forum threads; Blender parameters from 5.3.1 tests. The forums disagree on forward axis and scale, so the rule is: **export a 1 m cube and a small rig first and read the numbers in the engine.**

## Blender settings

```python
bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH', 'EMPTY'},
    apply_scale_options='FBX_SCALE_UNITS', global_scale=1.0, axis_forward='-Z', axis_up='Y',
    use_triangles=True, mesh_smooth_type='FACE', add_leaf_bones=False, use_armature_deform_only=True,
    bake_anim=False, path_mode='COPY', embed_textures=True)
```

- Forum summary: most guides use Up Z or Blender's defaults; one says X forward, another -Y forward with Z up for a skeletal mesh; none is official. Epic's pages give no Blender values. Start with the defaults above and change only if the mesh arrives rotated.
- Scale: UE works in centimetres. `FBX_SCALE_UNITS` writes unit factor 100 and node scale 1 (`fbx.md`); UE5's import dialog has **Convert Scene** and **Convert Scene Unit** options (named in forum answers). Expect 100 UE units for a 1 m cube; if not, fix the import options, not the object scale.
- Epic: the import pipeline uses **FBX 2020.2**; a different FBX version can cause incompatibilities. Blender writes its own FBX; if import fails, re-export with fewer options (no custom properties, no `bake_space_transform`).
- Meshes must be **triangulated**: model in tris, add a Triangulate modifier (`quad_method` `BEAUTY`, `ngon_method`), or let the exporter or importer do it (`use_triangles`); Epic ranks manual triangulation best and says automatic triangulation can give bad results (and random smoothing with FBX-triangulated meshes).

## Static meshes

- Pivot: the origin of the mesh in Blender is the pivot; place objects at the origin, usually at a corner for grid snapping.
- Collision: extra meshes named `UBX_<Mesh>_##` (box), `UCP_<Mesh>_##` (capsule), `USP_<Mesh>_##` (sphere), `UCX_<Mesh>_##` (convex hull); `<Mesh>` must equal the render mesh name (`Tree_01` and `UCX_Tree_01_00`). Boxes, capsules and spheres must stay primitive. Only the first mesh's collision imports when one FBX holds several meshes with custom collision.
- Sockets: empties named `SOCKET_<Mesh>_##`; only a single-mesh FBX can import sockets.
- LODs: aligned meshes with the same pivot; import with **Import LODs** on. Naming `_LOD0`, `_LOD1` follows the usual UE convention `(suffix from memory; the Epic page describes the LOD import without naming it)`.
- Materials: slot order is import order; textures import for colour and normal only, so reconnect other maps in the engine.
- Vertex colours: one set exports without setup.

## Skeletal meshes

- One skeleton, any number of skinned meshes (multi-part, modular characters), each with its own LODs. The pivot is the **root bone**; keep it at 0, 0, 0 and upright.
- Deform bones only, no leaf bones, scale 1, T or A pose. Weights: up to 4 influences per vertex is the safe target; UE's own limit is engine-settings dependent `(not re-checked)`.
- **One animation per FBX** is what Epic's page states: export a clip per file (`blender-animation/references/game-export.md`, scene range matched to the clip).
- Morph targets come from shape keys; Epic has a separate FBX morph target page.
- Mixamo or UE Mannequin skeletons: retarget in UE with the IK Retargeter, or rename bones in Blender to the Mannequin names before export.

## Naming prefixes (convention)

`SM_` static mesh, `SK_` skeletal mesh, `M_` material, `T_` texture, `A_` or `AS_` animation `(community convention)`. Name the Blender objects like the asset and drop `.001` suffixes.

## glTF

Recent UE5 versions import glTF through Interchange `(not verified here)`; for skeletal characters FBX remains the documented path.

## Nanite and big meshes

Nanite is a per-asset checkbox on static meshes in the engine; Blender's job is a clean high-poly triangulated mesh with UVs and unit-correct size `(engine feature from memory)`.

## Checks

1. 1 m cube = 100 UE units, upright, facing as expected.
2. Rig: skeleton bone count and names; no `_end` bones.
3. Collision shows in the Static Mesh Editor (Collision > Show Simple Collision).
4. Verify the file headless first (`verify.md`).

## Traps

- Epic's dialog warns multiple UVs, multiple smoothing groups and bad triangulation mismatch Blender's view of the mesh.
- `Convert Scene` on with Blender axes already rotated double-rotates; change one side only.
- Leaf bones (`add_leaf_bones=True`, the default) appear as extra skeleton bones.
