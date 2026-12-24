# Head, face and hair

Typical PSX / Y2K anime values, for finding mistakes. A different head, face or haircut in the request or picture is right as it is: measure that one.
A modern anime / VTuber-like head tapers from above the eyes and has other levels: `blender-style-toon/references/anime-head.md`.

## Head shape

- **Usual for this look: round skull, full behind the ears**; a flat-ish face plane, gently sloped back below the nose; a small soft pointed chin; a jaw made of 3-4 big polygons; one-wedge ears; eyes and mouth usually painted. The nose may be a ~1 cm bump on one face-plane vertex, or painted.
- **Front-view outline:** wide, near-vertical cheeks down to about mouth level, then a short turn into a small chin. A V that starts tapering at eye level reads as a long "mask"; one straight jaw facet per side reads as a hexagon.
- **Side view (human head):** the chin bottom sits at about the same height as the point where the back of the neck meets the skull (within 1 cm), so the underside of the head runs nearly level from chin to neck. A high nape plus a low chin reads as a wedge or "alien".
- **Profile, top to bottom:** forehead nearly vertical; a dip at the eye line; the nose tip is the furthest point (0.06-0.10 of the head height
  ahead of the lips); lips, then a small dip, then the chin, each a little further back than the one above (chin 0.05-0.10 of the head
  height behind the lips). The underside runs back from the chin **nearly level** for about a quarter of the head height to the throat;
  only behind that does the jaw edge climb to the ear. An underside that climbs straight from the chin to the ear makes a mask
  hanging in front of the neck.
- **Model the big face planes even when the features are painted:** eye sockets slightly in, a nose wedge of 3-4 faces, one lip step,
  cheek plane, chin. A smooth fine grid with a cone for a nose looks like a mask; 80-150 well-placed triangles beat 500 even ones.
- **Deciding, building and checking the jaw and neck** in any style: `face-and-jaw.md`.
- **Visible neck, when the design has one:** for a 1.6 m character 5-7 cm of skin between chin and collar from the front, thinner than the jaw, with the under-jaw plane readable in 3/4. Get it by lowering the collar / neck-base rings and dropping the shoulder top, not by growing the character.
- **Usually join the head to the body at the neck** (one mesh, no seam for the collar or rig to hide), with the face faces on their own material slot so the face texture still swaps.

## Face layout (ratios that read as anime; W = face width at the cheeks, L = eye line to chin)

| Measure | Target |
|---|---|
| Lower face L / W | about 0.60 |
| Eye line, share of head height from chin | about 0.46-0.47 |
| Eye width with lashes | about 0.34 W (each); opening about 0.29 W |
| Nose mark | about 0.72 L above the chin |
| Mouth | about 0.42 L above the chin, close under the nose |
| Width near the chin / at 1/3 / at 2/3 up | about 0.25-0.45 / 0.7-0.8 / 0.95 W |
| Chin behind the brow (side) | 0.25-0.35 L |

Typical first-build errors: eyes half the size and too high, the mouth too low (a big empty skin area under the eyes), the chin too wide. Read feature boxes off a fine grid by hand on refs; automatic feature finders confuse baked shading, sunglasses and hair creases with eyes and brows.

**Face texture:** full width (not mirrored) at about 2.7 mm per texel, for example 128x64 for a 0.23-0.29 m head. Paint lashes on straight pixel rows and tilt the eye with UVs. Keep shadow on the face plane light (tones 0..+1); a dark band under the chin turns a soft V into a "muzzle" at full-body distance. Check the face at 128 px tall with nearest downscaling every round.

## Hair: full, clumped hair

For designs with full hair. Short, thin, blocky, card or helmet hair follows the picture; use only the tests that fit it.

**Fast route:** `blender-character-pipeline/scripts/hair_locks.py` builds closed locks that tile a dome (whorl, ridges, split tips, layers).

**Read the clay, five tests.** Each of these failed on a rebuild that looked fine with its texture on:

