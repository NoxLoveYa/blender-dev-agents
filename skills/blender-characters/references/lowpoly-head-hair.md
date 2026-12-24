# Low-poly head, face texture, clumped hair, hat and pack fits

Construction and checks, learned on a few low-poly characters. Shape and haircut come from the request and the picture.

## Head

- **Side view of a human head:** the chin sits at about the height where the back of the neck meets the skull (within 1 cm), and the underside runs back from the chin nearly level for about a quarter of the head height before the jaw climbs to the ear. A high nape with a low chin reads as a wedge; an underside climbing straight to the ear reads as a mask in front of the neck.
- **Relief costs little:** eye sockets slightly in, a nose wedge of 3-4 faces, one lip step, cheek plane, chin. 80-150 well-placed triangles beat 500 even ones.
- **One jaw facet per side** makes a hexagon from the front; 3-4 polygons give a turn.
- **One mesh with the body** hides the neck seam from collar and rig; the face faces keep their own material slot so the texture swaps.
- **More visible neck:** lower the collar and neck-base rings and drop the shoulder top; do not grow the character.
- Jaw and neck in depth: `face-and-jaw.md`.

## Face texture

- Full width, not mirrored, if expressions must differ. About 2.7 mm per texel held up (128x64 for a 0.23-0.29 m head).
- Paint lashes on straight pixel rows and tilt the eye by moving its UVs: diagonals blur.
- Read feature boxes off a fine grid by hand on references; automatic finders confuse shading, sunglasses and hair creases with eyes.
- Look at the face at the smallest size it is seen, for example 128 px tall with nearest downscaling. Keep about 1.5 screen pixels per texel there, or 1-px lashes and mouths flicker.
- A dark band painted under the chin turns into a muzzle at full-body distance.

## Hair: full, clumped hair

For full hair. For short, thin, blocky or card hair use only the tests that fit.

**Fast route:** `blender-character-pipeline/scripts/hair_locks.py` builds closed locks that tile a dome (whorl, ridges, split tips, layers).

**Read the clay, five views.** Compare each with the reference; the faults named here showed on one long, swept haircut that looked fine with its texture on:

1. **Top:** do the locks run from the reference's whorl or parting to the rim? A hole, a ring of cut-off ends or jagged crossings are build faults in any design.
2. **Back:** does each lock read as a ridge with a valley beside it? A valley of 8-15 % of the lock's width read at game distance. Even columns with
   straight rows read as a helmet; uneven widths and tip heights break that up.
3. **Layers:** if the reference has a nape layer, give it its own mesh layer and its own tip direction; hanging straight down it melts into the back.
4. **Side:** where is the fringe furthest forward, and where do the tips land? One that ends at its furthest point reads as a cap visor.
   Compare the depth of the back of the head at eye height too.
5. **Flow:** direction, longest lock and flicks come from the reference. Stray locks are thin closed blades rooted at the whorl.

**Sheen band:** a colour step in the texture that follows each lock; a level ring across all locks looks like a stripe.

**Build that survived four review rounds** (rejected before it: a skull-hugging cap with spikes, flat strand cards, 13 stripy locks, one smooth shell):

- Thick rounded clumps with real depth front to back (several cm), rounded cross-sections, layered inner under outer.
- An inner mass under them (a second layer or a closed core), so no gap, edge or underside looks paper-thin.
- Up to about 600 triangles for long hair.

- **Single-sided, backface-culled where closed.** An inner skirt whose top ring sits 3 mm off the scalp (the mesh's only open edge) avoids the dozens of hidden crossings a closed shell makes inside the skull.
- A dark line down every crest, or a stripe on every column, reads as dreadlocks.
- **The hair's shadow on the skin** (forehead under the fringe) is painted into the face and head textures, 2-3 tones dark and a few pixels wide.

## Hats, packs and hair

- **Fit by shape keys, not by moving hair:** `hair_tuck` flattens what pokes through the hat; `hair_pack` lifts and drapes the back over a backpack. Both default to 0 in the export; the engine drives them when the hat or pack socket holds an item. Build each key with a settle loop (move crossing vertices until the crossing count is 0, inner vertices paired with their outer partners) and check hair x prop and hair x body with each key at 0 and 1.
- **Look at it without the pack too:** hair left hanging where the pack would be floats. Close to the back meant a 3-12 mm gap here.
- A new hat needs its own `hair_tuck`; the key is fitted to one hat shape.
