# blender-dev-agents

An OpenCode / OpenChamber agent and skills for Blender 5.3. Pick `blender` in the agent list and ask in your own
language. Ask a question and it teaches: the idea, why it works, the menu paths and hotkeys, the usual trap, a small
exercise and the best course for the topic. Give it an order and it builds with scripts in
headless Blender (no window opens), shows you renders in the chat, and checks every step with a picture and with
numbers.

The skills are about Blender: which tool, which setting, which trap. They do not decide how a thing should look. That comes from
you and your references, or from a style pack such as
[art-style-skills](https://github.com/NoxLoveYa/art-style-skills), which describes art styles for any tool. Each works without
the other; with both installed, `blender-hub` loads `art-direction` when a request names a style.

| Work | Agent | Model, effort |
|------|-------|---------------|
| Blender questions, lessons and hands-on work | `blender` (primary and subagent, no subagents of its own) | Opus 5.6, high |

The Godot and Roblox packs hand their Blender builds to this agent: `gd-modeller` and `rbx-modeller` write the engine
spec (sizes, axes, limits, export format) and call `blender` as a subagent, then import and check the result in the
engine.

## Skills

23 skills. The agent loads one small skill first, `blender-hub`, which maps the request to a target (render or game), an
object, a technique and a task and names the few skills to load next (see [Make sure it loads](#make-sure-it-loads)). Every skill of this
repo carries `metadata: blender-dev-agents: true`, the marker the installer uses to tell its own folders from yours.

Budgets are recommendations: triangle counts, texture sizes, texel density and bone counts are starting
points. The agent states a gap in one line and goes on. Only a real engine limit (Roblox 20,000 triangles per mesh,
bone and influence limits, Blender's 8 UV maps) is hard: it warns first and offers a split, LOD or bake.

| Skill | What it holds |
|---|---|
| `blender-hub` | the router: look, object and task words to skill IDs, load order |
| `blender-retro-render` | console-era rendering: vertex snap, affine warp, dither, texture formats, pixel-art 3D, HD-2D |
| `blender-npr` | cel shading, outlines, face normals, painted textures, halftone, clay, flat renders |
| `blender-lookdev` | physically based materials and scenes: skin, eyes, hair curves, PBR maps, comparing with photos |
| `blender-characters` | characters and creatures: measuring, blockout, topology, faces, hair, clothes, shoes, low-poly and sculpted builds |
| `blender-props` | props, hard surface, vehicles |
| `blender-architecture` | buildings, interiors, modular kits |
| `blender-vegetation` | trees, bushes, grass |
| `blender-terrain` | A.N.T. Landscape, geometry-nodes terrain and erosion, heightmaps, Gaea / World Machine, terrain for engines |
| `blender-environment` | rocks, cliffs, water, sky, set dressing |
| `blender-basics` | interface, hotkeys, preferences, files, version changes, learning paths, how to teach |
| `blender-modeling` | edit tools, modifiers, topology, joins, sculpting, retopology, voxels, flat-colour low-poly, mesh checks |
| `blender-uv-texturing` | UVs, materials, texture painting, palettes, baking, trims, external painters |
| `blender-rigging` | armatures, Rigify, weights, [mixed shape keys and mesh checker](skills/blender-rigging/references/mixed-keys.md), the game rig checklist |
| `blender-animation` | keys, Graph Editor, actions, NLA, cycles, game clips, cameras, character craft, props in hands, stepped and low-rate animation, mocap libraries |
| `blender-simulation` | spring bones, cloth, soft body, rigid body, drivers, baking, [contact and interactive Godot handles](skills/blender-simulation/references/godot-grab.md) |
| `blender-render` | Eevee, Cycles, Workbench, colour management, lighting, cameras, compositor, presets, judging a model from renders |
| `blender-geometry-nodes` | fields, scatter, curves, procedural recipes, zones, export |
| `blender-scripting` | headless runs, bpy patterns, builder scripts, checks, safety |
| `blender-export` | glTF and FBX for Godot, Roblox, Unity, Unreal and the web; verify after export; render asset vs game asset |
| `blender-addons` | add-ons per task, free and paid, with 5.x compatibility |
| `blender-asset-libraries` | HDRIs, textures and models, licences, Asset Browser, HDRI lighting, study references |
| `blender-character-pipeline` | building a low-poly character as code: builder, UVs, paint, rig, export |

The [surface guide](skills/blender-characters/references/moving-surface.md) covers weights, moving folds and garment fit.
If a shape changes under cel lighting or after export, see [morph shading](skills/blender-export/references/morph-shading.md).
The examples use synthetic checks. From the checkout with Blender 5.3 and the Godot 4.8 editor on PATH:

```text
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python skills/blender-rigging/scripts/sweep_check.py
godot --headless --path skills/blender-simulation/scripts --script res://zone_check.gd
godot --headless --path skills/blender-simulation/scripts --script res://handle_check.gd
```

## Install

```powershell
git clone https://github.com/NoxLoveYa/blender-dev-agents.git
cd blender-dev-agents
./install.ps1                    # check, then copy the agent and the 23 skills, for every project
./install.ps1 -WhatIf            # list every copy and removal, change nothing
./install.ps1 -Link              # the same, but each skill is a junction to this checkout (a git pull updates it)
./install.ps1 -Check             # only check the agent and skill files (sizes, links, frontmatter, valid YAML), install nothing
./install.ps1 -Uninstall         # remove the agent, the 23 skills and the transcripts copy, and restore what the install backed up
./install.ps1 -Target <folder>   # install into another OpenCode config folder (default ~/.config/opencode; relative and ~ paths work)
```

Everything goes into `~/.config/opencode/` (`agents/blender.md`, `skills/<name>/`, `blender-transcripts/`), because
Blender work is not tied to one project. Run it again after a `git pull` (not needed with `-Link`).

- A skill folder, junction, `blender-transcripts/` or `agents/blender.md` that is not from this repo (your own
  `blender-props`, an edited or other agent named `blender`) is moved to `backups/blender-dev-agents-<date-time>/`
  before it is replaced. `-Uninstall` removes only what this repo installed (a skill is ours when the frontmatter
  carries the marker or it is a junction to this checkout, the agent when it equals the repo's file, the transcripts
  when they hold the `.blender-dev-agents` marker file), then moves the newest backup of each back, once (also when
  our copy is already gone). It leaves anything else alone and says so. Copies from older versions of this repo
  count as ours: an older `blender.md`, a skill from before the marker, an unmarked transcripts folder that holds only
  fetcher files.
- When `skills/`, `agents/` or the target itself is a junction to another drive (dotfiles setups), the backups go to
  `blender-dev-agents-backups/` next to that real folder, because a backup is one rename on one drive. If that place
  cannot be written, the install stops before it changes anything.
- Skills an older version shipped (the `blender-style-*` family, `lowpoly-character`) are removed on install.
- Reinstalling replaces this repo's own copies without a backup: edit the repo, not the installed copy.
- `-WhatIf` lists every step and changes nothing.

Then pick `blender` in the agent list.

### Make sure it loads

In OpenCode only `blender-hub` shows in the skill list. It names the other 22, which stay hidden (`opencode/autoinvoke: false`) and cost
no context until one is loaded. Tools that do not know this key list them all.

So everything depends on `blender-hub` being loaded, and an agent that is busy with code may not notice that a crate lying on its side in
Godot is Blender work. Its description says so, and a rule in your global `AGENTS.md` (OpenCode) or `CLAUDE.md` (Claude Code) says it
again in every session:

```markdown
- Before any Blender question or task, load the `blender-hub` skill, then only the skills it names. This also holds when the Blender part is a
  small part of another task, or when nobody says Blender (a bpy script, a model that arrives wrong in the engine).
```

## Models

The agent uses the Claude Agent provider (`claude-agent/opus`); the part after `#` is the effort. On another provider,
change the `model:` line in `agents/blender.md` (`opencode models` lists the ids).

## Blender

- Blender 5.3 is the target. The agent runs `$BLENDER_EXE` when set, else `blender` from your PATH, else the default
  install (Windows `C:\Program Files\Blender Foundation\Blender <version>\blender.exe`, macOS
  `/Applications/Blender.app/Contents/MacOS/Blender`, Linux `/usr/bin/blender`), and checks `blender --version`.
  Other versions mostly work; the skills flag what changed in 5.x.
- The agent never drives an open Blender. It reads and writes files on disk: save your scene before you ask for a
  change, and open the new file it names afterwards. It opens a Blender window only when you ask to see the result.

## Course transcripts (local only)

The skills distil courses and tutorials into steps, settings and numbers. The transcript script is optional and meant
for personal study. Downloading captions automatically may conflict with YouTube's Terms of Service, so whether to run
it is your decision. Transcripts are copyrighted: they are gitignored, never committed, and no transcript text is
published in this repo. To give the agent the full text for private study:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
.venv\Scripts\python.exe tools\fetch_transcripts.py
./install.ps1
```

The transcripts land in `transcripts/` (gitignored) and `install.ps1` copies them to
`~/.config/opencode/blender-transcripts/`, where the agent greps them. If YouTube blocks your IP, `--cookies` takes a
browser export; keep that file outside the repo (the script refuses a path inside it): see `tools/README.md`.

## Sources and licence

`SOURCES.md` lists every source with its licence and what was taken from it. Code and text: MIT, see `LICENSE`.
