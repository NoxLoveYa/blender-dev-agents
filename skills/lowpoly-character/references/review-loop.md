# Review loop

## Every round

1. Rebuild from code, then render: front, side, 3/4, back (flat texture colours and shaded); front and side wireframes (black on white); head close-ups (front, 3/4, side, back, with and without hat); the face at 128 px tall with nearest downscaling.
   Also run `blender-character-pipeline/scripts/clay_sheet.py` (clay body and head, top view, side numbers) and, with reference pictures,
   `fit_view.py` for each view. A front and back score alone hid a side view that was 18 % off.
2. Make a **compare sheet** with the references, every figure scaled to the same height (full body) or the same chin-to-crown height (heads). Draw guide lines at the landmarks across all figures (red for the ref, a tick for ours). Add rows for the owner's own reference images whenever they send some.
3. **List the three biggest differences** in order: silhouette / proportions -> density / edge flow -> joints / transitions -> texture. Fix only those, then re-render. At least 2-3 rounds per step.
4. **Print numbers measured from the mesh**, not from the picture: tris per object and per material slot, the landmark heights, widths, the target ratios for this step, crossing counts (self, hair x body, prop x body, per shape-key state), clearances.
5. Save a numbered copy of the work file per step, and commit after each step the owner approves.

## Sheets that paid off

| Sheet | Shows |
|---|---|
| `contact_sheet` | 4 views textured + 2 wires |
| `head_compare` | owner notes, refs (front, 3/4, side, back), ours without / with hat, hair-only shaded + wire |
| `body_compare` | ref and ours full body front / side at the same height with landmark lines |
| `shoulder_compare` | neck to elbow, front / 3/4 / back, with and without hair |
| `outfit_sheet` | with props, without props, flat-colour "mud check", wires, close-ups of each piece |
| `pose_sheet` + `joint_closeups` | each test pose x 3 views; shoulder, armpit, elbow, hip / knee, neck, hem / boot |
| `atlas_sheet` | every texture enlarged with nearest filtering, UV layout drawn over it, strips labelled |
| `face_128` | the face at nameplate size |

## Owner-feedback patterns (what they said -> what it meant)

The numbers are from those characters. Take the pattern, then get your target from this owner's words and picture.

| They said | Measurable fix |
|---|---|
| "head shape is wrong", "alien" | lower face too long (L/W 0.74 -> 0.60), wedge side profile, skull too small behind |
| "mouth is too wide compared to closed" | open mouth over 1.15 times the closed width, a key above 1.0 or stacked keys: `blender-characters/references/eyes-mouth.md` section 4 |
| "face looks rough" | eyes about half size and too high, mouth too low, hexagonal jaw outline |
| "chin too wide", "no visible neck" | chin width 0.47 W -> 0.32 W; chin-to-collar 1.5 cm -> 5.5 cm |
| "chin at the height of the neck-head joint" (side sketch) | nape joint lowered to chin height (delta <= 1 cm) |
| "hair flat / strands look weird" | replace cards with a shaped shell of broad clumps |
| "hair should be full, not like a sheet" | thick rounded clumps with depth, layered over an inner mass, full back and sides |
| "the tool doesn't sit in the hand" | tool orientation from the hand socket bone, gameplay motion as an offset; grip centre at the socket |
| "looks like a doll / mannequin" | straight side view: calf not behind the thigh, arm on the torso centre line (`anatomy-depth.md`) |
| "hair looks like a helmet" | even columns, no valleys, no second layer, visor fringe |
| "less like an enderman" | thicker limbs, curves, primary-ref ratios |
| "did you remake the face?", "too simple" | source face lost: restore its lids, nose, lips and chin depths and its own eye paint (`fix-and-redress.md`) |
| "chin / jaw looks stuck on", folds under the jaw | compare chin, under-chin and neck with the reference from the side and below, then the mistake table in `face-and-jaw.md` |
| "clothes too loose" | torso cloth 3-6 mm off the skin; volume only where the design has it |
| "not Y2K", "you missed the ..." | write the item list from the picture and tick each one |
| "too sporty", "covers too much" (underwear) | regular everyday cut, thin band and straps, no contrast trim |
| "this broke the arm / shoulders" | flat shelf, arm root too far out, upper arm measured from the armpit |

Screenshots of faults: render the same angle first, fix, then render it again. Standing views alone miss faults: add the step, reach and arms-out poses and
a low camera. Open a render only after the job that writes it has ended, or you judge the old picture.

When the owner sends an image, save it under `refs/owner_note_<topic>.png` and put it in every later compare sheet.

## Known limits to report, not hide

Plain linear skinning cannot clear hair through raised arms (about 150 deg) or a full head turn against a backpack; the fixes are spring bones on the hair or corrective shape keys. Report crossing counts per pose and let the owner decide.
