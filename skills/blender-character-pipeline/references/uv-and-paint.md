# UVs and the layered painter

## UV layout

- **Strip islands** (`body_strip_defs()`): each chain section (torso, yoke, collar, neck, sleeve, arm, upper leg, lower leg / flare, boot, instep, cuff and hem insides) unrolls as a straight rectangular strip, one row per ring, snapped to texel borders. Every new ring must be added to its strip's row list. Density inside a strip stays within about 0.8-1.25; a flare cannot be even (about 0.7-1.3) and hidden insides may run at half density.
- **Other islands:** group the remaining faces by normal (within 50 deg), project with up kept up, and pack with a skyline packer (try several orders, keep the fullest). Padding 2 px is enough with nearest filtering and no mipmaps.
- **Props:** cut long strips (brim edge, crown, straps, tool segments) into pieces so they pack; tool node rings sit at segment tops.
- **Face:** front projection onto a full-width texture (for example 128x64) with the centre line at u = 0.5, eye rows on pixel rows. Tilt the eye by moving face UV vertices a pixel or two.
- **Mirror and full-width UVs:** the Mirror modifier gives both halves the same UVs. `use_mirror_u` cannot be used when the body atlas shares the mesh (it flips the body on -X too). Put a small Geometry Nodes modifier `GN_face_unmirror` directly after Mirror that sets u -> 1 - u only on the mirrored face-slot corners; keep it right after Mirror (and before Armature) forever.
- **Hair:** unroll the two shell halves side by side on 256x256 (or 256x128); texture columns run along the strands. Unwrapping the dome and the hanging part separately raises coverage above about 40 %.

## Painter passes (one texel at a time, from its 3D point)

1. **Base** colour ramp per material from the palette table (tone steps -2 ... +2). Keep the ramp even: a lopsided ramp (tone 0 dark, +1 much lighter) makes a mid base dither into patches; sit large areas on tone 0.
2. **Shading:** a weak key light from the top (a top-front key costs back faces 1-2 tones; use it on domes only for hair), plus a gradient toward the sides of each limb, torso panel or hair clump.
3. **AO by multiply:** rays against the body and hair with back-face hits ignored and distance weighting, smoothed per island; plus painted grooves (under collar, jaw, belt; arm under the sleeve; boot top; inseam; clump gaps) and the hair's shadow on the skin. Shadow paint on the face only on faces pointing down (normal z < -0.7), or the chin band reads as a flat bottom.
4. **Highlights:** top surfaces and edges (shoulder caps, yoke, collar edge, boot toes, band and brim edges, hair crests), faded where AO is present.
5. **Hue and detail:** warm skin, rose skin shadows, faded fabric; folds (one soft row of about 3), seams, stitching, pockets, weave rows, zips, buckles, the face pixel maps (eyes, brows, nose, mouth, blush) as small tables.

Keep dither around 0.2 and off metal and the face plane. Write textures to the export folder by relative path and never pack them into the .blend. Images use Closest interpolation.

## Projected screenshots

For a rebuild from pictures: every texel takes its colour from the pictures that see it. What decides the quality is the part they do not see (often
half of the atlas).

1. **Weights:** per texel and view: visible in that view's depth buffer, cosine of normal to camera to the power 4-5, zero below about 0.2 (hair 0.3), less near
   the outline (rim light and backdrop bleed in). Match the exposure of the views where they overlap.
2. **Class masks:** cut each picture into skin, hair, cloth, shoe. A texel takes only pixels of its own class, eroded 1-2 px. Hair never gets
   skin colour and skin never gets hair colour, except the painted shadow under the fringe.
3. **Locks print on what is behind them.** Where your lock is a little shorter or thinner than the real one, its picture lands on the dome or the cheek as
   a ghost lock with a dark rim. Treat dome texels within about 1 cm of a lock's edge in that view as unseen.
4. **Fill, in this order:**
   - Skin, cloth, shoes: the mirrored point if a picture sees it, then the nearest seen texels of the same part, leaving out the darkest quarter.
   - Hair: **not the nearest colour.** At the crown and the sides the nearest seen texels are dark roots and shadows, and they spread into a smudge. Use
     `scripts/fill_unseen.py` (`shade_fill`): smooth shading fitted on the well-seen hair, blended in where the view is grazing.
   - Head under the hair: the dark hair tone, flat. Ear: skin tone with a darker bowl. Soles and insides: the part's colour, a step darker.
5. **Look:** a coverage picture (seen, mirrored, filled), then flat renders of the top, both sides and the back. Fix each dark smudge, ghost lock, streak
   and torn colour border. `strays()` in the same script counts texels that wear another class's colour (use it on hair, cloth and limbs; a face with eyes
   and lips always scores high).

## Colour level

Paint the texture at the colour the part has in the picture (within about 20 %) and keep one fixed review light where a white card renders
about 1.0. If a part only matches after you change the lights, the texture is wrong. Compare a flat emission render as well: engines
light differently, and a texture tuned to a private rig came out 40 % too bright.

Cloth needs life at facet size: a small tone step per facet plus soft folds that start at seams, buttons and under the bust. One AO bake over
a flat fill looks like plastic.

## Checks

`uv_overlap(ob)` from `scripts/paint_checks.py` must read 0.000 (clean atlases gave 0.0001 at most). When you copy colour from another surface, use its `nearest_facing`. Lines that go round a limb
or the torso take the angle around the axis, not x, or they smear at the sides.

`atlas_sheet` with every texture enlarged nearest and UVs drawn over it; texel size per atlas (body about 4-4.5 mm at 85 % fill was fine; above 5 mm, split the atlas); `face_128` render; a determinism check (rebuild twice, compare PNG hashes).
