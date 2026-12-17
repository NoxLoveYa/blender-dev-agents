# HDRI lighting per style (Blender 5.3)

Node names, orientation rules and every pixel result below were measured in Blender 5.3.1 headless (Cycles, 8 samples, 16 to 32 px test renders, view transform Standard). Look and exposure of a final render: `blender-render`; style looks: the `blender-style-*` skills. Licence: Poly Haven HDRIs are CC0, so commercial use needs no credit (`licences-and-credits.md`).

## The world chain

```
Texture Coordinate(Generated) -> Mapping(Rotation Z) -> Environment Texture(HDRI) -> Background(Color, Strength 1.0) -> World Output(Surface)
```

```python
import bpy
w = bpy.data.worlds.new('Sky'); scene.world = w           # a new World already has nodes (World.use_nodes is deprecated, removed in 6.0)
nt = w.node_tree; nt.nodes.clear()
tc  = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
env = nt.nodes.new('ShaderNodeTexEnvironment'); bg = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld')
env.image = bpy.data.images.load(bpy.path.abspath('//hdri/clear_sky_2k.hdr'))     # projection EQUIRECTANGULAR, interpolation Linear by default
nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']);  nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
nt.links.new(env.outputs['Color'], bg.inputs['Color']);       nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
```

Socket names checked: Texture Coordinate outputs `Generated, Normal, UV, Object, Camera, Window, Reflection`; Mapping inputs `Vector, Location, Rotation, Scale`; Background inputs `Color, Strength, Weight`. A new float image gets colour space `Linear Rec.709` (checked); `.hdr` and `.exr` files should load the same way, so leave the setting alone (not re-checked per file). GUI: World Properties > Surface > Color > Environment Texture.

New scenes start with the AgX view transform, which tones HDRI brightness differently from Standard. Pick one view transform for the whole job.

## Orientation (verified with a banded test image)

- With Mapping Rotation at 0, the image centre (u = 0.5) faces **+X**, u = 0.25 faces **+Y**, u = 0.75 faces **-Y**. Azimuth from +X, counter-clockwise seen from above: `theta = (0.5 - u) * 360 deg`. Elevation: `(v - 0.5) * 180 deg`, v from the image bottom.
- **Mapping Rotation Z = +90 deg turns the environment clockwise by 90 deg** (the feature at +Y moves to +X). To move a feature at azimuth `theta` to azimuth `phi`, set Rotation Z = `theta - phi`.

Find the sun in an HDRI and point a Sun lamp at it (checked: the camera looking along the computed direction saw the sun, 1.0 against 0.15 elsewhere):

```python
import numpy as np, math
from mathutils import Vector
img = env.image; w, h = img.size
buf = np.empty(w*h*4, np.float32); img.pixels.foreach_get(buf); px = buf.reshape(h, w, 4)
lum = px[..., 0]*0.2126 + px[..., 1]*0.7152 + px[..., 2]*0.0722
row, col = np.unravel_index(np.argmax(lum), lum.shape)
az = (0.5 - (col+0.5)/w) * 2*math.pi - mp.inputs['Rotation'].default_value[2]   # add the Mapping Z rotation you chose, sign as above
el = ((row+0.5)/h - 0.5) * math.pi
d = Vector((math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)))
sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()          # lamp +Z points at the sun
```

The Mapping term of `az` was not tested separately (rotation 0 was); check by render. A Sun lamp added on top of a bright HDRI sun doubles the sun; lower the HDRI Strength or clamp it, or use the HDRI for fill and the lamp for the key.

## A. Realistic (Cycles or Eevee)

1. HDRI 2k for look-dev, 4k to 8k if the sky is visible; Strength 1.0 first, adjust exposure after.
2. Rotate with Mapping Z until shadows and sun position suit the shot; rotation turns light and reflections together.
3. Eevee: World > Sun has `sun_threshold` (default 10.0), `sun_angle` (default 0.0092 rad, 0.53 deg), `use_sun_shadow`. Light above the threshold is converted into a sun with shadows; a threshold of 0 turns the extraction off (from the research file, not re-tested). Cycles needs no setting; with a bright sun pixel use a high sample count or clamp indirect.
4. Add contact shadows and local lights only after the HDRI looks right.

