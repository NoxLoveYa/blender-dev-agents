---
name: blender-animation
description: "Animation in Blender 5.3: keyframes, the Graph Editor, actions with slots, the NLA, walk, run and idle cycles, game loops and root motion, camera animation (rigs, shake, focus pull, cuts, turntables), character craft (blocking to splining, motion paths, pose library, IK/FK, lip sync), props on characters (Child Of hand-offs, sockets), animation per art style (anime on twos, PS1, cartoon), motion libraries and licences (Mixamo, Rokoko, CMU), mocap retargeting, and exporting clips to engines. Use for any animation, camera-move or prop-in-hand question or task."
metadata:
  opencode/autoinvoke: false
---

# Animation

Target: render may keep constraints, drivers, live physics and any fps; game bakes onto deform bones and keys, loops each clip and fixes the fps.

Rigs and weights: `blender-rigging`. Jiggle, cloth, rigid body and baking sims: `blender-simulation`. File formats and engine settings: `blender-export`. Verified in Blender 5.3.1 headless unless marked `(unverified)`.

## Rules

1. **Set the frame rate first** (`scene.render.fps`, `fps_base`): 24 for film feel, 30 or 60 for most games. Changing it after keying shifts timing in seconds.
2. **One action per clip**, named for the engine (`walk-loop`, `idle-loop`, `jump`); give each a fake user (shield icon, `use_fake_user = True`) or it is lost on save.
3. **A loop's last key equals its first** (key 25 = key 1 for a 24-frame cycle). Check with `loop_seam` (`references/game-export.md`); a seam hitch is the commonest rework.
4. **5.x actions are slotted.** `action.fcurves` is gone (5.0): F-curves live in `action.layers[0].strips[0].channelbags`. Use `bpy_extras.anim_utils`, never the old API (`blender-scripting/references/api-changes.md`).
5. **Decide root motion before keying:** in place (the engine moves the body) or the root bone carries travel. Do not mix within one rig.
6. **Bake constraints, IK and drivers onto the deform bones** before an FBX export; glTF samples them. Keep rotation modes consistent per bone.
7. **Stepped looks:** set keys to `CONSTANT`, or add a Stepped modifier (`references/animation-per-style.md`). glTF keeps the steps because the exporter samples every frame (13 samples for a 13-frame clip, tested).
8. **FBX: export clips as takes, not "Scene":** `bake_anim_use_all_actions=True` or NLA strips honour each clip's range; the default single-action export baked the whole scene range 1 to 250 (tested).
9. Never delete a clip's only user: push it to an NLA strip or keep the fake user.

## Routing

| Task | Load |
|---|---|
| Keys, interpolation, Graph Editor, Dope Sheet, F-curve modifiers, timing and spacing | `references/keyframes-graph.md` |
| Actions with slots, NLA tracks and strips, push down, bake | `references/actions-nla.md` |
| Walk, run, idle, jump: key poses, frame counts, mirror, pose library | `references/cycles.md` |
| Game clips: names, loops, ranges, root motion, per-engine export checks | `references/game-export.md` |
| Mixamo and mocap: import, retarget by constraints, bake | `references/mocap-retarget.md` |
| Camera rigs, shake, focus pull, cuts, shots, turntable, camera bake | `references/camera-animation.md` |
| Blocking to splining, motion paths, 12 principles, IK/FK switch, lip sync | `references/character-craft.md` |
| Props in hands: Child Of hand-offs, sockets, two-handed, export | `references/props-on-characters.md` |
| Anime on twos, PS1 and PS2, cartoon, realistic, in-place clips | `references/animation-per-style.md` |
| Mocap libraries and licences (Mixamo, Rokoko, CMU, Quaternius) | `references/motion-libraries.md` |
| Video mocap, Cascadeur, pose references | `references/motion-tools.md` |

## Teach

- A key stores a value at a frame; the interpolation and handles between keys shape the motion.
- An action holds a clip's curves; a slot says which data-block they drive; the NLA stacks and times actions.
- Poses give the story; timing and spacing give the weight. Block the key poses first, then refine.

## Do

1. Set fps and the frame range. Key the contact pose at frame 1, mirror it, close the loop.
2. Add in-betweens (down, passing, up), check the Graph Editor curves for pops.
3. Name and fake-user the action, set its manual frame range, push it to an NLA track.
4. Run `loop_seam` and list clips (name, range, seconds).
5. Export (`blender-export`) and re-import headless to read the clip names and ranges back.
6. Judge the loop in the engine; fix in Blender, not in the engine.

## Learn more

- *How to Animate a Walk Cycle! [BEGINNER FRIENDLY]*, Crashsune Academy, https://www.youtube.com/watch?v=_DLSWiZ6NHo, beginner, free.
- *Blender to Godot: Rigged Character Workflow* (chapters: looping animations, idle/walk/run/crouch, jump), CGDive, https://www.youtube.com/watch?v=qwz9aPdVoFg, intermediate, free.
- *Create a Walk Cycle animation in Blender*, Pierrick Picaut, https://www.youtube.com/watch?v=SLh3hUIxv1s, beginner to intermediate, free.
- *Animation Fundamentals*, Blender Studio, https://studio.blender.org/training/animation-fundamentals, beginner to intermediate, subscription.
