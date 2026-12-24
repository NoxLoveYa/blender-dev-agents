# Output, batch and command-line renders (5.3)

Properties and command lines ran in headless 5.3.1 on Windows. `$B` below is the Blender executable (`BLENDER_EXE`, `blender` on PATH, or the OS default: `blender-scripting/references/headless.md`).

## Formats (`scene.render.image_settings`)

Set **`media_type` first** (5.0): `'IMAGE'`, `'MULTI_LAYER_IMAGE'`, `'VIDEO'`. Then `file_format` (assigning a format of another media type raises TypeError).

| Need | Settings |
|---|---|
| Game texture, still | `media_type='IMAGE'`, `file_format='PNG'`, `color_mode='RGBA'`, `color_depth='8'`, `compression=15` |
| Grading, 16-bit | PNG `color_depth='16'` or `OPEN_EXR`, `color_depth='16'` (half), `exr_codec='DWAA'` (lossy) / `'ZIP'` (lossless) |
| Passes in one file | `media_type='MULTI_LAYER_IMAGE'`, `file_format='OPEN_EXR_MULTILAYER'` |
| Web | `JPEG` (`quality=90`, `color_mode='RGB'`), `WEBP`, `AVIF` |
| Others | `TIFF` (`tiff_codec`), `HDR`, `BMP`, `TARGA`, `JPEG2000`, `DPX`, `CINEON` |
| Movie | `media_type='VIDEO'`, `file_format='FFMPEG'`, `ffmpeg.format='MPEG4'`, `ffmpeg.codec='H264'` (also `H265`, `AV1`, `PRORES`, ...), `ffmpeg.constant_rate_factor='MEDIUM'`, `ffmpeg.ffmpeg_preset='GOOD'`, `render.fps` |

Do not use `render.file_extension` to find movie outputs (it still read `.png` after switching to FFMPEG); list the folder instead. PNG and JPEG hold the viewed image; EXR holds scene-linear light (`references/colour-management.md`).

## Output path and naming

- `render.filepath`: `//renders/shot_####` (`//` = next to the .blend; the number of `#` pads the frame). No `#`: the frame number is appended. A still needs `write_still=True`; an animation needs `animation=True`.
- Animation of an image format writes `shot_0001.png ...`; a movie writes one file named `<name><start>-<end>.mp4` (checked: `mov_0001-0004.mp4`).
- A still of one frame in a loop: `s.frame_set(f)`, set `render.filepath`, `bpy.ops.render.render(write_still=True)` (verified; names `pf_001.png`, `pf_003.png`).
- `bpy.data.images["Render Result"].save_render(path)` writes the last render to a path of your choice.
- `render.use_overwrite=False` + `render.use_placeholder=True` let several processes share a frame range (each skips frames that already have a file); concurrent use is (unverified). A killed process leaves an empty placeholder, and later runs skip that frame (source): delete the 0-byte files first.
- Never overwrite the owner's renders: new folder or `_agent_<yyyymmdd-hhmmss>` suffix.

## Command line (flags run left to right)

```powershell
$B = $env:BLENDER_EXE    # or 'blender' when it is on PATH
# one frame, Cycles on OptiX, PNG, output set AFTER the .blend
& $B -b scene.blend -E CYCLES -o //renders/f_#### -F PNG -x 1 -f 1 -- --cycles-device OPTIX
# frame range as an animation
& $B -b scene.blend -E BLENDER_EEVEE -s 1 -e 120 -o //renders/a_#### -a
# settings tweak before rendering, abort with a code when the script fails
& $B -b --factory-startup --python-exit-code 1 scene.blend --python-expr "import bpy; bpy.context.scene.render.film_transparent=True" -f 1
```