## Hide the sky, keep the light (all verified)

| Method | Sky pixel | Ground pixel (lit by HDRI) | Notes |
|---|---|---|---|
| none (baseline, red HDRI) | red | red | |
| `world.cycles_visibility.camera = False` (Cycles ray visibility, Camera off) | black | red | Cycles only; reflections still show the HDRI |
| Light Path `Is Camera Ray` -> Mix Shader `Factor`; HDRI Background to the first Shader input, plain Background to the second | the plain colour (blue test) | red | Works in any engine |
| `scene.render.film_transparent = True` | alpha 0 | red | Save RGBA PNG or EXR |

`world.cycles_visibility` also has `diffuse, glossy, transmission, shadow, scatter`.

## B. Toon, anime, cel

Goal: clean two-tone bands, no HDRI noise in the diffuse term.

1. **Flat world, one key light**: World Color a soft neutral (for example 0.5, 0.5, 0.55), Strength 0.3 to 0.6 (starting range, tune by eye), a Sun lamp with an angle small enough for crisp shadows. Cel bands from Shader to RGB -> Color Ramp (Constant), or the Toon BSDF (`Color, Size, Smooth`).
2. **HDRI only for reflections** (Cycles): `world.cycles_visibility.diffuse = False`. Measured: a white diffuse plane lit by a red HDRI went from red 1.0 to red 0.07; glossy reflections stay on. Combine with the Camera Is-Camera-Ray mix above to keep a flat backdrop.
3. **Per-light shading in Eevee (5.3)**: nodes `Light Info` (Color, Power, Position), `Light Evaluation` (Position, Normal in; Factor, Mask, Direction, Distance out) and `Light Accumulation` (Diffuse Light, Diffuse Color, Glossy Light, ...) run your shader once per scene light; a result must end in Light Accumulation or the object renders black (video source). Whether the world HDRI enters that loop was not tested; assume the lamps drive the bands and the world only tints shadows. Details and presets: `blender-style-toon`.
4. Film Transparent off for a flat painted backdrop, on for compositing.

## C. Low-poly, flat, retro

1. No HDRI. World Color one flat colour (the default world colour is 0.05 grey; set a palette colour), Strength 1.0; ambient light comes from that colour.
2. A Sun lamp for shadows, small angle for crisp edges; Eevee is enough. Flat shading, limited palette (`blender-style-lowpoly`, `blender-style-retro`).
3. For an outdoor feeling without an image: Sky Texture node, `sky_type` one of `SINGLE_SCATTERING, MULTIPLE_SCATTERING, PREETHAM, HOSEK_WILKIE` (default MULTIPLE_SCATTERING), properties `sun_elevation` (default 0.262 rad), `sun_rotation`, `sun_size`, `sun_intensity`, `sun_disc`, `altitude`, `air_density`, `ozone_density`, `turbidity`, `ground_albedo`. A low `sun_elevation` gives long shadows.
4. Game-bound palette art: keep the in-game lighting in mind; the Blender world is only for the review render.

## D. Stylised painted (hand-painted, Ghibli-like)

Soft HDRI at low Strength for fill plus one warm Sun; keep saturation in the textures, not in the light. Clouds and sky are painted cards or a gradient world (a Color Ramp on `Texture Coordinate > Generated` Z). Style details: `blender-style-stylized`.

## Checks

1. Render a grey sphere and a white plane under the chosen world; the sphere shows the light direction, the plane the ambient level.
2. Read a pixel of the sky and of a lit surface (numbers) when you hide the background; do not trust the look in the viewport.
3. Record the HDRI name, author, licence and mapping rotation in the project notes (`licences-and-credits.md`).
