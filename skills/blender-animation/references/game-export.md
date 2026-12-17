# Game clips: names, loops, ranges, export checks

Verified headless on 5.3.1 unless marked. Engine facts from Godot, Epic and Roblox docs; format settings live in `blender-export`.

## Clip checklist

- [ ] One action per clip, one slot, name = the engine clip name (`walk-loop`, `idle-loop`, `jump`).
- [ ] `use_fake_user = True`; manual frame range set (`use_frame_range`, `frame_start`, `frame_end`).
- [ ] Loops: last key equals first key (`loop_seam` empty). Non-loops: ends on a held pose.
- [ ] fps matches the engine project (glTF stores seconds).
- [ ] Constraints, IK and drivers baked onto the deform bones (FBX) or sampled (glTF).
- [ ] Rig at its rest pose when the clip starts and ends the same way as the engine's idle.
- [ ] Root motion decided: in place or root-driven.
- [ ] Re-import and read back names, ranges and seconds (`blender-export/references/verify.md`).

## Seam and clip list (verified)

```python
from bpy_extras import anim_utils
def loop_seam(act, slot, tol=1e-4):
    """F-curves whose first and last key differ; an empty list means the loop closes."""
    cb = anim_utils.action_get_channelbag_for_slot(act, slot)
    return [(fc.data_path, fc.array_index) for fc in cb.fcurves
            if len(fc.keyframe_points) > 1
            and abs(fc.keyframe_points[0].co[1] - fc.keyframe_points[-1].co[1]) > tol]

fps = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base
for a in bpy.data.actions:
    print(a.name, tuple(a.frame_range), round((a.frame_range[1] - a.frame_range[0]) / fps, 3), "s", a.use_fake_user)
```

Duration is **last minus first**: keys 1 to 24 at 24 fps give 0.958 s, keys 1 to 25 give 1.0 s. A cycle that must last exactly 1 s therefore keys 25 = 1 and ranges 1 to 25.

## The duplicate end frame

Time-based engines (Godot, Unity, glTF players) wrap by time, so keep the last key equal to the first and let the engine skip the duplicate. Frame-sampled bakes can show the repeated frame as a one-frame hold; CGDive's Game Rig Tools **Loop** option skips the last baked frame to avoid that, and says Unreal needs the repeated frame (single source). Decide per engine, then judge the loop **in the engine**.

## Per engine

| Engine | Clips from Blender | Loop flag | Notes |
|---|---|---|---|
| Godot 4 (glTF) | one glTF holds all clips; NLA mode names them after tracks (verified), Actions mode after actions | Name the clip starting or ending with `loop` or `cycle` (`walk-loop`); no hyphen is needed (Godot docs) | Single-frame pose actions only carry moving tracks: enable `animation/import_rest_as_RESET` or reset bones before play (`character-to-godot`) |
| Unity (FBX) | takes in one FBX; names come from actions or NLA strips | Set Loop Time per clip in the Animation tab of the importer (engine side) | Humanoid avatar maps the rig; see `blender-export/references/unity.md` |
| Unreal (FBX) | Epic's skeletal-mesh page says only one animation per skeletal mesh imports from one FBX, so export one FBX per clip | Set in the animation asset | `blender-export/references/unreal.md` |
| Roblox (FBX) | Roblox's specification says only a single animation track exports with a mesh, so one export per clip | Set in the animation editor or script | `blender-export/references/roblox.md` |

## Export loops

glTF, all clips in one file (tested: names `walk-loop`, `idle-loop`):

```python
# one NLA track per clip, rig.animation_data.action = None
bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
    export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_def_bones=True)
```

Modes (`export_animation_mode`): `ACTIONS` (every action incl. fake-user ones, named after the action), `NLA_TRACKS` (named after tracks), `ACTIVE_ACTIONS` (only the assigned action, merged into one animation named `Animation`), `SCENE`, `BROADCAST`.

FBX, all clips as takes honouring each action's range (tested: `...|walk-loop` 1 to 25, `...|idle-loop` 1 to 49):

```python
bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
    add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
    bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True)
```

One clip per file for Unreal and Roblox: set `rig.animation_data.action` / `action_slot`, set the **scene frame range to the clip** (`scene.frame_start`, `frame_end`) and export with `bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False`. Tested: the file holds one take named `Scene` with the clip's length (25 keys gave 25 frames; Blender's FBX importer shows it shifted by one frame, 2 to 26); name the **file** after the clip. Without the matching scene range that mode baked frames 1 to 250, so the clip arrived padded.

## Root motion

- **In place:** the root stays at the origin; the engine moves the body at speed `stride / cycle seconds` (`cycles.md`). Simple, feet can slide if the speeds disagree.
- **Root motion:** the root bone carries the travel; the engine applies it (Godot: root motion track on the animation tree; Unity: Apply Root Motion; Unreal: root motion in the asset) `(engine settings from memory, not checked)`.
- Mixamo puts motion on `Hips`; its "In Place" clips remove travel; an extension can bake the hips travel to a root bone (`mixamo-fbx-import.md`). Pick one family per character. Zero the rig's pose position before an export, or root motion can leak into other clips (Auto-Rig Pro warns of this on FBX).

## Traps

- Keep clip names to letters, digits, `-` and `_`; FBX takes are written `<object>|<name>` and spaces or `|` in a name are asking for trouble `(not tested)`.
- Changing fps after export changes durations in seconds; re-export and reimport in the engine.
- Export with the pose cleared (Playermotion lists posing before export as a pitfall).
