# Scene, headless habits and hand-off

## Headless habits

- Every step is its own run (`blender -b --factory-startup --python-exit-code 1 -P script.py -- args`; details in `blender-scripting/references/headless.md`). Save after every part so a crash loses little.
- Image empties do not show in renders: compute the scale of a reference plane, do not check it by eye.
- Shader nodes: find by type, not by name (names are localised). Read enum identifiers instead of hardcoding them.
- Keep the working file free of study meshes: measure references and render previews in a separate run. Add `--disable-autoexec` for downloaded .blend files with rig UI scripts.
- Another Blender process may be the owner's; never touch it.

## Setup

- Save the working file first (`<pack>/blender/<char>.blend`), so `//..` resolves to the pack folder.
- Reference image planes in a `REFS` collection (image empties, alpha about 0.55, scaled from measured pixel boxes so the figure is the target height); blockout guides in a `GUIDE` collection, wire / in-front display, `hide_select`, `hide_render`, never reused as mesh data.
- Metric units, scale 1.0, faces -Y, feet at Z = 0.

## Review renders

An orthographic camera framed on the visible meshes (skip `REF_` and `GUIDE` objects; optionally exclude a long prop from framing with an env var), Workbench with flat light and TEXTURE colour (falls back to material colour), Standard view transform; a shaded pass with studio light; wireframe pass via a temporary Wireframe modifier. Restore every render setting afterwards and remove the temporary camera. Blender stamps date / time into PNGs, so compare renders by pixels, not bytes.

## Handing the scene to the owner

1. Object mode, rest pose, no action assigned, pose bones zeroed.
2. Collections by role: `<Char>` (body, vest, hair, straps), `Props`, `Rig`. Move, do not delete.
3. Exclude `REFS`, `GUIDE` and the startup camera / light from the view layer (checkbox in the outliner, one click to bring back).
4. Fit shape keys on to match the props shown; Material Preview, texture colour, front view, framed on the character, character selected. The view can be set headless and is saved with the file (checked): for each `VIEW_3D` area in `bpy.data.screens`, set `spaces.active.shading.type` and `spaces.active.region_3d` (`view_rotation`, `view_location`, `view_distance`).
5. Save the working file plus a numbered copy, commit.
6. Tell the owner: running `rebuild_all()` / `build_rig()` regenerates everything and erases hand edits; tell the agent what you changed so it can go into the scripts; re-export with the export script.
