# Joins between parts of any object

A join is where two parts or two planes meet: chin to neck, arm to chest, hair to scalp, handle to blade, wall to roof. Joins are where a model
most often looks wrong. This page says what to **check**, not which shape to build: the shape comes from the owner's words, then the
reference or approved model. General craft knowledge, not measurements.

## Before you build: one line per join

Write down for each visible join, from the request and the picture:

1. **Shape:** what each side looks like there (pointed chin, thick neck, square shoulder, no neck at all).
2. **Transition:** hard edge, soft blend, step, overlap, gap or cut line. A visible seam or a floating part is right when the design has it.
3. **Movement:** rigid, bends, or slides.
4. **How it is seen:** usual camera, the lowest and highest camera, what hides it.

If the request and the picture leave a join open, choose what fits the rest of the model and say so. Ask only when the choices look clearly different.

## Kinds of join

| Join | Build | Mistake to look for |
|---|---|---|
| Hard edge between few planes | a crisp edge; rigid pieces may simply overlap | sliver triangles, one face shaded unlike its neighbours, a gap when a joint bends |
| Stepped on a grid | box against box | slopes that leave the grid; two faces in one plane flickering |
| Continuous skin | shared vertices, smooth normals | a hard shading line across one skin |
| Stepped shading or an outline crosses it | clean normals on both sides | blotchy shadow; the outline breaks or doubles |
| Built or grown for close-ups | small bevel, contact shape or skin fold | parts pushed into each other with no contact shape |

## Joins to look at

| Object | Joins | Usual fault |
|---|---|---|
| Head | chin and jaw to under-chin to neck, ear to skull, hair to scalp, lids to eyeball | `blender-characters/references/face-and-jaw.md` for the jaw |
| Body | neck to shoulders, armpit, elbow, wrist to hand, hip and seat to thigh, knee, ankle to foot | notch at the armpit, tube stuck on a flat end, limb goes thin when bent |
| Clothes | rims at neck, wrist, waist, hem; sleeve to body; strap to body; boot to trouser (`blender-characters/references/shoes.md`) | gap to the skin, skin poking through, edge with no thickness |
| Creature | muzzle to skull, horn, wing and tail roots | root looks glued on |
| Prop, vehicle | handle to head, leg to top, wheel to arch, lid to box | parts float or sink with no contact; same-plane flicker |
| Building | wall to roof, corner, module to module, opening, wall to ground | gap or doubled wall, texture jump at the seam |
| Plant, rock | branch to trunk, trunk or rock to ground | cylinder stuck through a cylinder; hard line at the ground |

## Check each join

1. **Against the brief first:** put the reference beside it, same camera. Does it have the shape that was asked for? A clean join with the
   wrong shape is a fail.
2. **Grey, no texture,** front, side, 3/4, and from below and above. Take away whatever covers it. Characters:
   `blender-character-pipeline/scripts/clay_sheet.py` renders this, with `hide=` for hair and collar.
3. **Normal view with texture:** plane change readable, no colour step or seam that is not in the design.
4. **Moved:** bend, turn and open what moves; look at both extremes.
5. **Wireframe and numbers:** open edges only where intended, no slivers, no sudden jump in face size without a reason.
6. **From the real camera distance:** drop faults nobody can see, and fix those that change the outline.

## Which fix

| You see | Try |
|---|---|
| fan of thin creases | another edge ring between the two parts, or a different quad diagonal |
| two planes melt together and the design wants them apart | an edge of its own on the line, a sharp mark, a darker side |
| hard line where the design is soft | shared vertices, smooth normals, a bevel or an extra ring |
| part looks glued on | contact shape: widen the root, sink it, or add a rim |
| looks right, breaks in the pose | weights, then a ring on each side of the bend |

Change one join at a time, show before and after from the same camera, and leave the rest of the model as it was.
