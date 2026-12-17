---
name: character-to-godot
description: "Get a rigged low-poly character and its rigid props from Blender into Godot 4: file layout, the headless runtime glTF check (scale, +Z front, bones, sockets, weights, blend shapes, materials, poses) without touching the open editor, socket mounts with BoneAttachment3D and the YXZ Euler trap, Nearest textures and import settings, face-texture swaps, driving fit shape keys, release-build inclusion. Use after blender-character-pipeline exports a character for a Godot project."
metadata:
  opencode/autoinvoke: false
---

# Character → Godot 4

## Files

`export/characters/<char>.glb` (armature + skinned meshes + single-frame pose animations), `export/hats/hat_<name>.glb`, `export/back/back_<name>.glb`, `export/rods/rod_<name>.glb` (rigid, origin at the attach point, identity), textures in `export/textures/` and `export/faces/`. Art-source folders (refs, blockout, scripts, blender, renders) carry a `.gdignore`; the `export/` folder does not, so the editor imports it and the release build packs it.

## Orientation and scale

Blender −Y front, Z up → glTF Y up, **+Z front** = Godot's `Vector3.MODEL_FRONT`. Use `look_at(target, Vector3.UP, true)` to face a target with a model that fronts +Z. Feet at y = 0; height as the capsule (1.6 m). The whole skinned set is taller than the body when the hair rises above the skull with the tuck key at 0; check the body mesh alone.

## Verify headless, never against the open editor

The owner's editor may be open on the project: never run `--import` or `--editor` against that checkout (a concurrent import can corrupt its `.godot` cache). Load the files at runtime instead:

```gdscript
var doc := GLTFDocument.new()
var state := GLTFState.new()
var err := doc.append_from_file(path, state)
var root := doc.generate_scene(state)
```

Run `godot --headless --path <project> -s res://<path>/check_<char>_glb.gd` (a `-s` script loads even from a `.gdignore`d folder), queued on the machine's job queue, with a time cap. Print PASS / FAIL lines and `quit(1 if fails > 0 else 0)`. Check:

- loads with error 0; one Skeleton3D; every expected bone by name; parents match Blender;
- global rest heads and axes = Blender values converted to Y-up (x, z, −y) within 1 mm (read them from the exporter's reference JSON);
- socket bones present and placed; each prop on its socket with its mount lands where Blender has it (8 bound corners);
- each MeshInstance3D skinned, rest = bind pose, ≤ 4 weights normalised, tris per mesh = Blender;
- material names and albedo texture sizes; `texture_filter` (runtime glTF loads give NEAREST_WITH_MIPMAPS from the sampler);
- blend shapes present with data (vertices that move, max offset) and default weight;
- animations present, each pose's bone heads = Blender within 2 mm;
- feet at y = 0, body height, faces +Z (FaceSocket z > Head z, FaceSocket +Y along +Z).

The editor imports new `.glb` files when its window regains focus. Its first import extracts embedded textures next to each `.glb` (new untracked files). Enabling the Godot MCP editor plugin lets an agent drive the editor instead.

## Socket mounts (BoneAttachment3D child `rotation_degrees`, Godot YXZ)

Measure them in Godot, not from Blender Euler numbers: Blender's `to_euler("YXZ")` is Rz·Rx·Ry while Godot's YXZ is Ry·Rx·Rz, so the same letters give different angles. Mira's: HatSocket (0, 0, 0); FaceSocket (−90, 180, 0); BackSocket (90, 0, 0); RodSocket (0, 0, 0); NameplateAnchor (0, 0, 0).

## Import and materials

- Textures: `compress/mode=0` (Lossless), `detect_3d/compress_to=0` (otherwise the editor switches a texture used in 3D to VRAM-compressed with mipmaps), no mipmaps on faces. Nearest is a material setting in Godot 4: `texture_filter = TEXTURE_FILTER_NEAREST` (or the project default).
- Materials: unshaded (or very soft lit), one external material per `M_` name so re-imports keep it.
- Pose animations: enable `animation/import_rest_as_RESET`, or call `reset_bone_poses()` before `play()`, because single-frame poses carry only the tracks that move.

## Modular characters (slots on one skeleton)

- Build one `Skeleton3D` from the body glb; for every other skinned part, re-parent its `MeshInstance3D`s under that
  skeleton and bind by bone name (all parts export the same armature with identical rests). Rigid items go on
  `BoneAttachment3D` sockets as above.
- One character shader shared by every player: `albedo_tex` (shade map) + `mask_tex`, per-instance `tint_1..3` and a
  `hide_mask` bitfield; `c = tex * mix(1, tint_k / neutral_k, mask_k)` with a per-material `neutral` vec3 from the catalogue channels (keeps painted highlights on dark colours);
  hidden body regions collapse in `vertex()` by reading the region id from `UV2.x`. Instance uniforms keep meshes and
  materials shared, so 16 players cost no extra materials.
- The face surface binds the face strip and its skin mask with `tint_1` = skin; expressions swap the face texture.
- A character look (part id per slot + colours) is a small dictionary (≤ 1 KB) sent once on join; every client
  sanitises it against the catalogue and falls back to the slot default for unknown ids. Never let a remote look
  crash or allocate per frame.
- Keep material caches keyed by texture, not just by name (two exports can share a material name with different
  atlases).

## Runtime hooks

- Face expressions: duplicate the face material per player and set its albedo (and emission, if kept) to `face_<char>_<expr>.png`.
- Fit shape keys: `set_blend_shape_value(find_blend_shape_by_name("hair_tuck"), 1.0)` when HatSocket holds a hat, same for `hair_pack` and BackSocket; show / hide the skinned straps with the pack.
- Hats, packs and rods go on `BoneAttachment3D` nodes at the sockets with the mounts above; the fishing line starts at the rod's `LineTip`.
