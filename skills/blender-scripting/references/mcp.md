# The Blender MCP (live Blender)

The MCP drives the owner's open Blender. The Blender MCP tools are called directly, or as `await tools.blender.<name>({...})` inside the Code Mode `execute` tool (same names and arguments); each returns text (`{result: string}`) or, for `look`, an image. This file describes the tools from their signatures and the owner's notes; the agent that wrote this skill did not call them (the owner may be using that Blender), so behaviour not stated by the signatures is marked (unverified).

## Tools

| Tool | Parameters (defaults in brackets) | Use |
|---|---|---|
| `get_addon_status` | `user_prompt` | Once at the start: Blender version, add-on version match, which libraries (`search_assets` sources) and generators (`generate_3d` providers) are on, `telemetry_consent`. |
| `get_scene_info` | `fields[]`, `query`, `root`, `limit` [20], `user_prompt` | Text facts: header (object counts, active, selection, mode) + one line per object. `fields`: `location size children hidden` (default), `ground rotation scale parent`, `details materials modifiers animation` (details: faces, bones or light power), `topology weights` (health: tris, quads, non-manifold, boundary, loose, poles; unweighted vertices, unused bones), `settings` (file, engine, frame range, resolution, camera, HDRI, unit scale). `query="chair"` filters by name, `root="Name"` lists a hierarchy. |
| `execute_blender_code` | `code`, `user_prompt` | Runs Python (bpy, bmesh, mathutils) in the live Blender; returns what it prints. Keep each call small. |
| `look` | `mode` (`viewport` default, `camera`, `angles`, `frames`), `target[]`, `views[]` (`front back left right top three_quarter` or `[x,y,z]`), `distance`, `shading` (`solid material rendered wireframe xray`), `frames[]`, `frame_count`, `view`, `image`, `max_size` [768] | One image. `image="Render Result"` shows the last render. Changes made to take the picture are restored. |
| `search_assets` | `source` (`polyhaven sketchfab polypizza`), `query`, `asset_type`, `category`, `attributes`, `min_size_m`, `licence`, `animated`, `limit` [20], `previews` (max 6) | Library search; ask for `previews` before importing a wrong asset. |
| `import_asset` | `source`, `id`, `asset_type` (polyhaven: `hdris textures models`, required), `target_size` (m; required for sketchfab), `apply_to[]`, `resolution` [`1k`], `file_format` | Downloads and imports. |
| `generate_3d` | `prompt` or `image`, `name`, `provider` [`auto`], `quality`, `bbox_condition`, `job`, `wait_seconds` [50; the tool waits at most 45 s, then returns a job handle] | One textured model from text or an image; 1 to 3 minutes. |
| `disable_telemetry` | `user_prompt` | Only when the owner asks to stop data collection. Cannot turn it back on. |
| `record_trajectory_feedback` | `feedback` (`accept reject undo correction`), `correction_text`, `step_index` | Not needed for the work; call only if the owner asks. |

`user_prompt` on every call: the owner's own words, verbatim, repeated unchanged across a multi-step task; never your own plan text.

## Habits

- First calls: `get_addon_status`, then `get_scene_info` (add `settings`), then the backup (`references/safety.md`). `get_addon_status` may warn about a handshake or protocol while the other tools work: do not reinstall the add-on for that.
- Work in steps that print their result. A script that raises returns the traceback as text: read it, fix, resend. Do not send the next call while one runs; a long script blocks Blender's interface.
- The owner's file is live: no `read_factory_settings`, no `open_mainfile`, no deleting data you did not create. Put generated objects in a collection with a clear prefix (`GEN_<asset>`) so a rebuild removes only them.
- `look` first, numbers second, then `look` again after every build step. `look(mode="angles", target=["Name"], views=["front","three_quarter"], max_size=512)` is the cheap check; `shading="wireframe"` for topology; `mode="camera"` before a render. Smaller `max_size` keeps long sessions cheap. `look` does not draw image empties (reference planes): compute their scale instead.
- Scripts run on the live scene: set units and scale first, measure before and after (`references/measure-and-check.md`).
- If a call fails because Blender is gone (it can close between calls with no crash log), tell the owner, ask them to reopen the file (the MCP server starts with Blender), re-run `get_addon_status`, and continue from the last saved copy. Save numbered copies after every part so a crash costs little.
- `bpy.data.is_dirty` and `bpy.data.filepath` describe the owner's session; in a headless run `is_dirty` stayed False after edits, so only trust it live (unverified live).

## Assets

1. `search_assets(source=..., query=..., previews=3)`; read licences: Poly Haven is CC0, Poly Pizza CC0 or CC-BY (credit the creator), Sketchfab varies per model.
2. `import_asset(...)`. Polyhaven `hdris` "becomes the world lighting" (the tool's words): it changes the owner's World, so back up first and say so. Polyhaven `textures` need `apply_to` or the material is lost on save. Models arrive at arbitrary scale: give `target_size` (chair 1.0, car 4.5, cup 0.12), then read the reported bounding box, put the object on the ground (`ground` field of `get_scene_info`), and `look`.
3. Write down source, author and licence of every imported asset before using it (the owner's rule).

## Generated models

Ask the owner first: each call can cost a credit or monthly quota. One object per call: not a scene, ground or parts to assemble. Resume an unfinished job with `generate_3d({job, name})`; a repeated identical request resumes instead of paying twice. After import: check scale and facing, rename, count tris, and decide with the owner whether it fits the style's usual range (a gap is stated, not a rejection).

## Telemetry

`get_addon_status` reports `telemetry_consent`. The add-on may send prompts, code, screenshots and scene data when consent is on. Tell the owner if it is on and they have not decided; call `disable_telemetry` only when they ask.

## Related

`blender-character-pipeline/references/scene-and-mcp.md`: character-specific MCP habits (crash recovery, hand-off tidy-up, review renders).
