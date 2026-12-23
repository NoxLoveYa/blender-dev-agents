# Modular characters: swappable slots on one skeleton

How a finished character becomes customisable parts (example from one game project). The engine
side is in `character-to-godot`; the build side in `blender-character-pipeline` (`blender-character-pipeline/references/parts-split.md`).

## Slots

| Slot | Kind | Example file |
|---|---|---|
| body | skinned: skin + head + hands + feet, surfaces `M_body`, `M_face` | `bodies/body_regular.glb` |
| face | texture set only (128x64 strip + mask), swapped on `M_face` | `faces/face_<id>.png` |
| hair | skinned, keys `hair_tuck`, `hair_pack` | `hair/hair_<id>.glb` |
| top | skinned (tee + vest as two meshes) | `tops/top_<id>.glb` |
| bottoms | skinned | `bottoms/bottom_<id>.glb` |
| shoes | skinned | `shoes/shoes_<id>.glb` |
| hat, back, tool | rigid on sockets (origin = attach point) | `hats/`, `back/`, `tools/` |
| back straps | skinned, shown with the back item | `back/<id>_straps.glb` |

Every skinned glb carries the **same armature** (same bone names, order, parents, rests; bind = rest; sockets kept; no
weights on sockets; <= 4 influences; no animations). The game builds one skeleton from the body and binds every other
part to it by bone name.

## Body regions and hiding

- The body is **one skin mesh with skin everywhere**, including under clothes: if the clothes were painted zones of the
  body, repaint those zones as skin before splitting. Match the tone of the face, arms and legs, and look with every garment and the hair hidden.
- Region borders sit on the rings nearest the bone heads (neck base, elbow, wrist, waist, knee, ankle), mirrored.
  Region ids 1 head ... 8 feet go into a second UV map (glTF `TEXCOORD_1`), every face at `(id + 0.5, 0.5)`, vertices split
  at the borders. Each garment lists the regions it `hides`; the shader collapses hidden regions (`hide_mask` bitfield).
- Where a ring is a tie between two bones (elbow / knee ring pairs), pick the upper ring and say so.
- Faces under clothes may be simplified (plain tubes) since they are always covered; vertices may move inward
  (example: up to 34 mm) to keep clearances.

## Garment rules

- Layers inner -> outer: body, shoes, bottoms, tee, vest, straps, hair.
- A garment sits **>= 3 mm** out from skin or a lower layer and **overlaps >= 15 mm** at its borders, weights copied from
  the body (Data Transfer). This changes the look slightly (in the example the tee covered half the belt, collar 15 mm up the
  neck); show the owner.
- No skin through cloth in rest, idle, tool_hold, arms_up, foot_flex (crossing check per pose).

## Colour: shade map + tint mask

- Albedo becomes a **shade map**; a same-size **mask** marks up to 3 tint channels R/G/B (0 or 255, never two channels
  on one texel). Shader: `c = tex * mix(1, tint_k / neutral_k, mask_k)` per channel.
- **Use a per-channel neutral**, not white and not one global value. With a white neutral the map can only darken and every
  highlight clips; a global 0.75 still clipped the dark colours of the example, whose highlights are 7-50x their base (hair sheen,
  tee chest, boot toes, hat). Each catalogue channel stores `neutral` = the largest value with zero clipped texels for its
  default paint (hair about 0.02, tee 0.13, boots 0.09, skin 0.73), floored low (0.015-0.02) for precision. Masked texel
  = paint / tint x neutral; the shader divides the tint by the material's `neutral` vec3. Default colours then match the
  original paint within 2 levels; light recolours push highlights toward white (fine for anime).
- Unmasked areas keep absolute paint (tags, zips, hardware, grips).
- **The face needs its own skin mask** (R = face-plane skin, never eyes, brows, lashes, mouth, blush), or a recoloured
  body keeps a default-coloured face.
- **The scalp under the hair takes the hair colour** (a body-mask channel), or recoloured hair shows a scalp line.
- **Rigid props get masks too** (hat crown / band, pack body / flap / bedroll, tool shaft), or the catalogue's channels
  have nothing to drive.

## Catalogue (data, no code per part)

One data file lists slots, regions, palettes, materials, presets and one row per part: id, slot, name, glb, `hides`,
colour `channels` (name, palette, default), status `ready` / `locked` / `planned`, thumb. Adding a part = a row + its
files, checked by a headless test. Keep material names unique per texture: the same `M_body` name on two different
atlases (old single-mesh export vs the split body) breaks any material cache keyed by name. A character look (part id
per slot + colours) must stay small (example: <= 1 KB) because it replicates to every client; check the worst case.

## Reproduce the owner's hand edits

If the owner edits the generated .blend by hand, diff it against a fresh rebuild (positions, weights, UVs, textures per
object), turn the changes into a named delta table (vertex name -> delta) applied at the right pipeline stage (after
the rig keeps textures identical), and prove zero geometry difference before continuing.
