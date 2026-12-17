# Roblox (Blender side)

Facts from Roblox Creator Hub pages read in 2026-12 (modeling specifications, export settings); re-check the specification pages before publishing. Character rules, R15 bodies, cages, accessories and Tools: `character-to-roblox`. Verified numbers come from our tests on 5.3.1.

## FBX settings (Roblox page, then tested)

1. File > Export > FBX. Path Mode **Copy**, **Embed Textures** on (`path_mode='COPY'`, `embed_textures=True`).
2. Transform > Apply Scalings **FBX Unit Scale** (`apply_scale_options='FBX_SCALE_UNITS'`). Leave `global_scale` 1.0: the test wrote node scale 0.01 for `global_scale` 0.01 with this option (a 1 cm cube), so the page's screenshot caption "Scale .01" only fits other scaling options `(not tested in Studio)`.
3. Armature > **Add Leaf Bones** off (`add_leaf_bones=False`).
4. **Bake Animation** off unless the asset has keyframes (walk cycle, facial) (`bake_anim`).
5. Axes: Blender defaults `-Z` forward, `Y` up (`character-to-roblox` says Roblox characters face +Z and stand on +Y; export a test and compare).
6. If scaling is still wrong on import, see Roblox's "Blender FBX scaling" page; test with a 1 m cube.

```python
bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
    apply_scale_options='FBX_SCALE_UNITS', add_leaf_bones=False, bake_anim=False,
    path_mode='COPY', embed_textures=True, axis_forward='-Z', axis_up='Y')
```

glTF: Studio also imports `.gltf` / `.glb` with rigs, skinning, animation and cages; each primitive becomes a child MeshPart (`character-to-roblox`). `export_def_bones=True`, `export_yup=True`, `export_influence_nb=4`.

## Geometry and rig rules (Roblox specifications)

- **At most 20,000 triangles per mesh** (engine limit: warn before, offer a split or LOD); avatar items have their own limits.
- **Watertight:** no holes or open backfaces; **no n-gons** (quads where possible); no zero-thickness meshes.
- Rigging: all bones **frozen** (scale 1, 1, 1; rotation 0, 0, 0); root bone at **0, 0, 0**; **at most 4 influences** (engine limit); **no influence on the Root bone**; keep weights symmetric.
- **One animation track per export** (FBX): one clip per file, so export per clip (`blender-animation/references/game-export.md`).
- Cages: `<Mesh>_InnerCage`, `<Mesh>_OuterCage` named after the primary mesh; never delete cage vertices or change their UVs.

## Textures and materials

- Roblox supports colour textures and PBR (`SurfaceAppearance`); pixel-sharp look needs `ResamplerMode = Pixelated` (`character-to-roblox`). One material per mesh: split meshes by material.
- Base colour only exports as a texture reference; embed with `COPY` + `embed_textures`.

## Collision and LODs

- `MeshPart.CollisionFidelity` (Default, Hull, Box, PreciseConvexDecomposition) is set in Studio, not from Blender names `(engine side, from memory)`.
- Roblox generates render LODs from `RenderFidelity` in Studio `(from memory)`; Blender only needs one clean mesh. Stay below the 20,000-triangle engine limit rather than shipping hand-made LODs.

## Checks

1. Run `check_rig` (`blender-rigging/references/game-rig-checklist.md`).
2. Export, re-import headless (`verify.md`): bones, weights, triangles per mesh below 20,000.
3. Import in Studio with the Avatar Importer or the 3D Importer; compare size against a 1 m cube.

## Traps

- Default FBX scaling imports huge; use `FBX_SCALE_UNITS`.
- Weights on Root fail validation; transforms not frozen fail validation.
- Several animations in one FBX: only a single track is supported.
- n-gons and open meshes fail validation even for plain MeshParts.
