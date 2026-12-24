# Realistic eyes

Blender 5.3. Numbers are anatomy values from two web guides (bevelfish, irendering), each a single source; node and
property names were checked in headless 5.3.1. Wet-line and tear-meniscus shaders were not researched (open gap).

## 1. Geometry (real-world scale)

| Part | Size | Note |
|---|---|---|
| Eyeball | about 24 mm across (radius 12 mm) | sphere, origin at its centre so it rotates correctly |
| Iris | about 12 mm across | a slightly recessed disc inside the cornea bulge |
| Pupil | 2 to 4 mm bright light, 4 to 8 mm dim | pupil is 20 to 30 % of the iris indoors |
| Cornea | a clear dome over the iris, bulging out of the sphere | separate mesh or separate material slot |

- Build: UV sphere for the sclera; a smaller-radius dome (cornea) overlapping the front; the iris as a shallow concave
  disc just behind the cornea. General anatomy rule, not in our sources: the cornea radius of curvature is about 8 mm,
  smaller than the eyeball, which is why it bulges.
- Separate objects for eyeball and cornea make ray visibility easy; materials per part otherwise.
- Eyes sit slightly wall-eyed (diverging) at rest in real faces (Blender Studio). Aim them with a Track To constraint
  or a rig bone (`blender-rigging`), not by hand-rotation.

## 2. Materials

- Sclera: Principled BSDF, off-white, Subsurface Weight 1 with a small radius. One guide quotes radius 0.8 / 0.6 / 0.5 and
  IOR 1.4 (single source).
- Iris: image texture for colour, a Bump or Displacement from a height map for the fibre depth; pupil dark and flat.
- Cornea: Principled BSDF `Transmission Weight` 1.0, `Roughness` 0.0, `IOR` 1.376 (irendering) or about 1.45 (bevelfish).
  We use 1.376 (anatomy). Both were set in headless 5.3 without error.
- Cornea shadow: turn off the cornea object's shadow in Object Properties > Visibility > Ray Visibility
  (`ob.visible_shadow = False`). Without it the iris sits in a grey shadow.
- Other visibility flags on the object (verified): `visible_camera, visible_diffuse, visible_glossy,
  visible_transmission, visible_volume_scatter, visible_shadow, is_shadow_catcher`.
- Caustics from the glossy cornea cause fireflies: Render > Light Paths > Filter Glossy, `scene.cycles.blur_glossy`
  (default 1.0 in 5.3, a good start), and keep `caustics_reflective / caustics_refractive` for correctness only when
  needed.
- Glass / transmission also needs enough light bounces: `scene.cycles.transmission_bounces` default 12.

## 3. EEVEE

- EEVEE engine id is `BLENDER_EEVEE` since 5.0 (it was `BLENDER_EEVEE_NEXT` in 4.2 to 4.5).
- Material > Settings has `use_raytrace_refraction` and `use_screen_refraction` for refraction `(effect unverified)`.
- Easiest in EEVEE: skip refraction. Use a clearcoat (`Coat Weight` 1) on the eyeball material and a dark iris pupil.

## 4. Checks

- Close-up render with a bright rim light: the cornea must show a clean small reflection, the iris no grey shadow.
- Eyelids touch the cornea with a thin tight gap and cover the top of the iris slightly; always compare against a
  reference photo at the same angle (`lookdev.md`).
- Eye direction with the rig, blink with shape keys: `blender-characters/references/eyes-mouth.md`.
