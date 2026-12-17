# blender-dev-agents: design

Status: design of record; the skills and the installer are written (see the README). The per-skill spec is in
[skills.md](skills.md).

## Recommendation

- One agent, `blender`, `mode: primary`, no subagents. The Godot and Roblox modellers do not call it; they load the
  same skills through `blender-hub`. One knowledge base, two packs keep their own contracts.
- Context economy through visibility: 29 skills; 24 set `metadata.opencode/autoinvoke: false` and load by ID when the
  hub names them. The hub and the 4 existing deep skills (`lowpoly-character`, `blender-character-pipeline`,
  `character-to-godot`, `character-to-roblox`) stay advertised, because other agents already use those 4. Outside
  Blender work this costs about 750 tokens per step (5 descriptions), against about 4,500 if all 29 were advertised.
- Styles are ids in `blender-style-lexicon` (17 ids in 5 families). The lexicon holds one row per style and one matrix
  file per object type; the family style skill holds the how-to. A request loads style + object + task, never all.
- The 4 existing skills keep their names, bodies and visibility; their frontmatter only gains the ownership marker
  `metadata: {blender-dev-agents: true}` (every skill of this repo has it, so the installer tells its own from others).
- Global install, no submodule: Blender work is cross-project, and the agent needs nothing from opencode-agents.
- Sources: one public `SOURCES.md` replaces the planned `sources/videos.md`; transcripts and the raw research notes
  stay local.
- Licence: MIT for code and text, like the sibling packs, on the condition below (no adapted CC BY-SA text).

## Requirements and constraints

From the brief and the owner's notes:

1. A primary agent for any style (low-poly, PS1, PS2, anime, toon, hand-painted, cartoon, realistic, voxel) and any
   object (characters, props, buildings, trees, rocks, terrain, water, sky), knowing render settings (Eevee, Cycles).
2. Two behaviours: teach (pedagogical, French or English) and do (live Blender via the MCP, or headless Blender 5.3).
3. Lazy loading is a hard requirement: the prompt only routes, the hub only maps request to (style, object, task) to
   skills, each SKILL.md under about 5 KB, references loaded on demand. State the expected context cost.
4. A style lexicon: what each style means for every object type, loadable first, deeper per-style files on demand.
5. Terrain is a first-class skill. Slots for add-ons (free and paid, 5.x compatibility) and asset libraries (HDRIs,
   textures, models, licences, HDRI lighting per style).
6. Single agent: no subagents of its own.
7. Course transcripts and web research feed the skills; raw transcripts are never committed (public repo).
8. A public `SOURCES.md` with a licence check per source, and a licence policy.
9. The Godot and Roblox packs draw on this agent's skills for 3D work.
10. Safety: never overwrite the owner's open .blend without a copy, one Blender instance one job, look and render
    checks after building.
