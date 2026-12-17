# Styles: cel, painted, realistic (anime, toon, ghibli, spiderverse, handpainted, cartoon, clay, realistic-game, photoreal)

Same layout as `styles-retro-flat.md`. `(?)` = unverified estimate. How to build: `blender-style-toon`,
`blender-style-stylized`, `blender-style-realistic`.

## anime
- **Markers:** characters lit as one or two flat tones; shadows hand-painted into the texture (fold, neck, hair shadows),
  not self-shadowed in real time; face shadow from a light map, not from normals; coloured shadow edge (artificial
  subsurface); metal by matcap; hair shine from a mask; thin dark inverted-hull outline; rim light mostly composited.
  Guilty Gear Xrd: a surface is either lit or not, any surface noise reads as a defect.
- **Refs:** Genshin Impact, Guilty Gear Xrd (GDC 2015 talk), Dragon Ball FighterZ, Honkai, Blue Protocol (?).
- **Usual range:** character 20,000-60,000 (Genshin ripped models 25,000-55,000, single source); face texture 2048, body 1024
  (?); outline ~1-2% of character height (?).
- **Shading:** EEVEE only: Shader to RGB -> Color Ramp (Constant, stop near 0.5) -> shadow colour mix; or the 5.3
  Light Accumulation / Light Evaluation nodes (verified to exist). Cast shadow off on the character.
- **Preset:** Toon / NPR: EEVEE, `Standard`, one Sun from the camera side, low world strength (0.35 in one course).

## toon
- **Markers:** simplified exaggerated forms, large flat colour areas, one or two cel steps, strong silhouette, outline or
  line art, one key light plus ambient; no real specular, no photo textures.
- **Refs:** Wind Waker, Fortnite (softer stylized PBR-lite), Jet Set Radio, Borderlands (?).
- **Usual range:** hero 10,000-30,000 (?) for modern; Wind Waker Link 2,802 tris; texture 512-1024 (?).
- **Shading:** two-step ramp (Shader to RGB -> Color Ramp Constant), Toon BSDF is Cycles-only (verified node exists).
- **Preset:** Toon / NPR; outline by inverted hull or Freestyle (render only).

## ghibli
- **Markers:** hard-edged characters on soft painted backgrounds with visible brush texture, watercolour gradients,
  warm soft light; the painted background is the signature; no single "Ghibli shader".
- **Refs:** Studio Ghibli films (Kazuo Oga backgrounds), Ni no Kuni, Breath of the Wild grass.
- **Usual range:** character 5,000-15,000 (?); trees 500-3,000 (`blender-vegetation`); background texture 1024-2048 painted (?).
- **Shading:** characters: cel ramp + thin outline; environment: painted image as Base Color, low specular, soft
  diffuse, hue-shifted shadows (lavender), grass with transferred normals.
- **Preset:** Toon / NPR + Glare Bloom; `Standard` keeps paint colours.

## spiderverse
- **Markers:** line work on characters, flat graphic shading, halftone dots, painterly textures, 2D effects over the
  render, character motion on twos (every other frame, ~12 fps on a 24 fps film), chromatic fringe on distant things
  (a Mist-pass trick). Built per shot, not one shader.
- **Refs:** Into the Spider-Verse, Across the Spider-Verse.
- **Usual range:** hero 20,000-40,000 (?); texture 2048 painted (?).
- **Shading:** stepped cel ramp; Freestyle or Line Art for silhouette and crease; halftone by texture or compositor.
- **Preset:** Toon / NPR + Stepped Interpolation F-curve modifier (Graph Editor > Channel > Add F-Curve Modifier),
  step size 2; not on camera-following position keys.

## handpainted
- **Markers:** diffuse painted with visible brushwork, light and shadow painted in, no grunge overlay, no pore detail,
  chunky clean forms, mostly blank normal maps, saturated sky, soft bloom; clean edges carry the style.
- **Refs:** World of Warcraft, Sea of Thieves (Rare, GDC 2018 / SIGGRAPH 2018 talks), League of Legends, Overwatch.
- **Usual range:** hero 10,000-30,000 (?); tree 1,000-5,000 (`blender-vegetation`); painted texture 512-2048 (?).
- **Shading:** Image Texture -> Base Color, roughness high, specular low, vertex AO baked; optional silhouette line.
- **Preset:** EEVEE final, `Standard` or AgX (test one frame); Glare Bloom.

## cartoon
- **Markers:** Pixar / DreamWorks film look, not cel: sculpted exaggerated shapes, proportion sets the cartoon level,
  soft global light, stylized PBR (clean, saturated), subsurface on skin, optional no outline.
- **Refs:** Pixar and DreamWorks films, Blender Studio stylized character workflow.
- **Usual range:** film: topology for subdivision, fewest clean quads, detail in sculpt; game-ready 10,000-50,000 (?);
  texture 1024-2048 (?).
- **Shading:** Principled with soft roughness, toon ramp optional.
- **Preset:** Cycles fast preview, then Cycles final (`AgX` or `Standard`, untested here); or EEVEE final.

## clay
- **Markers:** matte rounded surfaces, fingerprint-like bumps, seams between parts, low specular, soft wrap light,
  slight desaturation, stop-motion wobble (animate on twos). No source found: all of it (?).
- **Refs:** Aardman (Wallace and Gromit), Laika (Coraline, Kubo).
- **Usual range:** hero 20,000-50,000 with displacement (?); texture 1024 (?).
- **Shading:** Principled, Subsurface Weight 0.1-0.3 (?), fine Noise Texture -> Bump (not high-frequency: reads as dirt).
- **Preset:** Cycles for soft light, or EEVEE final; `AgX` or `Standard`.

## realistic-game
- **Markers:** physically based metal / roughness, normal maps, AO, real-time shadows and GI, subsurface skin, LODs, 2K-4K
  textures, correct metre scale.
- **Refs:** The Last of Us Part II, Horizon Forbidden West, Red Dead Redemption 2 (?).
- **Usual range:** hero LOD0 20,000-100,000 (outfit 35,000-75,000 in one vendor guide); prop 5,000-50,000 (?); tree
  5,000-20,000 at LOD0 plus LODs (`blender-vegetation`); 512 px/m typical, 1,024 hero; textures 2K-4K.
- **Shading:** Base Color sRGB; Roughness, Metallic, Normal Non-Color; high-to-low bake (Cycles, Selected to Active).
- **Preset:** EEVEE final or Cycles fast preview, `AgX`.

## photoreal
- **Markers:** path-traced light, physically accurate sky and materials, displacement, depth of field, scanned or 4K-8K
  textures, real-world scale. Archviz and film VFX.
- **Usual range:** no polygon cap; 100,000+ scanned characters (?); film textures 4K-8K, UDIM tiles.
- **Shading:** Principled, Random Walk (Skin) subsurface for skin, correct IOR, HDRI or Sky Texture.
- **Preset:** Cycles final realistic: adaptive sampling, OpenImageDenoise, `AgX` (or `Khronos PBR Neutral` for product).
