---
name: blender-scripting
description: "Driving Blender from an agent, always headless (no window): command lines (blender -b --factory-startup -P script.py -- args, exit codes, parallel jobs, PowerShell quoting), bpy patterns for 5.3 (data API before operators, context overrides, bmesh, node lookup by type, reading enums), deterministic builder scripts, measuring a scene (triangles, bounds, non-manifold, crossings), review renders from code, the safety rules (backup copy before edits, the owner's open files) and API changes that break old scripts. Load before any build task."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Scripting headless Blender

Character-specific builder patterns are in `blender-character-pipeline`; render settings in `blender-render`. Everything here was run in headless Blender 5.3.1 (Python 3.13) unless marked (unverified).

## Rules

1. **Always headless** (`blender -b --factory-startup`): building, measuring, renders and exports. The owner sees renders in the chat; open a window only when they ask to see the file in Blender (`references/headless.md`).
2. **Backup before the first change** to an owner's file, and write the result to a new file: `backup_copy()` in `references/safety.md`. A headless run sees only what is saved on disk: ask the owner to save first.
3. **Independent jobs run in parallel**, each its own process (CPU cores - 2); one GPU render at a time.
4. **Scripts own their output**: numbers at the top, a `clean()` that removes what the last run made, a hash that matches on re-run.
5. **Data API before operators.** `bpy.data`, properties and `bmesh` need no context. Operators need the right context: pass `bpy.context.temp_override(...)`; view operators (`view3d.*`) fail headless ("Expected a view3d region").
6. **After moving objects in a script call `bpy.context.view_layer.update()`** before reading `matrix_world` or bounds, or the numbers are stale (bounds and overlap tests came out wrong without it).
7. **Look nodes up by type, read enums, never guess names.** `next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")`; for dynamic enums assign a bad value and read the TypeError list.
8. **Exit codes:** `--python-exit-code N` must come before `-P` / `--python-expr`. A failing script exits 0 without it.
9. **Measure after every step** (`references/measure-and-check.md`), and say what was not checked.
10. **Downloads are untrusted:** `--disable-autoexec` (`-Y`), a new folder per download. Ask before anything that costs money or credits and before installing anything.

## Routing

| Task | Load |
|---|---|
| Headless: command lines, args after `--`, exit codes, parallel, PowerShell, inspecting a file, showing the owner, `bpy` as a module | `references/headless.md` |
| bpy patterns: data vs ops, `temp_override`, bmesh, nodes, enums, libraries | `references/bpy-patterns.md` |
| Builder scripts: one per asset, shared kit, determinism, rebuilds | `references/builder-scripts.md` |
| Measure and check: tris, bounds, non-manifold, crossings, compare renders | `references/measure-and-check.md` |
| Safety: backup copies, files the owner has open, other processes, autoexec | `references/safety.md` |
| API changes 4.x to 5.3 that break old scripts | `references/api-changes.md` |

## Do (start of a build session)

1. Find Blender and print its version (`references/headless.md`).
2. An existing file: list its objects and sizes, then `backup_copy()` before the first change.
3. Write `build_<asset>.py`, run it with `--python-exit-code 1`, read the exit code and the `RESULT` lines.
4. Render the review views, open the PNGs, measure. Fix the script and run it again: one step at a time.

## Learn more

- Quickstart, Blender Python API docs: https://docs.blender.org/api/current/info_quickstart.html (doc, beginner, free)
- Blender Python for Beginners, 4peiron (Blender 5.0.1, headless first, 20 lessons, preview free, rest paid): https://4peiron.dev/course/blender/?lang=en
- Python scripting (bpy), Zach Simms (Blender 5.2: where code runs, bpy map, 5.0 to 5.2 API breaks): https://www.zachsimms.com/3d/blender/python-scripting/ (article, beginner to intermediate, free)
- Here's Everything You Need To Get Started With Blender Scripting!, Mina Pêcheux (Blender 4.2, 8 min): https://www.youtube.com/watch?v=aGsbOGK9Ia8 (video, beginner, free)
