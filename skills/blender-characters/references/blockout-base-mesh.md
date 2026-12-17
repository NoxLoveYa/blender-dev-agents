# Blockout and base meshes

Blender 5.3. Style-neutral routes from nothing to a base mesh. Properties and operators below were run headless in
5.3.1 unless marked `(unverified)`.

## 1. Pick the route

| Style / brief | Route | Next |
|---|---|---|
| Low-poly, PSX, game-ready cheap | box-model, mirror, extrude limbs (code or by hand) | `lowpoly-character`, `blender-character-pipeline/references/builder.md` |
| Stylised, cartoon, anime game | block with primitives or Skin modifier, sculpt, retopo | `head-face.md`, `blender-modeling` |
| Realistic | free base mesh or MPFB, sculpt, retopo, bake | `blender-style-realistic/references/character-sculpt.md` |
| Creature, odd anatomy | Skin modifier or voxel blockout | `creatures.md` |
| Many background characters | MPFB, vary sliders, share rig | section 4 |

## 2. Box-model with mirror (low and mid poly)

- Start with a cube or cylinder, delete half, add the Mirror modifier: `o.modifiers.new("Mirror", "MIRROR")`;
  `use_axis[0]` on, `use_clip = True` (keeps centre vertices on the plane), `use_mirror_merge = True`,
  `merge_threshold` (default small, raise a little for chunky meshes), `mirror_object` = the body for a hair or hat that mirrors
  around the body's origin. Properties verified.
- Extrude limbs from the torso ring (E) instead of joining separate tubes; add loops only at joints and silhouette
  changes (Ctrl+R loop cut `(standard keymap, unverified)`).
- Check after each block: `bpy.ops.mesh.remove_doubles()`, `normals_make_consistent()`, Dimensions, triangle count.
- Silhouette first (flat shade, front and 3/4). Stop for owner review when the body and head masses read right.

## 3. Sculpt-first blockouts

- Quad Sphere primitive (new in 5.3): `bpy.ops.mesh.primitive_quad_sphere_add(segments=..., radius=...)`; properties
  `segments, method, radius, calc_uvs`. A cleaner start than a UV sphere for heads (no pole at the nose).
- Voxel remesh: `bpy.ops.object.voxel_remesh()`; size `Mesh.remesh_voxel_size`, default 0.1 m (too coarse for a head).
  Remesh modifier modes: `BLOCKS, SMOOTH, SHARP, VOXEL`.
- Quad remesh: `bpy.ops.object.quadriflow_remesh(target_faces=..., use_mesh_symmetry=True)`.
- Skin modifier for limbs, creatures and stylised bodies: draw a vertex-and-edge skeleton, add `SKIN` then `SUBSURF`.
  Per vertex radius: `me.skin_vertices[0].data[i].radius = (x, y)`; mark the root `use_root = True`. Operators
  `object.skin_root_mark`, `skin_radii_equalize`, `skin_loose_mark_clear`, and `object.skin_armature_create` builds
  an armature from it. A 3-vertex test evaluated to 482 vertices with Subsurf level 2. Modifier properties:
  `branch_smoothing, use_smooth_shade, use_x_symmetry`.
- Primitive helper: the Round Cube primitive from some videos is not in core 5.3 (operator not found). It comes from the
  Extra Mesh Objects extension (id `extra_mesh_objects`, min 4.2; source read, not run in 5.3). Without it use a Cube
  plus Subdivision Surface level 2.

## 4. Base meshes

- **Blender Studio male base mesh** (`realistic_human_base.blend`, CC-BY, from the Heist production): quad-only, A-pose,
  face sets. See `blender-style-realistic/references/character-sculpt.md` for the requirements list.
- **MPFB (MakeHuman for Blender)**: free Blender extension (GPL, version 2.0.18 in 2026, Blender 4.2 or newer),
  Add Mesh and Rigging categories. Builds a complete human (body, face, skin, eyes, hair, clothes, rig, weights) with
  sliders for age, weight, muscle, height and proportions. Assets are CC0 or CC-BY; the extension page says the
  result is yours, including commercial use.
  - Install: Edit > Preferences > Get Extensions, search MPFB `(UI path from the extension page)`.
  - Install the asset pack "MakeHuman system assets" first (MPFB tab > Apply assets > Library settings > Load pack
    from zip file, then restart Blender). Without it the skins, eyes, teeth and proxy meshes are missing.
  - Rig choices include Rigify with IK and FK; works with Mixamo, Unity, Unreal, Godot exports.
  - It is scriptable (script samples in the project's repository) and an MPFB MCP server exists
    (`makehumancommunity/mpfb-mcp`) `(not tried)`.
  - Every character comes from the same base mesh: heads and bodies share topology, which suits crowds and shared
    rigs but not unusual proportions. It is not a photoreal scan library.
  - Check the asset licence of each pack you add (CC0 versus CC-BY credit lines) before shipping.
- Do not import a game character's mesh as the base (licence). Study references measure only (`lowpoly-character`).

## 5. Checks before the next step

- Scale 1.0 and Dimensions equal the height contract. Rotation and scale applied (Ctrl+A) `(standard keymap, unverified)`.
- Mirror and clip working; no vertices crossing the centre plane.
- Poles: none in joints (shoulder, elbow, hip, knee, mouth corners) if the mesh deforms; move them to flat areas.
- No N-gons where the mesh bends. Quads only for sculpting and subdivision.
- Save a numbered copy per step; the owner decides when the blockout is approved.
