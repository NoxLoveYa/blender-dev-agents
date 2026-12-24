# Eyes and mouths ready for animation

Blender 5.3. Property and operator names verified in headless 5.3.1. Realistic eye shading is in
`blender-lookdev/references/eyes.md`; anime eye looks in `blender-npr/references/hair-eyes.md`.

## 1. Eyes by build

| Character | Build | Notes |
|---|---|---|
| Low-poly / PSX | painted into the face texture; swap face textures for blinks and moods | `blender-characters/references/lowpoly-head-hair.md` |
| Anime, cel | flat texture or modelled concave iris | outline of the approach below |
| Stylised / cartoon | big eyeball sphere (two hemisphere materials or a texture), lids as modelled shells | |
| Realistic | eyeball + cornea + iris, real size 24 mm | `blender-lookdev/references/eyes.md` |

Anime eye outline (tutorial, single source): eyeball from a 32-vertex circle, rotated 90 degrees on Y, extruded, merged
at the centre (Alt+M, At Center), extruded again; sclera light grey rather than pure white, shadow under the lash line a
darker blue-tinted grey; a 4096 x 4096 canvas for the eye texture; eyelid creases and brows live on the face mesh;
reflections baked in or separate objects. A concave iris (circle, scale down, extrude and scale inward twice) reads
deeper from 3/4 views.

## 2. Make eyes rig-ready

1. Each eyeball is its own object, origin at the sphere centre:
   `bpy.ops.object.origin_set(type="ORIGIN_CENTER_OF_VOLUME")` (types verified: `GEOMETRY_ORIGIN, ORIGIN_GEOMETRY,
   ORIGIN_CURSOR, ORIGIN_CENTER_OF_MASS, ORIGIN_CENTER_OF_VOLUME`). A wrong origin makes the eye orbit.
2. Aim: Track To constraint (`TRACK_TO`, properties `target, track_axis, up_axis`; set `track_axis = "TRACK_NEGATIVE_Y"`
   and `up_axis = "UP_Z"` for a Blender-forward eye) or a rig aim bone with Damped Track. Verified constraint types:
   `TRACK_TO, DAMPED_TRACK, LOCKED_TRACK, COPY_ROTATION`. Details: `blender-rigging/references/shape-keys-drivers.md` (face rig basics).
3. Parent each eye to the head bone (or to the head mesh with Armature deform) so they follow head motion.
4. Pupil size: a shape key that scales the modelled iris vertices, or for a painted iris a driver on the texture's Mapping node. Shape keys move
   vertices, never UVs.
5. Eyes slightly diverge at rest in real faces (Blender Studio); do not cross them in the rest pose.

## 3. Eyelids and blink

- Lid loops ring the eye (`head-face.md`). Blink is a shape key per eyelid, or a rig bone that rotates the lid around the
  eye centre; lids must keep a thin gap over the cornea.
- Shape keys: `bpy.ops.object.shape_key_add(from_mix=False)`; key block properties `value, slider_min, slider_max,
  relative_key, vertex_group, interpolation`; `shape_key_mirror(use_topology=...)` flips a key to the other side (sculpt one side, mirror the key). Add a Basis key first.
- Name keys by action: `blink_L`, `blink_R`, `brow_up`, `jaw_open`, `smile`, `frown`, plus visemes `A`, `E`, `O`, `M`,
  `F` (viseme set is a common convention, unsourced).
- Finished expressions mixed from these keys, one side at a time, and layers on top: `expression-keys.md`.
- Realistic facial deformation (Blender Studio): the FACS action units were grouped into 6 shapes (Stretched, Sneer and
  Funnel, Smile, Closed, Frown, Compressed) with bone weights as masks; rotational deformations like eye movement
  and head turns are better done with bones.

## 4. Mouth

- A mouth bag (closed inner surface) behind the lips, with separate teeth and tongue meshes; hide teeth and tongue for
  closed-mouth styles (low-poly, chibi).
- Jaw: one jaw bone for the lower teeth, the lower lip and the chin; upper lip and teeth stay with the head. Weight the lip
  corners to both bones, 50 / 50.
- Open mouth shapes: `jaw_open`, `mouth_wide`, `mouth_funnel`; fix lip corners with a corrective key, not the bone.
- Low-poly: mouth is painted; texture swap per phoneme or mood with the face on its own material slot.
- Keep teeth and tongue inside the head; lips never intersect them in the rest pose.

### Open mouth versus closed mouth (check every face with expressions)

Usual mistake, made on two characters in a row: the open mouth is far wider than the closed one, so it looks like another
character's mouth. The owner rejected a grin at about 1.6 times the closed width and a laugh at 1.28.

- **That owner's limit:** corner to corner at most 1.15 times the closed width (the script's default), 1.20 for a wild grin. `--limit` counts for
  every key and stack of a run: run at 1.15, and accept only the wild grin above it, up to 1.20. Another request (rubber hose, monster) sets its own.
- To make a mouth bigger inside a width limit, move the lower lip and jaw down and the corners up, not out.
- Three causes: a key above 1.0; a "wide" stretch on top; **keys that stack**: smile 1.0 + joy 0.5 + "A" 0.45 gave 1.28, though each looked
  fine alone. Stock keys can be too wide on their own (VRoid `MTH_Fun` measured 1.22, `MTH_Joy` 1.20 to 1.26). Lower the smile while the jaw opens.
- **Verify** after building the keys, and again on the file with the face animation (it reads every frame, driven keys on the scene's
  range; exit code 1 = too wide):

```
blender -b --factory-startup --disable-autoexec --python-exit-code 1 FILE.blend -P <blender-characters>/scripts/mouth_width.py -- --limit 1.15
```

- No animation in the file yet: name the stacks that will be played, `--stack smile:1,joy:.5,A:.45` (repeat the option).
- **Fix:** correct the mix or the curves in the build script, so that a rebuild keeps it. For a file with no script add `--fix NEW.blend`: it narrows
  each wide key around the lips, lowers the widening keys on stacked frames, and saves a copy. Run the check on the copy.
- **Narrowing alone changes the shape:** a smile turns into a heart, an "A" into a V. Also lower the rise of corners and upper lip to about half, and let the sides
  of the lower lip drop nearly as far as its middle, so it stays a U. Skin, teeth, fangs and tongue get the same change.
- Measure corner to corner, not twice the distance to the middle: a lopsided smirk hides its width on one side.
- Then look: closed, widest key and widest frame side by side from one front camera, and at 30 degrees. Cheek stays visible on both
  sides; teeth, fangs and tongue stay inside the narrower lips. The script reads the mesh: a lip line painted past the slit
  makes the closed mouth look wider than its number, and painted mouths must be measured on the render or the texture.

## 5. Checks

- Blink at 100 percent closes the lids without poking through the cornea or the eyeball.
- Aim constraint test at three targets: far left, centre, up.
- Mouth width: `scripts/mouth_width.py` says ok on the keys and on every animated frame (section 4).
- Jaw open 20 degrees: lips and chin deform cleanly, teeth not exposed through skin.
- Export: glTF writes shape keys when `export_morph` is on (exporter property verified); keep key names unique
  (`blender-export`).
