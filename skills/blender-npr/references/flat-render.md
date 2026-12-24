# Flat renders: one sun, or unlit

| Setup | Engine | View | Camera | Light | Filter, samples | Post |
|---|---|---|---|---|---|---|
| Flat low-poly | EEVEE or Workbench Flat | `Standard` | perspective 35-50 mm | one sun, shadows on, sky ambient | `filter_size` 1.0, 64 samples | none, or slight glare |
| Voxel / blocky | EEVEE | `Standard` | perspective or 3/4 ortho | sun + ambient; optional baked AO | 1.0, 64 | none |
| Pixel-art 3D | EEVEE | `Standard` | orthographic | one sun, stepped toon tones | `filter_size` 0, 1 sample | nearest upscale, palette snap |
| HD-2D | EEVEE | `Standard` or `AgX` (test) | perspective, pitch 40-60 | warm key, cool fill, point lights | 1.0, 64 | tilt-shift, bloom |

Camera and sample values are starting points; the Standard view transform and `filter_size = 0` for pixel looks are
measured (hex colours came back exact; edges stayed hard).

## Script (verified in 5.3.1)

```python
import bpy

def lowpoly_eevee(scene, sun_energy=3.0, sky=(0.55, 0.7, 0.9), sun_dir=(0.9, 0.35, 0.6)):
    """Flat low-poly look in EEVEE: Standard view, one sun with shadows, soft sky ambient."""
    r = scene.render
    r.engine = 'BLENDER_EEVEE'
    r.filter_size = 1.0
    r.dither_intensity = 0.0
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.eevee.taa_render_samples = 64
    scene.eevee.use_shadows = True
    w = scene.world or bpy.data.worlds.new("World")
    scene.world = w
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (*sky, 1.0)
    bg.inputs['Strength'].default_value = 1.0
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
    sun.data.energy = sun_energy
    sun.rotation_euler = sun_dir
    scene.collection.objects.link(sun)
    return sun

def lowpoly_workbench(scene, aa='FXAA'):
    """Flat, unlit look with no lights: Workbench, flat light, texture colours."""
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.dither_intensity = 0.0
    scene.display.render_aa = aa                    # 'OFF', 'FXAA', '5' ... '32'
    sh = scene.display.shading
    sh.light, sh.color_type = 'FLAT', 'TEXTURE'     # 'VERTEX' for vertex colours, 'MATERIAL' for viewport colours
    sh.show_cavity = sh.show_shadows = sh.show_object_outline = False
    sh.show_specular_highlight = False
    scene.view_settings.view_transform = 'Standard'
```

Pixel looks: `pixel3d_preset` in `blender-retro-render/references/pixel-3d.md` replaces `lowpoly_eevee` (no shadows needed, 1 sample, ortho).

## Notes

- Workbench `Flat` light shows the texture colour with no shading and needs no lights. Use `Texture` colour type for
  palette images, `Vertex` for colour attributes. A 64x64 render of a two-colour sphere on a grey world gave **3 colours**
  with `render_aa = 'OFF'` and dither 0, 17 with dither 1.0 (the default), 78 with `'FXAA'`. So pixel looks need
  `'OFF'` and dither 0; smooth looks use `'FXAA'` or a higher `render_aa`.
- EEVEE: flat-shaded mesh + one sun gives lit, side and shadow tones; add the sky colour as ambient. Light colour
  affects the palette, so keep the sun near white.
- `view_transform` is `'AgX'` in a new scene (checked); set Standard **before** judging colours.
- Dither: Blender's output dither (`render.dither_intensity`, default 1.0) adds noise, so set 0 for flat colours
  (numbers above).
- Transparent background: `scene.render.film_transparent = True` and a PNG with `color_mode = 'RGBA'`.

## Traps

- A grey default world makes shadows grey; set the world colour (script) to the sky tone.
- Soft shadows blur pixel-art edges; for pixel looks use hard shadows: sun `angle` near 0 (default 0.0092 rad, already
  hard), point light `shadow_soft_size = 0`, and `light.shadow_filter_radius` low (properties exist; look not rendered).
- Bloom or filmic tone-mapping on flat-colour art shifts the palette; verify with a colour picker on the render.
