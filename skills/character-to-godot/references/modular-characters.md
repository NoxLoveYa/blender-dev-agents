# Modular characters in Godot (slots on one skeleton)

- Build one `Skeleton3D` from the body glb; for every other skinned part, re-parent its `MeshInstance3D`s under that
  skeleton and bind by bone name (all parts export the same armature with identical rests). Rigid items go on
  `BoneAttachment3D` sockets (see `character-to-godot`).
- One character shader shared by every player: `albedo_tex` (shade map) + `mask_tex`, per-instance `tint_1..3` and a
  `hide_mask` bitfield; `c = tex * mix(1, tint_k / neutral_k, mask_k)` with a per-material `neutral` vec3 from the catalogue channels (keeps painted highlights on dark colours);
  hidden body regions collapse in `vertex()` by reading the region id from `UV2.x`. Instance uniforms keep meshes and
  materials shared, so 16 players cost no extra materials.
- The face surface binds the face strip and its skin mask with `tint_1` = skin; expressions swap the face texture.
- A character look (part id per slot + colours) is a small dictionary (<= 1 KB) sent once on join; every client
  sanitises it against the catalogue and falls back to the slot default for unknown ids. Never let a remote look
  crash or allocate per frame.
- Keep material caches keyed by texture, not just by name (two exports can share a material name with different
  atlases).
