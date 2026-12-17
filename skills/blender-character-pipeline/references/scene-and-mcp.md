# Scene, MCP habits and hand-off

## Blender MCP

- `get_addon_status` may report a handshake / protocol warning while `execute_blender_code` and `get_scene_info` work fine. Do not reinstall the add-on for that.
- Blender can close on its own between calls (no crash log). If a call fails because Blender is gone, relaunch the GUI on the working file (the MCP server starts with it), say so, and carry on. Save after every part so a crash loses little.
- `look` does not draw image empties; ref-plane scaling has to be computed, not checked by eye.
- Shader nodes: find by type, not by name (names are localised). Read enum identifiers instead of hardcoding them.
- Keep the live file free of study meshes: run reference measuring and preview renders in headless Blender (`blender -b --factory-startup --disable-autoexec -P script.py -- args`). `--disable-autoexec` matters for downloaded .blend files with rig UI scripts.
- Another Blender process may be the owner's; never touch it.

## Setup

- Save the working file first (`<pack>/blender/<char>.blend`), so `//..` resolves to the pack folder.
- Reference image planes in a `REFS` collection (image empties, alpha about 0.55, scaled from measured pixel boxes so the figure is the target height); blockout guides in a `GUIDE` collection, wire / in-front display, `hide_select`, `hide_render`, never reused as mesh data.
- Metric units, scale 1.0, faces −Y, feet at Z = 0.

## Review renders

An orthographic camera framed on the visible meshes (skip `REF_`, `GUIDE`, `RF_` objects; optionally exclude a long prop from framing with an env var), Workbench with flat light and TEXTURE colour (falls back to material colour), Standard view transform; a shaded pass with studio light; wireframe pass via a temporary Wireframe modifier. Restore every render setting afterwards and remove the temporary camera. Blender stamps date / time into PNGs, so compare renders by pixels, not bytes.

## Handing the scene to the owner

1. Object mode, rest pose, no action assigned, pose bones zeroed.
2. Collections by role: `<Char>` (body, vest, hair, straps), `Props`, `Rig`. Move, do not delete.
3. Exclude `REFS`, `GUIDE` and the startup camera / light from the view layer (checkbox in the outliner, one click to bring back).
4. Fit shape keys on to match the props shown; Material Preview, texture colour, front view, framed on the character, character selected.
5. Save the working file plus a numbered copy, commit.
6. Tell the owner: running `rebuild_all()` / `build_rig()` regenerates everything and erases hand edits; tell the agent what you changed so it can go into the scripts; re-export with the export script.