- `-o` before the .blend is lost (loading resets it); `-f` before `-o` renders to the old path. Order: file, engine, output, format, frame.
- `-x 1` adds the extension; `-F PNG` (also JPEG, OPEN_EXR, OPEN_EXR_MULTILAYER, TIFF, ...: the `file_format` names). `-s/-e` frame range, `-j` step, `-S name` scene, `-t N` threads.
- `-- --cycles-device OPTIX` (after the double dash) forces the device; `OPTIX+CPU` adds the CPU.
- `--gpu-backend opengl|vulkan` forces the GPU backend for Eevee and Workbench (both rendered here). Vulkan is the 5.3 default on Windows x64.
- `--python-exit-code N` must come **before** `--python`/`--python-expr`: placed after, a failing script exits 0. Without it a script error also exits 0.
- `-b` with a scripted render: the script calls `bpy.ops.render.render(write_still=True)` itself; then no `-f` is needed.
- Render log text changed in 5.0 (single source: release notes via research): do not parse it; check the exit code and the output files.

## Background runs from an agent (PowerShell)

```powershell
$p = Start-Process $B -ArgumentList @('-b','scene.blend','-E','CYCLES','-o','//out/f_####','-f','1') `
     -PassThru -NoNewWindow -RedirectStandardOutput render.log -RedirectStandardError render.err
$p | Wait-Process -Timeout 600        # short jobs only: this kills a longer render, see the next section
if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force }       # by PID, only your own
```

`Start-Process -ArgumentList` splits an element at spaces (`'a b'` became two arguments): use `&` for arguments with spaces, or put quotes inside the string. Wait by PID with a timeout; never sleep more than 30 s in one call.

## Long animation: pause and resume

Render an image sequence, never a movie file: a stopped movie is lost, a stopped sequence loses one frame. Make the movie from the images afterwards.

```python
# blender -b scene.blend --python-exit-code 1 -P sequence.py       Cycles: add GPU setup and use_animated_seed (cycles.md)
import bpy, os
s = bpy.context.scene
out = bpy.path.abspath("//renders/shot_v01/")                      # new settings = new folder
os.makedirs(out, exist_ok=True)
s.render.use_persistent_data = True
ext = s.render.file_extension                                      # images only
for f in range(s.frame_start, s.frame_end + 1, s.frame_step):
    if os.path.exists(out + "STOP"):                               # pause: create this file; resume: delete it, rerun
        break
    done, tmp = f"{out}f_{f:04d}{ext}", f"{out}tmp_{f:04d}{ext}"
    if os.path.exists(done):
        continue
    s.frame_set(f); s.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    os.replace(tmp, done)                                          # the real name only once the file is whole
```

Start it in the background without a timeout and count the finished files. Bake simulations first (skipped frames break live ones). Two machines: give each its own frame range.

## Turntable

```python
import math, bpy
s = bpy.context.scene
pivot = bpy.data.objects.new("pivot", None); s.collection.objects.link(pivot)
subject.parent = pivot                                    # subject = the object to spin
s.frame_start, s.frame_end = 1, 120
pivot.rotation_euler = (0, 0, 0);                    pivot.keyframe_insert("rotation_euler", index=2, frame=1)
pivot.rotation_euler = (0, 0, math.radians(360));    pivot.keyframe_insert("rotation_euler", index=2, frame=121)
from bpy_extras import anim_utils
ad = pivot.animation_data
cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
for fc in cb.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
```

Key 360 deg at frame 121 and render 1 to 120, so the loop repeats without a double frame. `action.fcurves` no longer exists (5.0): use the channelbag. Constant speed needs LINEAR: the default Bezier eases in and out. Apply `EEVEE_FINAL` at 1080p, 30 fps, or Cycles with the user's preset (`references/cycles.md`) and `cycles.use_animated_seed=True`; `render.use_persistent_data=True` for both.

## Time budgets

Measure one frame, multiply, add 20 % and say it before starting. Count every step: render, denoise, filter, copy between machines, export. Seen here (RTX 5080 + Ryzen 9800X3D, Suzanne + plane, 1080p): Workbench 0.02 s, Eevee 0.34 s (no raytracing) to 0.5 s (raytracing, 128 samples), Cycles OptiX 256 samples 1.5 s, same on CPU at 64 samples 13 s. A real scene costs far more: measure its own frame. A 120-frame turntable at 5 s a frame is 10 minutes: run it headless, in the background.

Cycles over 30 minutes, or too slow: test first (`references/cycles.md`, Help the user choose). One GPU render at a time per machine.
