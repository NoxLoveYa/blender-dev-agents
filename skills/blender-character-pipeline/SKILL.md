---
name: blender-character-pipeline
description: "Build a low-poly game character in headless Blender as reproducible code: a ring-table builder (box-modelled torso, extruded limbs, mirror), head and hair-shell generators, props with socket origins, procedural straight-strip UVs and a layered pixel painter, fit shape keys with settle loops, a rig with procedural weights and sockets, crossing checks, review renders, glTF / FBX export, and handing the scene to the owner for hand edits. Blender 5.x quirks included. Use when an agent models, textures, rigs or exports a character or wearable in Blender, for Godot or Roblox."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Blender character pipeline (code-built, headless)

Everything is code: a fresh run of the pipeline rebuilds the meshes, UVs, textures, shape keys, rig and weights byte-identically. Hand edits are only for the very end, by the owner. What it should look like comes from the owner's reference (measure it: `blender-characters/references/measure-reference.md`); engine export settings from `blender-export`.

## Rules

0. **The body is one closed mesh in plain skin colour, hands and feet included; every garment is its own object** (`blender-characters/references/clothing.md` section 0). Assert 0 open edges in the build script.
1. **Builder scripts own the meshes.** Numbers live in named tables at the top (rings, offsets, palette hexes); every rebuild replaces the objects. Never hand-edit a generated mesh, or the next rebuild erases it.
2. **Pipeline order:** `build(body+head)` -> garments, each its own object -> `build_hair()` -> `build_props()` (pack, settle hair, hat, settle again) -> `uv_paint()` -> `build_rig()`. One entry point (`rebuild_all()`, `rebuild_rigged()`) runs it. Rig and weights are code too, because a rebuild drops weights.
3. **Deterministic:** sort faces, fix seeds, no time stamps in data; two rebuilds give identical mesh hashes and PNG bytes. Check it each step. If only the bytes differ, compare sorted vertices, faces and pixels: storage order can change.
4. **Shape before paint:** no UVs or texture until the clay sheet passes from the side, 3/4 and top.
5. **Check numbers every round:** tris per object and slot, crossing counts (self, between objects, per shape-key state, per pose), landmark measurements. A visual check alone misses hidden crossings and drift.
6. **Study refs never enter the work file.** Measure reference models in a headless Blender run or a separate `study.blend`.
7. **Save a numbered copy per step** (`<name>_<NN>_<step>.blend`) next to the working file, back up the scripts before a big pass, and commit after each approved step.
8. **Hand-off:** when the owner wants to hand-edit, tidy the scene (see `references/scene-and-handoff.md`) and warn them that running the build scripts overwrites their edits.

## Routing

| Task | Load |
|---|---|
| Ring-table builder, extrusion, mirror, head join, hair shell, Blender 5 bmesh quirk | `references/builder.md` |
| Straight-strip UVs, face UV unmirror, layered painter, atlases, texel checks | `references/uv-and-paint.md` |
| Props with socket origins, fit shape keys (hair_tuck / hair_pack), settle loops, crossing checks | `references/props-keys-checks.md` |
| Armature as code, procedural weights, sockets, test poses, limits of linear skinning | `references/rig-as-code.md` |
| glTF and FBX export settings, prop export, verification | `references/export.md` |
| Splitting the finished character into slot glbs (skin under clothes, regions in UV2, garment clearance, shade maps + masks, parts check) | `references/parts-split.md` |
| Clay review sheet and side-profile numbers of any .blend / .glb: `scripts/clay_sheet.py` (usage in the file header) | run it after every shape change |
| Camera solve and edge errors against one reference picture: `scripts/fit_view.py` | every reference view, 3/4 first |
| Projected screenshots: colour for texels no picture shows (crown, sides) | `scripts/fill_unseen.py`; rules in `references/uv-and-paint.md` |
| UV overlap share, colour lookup that ignores the inside of thin cloth: `scripts/paint_checks.py` | import it before any code-painted atlas |
| Jaw ring to neck ring, direct or with extra rings: `scripts/chin_join.py` | shape and checks in `blender-characters/references/face-and-jaw.md` |
| Hair from locks (dome, whorl, layers, swept fringe): `scripts/hair_locks.py` | import it; construction and fit checks in `blender-characters/references/lowpoly-head-hair.md` |
| Headless habits, scene setup, review renders, cleaning the scene for the owner | `references/scene-and-handoff.md` |
