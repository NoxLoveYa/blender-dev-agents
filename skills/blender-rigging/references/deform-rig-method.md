# Deform-only game rig from a control rig

Method from CGDive's *Blender to Godot: Rigged Character Workflow* and *Game Rig Tools* (videos read as excerpts only; the code below is ours and was run in 5.3.1 headless, pose error 0.0 over frames 1, 7, 13, 19; two clips baked in a row both exact, error 0.0).

## Idea

- **Control rig:** the animator's rig (IK, FK, stretch, pivots). Rigify output or your own.
- **Game rig:** a copy with only the deform bones. Each bone is **constrained** to the control rig's bone of the same name, never parented to it. Animate the control rig, bake onto the game rig, export the game rig.
- Why: the export holds no control, IK or pole bones, the hierarchy stays clean, and a bake gives the engine plain bone curves.

## Two setups

| Setup | Constraints on each game bone | Hierarchy | Use |
|---|---|---|---|
| **A, hierarchy** (CGDive: 80 to 90 percent of cases) | Copy Location + Copy Rotation | kept (nearest deform ancestor) | Humanoids, retargeting, Godot / Unity / Unreal; limited squash and stretch, no volume keeping |
| **B, flat** | Copy Transforms (copies scale too) | none, all bones unparented | Volume-keeping stretch (cartoon limbs); engines that cope with a flat skeleton |

## Code (setup A or B)

```python
import bpy
from bpy_extras import anim_utils

def make_game_rig(ctrl, flat=False):
    data = ctrl.data.copy(); data.name = ctrl.name + "_game"
    game = bpy.data.objects.new(ctrl.name + "_game", data)
    for c in ctrl.users_collection: c.objects.link(game)
    bpy.context.view_layer.objects.active = game
    bpy.ops.object.mode_set(mode='EDIT')
    eb = data.edit_bones
    def deform_parent(b):
        p = b.parent
        while p and not p.use_deform: p = p.parent
        return p.name if p else None
    keep = {b.name: (None if flat else deform_parent(b)) for b in eb if b.use_deform}
    for b in [b for b in eb if not b.use_deform]: eb.remove(b)
    for n, p in keep.items(): eb[n].parent = eb[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in game.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        if flat:
            c = pb.constraints.new('COPY_TRANSFORMS'); c.target = ctrl; c.subtarget = pb.name
        else:
            for kind in ('COPY_LOCATION', 'COPY_ROTATION'):
                c = pb.constraints.new(kind); c.target = ctrl; c.subtarget = pb.name
    return game

def bake_game(game, f0, f1):
    # do_constraint_clear=False: the constraints must survive until the LAST clip is baked
    opts = anim_utils.BakeOptions(only_selected=False, do_pose=True, do_object=False, do_visual_keying=True,
        do_constraint_clear=False, do_parents_clear=False, do_clean=True, do_location=True, do_rotation=True,
        do_scale=False, do_bbone=False, do_custom_props=False)     # do_scale=True for setup B
    return anim_utils.bake_action(game, action=None, frames=range(f0, f1 + 1), bake_options=opts)

def clear_game_constraints(game):
    for pb in game.pose.bones:
        for c in list(pb.constraints): pb.constraints.remove(c)
```

`bake_action` returns a new action named `Action`; rename it to the clip name (`act.name = "walk-loop"`). The slot is `OB<object name>`. With `do_constraint_clear=True` the first bake would strip the constraints and the next clip would bake the unconstrained rig (wrong pose, verified): bake every clip with `False`, then call `clear_game_constraints(game)` once.

## Steps

1. Weight the mesh to the **control rig**'s deform bones (Rigify: `DEF-*`). Controls have Deform off.
2. `game = make_game_rig(ctrl)`; weight transfer is not needed because bone names match: move the Armature modifier to `game` (`mod.object = game`) or re-parent the mesh.
3. Animate the control rig. For each clip set it as the control rig's action, `bake_game(game, start, end)`, rename the result, push to NLA (`blender-animation/references/actions-nla.md`). The constraints stay on the game rig for every clip.
4. Fix the hierarchy if setup A needs a different parent (clavicle under chest, legs under hips): mute the constraints on the **game rig only**, parent with Keep Offset (Ctrl+P), unmute. Never mute the control rig. Do it before the bakes.
5. After the last clip: `clear_game_constraints(game)`.
6. Export the game rig plus meshes (`blender-export`).

## Rules and traps

- Keep "unmute constraints before bake" behaviour: muted constraints bake nothing (CGDive).
- **Loop** in Game Rig Tools' bakery skips the last frame so a walk has no duplicate frame; some engines (Unreal, per CGDive, single source) need the repeated frame. Pick per engine and check the seam in it.
- Rename baked actions or they keep `.001` suffixes (Game Rig Tools note).
- The Armature modifier and vertex groups go to the game rig; the control rig keeps its own copy of the mesh if you still animate against it.
- Rigify rigs: all `DEF-*` bones are deform, including twist bones (`DEF-thigh.L.001`). Setup A keeps them; merge or drop twist bones if the engine rig has none (Godot humanoid, Roblox R15).
- After `clear_game_constraints`, check `[len(pb.constraints) for pb in game.pose.bones]` is all zeros; before it (between clips) the counts must not be zero.

## Game Rig Tools (paid add-on, same method)

CGDive's add-on automates this: tag deform bones, select the control rig, Generate Deform Rig, and use Action Bakery to bake several actions with per-action Loop and push to NLA. Pay-what-you-want, recommended $15. The newest build listed was for Blender 4.1 at the time of the search; Blender 5.x support is `(unverified)`. The code above does the same job without it.
