# Swappable gear: clothes, armour and hidden body parts

Operators, enums and the two traps below ran on Blender 5.3.1 headless. The build order comes from a 2017 low-poly RPG series (Blender 2.7x), with its UI translated to 5.3 (Remove Doubles is now Merge by Distance, layers are collections, Blender Internal is gone). Cloth, shells and weights for realistic outfits: `clothing.md`. The low-poly code route: `lowpoly-character/references/modular-parts.md`.

## Clothes cut from the body

1. Select the faces the garment covers (face mode is easier than vertices; C brush select or box select), Shift+D then right-click to cancel the move, then P > Selection (`mesh.duplicate`, `mesh.separate(type='SELECTED')`). Duplicate, never separate the original faces: the body stays complete (`clothing.md` section 0).
2. **The separated piece keeps the body's shape keys** (checked: the new object reported shape keys). Delete them on the garment (`bpy.ops.object.shape_key_remove(all=True)`) or the garment shrinks with the body key.
3. Rename it for its slot (`trousers`, `shirt`, `shoes`, `hair`), give it its own material and remove the old skin slots. Put each slot in its own collection (M in the 3D Viewport) so you can show two at a time while fitting.
4. Fit: select all, Shrink/Fatten (Alt+S, `transform.shrink_fatten`) a few millimetres so the cloth clears the skin, Smooth Vertices (`mesh.vertices_smooth`) once or twice, flatten hem rings with S Z 0, then pull vertices out where the body pokes through. Close a gap at the waist or neck with Bridge Edge Loops (`mesh.bridge_edge_loops`).
5. Hair: box select the top of the head, duplicate and separate, apply the Mirror modifier so the hair can be asymmetrical, then add Solidify for thickness.
6. Shoes: duplicate the foot, scale up, flatten the sole (S Z 0) and lower it a little so feet do not poke through. Scaling makes it fat: lengthen the toe and check the ratios in `shoes.md`.

## Weights and the movement test

- A garment cut from the body should carry the body's vertex groups (not checked here). If it has none, use Weight Paint > Weights from Bones (`paint.weight_from_bones`, `type` `AUTOMATIC` or `ENVELOPES`), then blur, add and subtract with the brushes.
- A rigid hat, helmet or visor: Ctrl+P > With Empty Groups (`parent_set(type='ARMATURE_NAME')`), then in Edit Mode assign all its vertices to the head bone's group (`vertex_group_assign` with that group active).
- Play the run or walk clip with the armature in Wire display. Where the trousers intersect the legs, pull the loop straight with S Z 0, or lower the leg weights near the hem (weights set by hand, for example 0.3, then 0.2 on the hem loop) and weight-paint the hip fold.

## Hide the body under the gear with a shape key

Equipping an item sets a shape key value to 1 (in an engine: `set_blend_shape_value`, `character-to-godot`); the key shrinks the body part under the item so it cannot poke through. One key per slot: `hide_torso`, `hide_legs`, `hide_arms`.

```python
vg = body.vertex_groups["under_gear"]                       # weight 1 on the region to shrink
w = {v.index: g.weight for v in body.data.vertices for g in v.groups if g.group == vg.index}
body.shape_key_add(name="Basis"); k = body.shape_key_add(name="hide_torso")
for v in body.data.vertices:
    k.data[v.index].co = v.co - v.normal * 0.02 * w.get(v.index, 0.0)     # 2 cm along -normal
k.value = 1.0
```

Checked on a test body: the displacement was 0.02 m on the 252 weighted vertices out of 630 and 0 elsewhere. Shrink the torso in X and Y and leave Z alone, or the shoulders drop. After shrinking an arm, retouch the sleeve cuff so the wrist does not look thin. Hand-made keys (Alt+S on the selection) work the same way. Shape keys export as glTF morph targets (`blender-export/references/gltf.md`: keep `export_apply=False`, or the keys vanish). Alternative without keys: a Mask modifier from the garment's vertex group (`clothing.md`), Blender only.

## Mirror and shape keys

- **A Mirror modifier cannot be applied on a mesh that has shape keys** ("Modifier cannot be applied to a mesh with shape keys", checked; applying it with the keys removed worked). Apply Mirror (and any modifier you want baked) **before** the first shape key.
- If keys already exist, remove them (`shape_key_remove(all=True)`), apply the Mirror, then regenerate: a key built from a vertex group as above costs nothing to rebuild. A tutorial reported that a live Mirror also broke the keys in Unity `(single source)`; the modifier is not exported anyway, so apply it on the export copy.
- Turn on mesh X symmetry in the Edit Mode header options so symmetric edits hit both legs `(the tutorial's 2.7 option; 5.3 location not run)`.

## Armour pieces

1. Duplicate the garment, move it to its own collection, give it a flat grey "under clothes" material, and set every body key to 0 to see the base shape.
2. Select the faces that become plates, duplicate and separate them as the metal part. Scale up, shape with Proportional Editing (O; Connected limits it to attached vertices), and separate pieces that must not twist (the kneecap) so they can have their own weights.
3. Add Solidify for thickness (`thickness`, `offset`; `use_rim` and `use_rim_only` exist: Only Rim adds the rim to the original data, effect on armour not run). Apply it, delete faces that sit hidden under the plate, close open ends (select the border, F) so a pickup model is a closed shell, then Ctrl+J to join the parts.
4. Put loops near ridges for sharper shading and give those faces a darker metal material; remove a middle loop with X > Edge Loops where it only adds noise.
5. Helmet: a cube, Subdivide (Smooth), scale up, delete the bottom faces and flatten the rim, Mirror with Clipping, Inset the eye slots and delete the inner faces, a loop near the top for a crest, Solidify.
6. Weights: Weights from Bones on the body piece, then in Edit Mode remove the lower-arm weight from the top armour and set the upper arm to 1.0 where a sleeve crosses the elbow. Elbows and shoulders that clip: add two loops, Edge Slide to centre, Shrink/Fatten to puff.
7. Origins: apply each piece's Mirror, select the pieces, Object > Set Origin > Origin to Center of Mass (`object.origin_set(type='ORIGIN_CENTER_OF_MASS')`), and view one alone with Shift+H (`object.hide_view_set(unselected=True)`) for the pickup icon (`blender-props/references/icon-renders.md`).

## Traps

- A garment that kept the body keys shrinks when the body key is on.
- `modifier_apply` raises a RuntimeError when keys exist: check `mesh.shape_keys` first in a script.