1. **Top view:** locks run from one off-centre whorl to a scalloped rim. No hole, no ring of cut-off ends, no jagged crossings.
2. **Back view:** every lock is a ridge with a V valley on both sides (valley 8-15 % of the lock's width or deeper). Even columns with
   straight horizontal rows read as a helmet or a lampshade. Vary the widths by a third and the tip heights by 10-15 %.
3. **Layers:** the upper layer ends in separate points at about the ear or jaw. Under it a second, narrower layer comes out at the nape,
   hugs the neck, then **kicks outward** at the tips. A nape layer that hangs straight down melts into the back.
4. **Side view:** the fringe rises from the whorl, bulges forward by 1-2 cm, then **curves back in** so the tips almost touch the brow.
   A fringe that ends at its furthest point forward is a cap visor. The back of the head is the deepest part, at eye height.
5. **Flow:** a swept fringe is 4-6 locks that all bend the same way, longest at the low side, the last one lifting off as a flick.
   Stray locks (ahoge) are thin closed blades rooted at the whorl, 2-3 in total.

**Paint on hair:** dark at the whorl, one broken sheen band that jumps up and down from lock to lock, darker valleys, and the tips back to
the mid tone. The band is a colour step in the texture; it follows each lock and never crosses it as a level ring.

What one owner settled on after four hair rounds: **full volume from every view, not a sheet or curtain**. A single outer shell, however well shaped, shows its thin edge in side and 3/4 views and looks
like a cape. Build:

- **Thick rounded clumps with real depth front-to-back** (several cm, not a skin of one face), rounded cross-sections
  rather than flat blades.
- **An inner mass under the outer clumps** (a second layer or a closed core) so no gap, edge or underside reads as
  paper-thin; the back and sides are full and round, not a flat panel.
- Clumps layered (inner under outer), tips kicking out a little for an irregular outline.
- Usual range up to about 600 tris for long hair; it is the character's main charm point.

Rejected on the way: a skull-hugging cap with spikes ("flat"), flat strand cards ("weird"), 13 stripy locks ("dreadlocks"), one smooth shell ("a sheet").

### Hair: the shaped-mass details that still apply

What the owner accepted on that character:

- **One closed outer shell** with a round dome that rises above and behind the skull (side view full and round), falling in one smooth straight curtain down the back.
- **6-9 broad clumps** (1.5-2.5x a "lock" width) that overlap their neighbours so no gaps or scalp show, with flat facets and a slight crest; pointed tips that kick out a little for an irregular outline.
- **A blunt fringe** of 3-6 chunky blocks standing 1.5-2.5 cm off the forehead with visible thickness, ending at about the eye top, with 1-2 small skin gaps; 2-3 locks across the face that leave both irises readable at 128 px; an optional ahoge.
- **Side curtains** hang straight in front of the ears over the cheek edges.
- **Volume** about 1.3x the head width at the temples.
- **Single-sided, backface-culled where closed.** An inner skirt whose top ring sits 3 mm off the scalp (the mesh's only open edge) avoids the dozens of hidden crossings a closed shell makes inside the skull.
- **Paint flat:** base on the spec colour, soft AO between clumps and at the roots, a side gradient per clump, one clean sheen band across the dome, a few highlight crests, only a few strand lines. A dark line down every crest or a stripe on every column reads as dreadlocks.
- **The hair's shadow on the skin** (forehead under the fringe) is painted into the face and head textures, 2-3 tones dark and a few pixels wide.

## Hats, packs and hair

- **Fit by shape keys, not by moving hair:** `hair_tuck` flattens what pokes through the hat; `hair_pack` lifts and drapes the back over a backpack. Both default to 0 in the export; the engine drives them when the hat or pack socket holds an item. Build each key with a settle loop (move crossing vertices until the crossing count is 0, inner vertices paired with their outer partners) and check hair x prop and hair x body with each key at 0 and 1.
- **Without the pack** the hair must lie close to the back (3-12 mm), not hang where the pack would be.
- A new hat needs its own `hair_tuck`; the key is fitted to one hat shape.
