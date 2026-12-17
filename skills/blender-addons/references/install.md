# Installing, enabling and checking add-ons (Blender 5.3)

Every command below ran on Blender 5.3.1 / Windows with a throw-away profile (`$env:BLENDER_USER_RESOURCES` pointing at a temp folder), so the owner's preferences were never touched.

## Where things live

| Thing | Location |
|---|---|
| Extensions (installed) | `%APPDATA%\Blender Foundation\Blender\5.3\extensions\<repo>\<package id>` |
| Config / legacy scripts | `...\5.3\config`, `...\5.3\scripts` (`bpy.utils.user_resource('EXTENSIONS' / 'CONFIG' / 'SCRIPTS')`) |
| Repositories | `blender_org` (remote, extensions.blender.org), `user_default` (local, for zips), `system` (read-only, empty) |
| Online index | `<extensions>\blender_org\.blender_ext\index.json`, created by a sync |

The module name of an installed extension is `bl_ext.<repo>.<package id>`, e.g. `bl_ext.blender_org.looptools`. Bundled add-ons keep plain names (`rigify`, `node_wrangler`).

## Bundled in 5.3 (nothing to download)

`rigify`, `node_wrangler`, `pose_library`, `io_scene_gltf2`, `io_scene_fbx`, `io_anim_bvh`, `io_curve_svg`, `io_mesh_uv_layout`, `cycles`, `viewport_vr_preview`, `hydra_storm`, `ui_translate`, `bl_pkg` (found in `<Blender>\5.3\scripts\addons_core`). Sapling Tree Gen is not bundled in 5.3 (it is a platform extension, min 5.2). Enable from Python:

```python
import addon_utils
addon_utils.enable('node_wrangler', default_set=True, persistent=True)   # default_set=True saves it in preferences
# or: bpy.ops.preferences.addon_enable(module='rigify')
```

GUI: Edit > Preferences > Add-ons, tick the box. Rigify loads its rig libraries on enable (a "Reloading external rigs" line in the log is normal).

## From the Extensions platform

GUI: Edit > Preferences > Get Extensions. Online access must be on (`preferences.system.use_online_access`, False in a fresh profile; Blender offers to enable it). Search by name and press Install. Dragging the website's install URL onto Blender works, and so does the drop-down menu in the top right > Install from Disk (or dropping a `.zip`). Updates are manual: Refresh Remote, then Install Available Updates.

CLI (the global flag `--online-mode` is needed for anything that downloads):

```powershell
$b = $env:BLENDER_EXE    # or blender on PATH, or the OS default: `blender-scripting/references/headless.md`
& $b -b --online-mode --command extension sync                    # fetch the index
& $b -b --command extension list                                  # packages from enabled repos; [installed] marks yours
& $b -b --online-mode --command extension install --enable looptools   # package id, comma-separated list allowed
& $b -b --online-mode --command extension update                  # upgrade outdated packages
& $b -b --command extension remove looptools                      # disable and remove
& $b -b --command extension repo-list                             # repositories and ids
```

Other subcommands (from `--help`): `server-generate, build, validate, install-file, repo-info, repo-add, repo-remove`. `install` flags: `-s/--sync` sync first, `-e/--enable` enable after install, `--no-prefs` treat preferences as read-only.

Trap (checked): `--enable` is saved to the user preferences only when Blender starts **without** `--factory-startup`. With `--factory-startup` the package installs but is not enabled next time. Do not add `--factory-startup` to a CLI install meant for the owner's profile; do add it, plus `BLENDER_USER_RESOURCES`, for tests.

Local zip (an extension built with a `blender_manifest.toml`, or a vendor zip that carries one):

```powershell
& $b -b --command extension validate .\addon-1.0.0.zip
& $b -b --command extension install-file -r user_default --enable .\addon-1.0.0.zip
```

Python equivalent (verified, returns `FINISHED`, module appears as `bl_ext.user_default.<id>`):

```python
bpy.ops.extensions.package_install_files(filepath=zip_path, repo='user_default', enable_on_install=True)
```

Build your own: put `blender_manifest.toml` next to `__init__.py` and run `& $b -b --command extension build --source-dir <dir> --output-dir <dir>`. Minimum keys used in the test: `schema_version = "1.0.0"`, `id`, `version`, `name`, `tagline`, `maintainer`, `type = "add-on"`, `blender_version_min`, `license = ["SPDX:GPL-3.0-or-later"]`.

Legacy add-ons (a `.py` or zip without a manifest, such as many paid add-ons and the PSX Retro Tools zip): Install from Disk in the same menu puts them in a local repository. `bpy.ops.preferences.addon_install` still exists in 5.3 (not run); prefer the manifest route when the vendor offers it.

Extension asset libraries (5.3, e.g. `poly_haven`): the same `install` works and adds an entry to Preferences > File Paths > Asset Libraries with `extension_id`. It came in **disabled** (`enabled` False); set `lib.enabled = True` in the GUI list or from Python (afterwards `is_available()` was True). Downloading its assets needs online access.

## Checking compatibility before you recommend

1. Sync, then read `index.json` (extensions only):

```python
import json, os, bpy
idx = os.path.join(bpy.utils.user_resource('EXTENSIONS'), 'blender_org', '.blender_ext', 'index.json')
data = {e['id']: e for e in json.load(open(idx, encoding='utf8'))['data']}
e = data['looptools']
print(e['version'], e.get('blender_version_min'), e.get('blender_version_max'), e.get('permissions'))
```

   A package fits 5.3 when `blender_version_min` <= 5.3 and `blender_version_max` is absent or higher. Example: Mixamo Rig has max `5.5.999`; Mio3 UV has min `5.0.0` (its 4.x line is a different release).
2. Paid or off-platform add-ons: open the product page and read the **Blender Version** field (Superhive) and the changelog. A page that ends at 5.2 is "not confirmed for 5.3". Quote the date you looked.
3. Read `permissions`: in the 2026-12-17 index, 475 extensions ask for `files`, 49 for `network`, 49 for `clipboard`, one each for `camera`, `microphone`, `scripts`. A texture tool that wants `network` needs a reason.
4. Every add-on is arbitrary Python with the owner's rights. Platform extensions are reviewed and GPL; everything else is not. Unzip any downloaded add-on into its own empty folder and read `__init__.py` and the manifest (network calls, `subprocess`, file deletes) before installing; never run an installer exe for a Blender add-on.

## Uninstall and tidy

`extension remove <id>` (or Preferences > Get Extensions > Uninstall) removes code and disables it. A scene that used an add-on's custom data keeps the data; apply or bake before removing if the file must open elsewhere.
