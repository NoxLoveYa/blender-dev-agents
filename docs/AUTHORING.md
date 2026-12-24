# Writing or changing a skill

1. Shape: read the original spec in [history/skills-build-spec.md](history/skills-build-spec.md) ("Common shape") and
   the finished skills `skills/blender-npr/` and `skills/blender-character-pipeline/` (a SKILL.md and one
   reference) for quality bar and tone. Keep the frontmatter as it is (the two `metadata` lines included).
2. Size: SKILL.md at most 5,120 bytes; each `references/*.md` at most 8,192 bytes, one topic each. You may rename,
   merge or split reference files; then update the skill's Routing section. `install.ps1 -Check` warns past the limits.
3. Content: steps, settings with values, numbers, menu paths (Editor > Menu > Item), default hotkeys, node chains
   written as `A -> B(setting) -> C`, traps and how to spot them, per Blender 5.3. Never trust a 2.8 to 4.x tutorial
   for a menu path or API: say when a technique changed with a version.
4. Verify in Blender 5.3, headless: every bpy property path, enum identifier, operator and operator parameter, node
   type and socket name you write. Run
   `& $B -b --factory-startup --python <script.py>` (`$B` = Blender 5.3 executable, see `skills/blender-scripting/references/headless.md`)
   (scripts in a temp folder, never inside the repo; no GUI Blender: someone may be using it).
   What you cannot verify gets `(unverified)` next to it.
5. Sources, in this order: local research notes in `research/` (when present); course transcripts in `transcripts/`
   (read `transcripts/index.md`, then grep for the topic; read only the matching parts, never a whole file); web
   search and fetch for gaps. Facts from a single weak source get `(single source)`.
6. Wording: ours only. No passage copied from a transcript, the Blender manual (CC BY-SA), a course or an article; a
   short quoted phrase with attribution at most. Facts, settings and numbers are fine. No downloaded assets in the repo.
7. Learn more: the one to three best videos or courses for the skill (title, creator, URL, level, free or paid).
   Every URL goes into `SOURCES.md` (`python tools\check_sources.py` checks it).
8. English only: all agent, skill and doc text is English. Published non-English titles and creator names stay as
   published, with an English description around them. Use ASCII punctuation (no typographic quotes, dashes or
   arrows). Write non-ASCII text only with the write and edit tools, never PowerShell `Set-Content`, `Out-File` or `>`.
9. One source of truth: 5.x Python API traps live only in `skills/blender-scripting/references/api-changes.md`; link to
   it instead of repeating them. Budgets are recommendations, never caps: write counts (tris, textures, texel density,
   bones) as "range" or "target" and say where they come from; the agent reports a gap, it does not refuse. Only a real engine or tool limit (Roblox
   20,000 tris per mesh, influence limits, Blender's 8 UV maps) is hard, written as "engine limit". Frontmatter keeps
   `blender-dev-agents: true` under `metadata` (the installer's ownership marker; `install.ps1 -Check` fails without
   it) and a one-line `description` in double quotes. Target axis: say where a rule differs between a render target
   (nothing leaves Blender) and a game target (an engine), in one line (hub, "Target: render or game").
10. No art direction: say which tool gives a result, what it costs and where it fails; never say what a style must look like. Name a
    look only as a word people search for ("cel shading") or as a fact about real hardware or a measured asset. The look comes from
    the owner, their reference or an art-style skill; no skill here depends on one, and only `blender-hub` mentions one.
