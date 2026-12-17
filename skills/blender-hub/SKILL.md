---
name: blender-hub
description: "Start here for any Blender question or task: teaching, modelling, sculpting, UVs, texturing, materials, rigging, animation, Eevee / Cycles rendering, geometry nodes, terrain, trees, props, buildings, bpy scripting, the Blender MCP and headless runs, and export to Godot, Roblox, Unity or Unreal, in any style (low-poly, PS1 / PS2, anime / toon, hand-painted, cartoon, realistic, voxel). Maps the request to a style, an object type and a task, and names the few Blender skills to load next; those are hidden from the skill list and load by ID."
---

# Blender hub (router)

Routes only. Load skills by ID, at most four at a time, and a `references/` file only when the step needs it. French and
English words match alike.

## Load order

1. Style named: `blender-style-lexicon` + the object's matrix file, then the family skill. No look named: skip.
2. Object skill. 3. Task skills. 4. `blender-scripting` before any build. 5. `blender-export` last.

## Style words -> id -> family skill

| Words | id | Family |
|---|---|---|
| PS1, PSX, Silent Hill, Crash, FF7, "rétro 90s" | psx | `blender-style-retro` |
| N64, Mario 64, Ocarina | n64 | retro |
| PS2, MGS3, Shadow of the Colossus | ps2 | retro |
| Dreamcast, GameCube, Jet Set Radio | dc-gc | retro |
| Mega Man Legends, anime low poly | lowpoly-anime | retro |
| "rétro" alone | ask: psx, n64 or ps2? | retro |
| low poly, Kenney, Synty, flat shaded | lowpoly | `blender-style-lowpoly` |
| voxel, Minecraft, blocky | voxel | lowpoly |
| pixel art 3D, HD-2D, Octopath | pixel-3d | lowpoly |
| anime, cel-shaded, Genshin-like | anime | `blender-style-toon` |
| toon, Wind Waker, Fortnite, NPR | toon | toon |
| Ghibli, Ni no Kuni, painterly | ghibli | toon |
| Spider-Verse, halftone, 2D look | spiderverse | toon |
| hand-painted, WoW, Sea of Thieves | handpainted | `blender-style-stylized` |
| Pixar, cartoon, stylisé | cartoon | stylized |
| clay, claymation, pâte à modeler | clay | stylized |
| réaliste, realistic, AAA, PBR | realistic-game | `blender-style-realistic` |
| photoreal, photoréaliste, archviz | photoreal | realistic |

## Object words -> object skill (+ matrix `blender-style-lexicon/references/<id>.md`)

| Words | id | Skill |
|---|---|---|
| personnage, character, NPC, creature | character | `blender-characters` |
| arme, sword, crate, meuble, voiture, vehicle | prop | `blender-props` |
| maison, house, castle, dungeon, interior | building | `blender-architecture` |
| arbre, tree, bush, grass, herbe, flower | vegetation | `blender-vegetation` |
| rocher, rock, cliff, falaise | rock | `blender-environment` |
| montagne, island, canyon, landscape, sol | terrain | `blender-terrain` |
| rivière, lake, ocean, eau, water | water | `blender-environment` |
| ciel, sky, cloud, fog, HDRI | sky | `blender-environment`, `blender-asset-libraries` |
Whole scene: `blender-environment`.

## Task words -> skill

| Task | Skill |
|---|---|
| beginner, interface, hotkeys, "où est" | `blender-basics` |
| modelling, topology, modifiers, sculpt | `blender-modeling` |
| UV, material, texture, bake | `blender-uv-texturing` |
| rig, weights, shape keys, Rigify | `blender-rigging` |
| animation, walk cycle, NLA | `blender-animation` |
| render, Eevee, Cycles, light, camera, colour | `blender-render` |
| geometry nodes, procedural, scatter | `blender-geometry-nodes` |
| MCP, headless, bpy, script | `blender-scripting` |
| export, glTF, FBX, LOD | `blender-export` |
| add-on, extension | `blender-addons` |
| downloads, HDRI, licences | `blender-asset-libraries` |

## Engines

Godot, Roblox, Unity, Unreal, web: `blender-export`. Rigged characters add `character-to-godot` or
`character-to-roblox`. A project's own asset-pipeline skill wins on engine contracts.

## Deep skills (win over the general ones)

- `lowpoly-character`: art direction and review of a PS1 / Y2K-anime low-poly character.
- `blender-character-pipeline`: building a character as code (builder, UV paint, shape keys, rig, export).
- `character-to-godot`, `character-to-roblox`: a finished rigged character, accessory or tool into that engine.

## Examples

- "un arbre PS1 pour Godot": do, psx, vegetation -> lexicon (`vegetation.md`), `blender-style-retro`,
  `blender-vegetation`, `blender-scripting`; then `blender-export`.
- "personnage anime riggé pour Roblox": do, anime, character -> lexicon (`character.md`), `blender-style-toon`,
  `blender-characters`, `blender-rigging`; then `blender-scripting`, `character-to-roblox`, `blender-export`.
- "pourquoi Cycles est bruité ?": teach -> `blender-render` only.
- "montagne low poly": lowpoly, terrain -> lexicon (`terrain.md`), `blender-style-lowpoly`, `blender-terrain`.
- "perso PS1 anime pour Godot": `lowpoly-character`, `blender-character-pipeline`, `character-to-godot`.

## Sources

`SOURCES.md` lists sources. Transcripts if installed: `~/.config/opencode/blender-transcripts/` (`index.md`,
then grep; never read a whole one).
