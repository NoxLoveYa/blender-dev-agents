# Writing a skill (rules for every writing session)

1. Spec: your skill's section in `docs/skills.md` (description, SKILL.md content, planned references, research files)
   and the shape in `docs/skills.md` "Common shape". Keep the frontmatter as it is (the two `metadata` lines included). Quality bar and tone: the done
   skills `skills/lowpoly-character/` and `skills/blender-character-pipeline/` (read their SKILL.md and one reference).
2. Size: SKILL.md under 5 KB; each `references/*.md` under 8 KB, one topic each. You may rename, merge or split the
   planned reference files; then update your skill's Routing section and its rows in `docs/skills.md`.
3. Content: steps, settings with values, numbers, menu paths (Editor > Menu > Item), default hotkeys, node chains
   written as `A -> B(setting) -> C`, traps and how to spot them, per Blender 5.3. Never trust a 2.8 to 4.x tutorial
   for a menu path or API: say when a technique changed with a version.
4. Verify in Blender 5.3, headless: every bpy property path, enum identifier, operator and operator parameter, node
   type and socket name you write. Run
   `& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup --python <script.py>`
   (scripts in your own temp folder, never inside the repo; no GUI Blender, never the Blender MCP: the owner may be
   using it). Fix what is wrong. What you cannot verify gets `(unverified)` next to it.
5. Sources, in this order: `research/*.md` (named in your spec); course transcripts in `transcripts/` (read
   `transcripts/index.md`, then grep for your topic; read only the matching parts, never a whole file); web search
   and fetch for gaps. Facts from a single weak source get `(single source)`.
6. Wording: ours only. No passage copied from a transcript, the Blender manual (CC BY-SA), a course or an article; a
   short quoted phrase with attribution at most. Facts, settings and numbers are fine. No downloaded assets in the repo.
7. Learn more: the one to three best videos or courses for the skill (title, creator, URL, level, free or paid).
8. Write only inside your own skill folders (plus your rows in `docs/skills.md`). A change another skill or the hub
   needs goes in your final answer. Write non-ASCII text only with the write and edit tools, never PowerShell
   `Set-Content`, `Out-File` or `>`.
9. One source of truth: 5.x Python API traps live only in `skills/blender-scripting/references/api-changes.md`; link to
   it instead of repeating them. Budgets: the better-sourced number wins, and the lexicon follows the family and object
   skills. Budgets are recommendations, never caps: write style numbers (tris, textures, texel density, bones) as
   "usual range" or "target"; the agent reports a gap, it does not refuse. Only a real engine or tool limit (Roblox
   20,000 tris per mesh, influence limits, Blender's 8 UV maps) is hard, written as "engine limit". Frontmatter keeps
   `blender-dev-agents: true` under `metadata` (the installer's ownership marker; `install.ps1 -Check` fails without
   it) and a one-line `description` in double quotes. Target axis: say where a rule differs between a render target (nothing leaves Blender) and a game target
   (an engine), in one line (hub, "Target: render or game").
10. Final answer: files written with sizes; what you verified in Blender (count, and the script path); what stays
   `(unverified)`; changes other skills or the hub need; and a source table, one row per source you actually used:
   `URL | creator | type (video, doc, article, course, add-on page, forum) | what we took | file(s) that use it`.
   That table feeds `SOURCES.md`, which the repo publishes: leave nothing out.
