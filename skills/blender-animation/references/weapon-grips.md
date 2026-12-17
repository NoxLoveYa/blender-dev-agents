# Held weapons: hold bones, grip layers, combat clips

Bone parenting, `Action.copy` and curve removal checked on Blender 5.3.1 headless; the layering code is in `nla-layering.md`. The workflow follows a 2018 sword-and-shield tutorial series (Blender 2.7x) with its UI steps translated to 5.3; UI keys below were not run. Props that change hands (Child Of): `props-on-characters.md`. Modelling the sword and shield: `blender-props/references/weapons-and-shields.md`. Engine sockets: `character-to-godot`, `character-to-roblox`.

## Hold bones

1. In Edit Mode extrude (E) a **hold bone** from each hand bone's tip and make it parented to the hand but **not connected** (`b.use_connect = False`; UI: Alt+P > Disconnect Bone). Deform off. Name them `hold.L` and `hold.R`.
2. Put the head at the grip (palm centre). A separate hold bone lets you move the grip without touching the hand's weights.
3. Parent the prop to it. UI: in Pose Mode snap the 3D cursor to the hold bone (Shift+S > Cursor to Selected), snap the prop to the cursor (Selection to Cursor), then select the prop, the armature and the hold bone and use Ctrl+P > Bone. By script:

```python
prop.parent = rig; prop.parent_type = 'BONE'; prop.parent_bone = "hold.R"
prop.parent_bone_head_tail_factor = 0.0      # origin at the bone head (default 1.0 = tail)
prop.matrix_parent_inverse = Matrix.Identity(4); prop.location = (0, 0, 0)
```

Checked: the prop origin landed on the hold bone's head and followed a hand rotation. **The prop's local axes are the bone's axes**: local Y ran along the bone and local Z pointed to world -Y, so a sword modelled along Z lay sideways. Model the blade along +Y with the origin at the grip centre, or rotate the prop 90 degrees.

4. A shield: apply its modifiers, join its parts (or keep the emblem as a child so it can change) and parent it to `hold.L` the same way.

## The grip layer

Key one pose on the finger bones and the hold bone (location and rotation) in an action `grip.R`, give it a fake user, and layer it over every other clip: a **higher NLA track**, REPLACE, extrapolation HOLD (checked, `nla-layering.md`). Only the channels the grip keys are overridden, so idle, walk and attack clips need no finger keys. `grip.L` for the shield is a second track, or one action keyed for both hands. Copy the pose to the other hand with Ctrl+C then Ctrl+Shift+V in Pose Mode (`pose.paste(flipped=True)`), then adjust the hold bone: the thumb needs room. Check clipping from the side.

For a game export, bake the layered result onto the deform bones (`actions-nla.md`); engines do not read NLA layers.

## Combat clips

- **Combat idle:** put the armour and weapon on first. Stance: lead foot forward, body lowered and turned sideways, sword ready, shield up, head forward. Key frame 1, a hip dip and a small arm turn about halfway, and the first pose again on the last key. The tutorial's idle ended on frame 38 with a copy of frame 1 at 39; keep the last key equal to the first (`game-export.md`).
- **Attack:** start from the idle pose on frame 1. Wind-up around frame 10: arm back over the shoulder, shield up, body turned to add force. The front foot steps and rolls to the ball. Duplicate the first column of keys to about frame 30 so the clip returns to the stance; delay the IK foot a couple of frames after the body and lift it mid-step.
- **Variants:** duplicate the action (`act.copy()` keeps the slot and curves) and remove the curves of the bones that should differ (`cb.fcurves.remove(fc)`; an emptied group disappears). A lunge is an attack with the sword arm re-keyed pointing forward; a punch hides the weapon and turns the upper body instead of swinging the arm.
- Check each wind-up for the elbow clipping into the armour: fix the mesh (loops, edge slide) or a shape key (`blender-characters/references/gear-swap.md`).

## Arcs of the blade

Add a temporary non-deform bone from the hold bone to the sword tip (turn the armature's X-Axis Mirror, `rig.data.use_mirror_x`, off so only one bone is made), parented to the hold bone. Keep hold and tip bones in a control bone collection, not a deform one (`blender-rigging/references/armature-basics.md`). Pose > Motion Paths > Calculate with a range that starts at the wind-up (`rig.pose.animation_visualization.motion_path.frame_start` and `frame_end`; the calculate call is in `character-craft.md`). Recalculate after every key change and smooth the arm keys until the arc is clean and the blade follows it. Delete the tip bone before export.

## Traps

- A prop parented to a bone's tail floats at the end of the hand: use a hold bone and `parent_bone_head_tail_factor = 0`.
- A connected hold bone cannot leave the hand's tip.
- A grip on the same NLA track as a clip cannot overlap it: use the track above.
