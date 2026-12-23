# Style: PSX / Y2K anime low poly

Defaults for this one look; the owner's words and picture win over any count or "no" below. The usual look: few, large, flat polygons; long straight silhouette edges; all detail painted into tiny pixel textures; almost unlit. Reference models of the genre: evanciao's "neto" (540 tris, one 256x256 texture + 32x32 face textures) and leedoppo's 256-polygon #256fes models.

## Geometry

- **One body mesh**, box-modelled: torso from a cube (8 around), neck, arms and legs extruded from its faces, Mirror on X. No separate limb tubes pushed into each other, no visible joint seams.
- **Ring counts:** limbs 5-6 sides; torso 8 around (5 points per half with the mirror); head about 10 around. Edge loops only at the neck, shoulder, elbow, wrist, waist, hip, knee and ankle, plus where the silhouette changes (bust, flare, hem).
- **Smoothing:** Smooth by Angle at 40 deg makes every facet crisp. At 45 deg an 8-around torso shades unevenly, because neighbouring faces meet at almost exactly 45 deg.
- **Hands:** a mitten plus a separate thumb. **Feet:** small shoes or boots with a flat sole slab.
- **Flares are geometry** (sleeve ends, trouser hems, vest edges, brims), made from a few big triangles. Folds, seams, buttons, zips and stitching are painted.
- **Pockets, flaps and sole ledges** may be raised geometry (a few mm) when they change the outline; otherwise paint them.

## leedoppo's "Let's LowPoly!" rules (256fes tips), applied

1. **Silhouette priority:** front and 3/4 views over top and bottom views. Put edges where the front / 3/4 outline changes.
2. **Charm points get the polygons.** Rin spends polygons on heavy bangs, soft cheeks and the boot shape; the head takes about half the texture.
3. **The face gets big texture space, laid out full width** (not mirrored), so expressions can be asymmetric.
4. **Straight UVs:** horizontal and vertical pixel lines read crisp, diagonals blur. Lay bands (belt, collar, hems, cuffs, hat band, straps, bedroll, tool segments) out as straight rectangular strips, paint them straight, and let the polygons wrap the strip.
5. **Rectangular islands** for anything with lines: pockets, baffles, ribs, seams.
6. **Distort the face UV on purpose:** paint lashes as straight horizontal strokes, and get the eye tilt or droop by moving face UV vertices.
7. **Paint in layers** (unlit, so the texture is the lighting): (a) base colour; (b) shading gradient toward the sides of each limb / clump; (c) ambient occlusion by multiply in grooves and overlaps (under hair, collar, chin, brim; armpits; between legs; inside sleeves and hems; between hair clumps; the hair's shadow on the forehead); (d) highlights on top surfaces and edges, faded where AO is, so the AO survives; (e) hue shifts and detail last.
8. **Joints:** a single edge loop makes a joint go thin when it bends. Use two rings per elbow and knee, with the outside of the bend pushed out (a kneecap / elbow point).
9. **Offset edges from colour borders:** put a paint border 1-2 texels off the geometry edge at hems, which gives two lines and reads smoother than the polygon count.

## Textures

- **Atlases:** one 256x256 atlas for body + clothes; a separate face texture so expressions swap by changing one texture on one material; one small atlas for props; hair on its own 256x256 (or 256x128) texture if it is a separate swappable part.
- **Texel targets:** body about 4-5 mm, face about 2-3 mm, hair about 4 mm. Do not go finer on the face than about 1.5 screen pixels per texel at the nameplate check (128 px tall head), or 1-px lashes and mouths flicker under nearest filtering.
- **Nearest filtering, no mipmaps on the face.** Visible pixels are wanted.
- **Corner colours instead of texture (reference point, not a rule):** the 512-polygon Crash Bandicoot used untextured polygons with per-corner colours on most characters, textures only for spots and shoelaces, because polygons a few pixels wide look better shaded than textured (Andy Gavin's posts, via `blender-style-retro/references/psx.md`). Use vertex colour for body parts that need no painted detail.
- **Face kit:** heavy black upper lash with a flick at the outer corner; big iris, dark top and light bottom; 1-2 white highlight pixels; thin lower lash; thin brows; tiny nose mark; 1-px mouth line; pink hatched blush.
- **Dither sparingly** (about 0.2). Heavy dither reads as screen-door noise, random grain reads as dirt, speckled wear reads as camouflage. Prefer clean blocks, straight weave rows and a few deliberate strokes.
- **Dark palettes:** check a flat-colour front render for "mud". Keep value steps between pieces (for example vest 0.42 -> sole 0.19), and keep hue in the shadows. Lopsided tone ramps make a mid base dither into patches.

## Materials

Nearly unlit: in Blender, Principled with the texture as base colour and emission at about 0.7, specular 0, roughness 1. In the engine, unshaded or a very soft lit material, Nearest filter. Usually no outlines, toon ramps or normal maps.
