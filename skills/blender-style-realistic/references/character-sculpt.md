# Realistic character: design sculpt

Blender 5.3. Order: base mesh -> design sculpt -> owner approves -> retopology (`retopo-bake.md`). Production method
from the Blender Studio "Realistic Character Workflow" (Project Heist); facts and numbers only, our wording.

## 1. Base mesh

A realistic sculpt starts from a base mesh, not a sphere: proportions, topology and density come for free.
Requirements (Blender Studio):

- Even quad-only topology, as few poles as possible. It is built for Multires sculpting, not for the rig.
- Density: not too high (leaves no room for subdivision levels), not too low (hard to reshape).
- Face Sets set up early, UV maps from the start (UDIM tiles for head, body, hands are fine).
- Strict A-pose: relaxed limbs, no stretched or squashed surface. All deformation is added from there.
- Real-world scale from the first minute: adult about 1.75 m, head about 0.23 m (7.5 heads).
- Free option: the Blender Studio male base mesh (`realistic_human_base.blend`, CC-BY, saved in Blender 3.4).
  Other options (MPFB, box-model, Skin modifier): `blender-characters/references/blockout-base-mesh.md`.

Face Sets (verified operators): `bpy.ops.sculpt.face_sets_init(mode=...)` with modes `LOOSE_PARTS, MATERIALS, NORMALS,
UV_SEAMS, CREASES, BEVEL_WEIGHT, SHARP_EDGES, FACE_SET_BOUNDARIES`; `sculpt.face_sets_create(mode=...)` with
`MASKED, VISIBLE, ALL, SELECTION`. Use them to hide and mask head, ears, hands.

## 2. Design sculpt (blocking, then approval)

1. Redefine height, build, age and ethnicity on the base mesh. Add every design element as blocks and blobs, no detail.
2. Colour early: coloured materials or colour attributes painted in Sculpt Mode show how parts fit.
3. Keep neck proportions symmetrical, so correctives can be mirrored later instead of sculpted twice.
4. Asymmetry sells realism in the face. Study references for eye, teeth and ear size and for natural quirks.
5. Approve the design before retopology. A design change afterwards redoes retopology, rigging, shading and grooming.
6. Clothes: sculpt a detailed base shape rather than simulating (reasons in `blender-characters/references/clothing.md`).
7. Present the sculpt for approval like Studio did on Sprite Fright (https://studio.blender.org/blog/sprite-fright-sculpting-advice-for-production): avoid a straight A- or T-pose, a neutral face, orthographic turnarounds and a high-contrast matcap. Show arms down, a subtle expression, soft studio or EEVEE light with subtle AO and shadows. Test poses with the Pose brush and transform tools in Sculpt Mode; make the production T-pose only at handover.
8. Brush behaviour (Clay Strips, Clay Thumb, Snake Hook, Crease, Scrape/Fill, Smear Multires Displacement): `blender-modeling/references/sculpting.md`.

## 3. Multires set-up (verified in 5.3)

- Add: Properties > Modifiers > Add Modifier > Generate > Multiresolution. Python: `o.modifiers.new("Multires", "MULTIRES")`.
- Operators: `bpy.ops.object.multires_subdivide(modifier="Multires", mode="CATMULL_CLARK")` (modes `CATMULL_CLARK, SIMPLE,
  LINEAR`), `multires_rebuild_subdiv`, `multires_unsubdivide`, `multires_higher_levels_delete`, `multires_base_apply`.
- Modifier properties: `levels` (viewport), `sculpt_levels`, `render_levels`, `total_levels`, `quality`, `uv_smooth`,
  `boundary_smooth`, `use_sculpt_base_mesh`.
- Apply Base moves the base mesh to the sculpted shape and inflates the result (subdivision shrinks it back).
  Blender 5.0 added Conform Base next to it: it moves the base vertices to their subdivided positions. Which button
  maps to which operator is `(unverified)`; operator `multires_base_apply` has the boolean `apply_heuristic`.
- Never press Subdivide or Unsubdivide in the modifier panel when the Sculpt Layers add-on drives the object.
- 5.3: Multires textures and colour attributes now show in Sculpt Mode (5.2 showed them black).
- Hotkeys, default keymap (read from the 5.3.1 keymap file): Ctrl+R voxel remesh in Sculpt Mode; Ctrl+0 to Ctrl+5 set
  the subdivision level (`object.subdivision_set`); Alt+1 and Alt+2 step it down and up in Sculpt Mode. F brush size and
  Shift+F strength: `(unverified)`.

## 4. Sculpt layers for tertiary detail

Pores, wrinkles, complexion, age: keep them on separate layers so changes stay cheap.

- The Sculpt Layers add-on is required for this workflow (no built-in feature; Blender Studio). Not installed in our
  headless 5.3, so its UI is `(unverified)`.
- Use layers only with Multires levels; layer state replaces every other deformation (modifiers, shape keys).
- Do not edit the add-on's helper collection or topology while layers exist: that corrupts them.
- Seams (clothing): keep the sculpted seam detail aligned with the topology seam. Face Sets + Auto-Masking restrict
  the stroke to one set; the Multires Displacement Smear brush moves detail back onto a seam.
- Free stamps: CG Cookie's Kent Trammell shared skin stamps as CC0 (`CGC_skin-stamps_CC0.zip`, via the Blender
  Studio page "Reprojection & Sculpt Layers").
- Do not age the character yet. Wrinkles need the expressions first (Blender Studio sculpts them on three layers:
  compression, stretch, and both together, at Multires level 5 or 6).

## 5. Remesh tools for blockout (verified)

- Voxel remesh: `bpy.ops.object.voxel_remesh()`, size in `Mesh.remesh_voxel_size`. The default is 0.1 m, far too coarse
  for a head at real scale: start near 0.005 m and halve it only where needed (our starting value).
- Quad remesh: `bpy.ops.object.quadriflow_remesh(target_faces=..., use_mesh_symmetry=True, use_preserve_sharp=True)`.
- Start shape: Add > Mesh > Quad Sphere (new in 5.3; `bpy.ops.mesh.primitive_quad_sphere_add(segments=4, method='EVEN_AREA' or 'EVEN_ANGLE', radius)`, verified; no pole pinch).

## Traps

- Scale left at 1 m = 1 unit but the head modelled 10x too big: SSS, hair width and bake distances all break later.
  Check Dimensions in the N panel (Item tab) before any sculpt detail.
- Dyntopo and remesh do not run on a Multires object `(unverified)`: finish the big shape first, then add Multires.
- Shape keys and sculpt layers store positions, not rotations: a bent limb sculpted in a shape breaks if the default
  pose changes. Lock the default shape before sculpting rotated shapes.

Next: `retopo-bake.md`.
