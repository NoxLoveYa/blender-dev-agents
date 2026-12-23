# Safety rules for scripted Blender work

The owner's Blender and files are theirs. These rules mirror the agent's own safety section; the commands ran in headless 5.3.1.

## Backup before the first change

```python
import os, shutil, time
def backup_copy(fp):                              # fp: the owner's .blend on disk
    base = "%s_before-agent_%s" % (os.path.splitext(fp)[0], time.strftime("%Y%m%d-%H%M%S"))
    b, n = base + ".blend", 1
    while os.path.exists(b):                      # never overwrite an earlier backup
        n += 1; b = "%s-%d.blend" % (base, n)
    shutil.copy2(fp, b)
    return b
```

- Name: `<name>_before-agent_<yyyymmdd-hhmmss>.blend`, next to the file; if that name exists, `-2`, `-3`... (checked: two calls in one second gave `...-2.blend`, and the copy has the same bytes). Never overwrite a backup. Print the path and put it in the report.
- One backup per session is enough; make another before a destructive pass (a rebuild that deletes objects, a purge, an import that replaces the world).
- Write your result to a new file. Never save over the owner's file unless they ask.

## The owner has the file open

- A headless run reads the file on disk, not what is on their screen: ask them to save first (`Ctrl+S`). A scene that was never saved is invisible to you: ask them to save it and give you the path.
- Do not write to that file while it is open: their next save would erase your work. Write a new file and tell them its path; they open it, or bring parts in with File > Append.
- Never close, restart or send input to a Blender you did not start.

## Processes

- Two GPU jobs at once compete for VRAM and time, so timings and results become unreliable.
- Headless jobs in parallel: CPU cores - 2, one GPU render at a time.
- Record the PID of every process you start (`Start-Process -PassThru`), wait on that PID with a timeout, and stop only that PID. Never stop by name: the owner's Blender has the same name (`Get-Process blender` lists both; the owner's has a window title).
- Never sleep longer than 30 s in one call; poll the PID, the log or the output file.
- Before ending, check that nothing you started still runs, and remove scratch copies you made.

## Untrusted files

- A downloaded or received .blend runs scripts when autoexec is on: open it headless with `--disable-autoexec` (`-Y`) in its own new folder. In `--factory-startup` runs `preferences.filepaths.use_scripts_auto_execute` was False; do not turn it on.
- Rig UI scripts, drivers and add-ons inside a downloaded file are code: read what a file does before opening it in the owner's Blender.
- Imported assets and downloads: write down source, author and licence before use; CC-BY needs credit; keep downloads out of the project repo.

## Costs and installs

- Ask before anything that uses money, credits or a monthly quota (AI model generators too), and before buying or installing anything (add-ons, extensions, libraries).

## Working in the owner's scene

- Put what you create into your own collection (`GEN_<asset>`); delete only that.
- Do not change the owner's units, render engine, view layer or world without saying so; if a render needs other settings, snapshot and restore them (`blender-render/references/workbench-and-review.md`) or render from a copy.
- Run with `--factory-startup` and never call `bpy.ops.wm.save_userpref()`: the owner's preferences stay as they are.
- Write non-ASCII text only with the write and edit tools, never PowerShell `Set-Content`, `Out-File` or `>`.

## When something goes wrong

Say what happened, what was changed, which backup exists, and what is needed from the owner. Do not retry a destructive step.
