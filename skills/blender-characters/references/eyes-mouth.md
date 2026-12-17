# Eyes and mouths ready for animation

Blender 5.3. Property and operator names verified in headless 5.3.1. Realistic eye shading is in
`blender-style-realistic/references/eyes.md`; anime eye looks in `blender-style-toon/references/anime-hair-eyes.md`.

## 1. Eyes by style

| Style | Build | Notes |
|---|---|---|
| Low-poly / PSX | painted into the face texture; swap face textures for blinks and moods | `character-to-godot` (face swaps) |
| Anime, cel | flat texture or modelled concave iris | outline of the approach below |
| Stylised / cartoon | big eyeball sphere (two hemisphere materials or a texture), lids as modelled shells | |
| Realistic | eyeball + cornea + iris, real size 24 mm | `blender-style-realistic/references/eyes.md` |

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
4. Pupil size: a shape key on the iris texture UV scale, or a driver on a texture Mapping node.
5. Eyes slightly diverge at rest in real faces (Blender Studio); do not cross them in the rest pose.

## 3. Eyelids and blink

- Lid loops ring the eye (`head-face.md`). Blink is a shape key per eyelid, or a rig bone that rotates the lid around the
  eye centre; lids must keep a thin gap over the cornea.
- Shape keys: `bpy.ops.object.shape_key_add(from_mix=False)`; key block properties `value, slider_min, slider_max,
  relative_key, vertex_group, interpolation`; `shape_key_mirror(use_topology=...)` flips a key to the other side (sculpt one side, mirror the key). Add a Basis key first.
- Name keys by action: `blink_L`, `blink_R`, `brow_up`, `jaw_open`, `smile`, `frown`, plus visemes `A`, `E`, `O`, `M`,
  `F` (viseme set is a common convention, unsourced).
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

## 5. Checks

- Blink at 100 percent closes the lids without poking through the cornea or the eyeball.
- Aim constraint test at three targets: far left, centre, up.
- Jaw open 20 degrees: lips and chin deform cleanly, teeth not exposed through skin.
- Export: glTF writes shape keys when `export_morph` is on (exporter property verified); keep key names unique
  (`blender-export`).
