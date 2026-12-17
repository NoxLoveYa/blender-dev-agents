# Vehicles

Cars, carts, boats, aircraft, mechs: a hard-surface body plus parts the engine moves. Style target ranges in `budgets-lods.md`: PS1 300 to 800 tris, N64 about 500, PS2 2 to 5k, hero modern 15 to 30k, AAA 100k+.

## Plan

1. Pick the style and the engine's vehicle model (wheel colliders, a rigid body, a character-style rig). Ask what the engine moves: wheels, steering, doors, turrets, propellers.
2. Real size in metres: a car is about 4.5 x 1.8 x 1.45 m; wheels 0.6 to 0.7 m across (general reference sizes, check the reference). Game scale may stretch this.
3. Reference: 3-view blueprints placed as reference images (front, side, top) at the right size and locked. Cars and aircraft need them; model against the side view first.
4. Choose the forward axis once and tell `blender-export`; do not change it mid-model.

## Parts and pivots

| Part | Object | Origin | Notes |
|---|---|---|---|
| Body | one mesh (or body + doors) | ground contact centre between the wheels, or the engine's expected pivot | check the engine's convention |
| Wheel | one object per wheel, all identical copies | wheel centre (axle) | spin axis is a local axis; apply scale and rotation before setting it |
| Steering | an Empty at the steering pivot (kingpin), wheel parented to it | pivot | front wheels steer around the empty, spin on their own axis |
| Door | one object | hinge edge | open angle checked in the viewport |
| Turret, propeller | one object | rotation centre | |
| Collision | convex hull(s) of the body | body origin | `game-ready.md` |

Parenting that keeps the world position (verified):

```python
w.parent = body
w.matrix_parent_inverse = body.matrix_world.inverted()
```

A cylinder wheel of radius 0.3 and depth 0.2 reported dimensions (0.6, 0.2, 0.6) with the axle on local Y after applying a 90 degree X rotation (`transform_apply(rotation=True)`). Make wheels from one mesh, instanced or linked duplicates (`Alt+D`), so a fix reaches all four.

## Modelling approach

- Body panels: a Subdivision route (box-model half, Mirror with clip, Subdivision 1 to 2) for smooth cars; Boolean + Bevel for angular vehicles (trucks, mechs, spaceships). See `hard-surface.md`.
- Wheel arches: Boolean cut with a cylinder cutter, then Bevel; for low-poly just a notch.
- Wheels: cylinder (24 sides realistic, 12 to 16 stylised, 8 PS1), tyre tread by a normal map or an Array of small cutters around an Empty (radial array).
- Windows: separate faces with a glass material or a second mesh; keep interior simple (a seat block and dashboard plane) unless the camera sees it.
- Lights, mirrors, bolts: kitbash parts (`booleans-kitbash.md`).
- Symmetry: model one side and Mirror (X). Apply the mirror only on the export copy.

## Style variants

- PS1 and N64: low-poly body, 4 separate wheel quads or 8-sided cylinders, texture painted on (shadows, window), vertex colour. Per-poly sorting pops on PS1: keep shapes convex and simple (style research).
- Flat low-poly: faceted body, one colour per part, wheels as plain cylinders.
- Toon and cel: smooth body, cel shader with outline; keep edges clean (`blender-style-toon`).
- Hand-painted: painted diffuse, clean edges.
- Realistic: PBR, car paint = Principled BSDF with Coat Weight (clear coat), Metallic, bevel everything; interior and wheels with full detail on hero only.

## Checks

- `prop_report` on each part; wheels identical in size.
- Spin test: rotate a wheel about its axis; it must not wobble (origin on the axle).
- Steering test: rotate the steering empty; the wheel stays attached.
- Scale 1 everywhere; the vehicle sits on Z = 0.
- Export a test and import it to the engine before detailing: pivot and axis problems are cheap to fix early.

## Learn more

- Imphenzia's low-poly car series (2020 era, Blender 2.8 UI; the thinking holds). Channel: https://www.youtube.com/@Imphenzia (beginner, free).
- Josh Gambrell, SUBD Hard Surface Modeling Tutorial in Blender, https://www.youtube.com/watch?v=3wJ81Ua7o_w (intermediate, free).
