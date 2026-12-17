# Asset Browser: libraries, catalogues, import, extensions

Facts from the 5.3 manual (Asset Libraries preferences, Asset Browser) and checks in Blender 5.3.1 headless.

## Set up a local library

1. Make an empty folder, e.g. `~/BlenderAssets/library` (outside any git repo that is public).
2. Edit > Preferences > File Paths > Asset Libraries, press **+**, pick the folder, name it. Every `.blend` in it and its subfolders contributes its assets. Options per library: **Import Method** (Link, Append, Append (Reuse Data), Pack) and **Relative Path**.
3. Script: `bpy.context.preferences.filepaths.asset_libraries.new(name='Mine', directory=os.path.expanduser('~/BlenderAssets/library'))`. Library properties (5.3): `name, enabled, path, import_method, use_relative_path, remote_url, extension_id, is_project_defined, use_auth_token`. A fresh profile holds one `User Library` at `Documents\Blender\Assets`.
4. Defaults seen in 5.3: `import_method` = **PACK**, `use_relative_path` = True.
5. Preferences saved in the profile; a script run with `--factory-startup` does not keep the library.

## Open it

Split an area, Editor Type > **Asset Browser**. Left region (toggle with **T**): Asset Library list (All Libraries, Current File, Essentials, your libraries) and the catalog tree. Right region (**N**): metadata. The Import Method in the header applies to libraries other than Current File and Essentials; "Follow Asset or Preferences" uses the library setting.

| Method | Result | Use when |
|---|---|---|
| Link | read-only reference; library changes flow into every file that links it | shared kit you keep updating |
| Append | independent copy with dependencies; each drag makes a new copy | one-off use, edit freely |
| Append (Reuse Data) | copy that reuses data already in the file (enum `APPEND_REUSE`; behaviour not tested) | many drags of the same asset |
| Pack | linked data packed into the file | self-contained files to hand over (the 5.3 default) |

Online libraries do not support Link (manual). Collections dragged into the viewport can be added as an instanced collection (Instance option) or as the full hierarchy.

## Make assets

GUI: right-click an object, material, collection, world, node group or pose, **Mark as Asset**; save the `.blend`. Then catalogue: add catalogs in the left region (double-click renames, drag reparents); drag assets onto a catalog. Catalog definitions are stored in a `blender_assets.cats.txt` file in the library root (manual); 5.3 lets you move or rename assets that live in external `.asset.blend` files from the browser.

Script (verified: `asset_mark()` works on ID types such as node groups, objects and materials):

```python
import os
mat.asset_mark(); mat.asset_data.description = 'Mossy stone'; mat.asset_data.author = 'me'
mat.asset_data.tags.new('stone'); mat.asset_data.license = 'CC0'
mat.asset_generate_preview()                      # thumbnail (exists; GUI draws it automatically)
bpy.data.libraries.write(os.path.expanduser('~/BlenderAssets/library/stone.blend'), {mat}, fake_user=True)
```

`asset_data` fields: `author, description, copyright, license, tags, active_tag, catalog_id, catalog_simple_name, use_preferred_import_method, preferred_import_method`. `catalog_id` must name an existing catalog (UUID from the cats file); create the catalog in the GUI first. Operators in `bpy.ops.asset`: `mark, clear, catalog_new, catalog_delete, catalogs_save, library_refresh, tag_add, asset_download`, and others.

Name assets for what they are (`Rock_Mossy_01`), keep one asset type per file when sharing, and write a description.

## Use an asset from a script (headless)

The Asset Browser loads asynchronously; operators that depend on it (for example `object.modifier_add_node_group` with an asset library type) were CANCELLED in a background run ("Asset loading is unfinished"). Use file-level calls:

```python
bpy.ops.wm.append(filepath=f'{blend}\\NodeTree\\Array', directory=f'{blend}\\NodeTree\\', filename='Array')   # FINISHED, brings dependencies
bpy.ops.wm.link(filepath=..., directory=..., filename=...)                                                      # FINISHED; linked ids have library set
with bpy.data.libraries.load(blend, link=False, assets_only=True) as (src, dst):
    dst.materials = [m for m in src.materials if m == 'Stone']                                                  # list = names in the file
```

Folder name inside the blend by type: `Object, Material, NodeTree, Collection, World, Action, Image`. The bundled Essentials sit under `<Blender>\5.3\datafiles\assets\` (nodes, hair, brushes and more).

## Extension asset libraries (5.3)

- Install like any extension (`blender --online-mode --command extension install poly_haven`, or Preferences > Get Extensions, filter Asset Libraries). The library appears under Preferences > File Paths > Asset Libraries with `extension_id` `blender_org.poly_haven`, **disabled** after a CLI install; tick it (Python: `lib.enabled = True`, then `lib.is_available()` was True).
- Assets download on demand; this needs **Online Access** (Preferences). Browser filter **Access**: Online and Offline / Online Only / Offline Only. Context menu: Refresh Remote Listing, **View Extension**.
- Disable a library to hide it without uninstalling; disable the repository to hide all its libraries. A library cannot be removed from the list; uninstall the extension.
- The Essentials library has a **Include Online Essentials** option that adds assets hosted online (needs Online Access).
- Authors can publish replacements for newer Blender versions by naming a second file `my_asset@b5_3.blend` (used from 5.3 up). Access tokens for private libraries go in the library's Advanced settings, or the repository's token if it shares it.
- Python (5.3): `asset_libraries.new(...)` accepts `remote_url` and `extension_id`; `UserAssetLibrary.is_available()` checks the library, its extension and the repository are enabled.

## Project libraries (single source, 5.3 project page)

A library kept under the project root can be stored with a `{project_root}` path so it travels with the project. Property `is_project_defined` exists on library entries (checked); how to define a project was not re-checked here.

## Traps

- A linked asset is read-only and breaks when the library moves: use Pack or Append for files you hand over, or keep **Relative Path** on and move library and project together.
- A library folder with thousands of blends scans slowly the first time; split by category.
- Marking an asset does not save it: save the `.blend` into the library folder, then **Refresh** (right-click in the browser, or `bpy.ops.asset.library_refresh()`).
- Downloaded `.blend` files are untrusted; Auto Run Python Scripts stays off (`preferences.filepaths.use_scripts_auto_execute` is False by default).
