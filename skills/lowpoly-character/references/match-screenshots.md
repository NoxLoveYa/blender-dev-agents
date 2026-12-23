# Recreate a character from screenshots ("as close to 1:1 as possible")

For a model the owner shows in pictures. Here the pictures set the triangle count, the texture size and the proportions; the
usual ranges in `SKILL.md` do not. Written after an audit of a finished rebuild against the real model: the front view
matched at 0.92 overlap, the side view only at 0.82, and every ugly part was one the front view cannot show.

## 1. List the views before you build

Cut every figure out of every picture (one picture can hold several: front, back, 3/4, face). Table: `view | angle | pixels tall
| what only this view shows`. Then a **depth ledger**: for each part (skull, fringe, nose, chin, neck, collar, chest, belly,
seat, thigh, knee, calf, heel, arm, hand) write which picture proves its depth. No picture: take the depth from
`anatomy-depth.md`, never "same as the width" and never a straight tube.

The 3/4 view is the main depth evidence. Read off it: how far the fringe, nose and chest stand forward, how the calf sits
behind the knee, where the arm hangs against the torso, how the nape hair kicks out.

## 2. Solve the camera per view

- Game and viewer screenshots have perspective (25-45 deg). Undo it, or feet and chest come out too big.
- `blender-character-pipeline/scripts/fit_view.py` finds the angle, height and lens from a figure mask and prints the edge error
  per height. Run it for **every** view, 3/4 included, from the first blockout on.
- Make masks that hold: threshold against the local backdrop, then fix by hand with a polygon where legs and floor are both dark.
  Look at each mask. Gaps (arm to waist, between legs) must stay open.
- Heights: measure crown, eye line, chin, collar, waist, hem, knee and ankle in two pictures and compare. The crown is the hair
  dome, not a stray lock: a lock counted as the crown pushed the whole head 1.3 % H too low.

## 3. Order of work

1. Blockout from the ledger. Clay sheet (`blender-character-pipeline/scripts/clay_sheet.py`). Fix the side view and the 3/4 before any detail.
2. Head and hair in clay until they read without texture.
3. Texture. 4. Rig, poses, export.

**Gate before texturing:** overlap 0.93 or more in front and back, 0.90 or more in 3/4, the side checks in `clay_sheet.py`
pass, and the clay head looks like hair and a face, not like a helmet. Paint and lighting hide bad shapes from you, not from
the owner, who turns the model round.

## 4. Colour without fooling yourself

- **The texture carries the colour, not your light rig.** Tuning paint and invented lights together gives a match in your render
  and a washed-out model in the game: the rebuild's shirt was 220 where the real texture was 150, skin 60 against 40.
- Start with texture colour = screenshot colour (medium tone of the part, within about 20 %). Then light the review with one
  fixed rig under which a white card facing the camera renders about 1.0. Do not change the rig later to win a colour.
- Check a flat (emission) render next to the screenshot too: it must look a bit flatter, not brighter.
- Paint what the picture shows inside each part: soft folds, seams, a tone step per facet on cloth (spread of about 10 levels in
  a patch, not 2-3), dirt-free but not one smooth gradient.
- Eyes: compare at the size they have in the picture. The white is grey, cut by the lid and lash. A bright clean white band is
  the first thing people see and reads as a stare.

- **Projecting the screenshots onto the atlas** gives the closest colour and hides bad shape best. Do it only after the gate, and fill the rest with the
  rules in `blender-character-pipeline/references/uv-and-paint.md`, Projected screenshots. A high overlap or a low colour difference in the
  projected views proves nothing about the model: those pixels are the picture itself.

## 5. Compare at the picture's size and at yours

For every view: reference, yours at the same pixel size, yours large, edge overlay. Then the clay sheet. Rank the differences
over **all** views and fix the top three. Two rounds at least on clay, two on texture.

## 6. Report

Overlap per view including 3/4, the side checks, what no picture showed and which rule filled it.
