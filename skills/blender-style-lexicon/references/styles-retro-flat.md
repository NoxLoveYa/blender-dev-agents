# Styles: retro and flat (psx, n64, ps2, dc-gc, lowpoly-anime, lowpoly, voxel, pixel-3d)

One entry per style id: markers, references, usual ranges, shading, render preset name. `(?)` = unverified estimate, not
from a source. Triangle counts are of the shipped game model, a target, not a rule. How to build each look: family
skills `blender-style-retro` and `blender-style-lowpoly`.

## psx
- **Markers:** vertices snap to whole pixels (jitter), affine texture warp on big quads, nearest-sampled textures with no
  mips, dither, Gouraud vertex colour or flat polygons, per-polygon depth pop, no real-time shadows, cutout alpha.
  Output 256x240, 320x240 or 512x240.
- **Refs:** Crash Bandicoot, Spyro, Final Fantasy VII, Metal Gear Solid, Wipeout, Silent Hill, Resident Evil.
- **Usual range:** hero 300-800 tris (Spyro 411, Leon RE2 732, MGS1 Snake ~690; `blender-style-retro/references/psx.md`); prop 50-300; texture 64-128 px common, 256 max.
- **Shading:** flat shade, vertex colour (baked AO), unlit or nearly; no specular, no outline.
- **Preset:** Pixel / PSX (320x240, `Standard`, Closest, upscale nearest). Dither, snap and affine have no native
  Blender setting: add-on or node setup (unverified).

## n64
- **Markers:** small bilinear-filtered textures, so soft and smeared, never crisp; Gouraud vertex colour; rounded
  low-poly organic shapes; heavy distance fog hides pop-in; almost no dither; warm smooth palette.
- **Refs:** Super Mario 64, Ocarina of Time, Banjo-Kazooie, Majora's Mask, Conker.
- **Usual range:** hero ~500-1,500 (Mario 64 ~752, OoT Link ~757, ripped models); texture 32x32 typical, 128 px upper end
  (the 4 KB texture memory caps one texture at about 64x64 at 4 bits, 32x32 at 32 bits); output ~320x240 (?).
- **Shading:** smooth Gouraud on a low count, vertex colour tint, Mist fog. No normal maps.
- **Preset:** Pixel / PSX with Linear textures, resolution 320x240 (?), fog from the Mist pass.

## ps2
- **Markers:** more polygons than PS1, bilinear or trilinear textures, alpha-card hair and foliage, environment-mapped
  metal, bloom and fog, baked-feel light, specular highlights, no full PBR. "Mid-poly, vertex-based modelling,
  geometry balanced against painted texture detail."
- **Refs:** Silent Hill 3, Shadow of the Colossus, Metal Gear Solid 2 and 3, Devil May Cry 3, God of War, Jak II.
- **Usual range:** hero 1,500-5,000 working range (GameCube / PS2 / Xbox era 1,500-4,500 per ikamu64; GTA San Andreas ~2,000
  with one 256x256 texture, pedestrians ~1,200; MGS2 ~3,800; MGS3 Snake ~4,000-4,800; Dragon Quest VIII hero under 3,000;
  close-up heroes reach ~8,800, Jak II ~10,000); car 2,000-5,000 (Gran Turismo 3 and 4); texture: the games used many
  pieces of 64-256 px; a modern single atlas is 512 or less, 1,024 when needed. Measured table:
  `blender-style-retro/references/ps2.md`.
- **Spending:** most triangles in the face, body low, detail painted; eyes are spheres with teeth and tongue (Western /
  Konami) or painted on the face texture (Square Enix, Kingdom Hearts / FFX).
- **Shading:** baked or vertex light, Principled with high roughness, soft normals hide bad topology. Kingdom Hearts / FFX
  look: unlit materials with painted light (`blender-style-retro/references/render-presets.md`, `make_unlit_material`).
