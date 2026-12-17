# Sword and shield: bent blade, NURBS shield, emblem

Operators, properties and the numbers marked "checked" ran on Blender 5.3.1 headless. The build order follows a 2017 low-poly RPG tutorial series (Blender 2.7x) with its UI steps translated to 5.3; UI keys were not run. Style ranges and bevels: `budgets-lods.md`, `hard-surface.md`. Holding and animating the prop: `blender-animation/references/weapon-grips.md`. Icons: `icon-renders.md`.

## Sword

1. **Grip and pommel:** a cylinder with 8 vertices (`primitive_cylinder_add(vertices=8)`), laid along the blade axis, then a few extrudes and scales for the pommel. Fill open ends (F) and recalculate normals (Shift+N, or Mesh > Normals > Recalculate Outside) if the shading looks inverted.
2. **Guard:** a cube rotated 45 degrees about Z, scaled to meet the grip, one loop through the middle, delete one half and add a Mirror modifier (X, Clipping), then extrude the top and flare the ends. A small collar piece is another cube.
3. **Blade:** a plane or a flat box, built **straight** along the axis you will bend, with the cross-section shaped sharp at the edge side and blunt at the spine. Add many loops across its length (a test blade had 266 vertices over 2 m): too few loops make the bend faceted.
4. **Bend with a Curve modifier** (scimitar, curved fantasy blade): Add > Curve > Bezier (or Path), a two-point curve whose first point sits at the blade base. Add the Curve modifier (`CURVE`), set `object` to the curve and `deform_axis` (`POS_X NEG_X POS_Y NEG_Y POS_Z NEG_Z`) to the blade's long axis (checked: a 2 m blade along X on a path rising 0.6 m ended up bent, y range -0.335 to 0.335). Move the curve points to shape the bend; set both objects' origins at the base first (cursor to the base vertex, then `object.origin_set(type='ORIGIN_CURSOR')`, checked).
5. **Taper to a point:** with the curve's `use_radius` on (default True), point `radius` scales the deformed cross-section: radius 1 at the base and 0 at the tip made the last tenth of the blade 0.23 wide against 0.29 at the base; equal radii left it 0.29 everywhere. In the UI: select the tip point, Alt+S, drag to 0.
6. **Apply** the Curve modifier on the blade (`modifier_apply`), delete the curve, apply the Mirror on the guard and collar, join the parts (Ctrl+J) and **put the origin at the grip centre**: select the handle faces, Shift+S > Cursor to Selected, then Object > Set Origin > Origin to 3D Cursor. Apply rotation and scale (Ctrl+A).
7. **Materials** (one per colour region in a flat low-poly style): metal for the guard and pommel, dark metal for the pommel tip, a grey blade and a white blade highlight on the edge loops.

The prop's local axes become the bone's axes when parented to a hold bone: build the blade along +Y, or rotate 90 degrees (`blender-animation/references/weapon-grips.md`).

## Shield

1. Add > Surface > NURBS Surface (`surface.primitive_nurbs_surface_surface_add`). Its default grid is 4 x 4 control points. Turn Endpoint on (`spline.use_endpoint_u` / `use_endpoint_v`, both False by default) so the surface reaches its end points, then delete half and add a Mirror modifier with Clipping: a surface object accepts modifiers (checked).
2. Move the control points to a kite or round outline; bend the profile in side view. Add Solidify for thickness.
3. **Reduce the face count before converting:** `resolution_u` and `resolution_v` set the density: 2 gave 49 faces, 3 gave 121, 4 gave 225 on the default surface (checked). Then Object > Convert > Mesh (`bpy.ops.object.convert(target='MESH')`).
4. **Rim:** select the border loop, extrude and scale it out for a raised edge, invert the selection (Ctrl+I) for the face; give the rim a dark metal material and the face wood or paint.
5. **Emblem:** a plane facing the shield, subdivided so it can bend, a Shrinkwrap modifier with `wrap_method = 'PROJECT'`, the `target` set to the shield, one `use_project_*` axis ticked along the plane's normal and both `use_positive_direction` and `use_negative_direction` on, then Solidify for thickness (checked on a sphere target: the plane landed on the surface, y -0.99 to -0.91). With no axis ticked Project works along the vertex normals (manual); a ticked axis gives a fixed direction, which keeps a flat emblem undistorted.
6. **Parent the emblem to the shield instead of joining it**, so it can be swapped for a different crest.
7. Move the shield to the left hold bone, apply rotation and scale, and match the rim colour to the armour set.

## Traps

- A Mirror modifier cannot be applied on a mesh that has shape keys (Blender says "Modifier cannot be applied to a mesh with shape keys", checked): apply it before creating any key, or rebuild the keys (`blender-characters/references/gear-swap.md`).
- Apply the Curve modifier on an export copy; the curve object is not part of the exported prop.
- A prop whose origin is not at the grip rotates around the wrong point in the hand.
