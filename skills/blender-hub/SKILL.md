---
name: blender-hub
description: "Load this before any Blender work, even when it is a small part of another task or nobody says Blender: writing or fixing a bpy script, making, changing or judging a 3D model, UVs, textures, a rig, animation, a render, geometry nodes, terrain, props or buildings, headless runs, a model that arrives wrong in Godot, Roblox, Unity or Unreal, or a question about Blender. Any look: low-poly, PS1 / PS2, anime, toon, hand-painted, cartoon, realistic, voxel, pixel. Start here: it maps the request to target (render or game), object, technique and task, and names the hidden skills to load by ID."
metadata:
  blender-dev-agents: true
---

# Blender hub (router)

Routes only. Load skills by ID, four at most at a time (this hub and `art-direction` not counted), `references/` files only when needed.

## Target: render or game (ask when unclear)

- **render**: film or still, shown from Blender. No tri target; live modifiers, procedural and Cycles-only shaders, control rigs, live physics.
- **game** (name the engine; none yet: neutral GLB + FBX, say so once): target ranges, applied modifiers, baked shaders, deform-only rigs, baked physics, export. Steps: `blender-export/references/render-vs-game.md`.

## The look

These skills say how Blender does a thing, not how it should look. The look comes from the owner's words, their reference or approved model. When a
style is named or open and `art-direction` is installed (a separate pack), load it too: it describes styles, this pack builds them. A pure repair (broken rig, export error, slow render) needs no look step.

Fixed: engine limits (warn, offer split, LOD or bake), Blender facts, licences, safety. Counts, ratios and examples are starting points, never caps
or a reason to overrule the owner.

## Technique per look

| Words | Load |
|---|---|
| PS1, N64, PS2, Dreamcast, GameCube, "retro 3D", Silent Hill, MGS3, pixel-art 3D, HD-2D | `blender-retro-render` |
| anime, Ghibli, cel, toon, outlines, comic, halftone, painterly, hand-painted textures, clay, flat unlit | `blender-npr` |
| realistic, photoreal, PBR, archviz, skin, strand hair | `blender-lookdev` |
| flat low-poly kits; voxels | `blender-modeling/references/flat-lowpoly.md`; `blender-modeling/references/voxel.md` |
| one palette image for many models | `blender-uv-texturing/references/palette-texturing.md` |
| cartoon film character, Pixar-like | `blender-characters/references/cartoon-build.md`, then `blender-npr` or `blender-lookdev` |

## Object

| Words | Skill |
|---|---|
| character, NPC, creature, clothing, shoes, hair, face | `blender-characters` |
| weapon, crate, furniture, food, vehicle | `blender-props` |
| house, castle, dungeon, interior | `blender-architecture` |
| tree, bush, grass, flower | `blender-vegetation` |
| mountain, island, landscape, ground | `blender-terrain` |
| rock, cliff, water, sky, cloud, fog, whole scene | `blender-environment` |

- Low-poly character as code: `blender-character-pipeline`, with `blender-characters/references/lowpoly-build.md`.
- Character from screenshots ("1:1"): first `match-screenshots.md` and `anatomy-depth.md` in `blender-characters/references/`.
- Fix, split or re-dress a supplied character: first `blender-characters/references/fix-and-redress.md`.

## Task

| Task | Skill |
|---|---|
| beginner, interface, hotkeys, first course | `blender-basics` |
| modelling, topology, modifiers, sculpt, joins | `blender-modeling` |
| UV, material, texture, bake | `blender-uv-texturing` |
| rig, weights, shape keys, slider combinations, correctives, Rigify, Mixamo | `blender-rigging` |
| animation, walk cycle, NLA, camera move, mocap | `blender-animation` |
| spring bones, grab and squeeze, contact deformation, cloth, physics, bake a sim | `blender-simulation` |
| render, noise, flicker, slow, light, camera, colour, judging renders | `blender-render` (Cycles: ask first, its rule 3) |
| geometry nodes, procedural, scatter | `blender-geometry-nodes` |
| headless, bpy, script | `blender-scripting` |
| old tutorial or script breaks | `blender-scripting/references/api-changes.md`, `blender-render/references/changes-4x-to-53.md` |
| export, glTF, FBX, LOD, engines, web | `blender-export` |
| add-on, extension | `blender-addons` |
| downloads, HDRI, licences | `blender-asset-libraries` |

Order: object, technique, task; `blender-scripting` before any build; `blender-export` last (game only). A project's own asset-pipeline skill
wins on engine contracts.

"A PS1 tree for Godot": game; `blender-vegetation`, `blender-retro-render`, `blender-scripting`, then `blender-export`.

"A Ghibli-style house for Unity", with both packs: first the look (`art-direction` and the pages it names) ending in a brief of a few lines: shapes,
palette, light, what it is not. Then build: `blender-architecture`, `blender-npr`, `blender-scripting`, comparing renders with the brief. Last `blender-export`.

Transcripts: `~/.config/opencode/blender-transcripts/` (`index.md`).
