# Body depth: what the side view must show

Use when no reference shows a part from the side, and as a check when one does. Fractions of the height H; "forward" is
toward the face. Ranges come from measured stylised adults and general figure anatomy: the request and pictures win over them. Chibi, tube-limbed, blocky, child, heavy
and creature designs have their own line; there, use the table as a list of places to look at.
`blender-character-pipeline/scripts/clay_sheet.py` prints the outline and the calf check.

## The standing line

From the side the body is a chain of offsets, not a column: chest forward, waist back in the middle, seat back, thigh
forward, **calf back**, foot forward. Straight centre lines are the main reason a coded body looks like a doll.

| Part | Rule |
|---|---|
| Thigh | full at the front, nearly flat at the back; tapers to the knee (knee about 0.6 of the thigh) |
| Knee | the front edge ends the thigh line, then steps back: within 0.05 H below the knee the leg's centre moves back 0.012-0.02 H |
| Calf | centre 0.012-0.028 H behind the thigh centre; widest 0.04-0.06 H below the knee; the bulge is on the back, the shin is a nearly straight front edge |
| Ankle | thinnest point, about half the calf, still behind the thigh centre |
| Seat | the furthest point back, at about the crotch height + 0.05 H, one round mass that runs into the thigh |
| Belly | flat and steep from the ribs to the hem; the waist is narrow in width more than in depth (depth about 0.85 of the width) |
| Chest | bust hangs from a slope that starts at the collarbone; its lower edge turns back to the ribs in a short step; one mass with the ribcage, no separate balls, no gap seen from behind |
| Back | shoulder blades back, small of the back 0.01-0.03 H further forward, then the seat |
| Neck | leans forward: the base sits behind the chin by most of the head's depth; from the side the throat starts under the middle of the jaw, not at the ear |

## Arms and hands

- The arm hangs on the **rear half** of the torso: its centre is 0.02-0.03 H behind the torso centre, elbow slightly behind the
  shoulder, hand a little forward again. An arm on the torso centre line hides the waist from the side.
- Forearm: widest right below the elbow (a clear outer corner), then a long taper to a thin wrist (2 : 1).
- Wrist to hand: palm in line with the forearm, back of the hand faces outward and slightly forward.
- Relaxed hand: a wedge palm, fingers as one curled group stepping back at each knuckle, ends at different heights, the thumb
  leaves the palm at the wrist and points down and forward. Straight parallel fingers read as a comb or a rake.
  Merge the fingers into the palm ring; do not stick tubes on a flat end.

## Feet and shoes

Length, width and toe height, or a shoe with modelled sole, panels and laces: `shoes.md`. For a low-poly shoe:

- One shell from shaft to toe, its own object over the bare foot (part of the leg only when the owner wants a single mesh, `clothing.md` section 0).
  Shaft, instep and toe box share rings, so there is no lip where a shoe "block" starts.
- Heels: the heel cup bulges **behind** the ankle line by about 0.02 H, the spike grows out of that cup and leans slightly forward.
  The instep is a steep, straight slope into the toe box.
- Platform: the front sole stops at the ball of the foot and its rear face slants up into the arch. A box under the whole
  front foot with its own top face reads as a brick.
- Bevel the toe box's top edge; that facet catches the light.

## Clothes with depth

- **Shirt collar:** a stand (a band 0.02-0.03 H tall that hugs the neck and rises toward the nape) plus two wings folded down
  over it, with a sharp front point and visible thickness. Wings lying straight on the chest look like a bib.
- **Tie:** knot tucked under the wings; it hangs from the knot, touches the furthest point of the chest, then falls free.
- **Hems:** one clean line of few edges, 3-6 mm off the layer below, with a turned-in edge. Many thin columns cut along a slanted
  hem give teeth; cut the hem along the mesh edges instead (move the ring's points onto the hem line).
- **Puff sleeve:** narrow top seam, widest at one third, gathered into a straight cuff band that is thinner than the puff.
- **Straps and buckles** are thin boxes that stand off the leg and cast a shadow, not flat faces on it.

## Check

Cover the front view and look only at side and 3/4 clay. Name each part from its outline alone. If you cannot find the knee,
the calf, the heel or the chin, fix that before anything else.