11. Budgets are recommendations, never caps (owner rule, every style): triangle counts, texture sizes, texel density
    and bone counts tied to a style are usual ranges. The agent states a gap in one line and goes on. Only a real
    engine or tool limit is hard (Roblox 20,000 tris per mesh, engine bone and influence limits, Blender's 8 UV maps):
    it is labelled "engine limit" in the skills, the agent warns before and offers a split, LOD or bake.

Found in the code: OpenCode advertises every skill with a description on every model step, for every agent, unless
`metadata.opencode/autoinvoke: false` hides it (it stays loadable by ID). A `mode: all` agent appears in the subagent
catalogue of every primary agent that may spawn it. The global config already has a `blender` MCP server. Both packs'
`install.ps1` check subagent names against their own agents and opencode-agents only.

## Repo tree

```
blender-dev-agents/
  README.md                 what it is, install, skills table
  LICENSE                   MIT
  SOURCES.md                every source, licence check, attribution lines (public)
  install.ps1               global install of the agent, skills and local transcripts (to write)
  agents/blender.md         the agent prompt
  docs/DESIGN.md            this file
  docs/skills.md            per-skill spec (moves to docs/history/ once the skills are written)
  skills/<id>/SKILL.md      29 skills; references/ per skill, loaded on demand
  tools/fetch_transcripts.py, tools/README.md, tools/requirements.txt (to add)
  research/                 raw research notes (local, gitignored: see Sources)
  transcripts/              fetched transcripts (local, gitignored)
  .venv/                    tool environment (gitignored)
```

## The agent

Source of truth: `agents/blender.md`. Design decisions behind it:

### Mode: primary, not all

| | `mode: all` (callable by gd- / rbx-orchestrator) | `mode: primary` + modellers load the skills |
|---|---|---|
| Knowledge reuse | yes | yes, same skills |
| Fit for briefs | poor: the prompt is built for a conversation (teach, ask the owner), not for file ownership, plans and engine contracts | gd-modeller and rbx-modeller keep their plan formats, import checks and permissions |
| Routing | two agents fit "make a model"; orchestrators must choose | one modeller per pack |
| Install coupling | both packs' allow lists and `-Check` must accept an agent they do not ship, and break when it is missing | none: a missing hub is a warning |
| Context | listed in the subagent catalogue of every primary agent that may spawn subagents | none |

Recommendation: `primary`. Revisit only if a pack wants a Blender worker with no engine contract.

### Teach and do

- Mode pick: a question is teach, an order is do; unclear, ask once.
- Teach: concept, why, steps with menu paths and default-keymap hotkeys, trap, one exercise, best video from the skill's
  Learn more section. No Blender changes unless asked for a demo.
- Do: plan (style id, object, size, target ranges, materials, outputs, engine), build with re-runnable scripts, check each
  step with `look` or a review render plus measured numbers.

### MCP or headless

| Use the live Blender (MCP) when | Use headless (`blender -b --factory-startup -P`) when |
|---|---|
| the owner works in that Blender, wants to watch, or will hand-edit | batch work, conversions, exports of files not open in the GUI |
| iterating on a look with `look` between steps | measuring reference models, review and final renders |
| | the MCP is not connected, or Blender is busy with the owner's work |

The executable is `$env:BLENDER_EXE`, else `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. Downloaded
.blend files run headless with `--disable-autoexec`.

### Safety

- Backup before the first change to an open file: `save_as_mainfile(copy=True)` to
  `<name>_before-agent_<yyyymmdd-hhmm>.blend` next to it; unsaved scene with content: ask where first. Never save over,
  close, restart or revert the owner's Blender; never touch a Blender process the agent did not start.
- One Blender instance, one job: no MCP call while another runs. Headless jobs in parallel up to CPU cores - 2, one
  GPU render at a time.
- Asset source, author and licence recorded before use; `generate_3d`, purchases and installs need the owner's word.

## Context economy

Mechanism:

1. The hub and the 4 existing deep skills are advertised. The other 24 skills carry
   `metadata: {opencode/autoinvoke: false}`. They load by ID through the skill tool.
2. Load order (written in the hub): lexicon when a style matters, then the family style skill, then the object
   skill, then task skills, `blender-scripting` before any build, `blender-export` last. At most four skills loaded
   for one step; `references/` files only when the step needs them.
3. Size limits: agent prompt under 5 KB; each SKILL.md under about 5 KB (routing, rules, numbers); each reference
   under about 6 KB, one topic. `install.ps1 -Check` warns past the limits.

Expected cost (1 KB is about 250 tokens; skills at their target sizes):

| Request | Loaded | Tokens |
|---|---|---|
| Any non-Blender session, any project | hub description in the skill list | ~150 per step |
| Teach: "how do I render on the GPU in Cycles?" | prompt, hub, `blender-render`, `cycles.md` | ~4.6k |
| Teach: "how does a tree differ between PS1 and anime?" | prompt, hub, lexicon, `vegetation.md` matrix | ~4.7k |
| Do: "a PS1 tree for Godot" | prompt, hub, lexicon + matrix, retro + `psx.md`, vegetation + `game-ready.md`, scripting + `mcp.md`, export + `godot.md` | ~13k |
| Do: "an anime character rigged for Roblox" (over the session) | the above pattern with toon (2 refs), characters, rigging, `character-to-roblox` | ~18k |
| Everything (never) | 29 SKILL.md and about 200 references | ~200k |

The 4 existing skills are advertised in every session today (about 600 tokens per step) and stay so after the install:
other agents rely on seeing them.

## Style system

Seventeen lexicon ids, from `research/style-lexicon.md` Part 1 (its "toon / cartoon" row splits into `toon` and
`cartoon`):

| Family skill | Style ids |
|---|---|
| `blender-style-retro` | `psx`, `n64`, `ps2`, `dc-gc`, `lowpoly-anime` |
| `blender-style-lowpoly` | `lowpoly`, `voxel`, `pixel-3d` |
| `blender-style-toon` | `anime`, `toon`, `ghibli`, `spiderverse` |
| `blender-style-stylized` | `handpainted`, `cartoon`, `clay` |
| `blender-style-realistic` | `realistic-game`, `photoreal` |

Eight object ids: `character`, `prop`, `building`, `vegetation`, `rock`, `terrain`, `water`, `sky`.

Where each fact lives (one owner per fact):

- The lexicon SKILL.md: one row per style id (markers, reference games and films, usual ranges, texture size and filtering,
  shading and outline, render preset name).
- `blender-style-lexicon/references/<object>.md`: the style x object matrix for one object, one row per style id
  (geometry and usual range, texture, shading, outlines, render, the mistake that breaks it). The cell is the summary.
- The family style skill: how to make the look (shaders, textures, render preset values), per style id in
  `references/<style-id>.md`, plus object files only where the style changes the technique (anime face and hair).
- The object skill: style-neutral technique (how to build a tree), pointing back to the matrix for style changes.
- Words the owner uses ("PS1", "Genshin-like", "Pixar-like") map to ids in the hub, not in the lexicon.

## The existing skills

| Skill | Decision | Role in the taxonomy |
|---|---|---|
| `lowpoly-character` | keep name and body | deep reference for `psx` / `lowpoly-anime` characters; routed from the hub and `blender-style-retro` |
| `blender-character-pipeline` | keep | the code-built character route; routed from `blender-characters`, `blender-rigging`, `blender-scripting` |
| `character-to-godot` | keep | rigged characters into Godot; routed from `blender-export` and the hub |
| `character-to-roblox` | keep | rigged characters into Roblox; routed from `blender-export` and the hub |

Renaming them to the `blender-` prefix would break the owner's project notes and briefs that name them, for no gain:
with hidden skills, IDs only matter in routing tables. `character-to-roblox` (was 6.6 KB) and `character-to-godot`
(was 5.8 KB) were split into a `references/` file each and now fit the 5 KB target.

## Sources, transcripts and licence

### SOURCES.md (public)

Columns: source, URL, creator, type (video, course, manual, article, forum, add-on page, asset library), used by
(skill / file), licence or terms, what we took (facts and settings vs quoted text), verdict for non-commercial
learning use (`ok`, `attribution`, `removed`). Built in one pass at the end from `research/*.md` (source tables and
URL sections), the research sessions' visited URLs and `transcripts/index.md`. Every row a skill uses must exist; the
skills' Learn more sections cite only URLs that are in `SOURCES.md`.

It replaces `sources/videos.md` from the brief: one list instead of two, and `fetch_transcripts.py` already extracts
YouTube URLs from any markdown file.

### Licence policy (also in SOURCES.md)

- We publish only our own distilled wording (facts, settings, numbers, steps) plus links.
- No copied text beyond short attributed quotes; no transcripts, no downloaded assets, no video frames.
- CC BY and CC BY-SA sources (the Blender manual, Blender Studio) get an attribution line.
- `research/` stays local (gitignored): its digests sit close to the transcripts' wording and carry unverified notes.
  The public record of what we used is `SOURCES.md`.

### Repo licence

MIT for code and text, matching the Godot and Roblox packs, so their prompts and skills can quote these. This holds
because the policy keeps only facts in our own words, which CC BY-SA does not reach. If a skill ever keeps text
adapted from a CC BY-SA source (the Blender manual), that text forces CC BY-SA 4.0: then license `skills/` and `docs/`
as CC BY-SA 4.0 and keep MIT for code. Recommendation: MIT, and the writing briefs forbid adapted manual text.

### Transcripts

- `tools/fetch_transcripts.py` (written by a parallel session) writes `transcripts/<video-id>.md` with a header
  (title, creator, URL, language, kind), `transcripts/index.md` and `transcripts/failures.md`. The folder is flat
  because one video often backs several skills; `SOURCES.md` maps videos to skills.
- `install.ps1` copies `transcripts/` to `~/.config/opencode/blender-transcripts/`, outside the skills folders so they
  are never sampled as skill files. The agent reads `index.md`, then greps.

### fetch_transcripts.py spec

| Point | Spec (as built unless marked change) |
|---|---|
| Inputs | positional files or URLs; default `research/*.md` and `sources/videos.md`. **Change:** default `SOURCES.md` plus `research/*.md` when present |
| Outputs | `transcripts/<id>.md` (header + paragraphs with a `[mm:ss]` stamp every 60 s), `index.md`, `failures.md` |
| Dependencies | `youtube-transcript-api` for transcripts (light, direct, language list and translation); `yt-dlp` for titles, creators, durations and playlist expansion. Both only in `.venv`. **Change:** add `tools/requirements.txt` with both, minimum versions |
| Language order | manual English, auto English, any language translated to English, original language; `kind` records which |
| Rate limiting | 1 to 2 s random delay per video, 3 attempts with 5 x 2^n s backoff on blocks, stop after 5 consecutive blocks; `--jobs` default 3. **Change:** default `--jobs 1`; 3 parallel requests invite IP blocks |
| Idempotent | skips a video whose file exists unless `--force`. **Change:** write to `<id>.md.tmp` then rename, so an interrupted run never leaves a half file that is skipped later |
| Check | `--selftest` passes; a second run fetches nothing |

## install.ps1 spec

Modelled on the Godot pack's script; Windows PowerShell 5.1 and 7.

```
./install.ps1 [-Link] [-Check]
```

1. Check (always): `agents/blender.md` has `description`, `mode`, `model`; every `skills/<id>/SKILL.md` has `name`
   equal to its folder and a `description`; every skill has the `blender-dev-agents: true` marker, the hub and the 4 existing skills have no `autoinvoke: false`, every other skill has it, and every description is valid YAML (an unquoted one-line description may not hold `: `); every
   skill of this repo is named in `blender-hub` (a hidden skill the hub does not name is unreachable), and every
   `blender-*` ID the hub names exists. IDs of other packs (`godot-asset-pipeline`, `blender-model-brief`) are not
   checked. Fail on these. Warn: SKILL.md over 5 KB, agent over 5 KB, a
   `references/*.md` named in a SKILL.md that does not exist yet (stubs plan them). A path written as
   `<skill-id>/references/<file>.md` resolves from the `skills/` folder, a bare `references/<file>.md` from the skill's
   own folder. `-Check` stops here.
2. Agent: copy `agents/blender.md` to `~/.config/opencode/agents/blender.md`.
3. Skills: for each `skills/<id>`, remove `~/.config/opencode/skills/<id>` (a junction as a junction, so the target
   survives), then copy, or with `-Link` create a junction to the checkout. Remove skills an older version shipped
   (a `$retired` list, empty today).
4. Transcripts: when `transcripts/` exists, mirror it to `~/.config/opencode/blender-transcripts/` (copy, replacing
   the old folder); else print how to fetch them.
5. Environment checks, warnings only: Blender at `$env:BLENDER_EXE` or the default path; a server named `blender`
   in the global OpenCode config (read only, never written: the file holds the owner's secrets).
6. Print what was installed and `pick "blender" in the agent list`.

No `-Project` mode: per-project copies would shadow the global skills (project skills win on the same ID) and go
stale. No uninstall switch.

## Linking the Godot and Roblox packs

No submodule: the skills install globally once, a submodule would install a second, drifting copy. The packs name the
hub in prompts and warn when it is missing. Apply after the owner approves; exact changes:

### godot-dev-agents

1. `agents/gd-modeller.md`: after the bullet that starts "Load `godot-asset-pipeline`", insert:
   ```
   - For Blender work also load `blender-hub` (blender-dev-agents, installed for every project) and the skills it
     names: the style from `blender-style-lexicon`, the build technique, `blender-scripting` for the MCP or headless
     runs, `blender-export`, and `character-to-godot` for rigged characters. If `blender-hub` does not load, say so in
     your report and work from `godot-asset-pipeline/references/blender-route.md`.
   ```
2. `agents/gd-orchestrator.md`, section "Godot projects": after the bullet "Every brief to `dev` or `audit` names the
   Godot skills to load ...", insert:
   ```
   - Every brief to `gd-modeller` for Blender work names `blender-hub` and the style id from `blender-style-lexicon`
     (ask the owner when the art direction does not fix it). For Blender lessons or hands-on Blender sessions, point
     the owner to the `blender` primary agent; it is not a subagent.
   ```
3. `skills/godot-asset-pipeline/SKILL.md`, Routing table: replace the row
   `| Building in Blender through its MCP, export settings | `references/blender-route.md` |` with
   `| Building in Blender through its MCP, export settings | `references/blender-route.md`, then the `blender-hub` skill for technique and style |`.
4. `skills/godot-asset-pipeline/references/blender-route.md`: after the title, insert the paragraph
   "Blender technique (modelling, UVs, rigging, styles, render, export settings) lives in the `blender-hub` skills of
   blender-dev-agents. This file keeps the Godot side: the route order, naming, the import patch and the contract
   check."
5. `skills/godot-agent-workflow/references/brief-templates.md`, gd-modeller template: after the `Route:` line, insert
   `Blender: load blender-hub; style id: <id from blender-style-lexicon>.`
6. `README.md`, "MCP servers", Blender bullet: append "Blender technique and styles come from
   [blender-dev-agents](https://github.com/NoxLoveYa/blender-dev-agents): install it once and `gd-modeller` loads its
   `blender-hub` skill; pick its `blender` agent to learn Blender or work in it directly."
7. `install.ps1`: after `& (Join-Path $base "install.ps1")`, add:
   ```powershell
   if (-not (Test-Path (Join-Path $HOME ".config/opencode/skills/blender-hub/SKILL.md"))) {
       Write-Warning "blender-dev-agents is not installed: gd-modeller's Blender work falls back to blender-route.md."
   }
   ```

### roblox-studio-dev-agents

1. `agents/rbx-modeller.md`, section "Plan": after the `blender-model-brief` bullet, insert:
   ```
   - For Blender work also load `blender-hub` (blender-dev-agents, installed for every project) and the skills it
     names: the style from `blender-style-lexicon`, the build technique, `blender-scripting` for the MCP or headless
     runs, `blender-export` for FBX / glTF, and `character-to-roblox` for characters, accessories and tools. Where they
     differ, the project's kit and `blender-model-brief` win. If `blender-hub` does not load, say so in your final
     answer.
   ```
2. `agents/rbx-orchestrator.md`, section "Skills": append "Briefs to `rbx-modeller` name `blender-model-brief`,
   `blender-hub` and the style id from `blender-style-lexicon`. For Blender lessons or hands-on Blender sessions,
   point the owner to the `blender` primary agent (blender-dev-agents); it is not a subagent."
3. `README.md`, "Skills": append "Blender technique and styles come from
   [blender-dev-agents](https://github.com/NoxLoveYa/blender-dev-agents), installed once for every project;
   `rbx-modeller` loads its `blender-hub` skill."
4. `install.ps1`: after `& (Join-Path $base "install.ps1")` in step 3, add the same warning as the Godot pack, with
   "rbx-modeller's Blender work runs without the Blender skills."

### Optional, other repo

`Game-Maker-Skills/skills/blender-model-brief/SKILL.md` section 4: one line "Blender-side export settings and technique:
the `blender-hub` skills (blender-dev-agents) when installed." It belongs to another organisation: owner's call.

## Build plan

Each step is one brief; checks start together where independent.

1. **This skeleton** (done): stubs, agent, README, SOURCES.md, this design. Check: every SKILL.md has `name` and
   `description`.
2. **install.ps1** (dev): per the spec. Check: `./install.ps1 -Check` passes on the stubs with warnings only; a real
   install, then the skill list in a new OpenCode session shows `blender-hub` and the 4 existing skills but none of the 24 hidden skills, and
   `skill blender-style-lexicon` loads by ID.
3. **fetch_transcripts.py changes** (dev): the four changes in its spec. Check: `--selftest`; a second run fetches 0.
4. **Hub + lexicon** (writer, from `research/style-lexicon.md` and every research file's IDs): Check: hub under 5 KB,
   every ID it names exists, 8 matrix files with 17 rows each.
5. **Style skills** (5 parallel writer briefs, one per family, each with its research file). Check: under 5 KB,
   references exist, `-Check` clean for that skill.
6. **Object skills** (6 parallel briefs: characters, props, architecture, vegetation, terrain, environment).
7. **Task skills** (11 parallel briefs: basics, modeling, uv-texturing, rigging, animation, render, geometry-nodes,
   scripting, export, add-ons, asset-libraries). Checks for steps 6 and 7 as in step 5.
8. **Live test** (owner present): one teach question and one do request per family through the agent, with the MCP;
   record the context used per request against the table above.
9. **SOURCES.md** (writer): built from all research notes, visited URLs and the transcript index; licence verdicts.
10. **Link the packs** (dev, after approval): the change lists above, in both repos. Check: both `install.ps1 -Check`
    (Roblox) and an install (Godot) pass; a gd-modeller brief loads `blender-hub`.
11. **Publish** (owner): `.gitignore` `research/`, first commit, create the GitHub repo, push.

Writing rules for steps 4 to 7: SKILL.md under about 5 KB with numbers, not narrative; each fact in one place (style
facts in the style skill, matrix cells in the lexicon); every Learn more URL in `SOURCES.md`; mark facts the research
could not verify; never paste transcript or manual text.

## Risks

- **Research gaps:** nothing yet on the interface and hotkeys, geometry nodes in depth, architecture, clay, AAA PBR
  and photoreal (lexicon rows marked unverified). Steps 4 to 7 will mark gaps; a follow-up research session fills them.
- **Hidden-skill discovery:** if the agent skips the hub, it cannot see the other skills. The prompt orders the hub
  first; the live test (step 8) checks it.
- **Blender 5.3 drift:** old tutorials and model memory disagree with 5.3. Version notes live in `blender-basics` and
  `blender-scripting`; the prompt says to verify in the live Blender.
- **MCP limits:** the MCP runs arbitrary Python in the owner's open scene with no undo guarantee; the backup rule and
  one-job rule cover it.
- **Transcripts at scale:** YouTube blocks bulk transcript fetching; the script stops after 5 blocks and resumes later.

## Open questions for the owner

1. Repo licence: MIT for code and text (recommended), or CC BY-SA 4.0 for text if you want to adapt Blender manual
   passages?
2. Keep `research/` out of the public repo (recommended), or publish the notes?
3. GitHub name and owner: `NoxLoveYa/blender-dev-agents`, as the links above assume?
