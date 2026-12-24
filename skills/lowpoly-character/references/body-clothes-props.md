# Body, clothes and props

Values from a few stylised adults, for finding mistakes. Body type, limb thickness and fit come from the request and the picture.

## Body

- **Limbs look like sticks and the design does not want that?** Upper arm thicker than the forearm, which bulges below the elbow and tapers to a thinner wrist (forearm / wrist >= 1.5); fuller thighs tapering to the knee (knee / thigh about 0.64); visible calves; ankles not too thin.
- **A readable curve front and side (adult feminine figure):** chest -> under-bust -> waist -> high hip -> widest hip, with bust ahead of the waist and seat behind it in the side view. How strong the curve is follows the reference and the game's audience.
- **Shoulders, natural type:** sloped about 23-24 deg from the neck base, rounded deltoid cap of 2-3 big facets, arm root low and in, a clean armpit fold (not a notch), upper arm hanging close to the bust side. See the traps in `proportions.md`.
- **Hands and boots scale with the limbs.** Small hands read as paddles; the boot is often a charm point (chunky platform sole, toe-cap seam). Chunky means a thick sole on a long foot; ratios in `blender-characters/references/shoes.md`.
- **Joint volume:** two rings per elbow and knee, outside of the bend pushed out by 5-8 mm.

## Clothes

- **The body is complete under the clothes, always** (owner's rule): one closed skin-coloured mesh, hands and feet included, no clothes painted on it and no skin deleted. Clothes are separate objects, also those the character never takes off; a tight one is a copy of the body faces lifted 1.5-3 mm, with flares, collars and pockets added to the copy. Details and the check: `blender-characters/references/clothing.md` section 0.
- **A layered piece that must stand off the body** (an open vest) may be a separate skinned object, weighted by copying the nearest body weights. Check its clearance under the arm (9 mm was too tight for arms-forward poses).
- **Every clothing ring is also a UV strip row**: when the builder adds a ring, add it to the strip definitions.
- **Hem against boot:** keep the trouser hem front >= 1 cm above the instep, or the boot pushes through the hem when the foot flexes.
- **Outfit swap = a new pass with its own spec row**: pieces, palette hexes, accents, and the coverage the owner asked for. Write the hexes into the spec and into one table in the code.
- **Y2K utility example:** cropped utility vest with chest pockets and flaps over a fitted short-sleeve baby tee, low-rise baggy cargo pants with thigh pockets and knee panels, platform boots with a thick sole, a 12-sided bucket hat. Browns #6B4A33 / #4A3222, greys #3A3B3F / #5A5C61, sole #2B2C30, gunmetal hardware, one muted orange accent #C2672F.

## Props

- **Rigid props are separate objects** with their origin at the attach point (hat: crown / HatSocket; pack: behind the shoulder blades / BackSocket; held tool: inside the grip / ToolSocket), exported without the armature at identity in their own frame.
- **Straps that hug the body are not rigid.** Backpack straps riding on the pack cut through the vest when the arms rise; split them into a separate skinned straps object weighted to the chest and shoulders, shown and hidden together with the pack.
- **A long held tool (rod, staff, sword) has a child empty `ToolTip`** at the tip for effects or attachments. Its long axis is local +Z in Blender; orient the hand socket so the tool mounts with an identity transform, and record the mount.
- **Hand choice follows the game code, not the concept art.** When the concepts and the game's player script disagree on which hand holds the tool, check the code and ask before you pick.
- **Prop ranges:** hat 50-200, pack 100-300 including straps, held tool 80-250.
