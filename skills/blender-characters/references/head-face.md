# Head and face topology

Blender 5.3. Edge-flow rules are from the Blender Studio character courses (summarised in our research), a
Blender 5 retopology video outline, an anime-face video and Topology Guides. Face loops are visual work: nothing here
needs a script; only the checks do.

## 1. Loops a moving face needs (painted or static faces can skip this)

- Eyes: concentric rings around each eye, so the lids can open, close and squash.
- Mouth: concentric rings around the lips, running into the cheeks; a ring around the muzzle for smile and pucker.
- Nasolabial fold and nose: loops that follow the fold from the nose wing to the mouth corner.
- Brow and forehead: loops across the brow for lowering and raising.
- Jaw and chin: loops that follow the jaw line; a ring at the neck base.
- Ears: a spiral of loops around the helix; keep few for stylised heads.

Blender Studio rules (via research): the three-curve principle is at least 3 loops plus 2 proximity loops around each
eyebrow, eye and mouth; a primary crease gets 1 loop plus 2 proximity loops, a secondary crease the same, further out.
Keep the top and bottom of the face symmetrical. A pole or triangle can be moved by adding a loop that ends at the
marked pole, or by ripping a loop in from the other side. Plan loops with a quick sketch on a reference image (Grease
Pencil `(unverified)`) before you build.

## 2. Face layout (rough canon)

General drawing canon, not from our research (check against the owner's reference):

- The eye line sits about half way down the head for a realistic skull (hair adds height above it).
- One eye width between the eyes. The nose base about half way between the eye line and the chin. The mouth about
  one third from the nose to the chin. The ears run from the brow line to the nose base.
- Anime and chibi: eyes bigger, lower on the face; nose and mouth small. Measured numbers: modern anime
  `blender-characters/references/measured-anime-head.md`, checks for a low-poly head `lowpoly-head-hair.md`.
- Measure any head in the same units with `scripts/head_compare.py` (`--target anime` adds the one table it has).

Chin, jaw, under-chin and neck: `face-and-jaw.md`.

## 3. Pick a route

| Build | Face approach | Where |
|---|---|---|
| Low-poly / PSX | flat face plane, painted eyes and mouth, 3 to 4 jaw polys, wedge ears | `blender-characters/references/lowpoly-head-hair.md` |
| Anime / cel | proportions and profile from `blender-characters/references/measured-anime-head.md`; few loops, face block-out 2 x 7 plus a 3 x 2 chin layout, face shadows from normals or shadow maps | `blender-npr/references/face-normals.md` |
| Stylised / cartoon | sculpt big shapes, retopo with the fewest quads, keep creases in the cage | Blender Studio Stylized Character Workflow |
| Realistic | even quad base, the loops above, then maps for wrinkles | `blender-characters/references/retopo-bake.md` |

- Anime 2 x 7 plus 3 x 2 layout: a video block-out with no subdivision, cube merged to one vertex, Mirror on Y, sculpt
  by snapping to a guide sphere (Face Nearest). Source: 2AM face video (single source), details in `blender-npr/references/face-normals.md`.
- Face mouth interior: a closed "mouth bag" (inside the lips) with teeth and tongue as separate meshes. In a Blender 5
  retopo video the eye and mouth bags are built right after the face and tested in sculpt mode (chapter list).
- Teeth and tongue: keep as separate objects (hidden for closed-mouth styles) so the owner can swap them.

## 4. Deformation checks

1. Add temporary shape keys for blink, jaw open and smile (`eyes-mouth.md`).
2. Sculpt-mode deformation test: grab and pull the face; loops should follow the muscles, not pinch.
3. Poles in cheeks and the forehead are fine; poles in the mouth corners or eyelids are not.
4. Check with the rig: jaw bone rotated 20 degrees, eye bones rotated; no crawling vertices.
5. Print the quad and tri counts per object; state the gap to the target.

## 5. Traps

- Face modelled symmetric to the vertex: fine for topology, bad for realism. Add asymmetry in the sculpt after the
  rig is approved (Blender Studio: asymmetry makes a face; keep neck shapes symmetric to mirror correctives).
- Too few loops around the mouth: lip corners crush when the mouth opens.
- Loops flowing vertically down the cheek instead of around the mouth: smiles look like crumpled paper.
- Ears glued on late with a bad seam: build or snap them to the head loops early.
