# Expression keys: designed faces and layers

Blender 5.3. How to turn plain face keys (blink, smile, brow up, vowels) into finished expressions that mix without breaking. From one anime game
face: 32 plain keys, eight full faces and eight layers; which faces a character needs comes from the owner. Mouth width and its check:
`eyes-mouth.md` section 4. Key basics, drivers: `blender-rigging/references/shape-keys-drivers.md`.

## 1. Two kinds of key

| Kind | Holds | Used |
|---|---|---|
| Full face (`F_Smug`, `F_Glare`) | brows, lids, iris and mouth together, stored against the Basis | one at a time; cross-fade by lowering one while the other rises, sum 1 |
| Layer (`BRW_Up_L`, `EYE_Half`, `MTH_Smirk_R`) | one part, on one side or both | added on top of the rest face or of a full face |

- One slider per emotion for the engine or animator, instead of six that must be kept in step.
- Two full faces at 1.0 add up and tear the lids: tell whoever drives them.
- A layer moves only what its name says. A smirk layer that only **lifts** the corner, with the X offset removed, cannot widen a mouth it is added to (measured: a grin at 1.14 stayed at 1.14).
- `_L` is the character's left, +X when the face looks along -Y.

## 2. Mix them in code

Finish the topology and the plain keys first. Each side gets its own strength through a soft mask:

```python
import bpy, numpy as np
ob = bpy.data.objects["Face"]; me = ob.data; n = len(me.vertices)
def co(k): a = np.empty(n * 3, np.float32); k.data.foreach_get("co", a); return a.reshape(-1, 3)
def mask(k):                                                                           # the key's vertex group, if it has one
    g = ob.vertex_groups.get(k.vertex_group)
    return 1 if g is None else np.array([next((e.weight for e in v.groups if e.group == g.index), 0) for v in me.vertices])[:, None]
K = me.shape_keys.key_blocks; B = co(K[0]); D = {k.name: (co(k) - B) * mask(k) for k in K[1:]}     # every key relative to Basis
t = np.clip(B[:, 0] / .028 + .5, 0, 1); L = (t * t * (3 - 2 * t))[:, None]             # 0 right, 1 left, soft over the middle 28 mm
def face(mix): return B + sum(D[k] * (l * L + r * (1 - L)) for k, (l, r) in mix.items())
def add(name, c): ob.shape_key_add(name=name, from_mix=False).data.foreach_set("co", c.astype(np.float32).ravel())
add("F_Smug", face({"smile": (1, .3), "brow_up": (1, 0), "brow_down": (0, .5), "blink": (.1, .25)}))
```

- Keep the mixes in one table in the build script, so a changed base key rebuilds every face.
- Values above 1 or a sum of mouth keys are fine here, because the result is measured as one key.
- **Smaller iris:** scale the iris and highlight vertices of each eye about that eye's own centre, in X and Z, inside the key.
- **New rest face in the Basis** (a slight smile, lowered lids). Read the old Basis and all plain keys first, then write everything in one go. `D` already
  includes each key's vertex group: clear `k.vertex_group` on every key you write back, or the mask counts twice.
  - Full faces: mix from the **old** Basis and store the finished coordinates. They replace the rest face; subtract nothing.
  - Layers: new Basis plus the layer's movement.
  - Plain keys that stay in use: new Basis plus the key's movement, minus the rest offset of the part **and side** it sets. Otherwise a smile lands on
    top of a smile and a blink pushes the lids too far. Two such keys on one part (smile + "A") subtract it twice: make that mix a full face.
- **Width limit:** scale the lips' sideways offset from the closed mouth until the key fits. The scaling is linear, so a cross-fade between two keys
  that fit also fits.

## 3. Fangs, tongue and other parts that come and go

Vertex count is fixed, so the part is always in the mesh. In the Basis and in every key without it, park it tiny (about 0.15 of its size) behind
the closed lips. In the keys that show it, place it from a ray cast along +Y that finds the lip edge **of that key**, not of the Basis. A layer that lifts the lip
moves the part with it.

Look at partial values too. On that face nothing came in front of the lips up to .5; the tongue came out between .5 and .75, the fangs only near 1.

## 4. Animate

- **Blink over a wide-eye key:** both move the same lids. Multiply the wide-eye value by `1 - blink` on those frames, or the eye does not close.
- One film's blink at 24 fps, value per frame: .35, .9, 1, .8, .4, .12.
- Rebuild custom face normals after the keys (`measured-anime-head.md`, Build notes).

## 5. Check

1. Every key alone: `scripts/mouth_width.py`.
2. **Stacks.** Keys that pass alone can fail together. Name the ones the game or film will use, `KEY:VALUE` joined by commas; repeat the option:

```
... -P <blender-characters>/scripts/mouth_width.py -- --stack F_Grin,MTH_Smirk_L --stack smile:1,joy:.5,A:.45
```

3. Teeth, fangs, tongue and lining behind the lips: from the front, cast a ray along +Y through each of their vertices onto the lip skin of the same key; none may
   be hit in front of it, except where the part is meant to show.
4. One sheet: rest face first, then every face and layer, same camera, front and 45 degrees, hair on. Then blends at .5 between the pairs that follow each other.
5. After export, read the target names and count back from the GLB or FBX.
