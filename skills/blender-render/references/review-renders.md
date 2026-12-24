# Judge a model from renders

How to see faults and turn "it looks off" into a number. Camera and Workbench script: `workbench-and-review.md`. Measuring a
reference: `blender-characters/references/measure-reference.md`. The scripts ran in Blender 5.3.1 headless.

## Quick tests

1. **Silhouette:** black on white, front, 3/4 and side:

```python
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "FLAT"; sh.color_type = "SINGLE"; sh.single_color = (0, 0, 0)
sc.world.color = (1, 1, 1); sc.view_settings.view_transform = "Standard"
```

2. **Squint:** scale the render down to 64 px; do the big forms still read?
3. **Value:** greyscale (compositor `CompositorNodeHueSat`, Saturation 0); are the main shapes apart?
4. **Line-up:** everything of the project in one render, same light, same scale.
5. **Poses:** the silhouette in the poses the job needs, before retopology (hat brims, props and hands collide there).

## Each round

1. Rebuild, then render front, side, 3/4, back, textured and shaded; front and side wireframes; close-ups of what changed. For a character add the
   head from four sides and `blender-character-pipeline/scripts/clay_sheet.py`.
2. **Compare sheet:** reference and model side by side, same camera, scaled to the same height, with guide lines at the landmarks. With reference
   pictures use `fit_view.py` for each view: a good front and back score once hid a side view that was 18% off.
3. **List the three biggest differences** in this order: silhouette and proportions, density and edge flow, joints, texture. Fix only those, render again.
4. **Print numbers from the mesh**, not from the picture: triangles per object, landmark heights, widths, clearances, crossings.
5. Keep a numbered copy of the file per step. When the owner sends a picture, save it with the references and put it in every later sheet.

Render the angle of a fault first, fix, then render the same angle. Standing views alone miss faults: add a step, a reach, arms out and a low camera.
Open a render only after the job that writes it has ended, or you judge the old picture.

## Sheets that paid off

| Sheet | Shows |
|---|---|
| contact | 4 views textured, 2 wires |
| compare | references and model at the same height with landmark lines |
| flat colour | untextured part colours: which parts melt together |
| pose and joint close-ups | each test pose from 3 sides; armpit, elbow, hip, knee, neck, hem |
| atlas | every texture enlarged with nearest filtering, UV layout over it |
| smallest size | the face or object at the size the player sees |

## What people said, and what the number was

From a few characters: take the pattern, measure your own reference.

| They said | It was |
|---|---|
| "head shape is wrong", "alien" | lower face too long, wedge-shaped profile, skull too small behind |
| "face looks rough" | eyes about half size and too high, mouth too low, hexagonal jaw outline |
| "no visible neck", "chin too wide" | chin-to-collar 1.5 cm instead of 5.5; chin 0.47 of the head width instead of 0.32 |
| "chin / jaw looks stuck on" | chin, under-chin and neck from the side and below: `blender-characters/references/face-and-jaw.md` |
| "mouth is too wide compared to closed" | open mouth over 1.15 times the closed width (that owner took 1.20 for a wild grin): `blender-characters/references/eyes-mouth.md` |
| "hair flat", "like a sheet", "like a helmet" | no depth, no second layer, even columns: `blender-characters/references/lowpoly-head-hair.md` |
| "looks like a doll" | straight side view: `blender-characters/references/anatomy-depth.md` |
| "did you remake the face?" | source face lost: `blender-characters/references/fix-and-redress.md` |
| "the tool doesn't sit in the hand" | orient from the hand socket bone, grip centre at the socket |
| "clothes too loose" | 3 to 6 mm off the skin, volume only where the design has it |
| "this broke the arm" | arm root too far out, upper arm measured from the armpit |
| "bulky", "short" | length, width and height ratios, before any detail |
| "you missed the ..." | list every item of the picture and tick it |

Report limits instead of hiding them: plain linear skinning cannot keep long hair out of raised arms (about 150 deg) or a full head turn against a
backpack. Give the crossing count per pose; the fixes are spring bones or corrective shape keys.
