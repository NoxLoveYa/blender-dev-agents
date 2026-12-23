# Headless Blender (5.3)

All commands below ran on Windows with Blender 5.3.1 (Python 3.13.13). Flags are the same on every OS; only the executable path and the shell syntax differ.

## Finding Blender

Take the first that exists: `BLENDER_EXE` (environment variable), `blender` on PATH, then the OS default install:

| OS | Default executable |
|---|---|
| Windows | `C:\Program Files\Blender Foundation\Blender <ver>\blender.exe` (checked with 5.3) |
| macOS | `/Applications/Blender.app/Contents/MacOS/Blender` `(unverified)` |
| Linux | `/usr/bin/blender`, `/snap/bin/blender`, or `blender` inside the unpacked download `(unverified)` |

```powershell
$B = if ($env:BLENDER_EXE) { $env:BLENDER_EXE } elseif (Get-Command blender -ErrorAction SilentlyContinue) { 'blender' } else { 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' }
& $B --version      # prints "Blender 5.3.1" and the build date (checked)
```

```sh
B="${BLENDER_EXE:-$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)}"   # (unverified)
"$B" --version
```

5.3 is the targeted version. On an older or newer 5.x, expect small differences and apply the traps in `api-changes.md`; before 5.0 do not trust these paths and properties.

## The standard command

```powershell
& $B -b --factory-startup --python-exit-code 1 -P build.py -- --name crate --n 3
"exit $LASTEXITCODE"
```

```sh
"$B" -b --factory-startup --python-exit-code 1 -P build.py -- --name crate --n 3; echo "exit $?"
```

- `-b` background (no window), `--factory-startup` ignores the owner's startup file and preferences (repeatable results), `-P` = `--python`, `--python-expr "code"` for one-liners. Options are processed left to right.
- `--python-exit-code N` **first**: then an uncaught exception in the script exits N (checked: 7). Placed after the script flag, or left out, a failing script exits 0 (checked both). `sys.exit(3)` exits 3.
- Everything after a bare `--` is yours: `sys.argv[sys.argv.index("--") + 1:]`. Arguments with spaces survive the `&` call operator (`"a b"` arrived as one argument).
- Put the .blend before `-P` if the script needs its data: `blender -b file.blend -P script.py`. With `--factory-startup` and no file you get the default Camera, Cube and Light; `bpy.ops.wm.read_factory_settings(use_empty=True)` gives an empty scene.
- A downloaded or unknown .blend: add `--disable-autoexec` (`-Y`). Autoexec is already off in these runs (`preferences.filepaths.use_scripts_auto_execute` False); the flag is for safety on machines where it is on.
- `-t N` limits threads; `--gpu-backend opengl|vulkan` picks the Eevee/Workbench backend; `-- --cycles-device OPTIX` picks the Cycles device (more in `blender-render/references/cycles.md`).
- A script that asks for the GPU module in `-b` must call `gpu.init()` first (5.2+).

Skeleton:

```python
import bpy, sys, argparse
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args(argv)
# ... work ...
print("RESULT", {"tris": 1234})          # machine-readable line the agent greps for
```

Print one `RESULT {...}` line and write files to paths from arguments; the agent reads the exit code, the RESULT line and the output files, not the whole log.

## Look into a file, look at the result

```powershell
$e = "import bpy; [print('RESULT', o.name, o.type, tuple(round(x, 3) for x in o.dimensions)) for o in bpy.data.objects]"
& $B -b --factory-startup --disable-autoexec --python-exit-code 1 own.blend --python-expr $e     # objects and sizes (checked)
```

- **See the work:** render PNGs (`review_render()` in `blender-render/references/workbench-and-review.md`, about 0.02 s per small frame) and open them with your image-reading tool. Put them in the reply too: that is how the owner watches.
- **Each run starts empty:** nothing stays in memory between two runs. Save the .blend at the end of a step, or rebuild from the script. A crash costs one step.
- **Show it in Blender only when the owner asks:** `Start-Process $B -ArgumentList '"C:\path\result.blend"'` opens a new window on the finished file. Leave that window alone afterwards and write the next version to a new file name.

## Running from an agent (PowerShell; POSIX notes inline)

- Foreground, short: `& $B ...` then `$LASTEXITCODE` (POSIX: `"$B" ...` then `$?`).
- Background with a cap, by PID:

```powershell
$p = Start-Process $B -PassThru -NoNewWindow -ArgumentList @('-b','--factory-startup','--python-exit-code','1','-P','build.py') `
     -RedirectStandardOutput build.log -RedirectStandardError build.err
$p | Wait-Process -Timeout 600
if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force; "timeout" } else { "exit " + $p.ExitCode }
```

- POSIX, same cap: `timeout 600 "$B" -b --factory-startup --python-exit-code 1 -P build.py > build.log 2>&1; echo "exit $?"` (124 means the cap hit) `(unverified)`.
- `Start-Process -ArgumentList` splits an array element at spaces (`'a b'` became `a` and `b`). Avoid spaces in arguments there, or use `&`.
- Parallel jobs: start each with its own log files, collect the PIDs, wait on each with a timeout. 3 parallel jobs started with `Start-Process` finished cleanly here; two started with `Start-Job` hung once (see `api-changes.md`). Cap at CPU cores - 2; never two GPU renders at once.
- Stop only processes you started, by PID. Never stop by name: the owner's Blender has the same name.
- Output: the log is long (shader and add-on messages). Send it to a file and grep `RESULT`, `Error`, `Traceback`.
- Windows PowerShell 5.1: `2>&1` on `blender.exe` wraps each stderr line as a red `NativeCommandError`, even when the job works. Use `> build.log 2> build.err` and trust the exit code.
- `PermissionError` on a file downloaded seconds ago is usually the antivirus scan: retry once after a few seconds before you change anything.
- A job that needs a render result in another process: write a file, read the file. Never write to a `.blend` the owner has open: the next save in their window would undo it.

## One script, one purpose

`build_*.py` builds and saves; `measure_*.py` prints numbers; `review_*.py` renders views; `export_*.py` exports. Each re-runnable from a clean start, taking its paths as arguments (`references/builder-scripts.md`).

## Blender as a Python module (`bpy`)

```powershell
py -3.13 -m venv .venv          # POSIX: python3.13 -m venv .venv, then .venv/bin/python
.venv\Scripts\python.exe -m pip install bpy==5.3.1        # win_amd64 wheel is about 356 MB
.venv\Scripts\python.exe -I tool.py out\m
```

- Needs CPython **3.13 exactly** (`Requires-Python ==3.13.*`); wheels exist for Windows x64 and ARM, Linux x64, macOS ARM. The version should match the Blender you export for.
- Verified: `import bpy` reports 5.3.1 with `app.background` True; the default scene (Camera, Cube, Light) is loaded; `read_factory_settings(use_empty=True)`, a Workbench render to PNG, `save_as_mainfile`, the glTF add-on (`export_scene.gltf`) and the Cycles preferences are present.
- Not verified: Cycles GPU rendering from the module, and the 5.2 / 5.3 differences of its bundled add-ons.
- Use it for tests and pipelines that need no GUI; use the installed Blender for rendering on the owner's GPU setup. Run with `-I` (isolated) so a stray `bpy.py` in the working folder is not imported.

## Console and logging

`--log "render,cycles"` filters log categories; `--log-file path` writes to a file; `-d` debug is noisy. `blender --version` prints the build; `--help` lists flags (`-Y` autoexec off, `-X` factory startup, `-a` animation, `-c` command).
