# Files, data-blocks and resources (Blender 5.3)

Operators below exist in 5.3.1 (checked headless). Paths are Editor > Menu > Item.

## Saving habits

| Do | How |
|---|---|
| Save early, name it | `Ctrl+S` > pick a folder and a name before modelling |
| Numbered versions | `Ctrl+Alt+S` (File > Save Incremental: `wm.save_mainfile(incremental=True)`) writes `name_001.blend`... |
| Backup | `.blend1` is the previous save (`filepaths.save_version` 1). `File > Open`, filter shows it |
| Copy without switching file | File > Save Copy (`wm.save_as_mainfile(copy=True)`). Use it for export copies |
| Compression | on by default since 5.0 |
| Crash or lost work | File > Recover > Auto Save (`wm.recover_auto_save`) or Last Session (`wm.recover_last_session`). Auto-saves go to the temp folder every 2 min by default (`filepaths.auto_save_time`). Texture-paint images join the auto-save since 5.2 |
| Undo a bad session | File > Revert (`wm.revert_mainfile`) reloads the last saved state |
| Open a file from a newer Blender | not guaranteed: 5.0 blends open in 4.5 LTS, with data-block names cut to 63 bytes and packed-linked data turned local. Blends before 4.5 cannot read 5.0+ files |

## What lives in a .blend

- Everything is a data-block: Object, Mesh, Material, Image, Collection, Action, World... An object *uses* mesh and material data-blocks; deleting an object does not delete its mesh.
- Names: up to 255 bytes since 5.0 (63 before). A name that is too long can break file names derived from it on Windows.
- Fake user (shield icon): keeps an unused data-block through save. Unused data-blocks with zero users disappear on save and reload.
- Clean up: File > Clean Up > Purge Unused Data (`outliner.orphans_purge`, options `do_local_ids`, `do_linked_ids`, `do_recursive`). Outliner display mode `Blender File` and `Orphan Data` show them. Purge removes things the owner may still want: warn before.

## Images and external files

- A painted or generated image is **not** saved with the .blend until you save it (Image > Save, `image.save`) or pack it (Image > Pack, `image.pack`). Unsaved images show an asterisk and are lost on close.
- File > External Data: Pack Resources (`file.pack_all`), Unpack Resources (`file.unpack_all`, method `USE_LOCAL`, `WRITE_LOCAL`, `USE_ORIGINAL`, `WRITE_ORIGINAL`, `KEEP`, `REMOVE`), Automatically Pack Resources (`file.autopack_toggle`), Make Paths Relative / Absolute (`file.make_paths_relative`, `file.make_paths_absolute`), Report Missing Files (`file.report_missing_files`), Find Missing Files (`file.find_missing_files`).
- Relative paths start with `//` and are relative to the .blend. Moving the .blend alone breaks them unless textures move with it.
- For game assets, keep textures as files next to the project and do not pack; pack only for single-file hand-off.

## Append, link, overrides, packed assets

| Goal | How |
|---|---|
| Copy an object, material or collection from another file | File > Append (`wm.append`), pick the `.blend` > folder (Object, Material, Collection) > item. Result is local and editable |
| Reference the original so updates flow in | File > Link (`wm.link`). Linked data is read-only |
| Edit a linked collection or rig | Object > Library Override > Make (`object.make_override_library`) |
| Turn linked data local | Object > Relations > Make Local (`object.make_local`) |
| Link but keep a copy inside this file | 5.0+ packed linked data: stays read-only, survives a missing library, updated by relinking. 5.3 writes only directly used packed IDs |
| Drag a texture or model in | Drag from the OS into the viewport. Images become empties or planes; `.blend` opens a chooser |

## Project (5.3, optional)

A folder with a `.blender_project` directory becomes a project: paths can use `{project_root}` and project variables, project asset libraries, project OpenColorIO choice (default, ACES 1.3, ACES 2.0, custom). It is opt-in; do not set it up for a beginner. An Area type `PROJECT` exists in the editor list (5.3).

## Scene units and scale (do this before modelling)

Scene > Units: Unit System Metric, Unit Scale 1.0, Length Meters (defaults, verified). Model at real size: a door 2 m, a human 1.7 m. Game engines read 1 Blender unit as 1 m. Apply scale (`Ctrl+A` > Scale) before modifiers that depend on it.

## Startup file

File > Defaults > Save Startup File (`wm.save_homefile`) keeps the owner's current scene as the new startup. File > Defaults > Load Factory Blender Settings (`wm.read_factory_settings`) resets startup file and preferences; warn first.

## Command line (headless)

- `blender.exe -b file.blend --python script.py` runs a script without UI. Add `--factory-startup` to ignore user preferences. After `--`, arguments go to the script (`sys.argv[-1]`).
- 5.0+ logging: `--log-level info|debug|trace`, `--log-show-source`, `--log-list-categories` (old `--verbose`, `--debug-cycles` were replaced).
- Background mode has no GUI areas: operators that need a 3D view or image editor context (view3d, some image and paint ops) may fail; use bmesh and data API there.
