---
name: blender-scripting
description: "Driving Blender from an agent: the Blender MCP tools, called directly or as tools.blender.* inside Code Mode execute (execute_blender_code, look, get_scene_info, get_addon_status, search_assets, import_asset, generate_3d), headless runs (blender -b --factory-startup -P script.py -- args, exit codes, parallel jobs, PowerShell quoting), bpy patterns for 5.3 (data API before operators, context overrides, bmesh, node lookup by type, reading enums), deterministic builder scripts, measuring a scene (triangles, bounds, non-manifold, crossings), review renders from code, the safety rules (backup copy before edits, one job per Blender) and API changes that break old scripts. Load before any build task."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Scripting, MCP and headless Blender

Character-specific builder patterns are in `blender-character-pipeline`; render settings in `blender-render`. Everything here was run in headless Blender 5.3.1 (Python 3.13) unless marked (unverified); the MCP itself was not called.

## Rules

1. **Choose the channel.** Live Blender through the MCP when the owner works in that Blender, wants to watch, or will hand-edit. Headless (`blender -b --factory-startup`) for batch work, measuring, renders, exports, files not open in the GUI, and whenever the MCP is not connected.
2. **Backup before the first change** to a file the owner has open: `bpy.ops.wm.save_as_mainfile(filepath=..., copy=True)` (keeps the open file's path). Details in `references/safety.md`.
3. **One job per Blender instance.** Never send an MCP call while another runs. Headless jobs may run in parallel (CPU cores - 2); one GPU render at a time.
4. **Scripts own their output**: numbers at the top, a `clean()` that removes what the last run made, a hash that matches on re-run.
5. **Data API before operators.** `bpy.data`, properties and `bmesh` need no context. Operators need the right context: pass `bpy.context.temp_override(...)`; view operators (`view3d.*`) fail headless ("Expected a view3d region").
6. **After moving objects in a script call `bpy.context.view_layer.update()`** before reading `matrix_world` or bounds, or the numbers are stale (bounds and overlap tests came out wrong without it).
7. **Look nodes up by type, read enums, never guess names.** `next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")`; for dynamic enums assign a bad value and read the TypeError list.
8. **Exit codes:** `--python-exit-code N` must come before `-P` / `--python-expr`. A failing script exits 0 without it.
9. **Measure after every step** (`references/measure-and-check.md`), and say what was not checked.
10. **Downloads are untrusted:** `--disable-autoexec` (`-Y`), a new folder per download. Ask before `generate_3d` (may cost a credit) and before installing anything.

## Routing

| Task | Load |
|---|---|
| The Blender MCP: tools, signatures, first calls, `look`, assets, crashes | `references/mcp.md` |
| Headless: command lines, args after `--`, exit codes, parallel, PowerShell, `bpy` as a module | `references/headless.md` |
| bpy patterns: data vs ops, `temp_override`, bmesh, nodes, enums, libraries | `references/bpy-patterns.md` |
| Builder scripts: one per asset, shared kit, determinism, rebuilds | `references/builder-scripts.md` |
| Measure and check: tris, bounds, non-manifold, crossings, compare renders | `references/measure-and-check.md` |
| Safety: backup copies, untitled scenes, other processes, autoexec | `references/safety.md` |
| API changes 4.x to 5.3 that break old scripts | `references/api-changes.md` |

## Do (first three calls of a build session)

The MCP tools are called directly, or as below inside Code Mode `execute` (same names and arguments).

```js
const st = await tools.blender.get_addon_status({});                     // version, libraries, generators
const sc = await tools.blender.get_scene_info({ fields: ["placement", "health", "settings"] });
const bk = await tools.blender.execute_blender_code({ code: BACKUP_PY }); // BACKUP_PY = backup_copy() from references/safety.md + print(backup_copy())
```

Then one small step per call, print what you need to know, and check with `look` or numbers before the next step. Headless: write `build_<asset>.py`, run it with `--python-exit-code 1`, read the printed numbers and the render.

## Learn more

- Quickstart, Blender Python API docs: https://docs.blender.org/api/current/info_quickstart.html (doc, beginner, free)
- Blender Python for Beginners, 4peiron (Blender 5.0.1, headless first, 20 lessons, preview free, rest paid): https://4peiron.dev/course/blender/?lang=en
- Python scripting (bpy), Zach Simms (Blender 5.2: where code runs, bpy map, 5.0 to 5.2 API breaks): https://www.zachsimms.com/3d/blender/python-scripting/ (article, beginner to intermediate, free)
- Here's Everything You Need To Get Started With Blender Scripting!, Mina Pêcheux (Blender 4.2, 8 min): https://www.youtube.com/watch?v=aGsbOGK9Ia8 (video, beginner, free)
