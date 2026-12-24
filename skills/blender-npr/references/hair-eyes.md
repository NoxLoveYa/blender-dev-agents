# Drawn-look hair and eyes

Operator, enum and node names checked in Blender 5.3.1 headless; menu paths and brush behaviour from tutorials are marked (unverified). Choosing cards, clumps or strands, and head topology: `blender-characters`.

## Hair shapes

Ways to build hair as a few large clumps instead of strands.

| Approach | Use when | How |
|---|---|---|
| Clump meshes (hand-modelled) | Game characters, strong silhouette | Block out each clump as a plane or tube following the skull, then give it thickness. Curves flow root to tip with one curvature and one thickness profile; layers step above or below each other and split at the tips (Kreuter). Expect hours, not minutes. |
| Bezier or poly curves with a bevel | Fast spiky or ribbon hair | Path curve, scale and grab to the shape, extrude to follow the skull, Mirror modifier with the body as mirror object, convert to mesh (blendera, single source) |
| Round-cube blobs | Bangs, buns, ponytail ends | Cube (the Round Cube primitive is not in core 5.3), Subdivision (Ctrl+2), Shade Smooth, delete half and Mirror with clipping; Shift+N if faces shade wrongly |
| Hair Curves (Blender curves system) | Film-like or soft-clump anime hair | Object > Add > Curves > Empty Hair (`bpy.ops.object.curves_empty_hair_add()`), Sculpt Mode for curves, add Clump Hair Curves. If clumps explode, uncheck Existing Guide Map and tweak the guide mask (Techno V, single source). Convert or bevel before export. |

Notes:
- Start with the clumps the main camera sees.
- Curves of one clump run together at one point or along a line where they meet; if a curve needs a sharp kink to arrive, fix the neighbouring area.
- Hair gets its own material and its own normals (a spherical hair cover with Data Transfer, mapping `POLYINTERP_LNORPROJ`, keeps the shape under deformation; see `face-normals.md`).
- Layer the hair over an inner mass so the head never shows through; the inner mass can be one dark colour.

## Hair shading

- **Tones**: hair has its own material, so it can carry one more ramp stop than the skin.
- **Shine**: a painted band mask on the UVs, hard-stepped. To keep it in place while the camera moves, fix it in UV space and fade it with a Fresnel or Facing mask (xxerbexx). Lightning Boy shader 2.0 builds an anisotropic look from stripes along vertically flowing UVs (single source).
- **Specular ring ("angel ring")**: paint it as a U-direction band in the hair texture, not a real specular.
- **Hair shadow on the forehead**: do not rely on real shadow (Guilty Gear Xrd painted it by hand with vertex colour threshold). Options: assign the forehead faces to a flat shadow material, or a duplicate of the bangs flattened onto the forehead as a half-transparent mesh (Noggi calls these stamp meshes) (single source), or Shadow Raycast in the 5.3 route.
- **Permanent shadows**: select faces that should always be dark (under the nose, lips, eyelids), assign an Emission "shadow" material with the shadow colour (Noggi, single source). Or multiply a painted AO map.

## Eyes

Build the eye as stacked flat layers that read as a drawn eye from the front and from 3/4.

| Layer | Build | Texture |
|---|---|---|
| Socket and white | Loop around the eye on the face, extrude inward and scale, final loop merged to a point (Merge > At Center); leave a ridge past the eyelids | Light grey rather than pure white, shadow under the upper lid in a darker bluish grey |
| Shadow plane | A small plane with Subdivision, crease edges 100 percent (Shift+E, unverified), shaped like the lid shadow | Block colour |
| Iris | Circle with Fill Type Triangle Fan, 32 vertices, origin at (0,0,0), rotated and scaled flat; extra loop for a dark chamfer outline; pull the centre vertex back along Y for a slight dent | Dark outline, three rings light, medium and dark, light to dark gradient top and bottom |
| Highlights | A second small disc, 8 to 16 vertices, or 1 to 2 duplicates; pulled forward | White, unlit |
| Lashes | Triangulated tube, point at the tip, Subdivision with creases, extruded along the lid | Dark brown gradient |

Notes:
- A concave iris (circle scaled down and extruded inward in two steps) reads with more depth from 3/4 angles (2AM, single source). A flat eye texture is cheaper and also works.
- Iris UV island is the biggest on the eye sheet; the rest are colour blocks and can stay small. Symmetric UVs, set up before the Mirror modifier is applied.
- Eyes are unlit: use Emission, or Route A with a ramp that stays on the lit tone; the 5.3 route needs Diffuse Light set to a constant. Highlights usually white.
- Overlap: lashes and eyebrows that show through bangs need Material Properties > Settings > Render Method: Dithered (`surface_render_method = 'DITHERED'`, noisy but sorts) or Blended (`'BLENDED'`, smooth, sorts per object) (unverified which suits your shot).
- No hull on eyes and mouth: exclude them with the Solidify vertex group.
- Expressions: swap UV offsets or textures, or shape keys on the lid.
