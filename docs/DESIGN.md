# blender-dev-agents: design

How the agent, the 29 skills and the installer fit together, and why. The original per-skill spec is kept as history in
[history/skills-build-spec.md](history/skills-build-spec.md); the SKILL.md files are the truth.

## Summary

- One agent, `blender`, `mode: primary`, no subagents. The Godot and Roblox modeller agents do not call it; they load
  the same skills through `blender-hub`. One knowledge base, each pack keeps its own contracts.
- Context economy through visibility: 29 skills; 24 set `metadata.opencode/autoinvoke: false` and load by ID when the
  hub names them. The hub and the 4 deep character skills (`lowpoly-character`, `blender-character-pipeline`,
  `character-to-godot`, `character-to-roblox`) stay advertised, because other agents already use those 4. Outside
  Blender work this costs about 750 tokens per step (5 descriptions), against about 4,500 if all 29 were advertised.
- Styles are ids in `blender-style-lexicon` (17 ids in 5 families). The lexicon holds one row per style and one matrix
  file per object type; the family style skill holds the how-to. A request loads style + object + task, never all.
- Every skill carries `metadata: {blender-dev-agents: true}`, so the installer tells its own folders from others.
- Global install, no submodule: Blender work is cross-project.
- Sources: one public `SOURCES.md`; transcripts and the raw research notes stay local.
- Licence: MIT for code and text, on the condition below (no adapted CC BY-SA text).

## Requirements and constraints

1. A primary agent for any style (low-poly, PS1, PS2, anime, toon, hand-painted, cartoon, realistic, voxel) and any
   object (characters, props, buildings, trees, rocks, terrain, water, sky), knowing render settings (Eevee, Cycles).
2. Two behaviours: teach (pedagogical, in the user's language) and do (live Blender via the MCP, or headless Blender
   5.3).
3. Lazy loading: the prompt only routes, the hub only maps request to (style, object, task) to skills, each SKILL.md
   stays under 5 KB, references load on demand.
4. A style lexicon: what each style means for every object type, loaded first, deeper per-style files on demand.
5. Terrain is a first-class skill. Add-ons (free and paid, 5.x compatibility) and asset libraries (HDRIs, textures,
   models, licences, HDRI lighting per style) have their own skills.
6. Single agent: no subagents of its own.
7. Course transcripts and web research feed the skills; raw transcripts are never committed (public repo).
8. A public `SOURCES.md` with a licence check per source, and a licence policy.
9. The Godot and Roblox packs draw on this agent's skills for 3D work.
10. Safety: never overwrite the user's open .blend without a copy, one Blender instance one job, look and render
    checks after building.
