# blender-dev-agents

An OpenCode / OpenChamber agent and skills for Blender 5.3. Pick `blender` in the agent list and ask in French or
English. Ask a question and it teaches: the idea, why it works, the menu paths and hotkeys, the usual trap, a small
exercise and the best course for the topic. Give it an order and it builds: in your open Blender through the Blender
MCP, or in a headless Blender for batch work, renders and exports, and it checks every step with a look and with
numbers. Any style: low-poly, PS1 / PS2, anime / toon, hand-painted, cartoon, realistic, voxel.

| Work | Agent | Model, effort |
|------|-------|---------------|
| Blender questions, lessons and hands-on work in any style | `blender` (primary, no subagents) | Opus 5.5, high |

The Godot and Roblox packs use the same skills: `gd-modeller` and `rbx-modeller` load `blender-hub` for Blender work.

## Skills

29 skills. The agent loads one small skill first, `blender-hub`, which maps the request to a target (render or game), a
style, an object type and a task and names the few skills to load next. Only `blender-hub` appears in the skill list;
the other 28 set `metadata: opencode/autoinvoke: false` and load by ID, so they cost no context until loaded.

| Skill | What it holds |
|---|---|
| `blender-hub` | the router: style, object and task words to skill IDs, load order, worked examples |
| `blender-style-lexicon` | what each style means: definitions, budgets, shading, render preset; per-object matrices |
| `blender-style-retro` | PS1, N64, PS2, Dreamcast / GameCube, late-90s low-poly anime |
| `blender-style-lowpoly` | flat low-poly, voxel, pixel-art 3D and HD-2D |
| `blender-style-toon` | anime, toon, cel and NPR: shading, outlines, faces, hair, Ghibli-like, Spider-Verse-like |
| `blender-style-stylized` | hand-painted, cartoon 3D, clay |
| `blender-style-realistic` | realistic game assets, photoreal scenes, realistic characters |
| `blender-characters` | characters and creatures in any style |
| `blender-props` | props, hard surface, vehicles |
| `blender-architecture` | buildings, interiors, modular kits |
| `blender-vegetation` | trees, bushes, grass |
| `blender-terrain` | A.N.T. Landscape, geometry-nodes terrain and erosion, heightmaps, Gaea / World Machine, terrain for engines |
| `blender-environment` | rocks, cliffs, water, sky, set dressing |
| `blender-basics` | interface, hotkeys, preferences, files, version changes, learning paths, how to teach |
| `blender-modeling` | edit tools, modifiers, topology, sculpting, retopology, mesh checks |
| `blender-uv-texturing` | UVs, materials, texture painting, baking, trims, external painters |
| `blender-rigging` | armatures, Rigify, weights, shape keys, the game rig checklist |
| `blender-animation` | keys, Graph Editor, actions, NLA, cycles, game clips, cameras, character craft, props in hands, animation per style, mocap libraries |
| `blender-simulation` | spring and jiggle bones, cloth, soft body, rigid body, drivers, baking sims for export, engine-side springs |
| `blender-render` | Eevee, Cycles, Workbench, colour management, lighting, cameras, compositor, presets |
| `blender-geometry-nodes` | fields, scatter, curves, procedural recipes, zones, export |
| `blender-scripting` | the Blender MCP, headless runs, bpy patterns, builder scripts, checks, safety |
| `blender-export` | glTF and FBX for Godot, Roblox, Unity, Unreal and the web; verify after export; render asset vs game asset |
| `blender-addons` | add-ons per task, free and paid, with 5.x compatibility |
| `blender-asset-libraries` | HDRIs, textures and models, licences, Asset Browser, HDRI lighting per style |
| `lowpoly-character` | art direction for a low-poly PSX / anime character (from a finished character) |
| `blender-character-pipeline` | building that character as code: builder, UVs, paint, rig, export |
| `character-to-godot` | that character into Godot 4 |
| `character-to-roblox` | that character into Roblox |

## Install

```powershell
git clone https://github.com/NoxLoveYa/blender-dev-agents.git
cd blender-dev-agents
./install.ps1                    # check, then copy the agent and the 29 skills, for every project
./install.ps1 -WhatIf            # list every copy and removal, change nothing
./install.ps1 -Link              # the same, but each skill is a junction to this checkout (a git pull updates it)
./install.ps1 -Check             # only check the agent and skill files (sizes, links, frontmatter), install nothing
./install.ps1 -Uninstall         # remove the agent, the 29 skills and the transcripts copy
./install.ps1 -Target <folder>   # install into another OpenCode config folder (default ~/.config/opencode)
```

Everything goes into `~/.config/opencode/` (`agents/blender.md`, `skills/<name>/`, `blender-transcripts/`), because
Blender work is not tied to one project. Run it again after a `git pull` (not needed with `-Link`). An older copy of
`lowpoly-character`, `character-to-godot` and the like is saved under `backups/` before it is replaced. Then pick
`blender` in the agent list.

## Blender and the MCP

- Blender 5.3. The agent runs `$env:BLENDER_EXE`, or `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`
  when it is not set.
- The Blender MCP server (`pip install blender-mcp`, plus its add-on enabled in Blender) gives the agent the live
  Blender. Without it the agent still teaches and works headless. `install.ps1` warns when no `blender` server is in
  your OpenCode config; it never edits that config.

## Course transcripts (local only)

The skills distil courses and tutorials into steps, settings and numbers. The transcripts themselves are copyrighted
and never committed. To give the agent the full text for private study:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
.venv\Scripts\python.exe tools\fetch_transcripts.py
./install.ps1
```

The transcripts land in `transcripts/` (gitignored) and `install.ps1` copies them to
`~/.config/opencode/blender-transcripts/`, where the agent greps them.

## Sources and licence

`SOURCES.md` lists every source with its licence and what was taken from it. Code and text: MIT, see `LICENSE`.
