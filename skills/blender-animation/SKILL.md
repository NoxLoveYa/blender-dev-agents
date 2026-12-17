---
name: blender-animation
description: "Animation in Blender 5.3: keyframes, Graph Editor, actions with slots, the NLA, walk, run and idle cycles, game loops and root motion, camera animation, character craft (blocking, motion paths, IK/FK, lip sync, squash and stretch), held weapons and props (Child Of, sockets), animation per art style, motion libraries (Mixamo, Rokoko, CMU), FBX import and retargeting, and clip export to engines. Use for any animation, camera-move or prop-in-hand question or task."
metadata:
  opencode/autoinvoke: false
  blender-dev-agents: true
---

# Animation

Target: render may keep constraints, drivers, live physics and any fps; game bakes onto deform bones and keys, loops each clip and fixes the fps.

Rigs and weights: `blender-rigging`. Jiggle, cloth, rigid body and baking sims: `blender-simulation`. File formats and engine settings: `blender-export`. Verified in Blender 5.3.1 headless unless marked `(unverified)`.

## Rules

1. **Set the frame rate first** (`scene.render.fps`, `fps_base`): 24 for film feel, 30 or 60 for most games. Changing it after keying shifts timing in seconds.
2. **One action per clip**, named for the engine (`walk-loop`, `idle-loop`, `jump`); give each a fake user (`use_fake_user = True`) or it is lost on save.
3. **A loop's last key equals its first** (key 25 = key 1 for 24 frames). Check with `loop_seam` (`references/game-export.md`).
4. **5.x actions are slotted.** `action.fcurves` is gone (5.0): use `bpy_extras.anim_utils` (`blender-scripting/references/api-changes.md`).
5. **Decide root motion before keying:** in place (the engine moves the body) or the root bone carries travel. Do not mix within one rig.
6. **Bake constraints, IK and drivers onto the deform bones** before an FBX export; glTF samples them. Keep rotation modes consistent per bone.
7. **Stepped looks:** set keys to `CONSTANT`, or add a Stepped modifier (`references/animation-per-style.md`). glTF keeps steps (sampled per frame, tested).
8. **FBX: export clips as takes:** `bake_anim_use_all_actions=True` or NLA strips honour each clip's range; the default export baked scene range 1 to 250 (tested).
9. Never delete a clip's only user: push it to an NLA strip or keep the fake user.

## Routing

| Task | Load |
|---|---|
| Keys, interpolation, Graph Editor, Dope Sheet, F-curve modifiers, timing and spacing | `references/keyframes-graph.md` |
| Actions with slots, NLA tracks and strips, push down, bake | `references/actions-nla.md` |
| NLA layers, tweak mode, crossfades, track controls | `references/nla-layering.md` |
| Walk, run, idle, jump: key poses, frame counts, mirror | `references/cycles.md` |
| Blocking a cycle by hand, polish checks, idle | `references/cycle-blocking.md` |
| Walk travelling along a path (Follow Path, speed = stride) | `references/walk-along-path.md` |
| Game clips: names, loops, ranges, root motion, per-engine export checks | `references/game-export.md` |
| Mixamo and mocap: import, retarget by constraints, bake | `references/mocap-retarget.md` |
| FBX importers, Mixamo scale, retarget add-on status | `references/mixamo-fbx-import.md` |
| Camera rigs, shake, focus pull, cuts, shots, turntable, camera bake | `references/camera-animation.md` |
| DoF settings, markers, fix to camera, world-space copy | `references/camera-extras.md` |
| Blocking, motion paths, 12 principles, IK/FK switch, lip sync | `references/character-craft.md` |
| Squash and stretch: Stretch To, Maintain Volume | `references/squash-stretch.md` |
| Props in hands: Child Of hand-offs, sockets, two-handed, export | `references/props-on-characters.md` |
| Weapons: hold bones, grip layer, combat idle and attacks | `references/weapon-grips.md` |
| Anime on twos, PS1 and PS2, cartoon, realistic, in-place clips | `references/animation-per-style.md` |
| Mocap libraries and licences | `references/motion-libraries.md` |
| Video mocap, Cascadeur, pose references | `references/motion-tools.md` |

## Teach

- A key stores a value at a frame; interpolation and handles shape the motion between keys.
- An action holds a clip's curves; a slot names the data-block they drive; the NLA stacks clips.
- Poses give the story; timing and spacing give the weight. Block the key poses first, then refine.

## Do

1. Set fps and the frame range. Key the contact pose at frame 1, mirror it, close the loop.
2. Add in-betweens (down, passing, up), check the Graph Editor curves for pops.
3. Name and fake-user the action, set its manual frame range, push it to an NLA track.
4. Run `loop_seam`, list clips (name, range, seconds), export (`blender-export`) and re-import headless to read them back.
5. Judge the loop in the engine; fix it in Blender.

## Learn more

- *How to Animate a Walk Cycle!*, Crashsune Academy, https://www.youtube.com/watch?v=_DLSWiZ6NHo, beginner, free.
- *Blender to Godot: Rigged Character Workflow*, CGDive, https://www.youtube.com/watch?v=qwz9aPdVoFg, intermediate, free.
- *Animation Fundamentals*, Blender Studio, https://studio.blender.org/training/animation-fundamentals, subscription.
