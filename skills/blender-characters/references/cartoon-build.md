# Stylised film character: sculpt, pose test, rough retopo, subdivide

Property and operator names checked in Blender 5.3.1 headless. Workflow from Julien Kaspar's Blender Studio material (blog "Sprite Fright: Sculpting Advice", the "Stylized Character Workflow" course and its facial-retopology lessons), single source where nothing else backs it.

## Workflow

1. **Design in 3D early.** A few days of sculpting shows what fails in the 2D drawing. Sculpt is a design task: do not present a neutral T-pose with a straight turntable and a hard matcap. Put the arms down, add a subtle expression, light with the soft studio viewport or Eevee, add soft AO and shadows. Keep every version (Kaspar).
2. **Block out and sculpt.** Voxel remesh for the first volumes (`bpy.ops.object.voxel_remesh()`, size in `mesh.remesh_voxel_size`; in the Remesh modifier, mode `VOXEL`, `voxel_size`), or Dyntopo. Work all over the body, not one part; check the outline often (`blender-render/references/review-renders.md`). Sculpt the main characters side by side.
3. **Pose test with a lattice.** A Lattice on every object of the character gives simple posing and squash and stretch with no rig (Kaspar).
4. **Retopo once the design is approved.** A fast, rough retopo is enough for sculpting expressions and building shape keys; the clean retopo should look as close to the sculpt as possible.
   - Tools: a new mesh with Mirror on X; snap onto the sculpt with Face Project snapping (`tool_settings.snap_elements = {"FACE_PROJECT"}`, `tool_settings.use_snap = True`), or the Shrinkwrap modifier (`wrap_method`: `NEAREST_SURFACEPOINT`, `PROJECT`, `NEAREST_VERTEX`, `TARGET_PROJECT`). Quad remesh exists as `bpy.ops.object.quadriflow_remesh` (parameters unverified).
   - Rules: quads only, even quad size, few poles, top and bottom symmetrical. For a multires workflow, evenly sized quads matter most (community note, single source).
   - Face loops: the three-curve principle: at least three loops with two proximity loops around eyebrows, eyes and mouth; a primary crease gets 1 loop plus 2 proximity loops, a secondary crease the same further out. Fix a pole or triangle by adding a loop that ends at it or by ripping a loop from the other side (Kaspar, Blender Studio facial retopology).
5. **Subdivide instead of baking.** Use Subdivision Surface (`levels` 2, `render_levels` 3, `use_creases` for sharp edges) or Multires (`levels`, `sculpt_levels`, `render_levels`, `total_levels`). Kaspar does not bake a high poly for film: the subdivided retopo holds the sculpted shapes, and detail is added with textures and procedural shaders. Bake only for game targets (`blender-uv-texturing`).
6. **Expressions**: sculpt on the rough retopo, build shape keys, group them (`blender-rigging`).
7. **Handover**: a style guide (how it emotes and moves, required deformations, stylistic choices, art direction, limits) and a cleaned file.

## Material start values (not measured)

| Part | Setting |
|---|---|
| Skin | Principled, Roughness 0.45 to 0.6, Subsurface Weight 0.1 to 0.3 with a warm Subsurface Radius (red larger), Specular IOR Level 0.3 to 0.5 |
| Cloth | Roughness 0.7 to 0.9, optional Sheen Weight 0.1 to 0.3 |
| Hair | Hair BSDF or Principled with saturated colour; soft broad highlight rather than a thin ring |
| Details | Subtle bump or procedural noise only |

Principled identifiers in 5.3: `Subsurface Weight`, `Subsurface Radius`, `Subsurface Scale`, `Subsurface IOR`, `Subsurface Anisotropy`, `Specular IOR Level`, `Specular Tint`, `Coat Weight`, `Coat Roughness`, `Sheen Weight`, `Sheen Roughness`, `Diffuse Roughness`. Look the sockets up by identifier.

## Lighting and render

- Key, rim and fill setups: `blender-npr/references/painted-clay-presets.md`.
- AgX or Khronos PBR Neutral keeps highlights from clipping and a character from going harsh; AgX desaturates a saturated red from 0.906 to 0.784 on the same colour (measured), so push base colours up a little or use Neutral.
- Depth of field: camera `dof.use_dof`, `dof.aperture_fstop`, `dof.focus_object`; mild for film, off for games.

## When it goes wrong

- Uneven quads and poles where the face deforms: the shape keys pinch.
- A high poly bake for film when the subdivided retopo already holds the shapes: extra work, worse edits.
- The sculpt is judged in a neutral pose under a hard matcap: it looks worse than it is.