- **Preset:** EEVEE final, `Standard` or AgX, Glare node Bloom, Linear filter.

## dc-gc
- **Markers:** two sub-looks. Cel and outline: flat colour blocks, thick exterior line, painted detail (Jet Set Radio,
  Wind Waker). Sharper "realistic": 480p, bilinear 256 px textures, mip bands visible (Soul Calibur, Resident Evil 4).
- **Refs:** Jet Set Radio, Wind Waker, Phantasy Star Online, Sonic Adventure, Skies of Arcadia, Resident Evil 4.
- **Usual range:** hero 2,000-5,000 (Wind Waker Link 2,802, Soul Calibur DC ~4,000, Mario Sunshine ~1,500, RE4 Leon ~10,000);
  texture 128-256, 512 rare; output 640x480.
- **Shading:** cel: 2-step ramp + inverted-hull outline; sharp sub-look: bilinear + baked light.
- **Preset:** EEVEE final, `Standard`; for the cel sub-look use Toon / NPR (see `toon`).

## lowpoly-anime
- **Markers:** chunky faceted forms with some smoothing, cel ramp, small painted textures, bright palette, thin or no
  outline; hand-built environments with 3D characters (Mega Man Legends; Crashsune courses teach it).
- **Refs:** Mega Man Legends, late-90s Capcom and Namco character design.
- **Usual range:** hero 500-1,500 (Legends hero ~486, single source); texture 128-256 for the PS1 look, 512-1,024 for the
  course look (`blender-style-retro/references/lowpoly-anime.md`). For code-built PS1 / Y2K anime characters
  (500-1,000 tris) the deep skill `lowpoly-character` wins.
- **Shading:** cel ramp on the body, painted texture; vertex colour on props.
- **Preset:** EEVEE final, `Standard`, thin outline optional.

## lowpoly
- **Markers:** one normal per face (faceted), chunky simple silhouettes, colour from a shared palette or vertex colour,
  clean modern look, no outline, no pixel texture.
- **Refs:** Kenney packs, Synty POLYGON (the atlas method is unverified).
- **Usual range (third-party guides, conflicting):** background rock 100-500, prop (barrel, crate, tree) 300-1,500, hero prop
  2,000-5,000, character 3,000-10,000; one palette texture per asset family, Closest.
- **Shading:** Shade Flat, Principled with flat Base Color or Color Attribute, one shared palette material; colour
  variants = swap palette.
- **Preset:** EEVEE preview or Workbench Flat; flat world colour, small-angle Sun.

## voxel
- **Markers:** cubes or cuboids, hard edges, flat colour, 16 px tiles; Minecraft stores voxels but renders polygons.
- **Refs:** Minecraft, Roblox (parts-based), MagicaVoxel scenes.
- **Usual range:** 12 tris per cube (6 faces x 2); character 1,000-3,000 (?); block texture 16 px, Closest.
- **Shading:** flat, no bevel, no smooth; Workbench Flat or EEVEE with a 2-step ramp.
- **Preset:** Workbench Flat or EEVEE preview, `Standard`. Blobs: Remesh modifier mode Blocks (verified enum) or Voxel.

## pixel-3d
- **Markers:** pixel sprites or billboards in a 3D world; a point light casts shadows from sprites; tilt-shift depth of
  field, bloom, volumetric fog; sprites look like paper cut-outs; limited camera rotation. HD-2D started with Octopath
  Traveler (2018).
- **Refs:** Octopath Traveler I and II, Triangle Strategy, Live A Live remake, Dragon Quest III HD-2D.
- **Usual range:** sprite = one plane (2 tris), 16-64 px per side (?); environment low-poly with 256-512 textures (?).
- **Shading:** sprite plane with Image Texture Closest and alpha, facing the camera; never mipmapped or smooth.
- **Preset:** EEVEE final, Glare Bloom, camera depth of field, compositor tilt-shift (Defocus or Bokeh Blur node).
