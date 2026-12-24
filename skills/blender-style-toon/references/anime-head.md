# Anime head: shape, proportions, mouth, order of work

For a modern anime / VTuber-like head that must hold from every angle. Shading: `anime-face.md`. Eyes and hair: `anime-hair-eyes.md`. PSX heads:
`lowpoly-character/references/head-face-hair.md`. The numbers are **one measured head** (front, side and 45 degree views of saruda_ken's head
study, https://x.com/saruda_ken/status/2135931018913948128), checked on two characters whose owner had rejected the faces and approved this shape.
The owner's picture wins: measure it the same way.

## Order of work

1. **Front, bald, symmetric.** Outline, eyes, nose and mouth levels. No hair, no blush, one grey material.
2. **Side, eyes closed.** Forehead, eye dip, nose, lips, chin, then the back of the skull. Closed lids show the real curve of the face.
3. **45 degrees.** Only the cheek line: forehead, dip at the eye, soft cheek, chin. A drawn 45 degree view is a loose ideal; front and side win.
4. **From below, and an open "ah" mouth.** Both show faults that the first three hide.
5. Then lids, iris, paint, brows. Then hair. Show the owner the head alone, front / side / 45 / below, before the outfit or a second character.

Take few reference pictures, of one head, in the same style. Mixed references average into a bland face. AI pictures disagree between views:
use one for the front only, then derive the side from it.

## Numbers (head heights; t = height above the chin, 0 = chin, 1 = crown without hair)

| t | Half width | Midline behind the forehead | Depth front to back |
|---|---|---|---|
| .05 chin | .096 | .089 | |
| .10 | .177 | .072 | |
| .146 mouth | .223 | .049 | |
| .20 | .255 | .018 | |
| .25 | .276 | -.011 | |
| .285 nose tip | .290 | **-.036** (furthest forward) | |
| .35 lower lid | .313 | .012 | .71 |
| .398 eye centre | .329 | .034 (eye dip) | .72 |
| .50 | .359 | .011 | .78 |
| .60 widest | **.370** | 0 | **.81** |
| .70 | .361 | .015 | .78 |
| .80 | .328 | .054 | .70 |
| .90 | .255 | .138 | .55 |

- **Eyes:** opening from x .090 to .264, lids from t .350 to .455, outer corner .02 higher than the inner one. Iris about .10 wide and .11 high.
- **Mouth:** closed half width .052, corners raised by .007 so the resting face is friendly, not stern.
- **Ears:** t .24 to .46, behind the widest line of the skull.
- **Size on the body:** 7.0 to 7.2 heads tall on both characters.

Measure a head against this table (skin only, chin and crown in metres):

```
blender -b --factory-startup --disable-autoexec --python-exit-code 1 FILE.blend -P <blender-characters>/scripts/head_compare.py -- --objects Face,Body --chin 1.468 --crown 1.711
```

Measured: the two rejected heads had many values more than .03 off, the two approved ones none. `--target none` only prints, for another style or a reference mesh.

## What made the rejected heads look wrong

| Seen | Measured | Fix |
|---|---|---|
| wide, heavy lower face | half width .32 at nose level (.29) | taper from the widest line at t .60 down to the chin; no vertical cheeks |
| big, deep skull | depth .88 (.81) | pull the back in, keep the forehead |
| eyes low, long forehead | eye centre .366 (.398) | raise eyes, nose and mouth together |
| nose close to the mouth, snout | nose tip .247 (.285), lips and chin too far forward | raise the tip; lips .05 and chin .09 behind the forehead |
| wide doll mouth | half width .079 (.052) | narrow the closed mouth and every mouth key with it |
| flat mask at 45 degrees | outer eye level with the nose bridge | turn the outer eye and cheek back by about .03 |

## Build notes

- **Warp, do not redraw,** when the character already has keys and weights: one smooth function of position moves skin, lashes, eyes, keys and
  eye bones. Then relax the skin, never the lid and lip edges.
- **Nose:** a narrow bridge and one small tip, painted as one short line and one light plane. No nostrils, no wide wings.
- **Shade the face as one smooth egg** that leans forward: only the far cheek, the under-jaw and the back turn dark. Rebuild those normals after the
  shape keys, or a smile brings blotches back.
- **Lashes ride on the lid line,** not on the folded lid skin. Test the blink at .25, .5, .75 and 1.
- **Narrower mouth, old keys:** smiles turn into hearts and open mouths into a V. Lower the corner rise to about half and round the lower lip
  (`blender-characters/references/eyes-mouth.md`, section 4).
- **Outline:** cut the hull at mouth corners and lid folds (`outlines.md`, Traps).

## Several characters on one head

Share the skull, profile, lids and mouth. **Keep what makes each one herself:** brows (thickness, angle, peak), iris, liner colour, blush, face marks, lip
colour, resting expression, hair. Put the old and new version side by side from the same camera: the likeness must survive.

## Check before you show it

1. `head_compare.py`, and `mouth_width.py` on all keys.
2. Clay, then painted: front, 45, side, below, with and without hair, same cameras as the reference.
3. Blink, smile, "A", "O", the widest grin, close up, front and 45.
4. Neck, collar, headphones, fringe and ears after a head change: they were fitted to the old skull.
5. Every pose or clip that already exists: watch it again.