11. Budgets are recommendations, never caps, in every style: triangle counts, texture sizes, texel density and bone
    counts tied to a style are usual ranges. The agent states a gap in one line and goes on. Only a real engine or
    tool limit is hard (Roblox 20,000 tris per mesh, engine bone and influence limits, Blender's 8 UV maps): it is
    labelled "engine limit" in the skills, the agent warns before and offers a split, LOD or bake.

OpenCode advertises every skill with a description on every model step, for every agent, unless
`metadata.opencode/autoinvoke: false` hides it (it stays loadable by ID). A `mode: all` agent appears in the subagent
catalogue of every primary agent that may spawn it.

## Repo tree

```
blender-dev-agents/
  README.md                 what it is, install, skills table
  LICENSE                   MIT
  SOURCES.md                every source, licence check, attribution lines
  install.ps1               global install of the agent, skills and local transcripts
  agents/blender.md         the agent prompt
  docs/DESIGN.md            this file
  docs/AUTHORING.md         rules for writing or changing a skill
  docs/history/             superseded specs
  skills/<id>/SKILL.md      29 skills; references/ per skill, loaded on demand
  tools/                    fetch_transcripts.py, check_sources.py, requirements.txt, README.md
  research/                 raw research notes (local, gitignored)
  transcripts/              fetched transcripts (local, gitignored)
  .venv/                    tool environment (gitignored)
```

## The agent

Source of truth: `agents/blender.md`. Design decisions behind it:

### Mode: primary, not all

| | `mode: all` (callable by orchestrators) | `mode: primary` + modellers load the skills |
|---|---|---|
| Knowledge reuse | yes | yes, same skills |
| Fit for briefs | poor: the prompt is built for a conversation (teach, ask the user), not for file ownership, plans and engine contracts | the engine packs' modellers keep their plan formats, import checks and permissions |
| Routing | two agents fit "make a model"; orchestrators must choose | one modeller per pack |
| Install coupling | both packs' allow lists and `-Check` must accept an agent they do not ship, and break when it is missing | none: a missing hub is a warning |
| Context | listed in the subagent catalogue of every primary agent that may spawn subagents | none |

`primary` is the choice. Revisit only if a pack wants a Blender worker with no engine contract.

### Teach and do

- Mode pick: a question is teach, an order is do; unclear, ask once.
- Teach: concept, why, steps with menu paths and default-keymap hotkeys, trap, one exercise, best video from the skill's
  Learn more section. No Blender changes unless asked for a demo.
- Do: plan (style id, object, size, target ranges, materials, outputs, engine), build with re-runnable scripts, check
  each step with `look` or a review render plus measured numbers.

### MCP or headless

| Use the live Blender (MCP) when | Use headless (`blender -b --factory-startup -P`) when |
|---|---|
| the user works in that Blender, wants to watch, or will hand-edit | batch work, conversions, exports of files not open in the GUI |
| iterating on a look with `look` between steps | measuring reference models, review and final renders |
| | the MCP is not connected, or Blender is busy with the user's work |

The executable is `$BLENDER_EXE`, else `blender` on PATH, else the OS default install (Windows, macOS, Linux paths in
`blender-scripting/references/headless.md`). Downloaded
.blend files run headless with `--disable-autoexec`.

### Safety

- Backup before the first change to an open file: `save_as_mainfile(copy=True)` to
  `<name>_before-agent_<yyyymmdd-hhmmss>.blend` next to it; unsaved scene with content: ask where first. Never save
  over, close, restart or revert the user's Blender; never touch a Blender process the agent did not start.
- One Blender instance, one job: no MCP call while another runs. Headless jobs in parallel up to CPU cores - 2, one
  GPU render at a time.
- Asset source, author and licence recorded before use; `generate_3d`, purchases and installs need the user's word.

## Context economy

1. The hub and the 4 deep character skills are advertised. The other 24 skills carry
   `metadata: {opencode/autoinvoke: false}`. They load by ID through the skill tool.
2. Load order (written in the hub): lexicon when a style matters, then the family style skill, then the object
   skill, then task skills, `blender-scripting` before any build, `blender-export` last. At most four skills loaded
   for one step; `references/` files only when the step needs them.
3. Size limits: agent prompt at most 5,120 bytes; each SKILL.md at most 5,120 bytes (routing, rules, numbers); each
   reference at most 8,192 bytes, one topic. `install.ps1 -Check` warns past the limits.

Expected cost (1 KB is about 250 tokens; skills at their target sizes):

| Request | Loaded | Tokens |
|---|---|---|
| Any non-Blender session, any project | hub description in the skill list | ~150 per step |
| Teach: "how do I render on the GPU in Cycles?" | prompt, hub, `blender-render`, `cycles.md` | ~4.6k |
| Teach: "how does a tree differ between PS1 and anime?" | prompt, hub, lexicon, `vegetation.md` matrix | ~4.7k |
| Do: "a PS1 tree for Godot" | prompt, hub, lexicon + matrix, retro + `psx.md`, vegetation + `game-ready.md`, scripting + `mcp.md`, export + `godot.md` | ~13k |
| Do: "an anime character rigged for Roblox" (over the session) | the above pattern with toon (2 refs), characters, rigging, `character-to-roblox` | ~18k |
| Everything (never) | 29 SKILL.md and about 200 references | ~200k |

The 4 deep character skills are advertised in every session (about 600 tokens per step): other agents rely on seeing
them.

## Style system

Seventeen lexicon ids (the "toon / cartoon" family splits into `toon` and `cartoon`):

| Family skill | Style ids |
|---|---|
| `blender-style-retro` | `psx`, `n64`, `ps2`, `dc-gc`, `lowpoly-anime` |
| `blender-style-lowpoly` | `lowpoly`, `voxel`, `pixel-3d` |
| `blender-style-toon` | `anime`, `toon`, `ghibli`, `spiderverse` |
| `blender-style-stylized` | `handpainted`, `cartoon`, `clay` |
| `blender-style-realistic` | `realistic-game`, `photoreal` |

Eight object ids: `character`, `prop`, `building`, `vegetation`, `rock`, `terrain`, `water`, `sky`.

Where each fact lives (one owner per fact):

- The lexicon SKILL.md: one row per style id (markers, reference games and films, usual ranges, texture size and
  filtering, shading and outline, render preset name).
- `blender-style-lexicon/references/<object>.md`: the style x object matrix for one object, one row per style id
  (geometry and usual range, texture, shading, outlines, render, the mistake that breaks it). The cell is the summary.
- The family style skill: how to make the look (shaders, textures, render preset values), per style id in
  `references/<style-id>.md`, plus object files only where the style changes the technique (anime face and hair).
- The object skill: style-neutral technique (how to build a tree), pointing back to the matrix for style changes.
- Words the user writes ("PS1", "Genshin-like", "Pixar-like") map to ids in the hub, not in the lexicon.

## The deep character skills

| Skill | Role in the taxonomy |
|---|---|
| `lowpoly-character` | deep reference for `psx` / `lowpoly-anime` characters; routed from the hub and `blender-style-retro` |
| `blender-character-pipeline` | the code-built character route; routed from `blender-characters`, `blender-rigging`, `blender-scripting` |
| `character-to-godot` | rigged characters into Godot; routed from `blender-export` and the hub |
| `character-to-roblox` | rigged characters into Roblox; routed from `blender-export` and the hub |

They keep their names (no `blender-` prefix) because project notes and briefs outside this repo name them; with hidden
skills, IDs only matter in routing tables. The two engine skills keep their bodies under 5 KB by moving detail into one
`references/` file each.

## Sources, transcripts and licence

### SOURCES.md (public)

Columns: source, creator, URL, type (video, course, manual, article, forum, add-on page, asset library), what we took
(facts and settings, not quoted text), used by (skill / file), licence or terms, verdict for non-commercial learning
use (`ok`, `ok-attribution`, `link-only`, `check`). Every URL in a skill's Learn more section must be in `SOURCES.md`;
`tools/check_sources.py` reports any that is missing (must be 0).

### Licence policy (also in SOURCES.md)

- We publish only our own distilled wording (facts, settings, numbers, steps) plus links.
- No copied text beyond short attributed quotes; no transcripts, no downloaded assets, no video frames.
- CC BY and CC BY-SA sources (the Blender manual, Blender Studio) get an attribution line.
- `research/` stays local (gitignored): its digests sit close to the transcripts' wording and carry unverified notes.
  The public record of what was used is `SOURCES.md`.

### Repo licence

MIT for code and text, matching the Godot and Roblox packs, so their prompts and skills can quote these. This holds
because the policy keeps only facts in our own words, which CC BY-SA does not reach. If a skill ever keeps text
adapted from a CC BY-SA source (the Blender manual), that text forces CC BY-SA 4.0: then `skills/` and `docs/` would
need that licence and only code stays MIT. Authoring rules forbid adapted manual text.

### Transcripts

- `tools/fetch_transcripts.py` writes `transcripts/<video-id>.md` with a header (title, creator, URL, language, kind),
  `transcripts/index.md` and `transcripts/failures.md`. The folder is flat because one video often backs several
  skills; `SOURCES.md` maps videos to skills.
- `install.ps1` copies `transcripts/` to `~/.config/opencode/blender-transcripts/`, outside the skills folders so they
  are never sampled as skill files. The agent reads `index.md`, then greps.

| Point | Behaviour |
|---|---|
| Inputs | positional files or URLs; default `SOURCES.md` plus `research/*.md` when present |
| Outputs | `transcripts/<id>.md` (header + paragraphs with a `[mm:ss]` stamp every 60 s), `index.md`, `failures.md` |
| Dependencies | `youtube-transcript-api` for transcripts; `yt-dlp` for titles, creators, durations and playlist expansion. Both only in `.venv`; minimum versions in `tools/requirements.txt` |
| Language order | manual English, auto English, any language translated to English, original language; `kind` records which |
| Rate limiting | 1 to 2 s random delay per video, 3 attempts with 5 x 2^n s backoff on blocks, stop after 5 consecutive blocks; `--jobs` default 1 |
| Idempotent | skips a video whose file exists unless `--force`; writes `<id>.md.tmp` then renames, so an interrupted run never leaves a half file |
| Check | `--selftest` passes; a second run fetches nothing |

## install.ps1

Windows PowerShell 5.1 and 7. Switches: `-Link`, `-Check`, `-Uninstall`, `-Target`, `-WhatIf`.

1. Check (always): `agents/blender.md` has `description`, `mode`, `model`; every `skills/<id>/SKILL.md` has `name`
   equal to its folder, a `description` that is valid YAML (an unquoted one-line description may not hold `: `) and the
   `blender-dev-agents: true` marker; the hub and the 4 deep skills have no `autoinvoke: false`, every other skill has
   it; every skill of this repo is named in `blender-hub` (a hidden skill the hub does not name is unreachable), and
   every `blender-*` ID the hub names exists. IDs of other packs (`godot-asset-pipeline`, `blender-model-brief`) are
   not checked. These fail the check. Warnings: SKILL.md or agent over 5 KB, a `references/*.md` named in a SKILL.md
   that does not exist. A path written as `<skill-id>/references/<file>.md` resolves from the `skills/` folder, a bare
   `references/<file>.md` from the skill's own folder. `-Check` stops here.
2. Agent: copy `agents/blender.md` to `~/.config/opencode/agents/blender.md`.
3. Skills: for each `skills/<id>`, replace `~/.config/opencode/skills/<id>` (a junction as a junction, so the target
   survives) with a copy, or with `-Link` a junction to the checkout. Skills an older version shipped are removed (a
   `$retired` list, empty today).
4. Transcripts: when `transcripts/` exists, mirror it to `~/.config/opencode/blender-transcripts/`; else print how to
   fetch them.
5. Environment checks, warnings only: Blender at `$BLENDER_EXE`, on PATH or at an OS default path; a server named `blender` in
   the global OpenCode config (read only, never written: the file may hold secrets).
6. Print what was installed and `pick "blender" in the agent list`.

Backups and `-Uninstall` follow the rules in the README. No `-Project` mode: per-project copies would shadow the global
skills (project skills win on the same ID) and go stale.

## Other packs

No submodule: the skills install globally once, a submodule would install a second, drifting copy. The Godot and Roblox
packs name `blender-hub` in their modeller prompts, load the skills it names, and warn when it is missing. Where a
pack's own asset-pipeline skill and these skills differ on engine contracts, the pack wins. For Blender lessons or
hands-on Blender sessions, the user picks the `blender` primary agent; it is not a subagent.

## Risks

- **Hidden-skill discovery:** if the agent skips the hub, it cannot see the other skills. The prompt orders the hub
  first.
- **Blender 5.3 drift:** old tutorials and model memory disagree with 5.3. Version notes live in `blender-basics` and
  `blender-scripting`; the prompt says to verify in the live Blender.
- **MCP limits:** the MCP runs arbitrary Python in the user's open scene with no undo guarantee; the backup rule and
  the one-job rule cover it.
- **Transcripts at scale:** YouTube blocks bulk transcript fetching; the script stops after 5 blocks and resumes later.
- **Unverified facts:** research gaps are marked `(unverified)` or `(single source)` in the skills.
