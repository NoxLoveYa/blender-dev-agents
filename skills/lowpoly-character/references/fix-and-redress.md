# Fix, split or re-dress a model the owner supplies

For "fix this download", "split hair and clothes from the body", "make it game-ready" and "make another character on the same body".
Here the supplied model is the **base**, not a study reference: check that its licence allows changes, keep the download untouched, and
ship the credit line in a file next to the export. Numbers below come from one 1.0 m tall, 11k triangle character: examples to scale and question, not targets.

## Keep what the owner already likes

- **The source is the spec.** Face, proportions, palette and silhouette stay unless the owner asks. Lock the body in code and print the
  difference between versions.
- **A closed head is not a new face.** First try: a smooth head with redrawn eyes. The sleepy look was gone, and the owner asked whether the
  face had been remade, then called it too simple. What worked: socket, lid, nose bridge, lip and chin depths measured on the source, plus
  the source's own eye paint, cleaned and mirrored from its better side.
- Compare source and result with the same camera and light, face close-up first, **before** the owner sees it.
- Say in the first report which parts are rebuilt or repainted. "Completed" hides that.

## Take it apart

1. **Inspect:** triangles, loose parts, open edges, left / right error, views from every side and from below. AI-generated shells are usually one
   closed skin with nothing under hair or clothes, so the hidden surfaces must be built.
2. **Label faces** by colour, position and crease angle; let neighbours vote; join tiny islands to the part they touch. Render the labels as
   flat colours and correct them before cutting. Usual mistakes: thin lock tips, a tie knot, dark shadows on skin.
3. **Rebuild what was hidden:** a closed skull with modelled ears under the hair (face, chin and neck join: `face-and-jaw.md`), a closed body under the clothes. Raycast rings from the
   source; measure one side and mirror when the source is symmetric. Report the largest and mean distance to the source.
4. **Skin everywhere, one colour.** The body under the clothes matches face, arms and legs, with no dark mannequin layer and no shadow of the
   removed hair on the scalp. Look with every garment and the hair hidden.
5. **Garments:** rims turned in, neighbours overlap with no gap. Rebuild a ragged hem as a clean loft instead of smoothing it. Hide each part
   in turn: what is left must not float (a tie needs its neck band).
6. **Move the colour** with `blender-character-pipeline/scripts/paint_checks.py`: `nearest_facing` (a plain nearest lookup copies colour from
   the wrong side of thin cloth) and `uv_overlap` (0.000 to three decimals, or one part paints another).
7. Rig, export, re-import: `blender-rigging`, `blender-export/references/verify.md`.

## Another character on the same body

- **List every item first,** from the picture and from the owner's words, and tick each one in the report. Brighten a dark picture before you
  read it. "Baggy pants" and "long mitten sweater" were missed because the list was never written.
- **Fit is per garment.** Close to the body: follow the body surface 3-6 mm out. Baggy: fitted at the hip, volume from the thigh down, gathered
  at the boot. A loose shell all over reads as wrong size, not as style.
- **An era word needs named pieces** (Y2K: fitted knit, striped long sleeves, low studded belt, baggy pants, platform boots with fur).
  Ask when a word can mean two things: a "long" sweater is long in the sleeves or in the body.
- Share body, head and skeleton code; only paint and garments differ. When one head improves, offer the same change for the other.
- Keep file and folder names once the owner may have imported them.

## Underwear layer (only when asked)

- Adult characters only, opaque and plain: normal game-body underwear, never lingerie.
- Settle cut and coverage in one question, with a default: **regular everyday cut**, a classic bra with thin band and slim straps, mid-rise briefs.
  Full-coverage sets with contrast trim read as sportswear; high waists read as too covering.
- Take the colour from the outfit, one small detail at most. Pale colours flash under a skirt, dark ones do not.
- **Painted into the body texture:** cannot clip, bends with the body, 0 triangles, but cannot be removed or swapped. **Separate mesh:** the
  reverse. Say which one you chose.
- Draw edges and seams from the angle around the body, not from x: x-based lines smear into blotches at the sides.
- Check dressed from every side, then the step pose from low cameras.

## Show it

- Renders in the chat after every round: whole figure, face, and each fault from the owner's own screenshot angle, before and after.
- A comparison `.blend` with source, last version and new version in a row, name labels, skeletons hidden. A new file per round, because the
  owner may still have the old one open.
- Poses that found real faults: arms out, long step, reach forward. Look at armpits, hip, hems and collar up close.
