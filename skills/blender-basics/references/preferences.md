# Preferences (Blender 5.3)

Open with `Edit > Preferences` or `Ctrl+,`. Python paths below were read in a headless 5.3.1 run; the factory values are the defaults. Preferences save automatically (`bpy.context.preferences.use_preferences_save`, default True); `Edit > Preferences > hamburger > Save Preferences` forces it. Factory reset: File > Defaults > Load Factory Settings.

## Interface

| Setting | Where | Path / default |
|---|---|---|
| Resolution Scale (UI too small on a 4K screen) | Interface > Display | `view.ui_scale`, 1.0. 1.5 to 1.8 is typical on high-DPI (single source: donut part 1) |
| Splash screen | Interface > Display | `view.show_splash`, True |
| Tooltips, Python tooltips | Interface > Display | `view.show_tooltips`, `view.show_tooltips_python` (shows the bpy path of any button) |
| Developer Extras | Interface > Display | `view.show_developer_ui` False; turn on to see `Copy Data Path` and Python tooltips |
| Smooth View (view animation) | Interface > Editors | `view.smooth_view`, 200 ms |
| Translate interface | Interface > Translation | `view.use_translate_interface`. Tutorials and manuals use English labels: keep English when following tutorials |

## Input and keymap

| Setting | Path / default | Note |
|---|---|---|
| Emulate 3 Button Mouse | `inputs.use_mouse_emulate_3_button` False; modifier `inputs.mouse_emulate_3_button_modifier` = ALT (or OSKEY) | Alt+LMB orbits |
| Emulate Numpad | `inputs.use_emulate_numpad` False | top-row digits act as numpad |
| Orbit style | `inputs.view_rotate_method` TURNTABLE | or TRACKBALL |
| Zoom to Mouse Position | `inputs.use_zoom_to_mouse` False | |
| Orbit Around Selection | `inputs.use_rotate_around_active` False | |
| Auto Perspective | `inputs.use_auto_perspective` True | numpad 1/3/7 switch to ortho |
| Drag threshold | `inputs.drag_threshold_mouse` 3 px | |
| Select with (left / right click) | Keymap > Blender preset options | default LEFT. Old (2.7x) tutorials use right-click select |
| Spacebar action | Keymap options | PLAY (default), TOOL, SEARCH |
| Tool keys | Keymap options | IMMEDIATE (G R S act now) or active-tool |
| Select All Toggles | Keymap options | off: `A` only selects; `Alt+A` deselects |
| Alt+MMB drag | Keymap options | RELATIVE or ABSOLUTE view axis |
| Tab for pie menu | Keymap options | off |

Preset alternatives: `Industry Compatible` and `Blender 27x` keymaps exist (`scripts/presets/keyconfig`). Never assume the owner uses them: ask if a key does nothing.

## Editing, save and files

| Setting | Path / default |
|---|---|
| Undo steps | `edit.undo_steps` 32; memory cap `edit.undo_memory_limit` 0 (none) |
| Auto-save | `filepaths.use_auto_save_temporary_files` True; interval `filepaths.auto_save_time` 2 min |
| Backup copy on save | `filepaths.save_version` 1 (writes `name.blend1`); 0 disables |
| Compress files | `filepaths.use_file_compression` True (default since 5.0) |
| Relative paths | `filepaths.use_relative_paths` True |
| Recent files | `filepaths.recent_files` 200 |
| Temp folder (auto-saves live here) | `filepaths.temporary_directory`, empty = system temp |
| External image editor | `filepaths.image_editor` (Preferences > File Paths > Applications); used by Image > Edit Externally (`image.external_edit`) |
| Script directories | `filepaths.script_directories` |
| Auto-run Python in files | `filepaths.use_scripts_auto_execute` False. Keep off for downloaded files |
| Enter Edit Mode on adding objects | `edit.use_enter_edit_mode` False |
| Duplicate data (mesh) with Shift+D | `edit.use_duplicate_mesh` True |

## System, GPU, viewport

| Setting | Path / default |
|---|---|
| GPU backend | `system.gpu_backend`: OPENGL, VULKAN, METAL. Default VULKAN in this 5.3.1 Windows run (5.3 notes: Vulkan default on Windows/Linux); needs a restart. Fall back to OpenGL on driver trouble |
| Preferred GPU | `system.gpu_preferred_device` |
| Cycles render devices | Preferences > System > Cycles Render Devices: `addons["cycles"].preferences.compute_device_type` (None, CUDA, OptiX, HIP, oneAPI, Metal), then tick the device. Names depend on hardware (enum empty headless, unverified) |
| Viewport anti-aliasing | `system.viewport_aa` ('8' default) |
| Anisotropic filtering | `system.anisotropic_filter` FILTER_2 |
| Texture limit (viewport) | `system.gl_texture_limit` CLAMP_OFF. Leave off for pixel textures, or they are downscaled in the viewport |
| Memory cache | `system.memory_cache_limit` 4096 MB (sequencer) |

## Extensions and add-ons (4.2+)

- Add-ons became **extensions** in 4.2: `Edit > Preferences > Get Extensions`. Repositories: `extensions.blender.org` (remote, needs online access allowed), `User Default`, `System` (verified in `extensions.repos`).
- Install from disk: Extensions dropdown (top right) > Install from Disk (`extensions.package_install_files`); legacy single-file add-ons: `preferences.addon_install` still exists; enable with `preferences.addon_enable`.
- Bundled and on in a factory 5.3.1 run: Cycles, FBX, glTF 2.0, UV Layout export (`io_mesh_uv_layout`), BVH, SVG, Pose Library. Bundled but off: Rigify, Node Wrangler (Add-ons tab). Loop Tools is native since 5.3 (no add-on). Check the Add-ons tab before telling the owner to download anything.
- User folders (Windows): config `%APPDATA%\Blender Foundation\Blender\5.3\config`, scripts `...\5.3\scripts`, extensions `...\5.3\extensions`.
- Safety: extensions run Python. Prefer extensions.blender.org; read the permissions line on the extension page (network, files).

## First-run checklist for a new owner

1. Resolution Scale if text is tiny.
2. Emulate 3 Button Mouse and Emulate Numpad if no MMB or numpad.
3. Auto-save on, `.blend1` backups on (already default).
4. Cycles device: set GPU type if rendering.
5. Keep language English until the donut course is done.
