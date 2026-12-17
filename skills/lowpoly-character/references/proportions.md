# Proportions: from a reference model to numbers

## Method

1. **Pick one primary reference model** for proportions (with the owner). Other refs only inform details.
2. **Load it headless** (Blender `-b --factory-startup --disable-autoexec -P script.py`) in a separate study file, never in the deliverable's file. Normalise by total height H (feet at 0).
3. **Measure landmarks as fractions of H**: crown, chin, neck-skull joint, shoulder line, armpit, bust, under-bust, waist, high hip, widest hip, crotch, mid-thigh, knee, widest calf, ankle, sole. Arms: shoulder joint -> elbow -> wrist -> fingertip (hanging), and segment lengths in 3D.
4. **Measure widths and depths**: half-widths of shoulder, bust, waist, hip and widest thigh as fractions of H; limb thicknesses front and side; bust ahead of the waist and seat behind the waist (side view).
5. **Compute heads tall** = H / (chin-to-crown). Many anime refs have no skull under the hair (the hair is fused into one shell); bracket the crown (for example 6.65-7.92 heads) and let the owner pick.
6. **Write the table** (`ref | ours now | target | why`) into a study doc, then move the builder's rings to the targets. Draw guide lines at every landmark across ref and character in the compare sheet.
7. **Tone curves to taste:** for an exaggerated ref, use a fraction of the way from the current shape to the ref (example: about 70 % for bust and hip, waist / hip 0.60) and keep it modest for a cozy game.

## Traps measured the hard way

- **Hair inflates widths.** A reference's "shoulder width 0.126 H" was read off its hair; the real deltoid was 0.109 H. Measure shoulders on a hair-free section or by hand from a no-hair render.
- **The armpit is not the shoulder joint.** Measuring the upper arm from the armpit gave 0.115 H and a stumpy arm whose elbow sat right under the sleeve. From the real joint it was 0.135 H.
- **A flat shoulder shelf** (5-6 deg slope) reads as broken. Anime refs slope about 24 deg from the neck base to a rounded deltoid cap, and the arm root sits low and in, so the upper arm hangs against the bust side.
- **Moving the arm in costs bust width** when the torso ring is coarse (5 points per half): the torso side has to tuck in. Report the trade-off instead of hiding it.
- **Shortening segments by scaling** breaks joints that were not rebuilt (shoulder ring, armpit, sleeves). After any ratio pass, re-check the shoulders and armpit closely.
- **Total height is a contract** (the engine's capsule, for example 1.6 m). Gain neck length or head size by moving rings inside that height, never by growing the character.

## Example final ratios (one 7.0-heads anime adult, H = 1.595 m)

crown 1.000, chin 0.857, shoulder line 0.828, armpit 0.760, bust 0.760, waist 0.681, widest hip 0.531, crotch 0.493, knee 0.344, ankle 0.070, elbow 0.662, wrist 0.558 (above the crotch), fingertip 0.464, upper arm 0.133, shoulder slope 23 deg, shoulder half-width 0.118, waist / hip 0.60. A useful starting point for a cute 7-head anime adult; re-measure for any new primary ref.
