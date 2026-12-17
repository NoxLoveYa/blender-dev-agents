# Safety rules for scripted Blender work

The owner's Blender and files are theirs. These rules mirror the agent's own safety section; the commands ran in headless 5.3.1.

## Backup before the first change

```python
import bpy, os, time
def backup_copy():
    fp = bpy.data.filepath
    if not fp:
        raise RuntimeError("untitled scene: ask the owner where to save it first")
    stem, _ = os.path.splitext(fp)
    base = "%s_before-agent_%s" % (stem, time.strftime("%Y%m%d-%H%M%S"))
    b, n = base + ".blend", 1
    while os.path.exists(b):                      # never overwrite an earlier backup
        n += 1; b = "%s-%d.blend" % (base, n)
    bpy.ops.wm.save_as_mainfile(filepath=b, copy=True)     # copy=True: the open file keeps its path and name
    return b
```

- Name: `<name>_before-agent_<yyyymmdd-hhmmss>.blend`, next to the file; if that name exists, `-2`, `-3`... (checked: two calls in one second gave `...-2.blend`, the first file untouched). Never overwrite a backup. Print the path and put it in the report.
- `copy=True` was checked: the copy exists, `bpy.data.filepath` is unchanged, the open file stays the open file.
- Untitled scene with content (`bpy.data.filepath == ""`): do not save into a temp folder silently. Ask where to save, or build in a new scene/collection the owner agrees to.
- One backup per session is enough; make another before a destructive pass (a rebuild that deletes objects, a purge, an import that replaces the world). It gets its own name: it never replaces the first, untouched one.
- Never save over the owner's file unless they ask. Never close, restart, revert or `open_mainfile` the owner's Blender. Never touch a Blender process you did not start.
- `bpy.data.is_dirty` stayed False after edits in a headless run, so it is not a reliable "unsaved changes" signal there (live behaviour not verified).

## Processes

- One Blender instance does one job: never send an MCP call while another runs. Two GPU jobs at once compete for VRAM and time, so timings and results become unreliable.
- Headless jobs in parallel: CPU cores - 2, one GPU render at a time.
- Record the PID of every process you start (`Start-Process -PassThru`), wait on that PID with a timeout, and stop only that PID. Never stop by name: the owner's Blender has the same name (`Get-Process blender` lists both; the owner's has a window title).
- Never sleep longer than 30 s in one call; poll the PID, the log or the output file.
- Before ending, check that nothing you started still runs, and remove scratch copies you made.

## Untrusted files

- A downloaded or received .blend runs scripts when autoexec is on: open it headless with `--disable-autoexec` (`-Y`) in its own new folder. In `--factory-startup` runs `preferences.filepaths.use_scripts_auto_execute` was False; do not turn it on.
- Rig UI scripts, drivers and add-ons inside a downloaded file are code: read what a file does before opening it in the owner's Blender.
- Imported assets (`import_asset`, downloads): write down source, author and licence before use; CC-BY needs credit; keep downloads out of the project repo.

## Costs and installs

- Ask first before `generate_3d` (may use a credit or monthly quota) and before buying or installing anything (add-ons, extensions, libraries).
- Telemetry: `get_addon_status` shows `telemetry_consent`. Tell the owner if it is on; `disable_telemetry` only on request.

## Live-session habits

- Put what you create into your own collection (`GEN_<asset>`); delete only that.
- Do not change the owner's units, render engine, view layer or world without saying so; if a render needs other settings, snapshot and restore them (`blender-render/references/workbench-and-review.md`) or render headless from a copy.
- A tool or add-on step that changes preferences (`compute_device_type`, enabling an add-on) changes the owner's preferences: prefer a headless run, or say so.
- Write non-ASCII text only with the write and edit tools, never PowerShell `Set-Content`, `Out-File` or `>`.

## When something goes wrong

Say what happened, what was changed, which backup exists, and what is needed from the owner. Do not retry a destructive step. If Blender closed between MCP calls, ask the owner to reopen the file (see `references/mcp.md`).
