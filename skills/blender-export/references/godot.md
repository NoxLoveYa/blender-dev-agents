# Godot 4 (Blender side)

Godot recommends glTF 2.0 (Godot docs, 4.8 pages read). Engine import, runtime checks and socket mounts live in `character-to-godot`. Settings names below are from the 5.3.1 exporter.

## Route

| Route | How | When |
|---|---|---|
| `.glb` export (default) | `gltf.md` one-asset script; copy into the project | Everything, CI, shared teams |
| `.blend` in the project | Godot calls Blender's glTF exporter on import (Blender 3.0+, 3.5+ advised; use the blender.org build, set Editor Settings > Filesystem > Import > Blender > Blender Path) | Quick iteration; every team member needs Blender; unavailable in the Android and web editors |
| FBX | Imports with ufbx since 4.3 (older files may still use FBX2glTF) | Only when glTF is not possible |

Godot reads the same glTF as everyone else: Y-up, front = +Z (`export_yup=True`), metres, so Blender scale 1 and unit scale 1.0 are enough. No Apply Scalings step exists.

## Export settings that matter

- `export_def_bones=True` (UI Data > Armature > Export Deformation Bones Only) is Godot's documented setting **when the mesh has shape keys**: exporting non-deforming bones then leads to incorrect shading. It also removes control bones (see Traps for sockets).
- Backface culling: Blender's default (`mat.use_backface_culling = False`) exports `doubleSided: true`, and Godot imports the material with cull mode Disabled, which costs performance. Turn culling on in the material for solid meshes (tested effect: `doubleSided` disappears).
- `export_morph=True` for blend shapes; `export_animation_mode='NLA_TRACKS'` or `'ACTIONS'` for clips (`blender-animation/references/game-export.md`).
- `export_image_format='AUTO'`; Godot compresses textures itself (VRAM compression in the import dock), so PNG in the glb is fine.
- Vertex colours: `export_vertex_color='ACTIVE'` or `MATERIAL`; add the `-vcol` suffix to the material name so Godot enables the albedo-from-vertex-colour flags.

## Name suffixes (Godot reads them from node and clip names)

Separators `-`, `$` or `_`, case-insensitive; opt out with the import options `nodes/use_node_type_suffixes` or `nodes/use_name_suffixes`.

| Suffix | Effect |
|---|---|
| `-col` | Adds a trimesh static body from the mesh (visual stays) |
| `-convcol` | Convex collision shape |
| `-colonly` | Removes the mesh and creates a StaticBody3D collision (trimesh) |
| `-convcolonly` | Same with a convex shape (convex decomposition) |
| `-occ`, `-occonly` | Occluder (kept or replacing the mesh) |
| `-navmesh` | Navigation mesh; the mesh is removed |
| `-noimp` | Node or animation dropped on import |
| `-rigid`, `-vehicle`, `-wheel` | RigidBody3D, VehicleBody3D, VehicleWheel3D |
| `loop`, `cycle` at the start or end of a **clip name** | Loop flag set; no hyphen needed. In Blender name the NLA action `walk-loop` |
| `-alpha` on a **material** | Alpha transparency mode |
| `-vcol` on a **material** | Vertex colour as albedo (sRGB) |

For collision, add the helper mesh to the same collection: `crate` plus `crate-convcolonly` (a low-poly convex mesh). Primitive shapes are cheaper than trimesh: build them in Godot when a box or capsule will do. See `lods-collision.md`.

## Rigs and sockets

- Humanoid bone names for Godot's retargeting (`SkeletonProfileHumanoid`): `Hips`, `Spine`, `Chest`, `UpperChest`, `Neck`, `Head`, `LeftShoulder`, `LeftUpperArm`, `LeftLowerArm`, `LeftHand`, `LeftUpperLeg`, `LeftLowerLeg`, `LeftFoot`, `LeftToes` (pipeline names used in `blender-character-pipeline/references/rig-as-code.md`); engine-side BoneMap can also map other names.
- Sockets: a non-deform child bone exported with `export_def_bones=False` (so deform-only is off), or a named empty (an empty becomes a `Node3D` in glTF; the `-colonly` empty shapes apply to Collada only).
- Single-frame pose actions only carry moving tracks; see `character-to-godot` for `import_rest_as_RESET`.

## Checks

1. Export, then verify headless (`verify.md`) and load in Godot with the runtime glTF check in `character-to-godot` (never `--import` against an open editor).
2. 1 m cube = 1 unit; character feet on y = 0.
3. Clip names with `loop` show Loop on in the Animation panel; blend shapes list under the MeshInstance3D.

## Traps

- A `.blend` in the project with Blender missing: the file shows "no importer"; set the path or export glb.
- Leave `export_yup=True`; a Z-up glb arrives lying on its back.
- Non-deform socket bones plus blend shapes: Godot's docs warn of incorrect shading. Our character pipeline exports with `export_def_bones=False` for the sockets and checked the blend shapes in Godot (`character-to-godot`); still compare normals of shape-keyed meshes in the engine, and use empties for sockets if they look wrong.
- Material names must be unique per look; Godot keys external materials by name.
