# Pixel-art 3D

A 3D model rendered as pixel art: orthographic camera, tiny render, flat tones, a 1 px outline, a fixed
palette. For sprites (isometric tiles, 8-direction characters) and for pixel-look 3D scenes. HD-2D (sprites in a
3D diorama) is `hd-2d.md`.

## Settings

| Setting | Value |
|---|---|
| Camera | Orthographic; `ortho_scale` spans the **larger** side of the frame (measured: 10 over 320 px = 0.03125 m per pixel) |
| Side view | rotation X 90, Z 0 |
| Top-down 3/4 | X 60 |
| Isometric 2:1 (game "isometric") | X 60, Z 45: ground tile = diamond twice as wide as tall (64x32) |
| True isometric | X 54.7356 (= atan(sqrt 2)), Z 45 |
| Resolution | the final sprite or screen size: 64x64 sprite, 320x180 scene |
| Film filter | `filter_size = 0`, 1 sample, `Standard` view |
| Light | one sun, no soft shadows, strong enough that tones separate |
| Tones | 3-4 per material (stepped shading) |
| Outline | 1 px, black or a dark tone of the material |
| Palette | 16-32 colours, applied after the render |

## Script (verified in 5.3.1)

```python
import bpy, math

def pixel3d_preset(scene, res=(320, 180), ortho_scale=10.0):
    r = scene.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x, r.resolution_y, r.resolution_percentage = res[0], res[1], 100
    r.filter_size = 0.0
    r.dither_intensity = 0.0
    scene.eevee.taa_render_samples = 1
    scene.view_settings.view_transform = 'Standard'
    cam = scene.camera.data
    cam.type, cam.ortho_scale, cam.sensor_fit = 'ORTHO', ortho_scale, 'AUTO'
    return ortho_scale / max(res)        # world units per pixel

def snap_to_grid_in_camera_space(cam_obj, units_per_pixel):
    """Snap the camera so its (right, up) coordinates are whole pixels; depth stays free.
    Camera without a parent; call after every pan, before rendering."""
    R = cam_obj.rotation_euler.to_matrix()
    right, up = R.col[0], R.col[1]
    p = cam_obj.location.copy()
    for axis in (right, up):
        d = p.dot(axis)
        p += axis * (round(d / units_per_pixel) * units_per_pixel - d)
    cam_obj.location = p
    return p

def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def hex_linear(h):
    """sRGB hex -> linear RGBA for a node or ramp colour."""
    f = [c / 255 for c in hex_rgb(h)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in f] + [1.0]

def add_hull_outline(obj, thickness, hex_color="#000000"):
    """Inverted-hull outline: second material slot + Solidify with flipped normals.
    With an ortho camera `thickness = units_per_pixel` gives about one pixel."""
    mat = bpy.data.materials.new(obj.name + "_outline")
    nt = mat.node_tree
    nt.nodes.clear()
    out, em = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = hex_linear(hex_color)
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    mat.use_backface_culling = True
    obj.data.materials.append(mat)
    m = obj.modifiers.new("Outline", 'SOLIDIFY')
    m.thickness, m.offset = -abs(thickness), 1.0
    m.use_flip_normals = True
    m.material_offset = len(obj.data.materials) - 1
    return m

def toon_material(name, hex_tones, stops):
    """Diffuse -> Shader to RGB -> constant Color Ramp -> Emission. hex_tones dark..light,
    stops: ascending thresholds between tones (len(hex_tones) - 1 values)."""
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out, em = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeEmission')
    dif, s2r = nt.nodes.new('ShaderNodeBsdfDiffuse'), nt.nodes.new('ShaderNodeShaderToRGB')
    cr = nt.nodes.new('ShaderNodeValToRGB')
    ramp = cr.color_ramp
    ramp.interpolation = 'CONSTANT'
    ramp.elements[0].position, ramp.elements[1].position = 0.0, stops[0]
    for p in stops[1:]:
        ramp.elements.new(p)
    for e, h in zip(ramp.elements, hex_tones):
        e.color = hex_linear(h)
    L = nt.links
    L.new(dif.outputs['BSDF'], s2r.inputs['Shader'])
    L.new(s2r.outputs['Color'], cr.inputs['Fac'])
    L.new(cr.outputs['Color'], em.inputs['Color'])
    L.new(em.outputs['Emission'], out.inputs['Surface'])
    return mat
```

Needs light in the scene (`blender-npr/references/flat-render.md` has `lowpoly_eevee`). Measured: a 4 m sphere at 0.03125 m/pixel is 128 px
wide; a 2 m camera-aligned cube is 64 px; 3 of 4 toon tones came back as the exact hex (the fourth did not face the
sun). Node and ramp colours are linear; `hex_linear` converts them.

## Palette snap and direction sheets

Needs `_load_bytes` and `_save_bytes` from `render-presets.md`.

```python
import os
import numpy as np

def snap_to_palette(path_in, path_out, hex_colors):
    """Replace every pixel by the nearest palette colour (RGB distance on bytes)."""
    px = _load_bytes(path_in)
    pal = np.array([hex_rgb(h) for h in hex_colors], np.float32)
    rgb = np.rint(px[:, :, :3] * 255)
    d = ((rgb[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(axis=3)
    px[:, :, :3] = pal[d.argmin(axis=2)] / 255.0
    _save_bytes(px, path_out)

def _target(path, overwrite):
    path = bpy.path.abspath(path)             # Python does not know Blender's "//"
    if os.path.exists(path) and not overwrite:
        raise FileExistsError(path)
    return path

def render_directions(scene, pivot, out_dir, n=8, prefix="dir", overwrite=False):
    """Turn `pivot` (an Empty parenting the model) in 360/n steps; camera and light stay fixed."""
    if scene.render.image_settings.file_format != 'PNG' or scene.render.use_multiview or set("{}") & set(bpy.path.abspath(out_dir) + prefix):
        raise ValueError("needs PNG output, no multiview, no {templates} in the path")
    paths = [_target(os.path.join(out_dir, "%s_%d.png" % (prefix, i)), overwrite) for i in range(n)]
    path, z = scene.render.filepath, pivot.rotation_euler[2]
    try:
        for i, p in enumerate(paths):
            pivot.rotation_euler[2] = z + math.radians(360.0 * i / n)
            scene.render.filepath = p
            with bpy.context.temp_override(scene=scene):   # scene=name copies the active scene's frame
                bpy.ops.render.render(write_still=True)
    finally:
        scene.render.filepath, pivot.rotation_euler[2] = path, z
    return paths

def pack_sheet(paths, path_out, columns=4, overwrite=False):
    """Same-size frames -> one sheet, left to right, top row first."""
    path_out = _target(path_out, overwrite)
    frames = [_load_bytes(p) for p in paths]
    h, w = frames[0].shape[:2]
    rows = -(-len(frames) // columns)
    sheet = np.zeros((rows * h, columns * w, 4), np.float32)
    for i, px in enumerate(frames):
        r, c = divmod(i, columns)
        y = (rows - 1 - r) * h                 # image rows run bottom-up
        sheet[y:y + h, c * w:(c + 1) * w] = px
    _save_bytes(sheet, path_out)
```

`snap_to_palette` returned only palette colours (checked). Render with film transparent on and `RGBA` PNG for sprites
(`scene.render.film_transparent`, `image_settings.color_mode = 'RGBA'`); the palette snap keeps alpha. Snap each
frame, then pack (checked: 8 frames, a 4 x 2 sheet, every cell equal to its frame). Turning the model, not the camera, keeps the light on one side.

## Other outline route

Freestyle: `scene.render.use_freestyle = True`, `view_layer.use_freestyle = True`, `scene.render.line_thickness_mode =
'ABSOLUTE'`, `line_thickness = 1.0`, line set linestyle colour. It follows creases and silhouettes of the whole object; the hull is exact in
orthographic views. Details: `blender-npr/references/outlines.md`.

## Alternative: render big, pixelate

Compositor `Pixelate` after a k-times render makes flat k x k blocks, about 2% of pixels off a true low-res render (measured): `pixelate_output` in
`render-presets.md`.

## Traps

- **Pixel crawl:** snap a moving ortho camera each frame.
- **Mixed pixel sizes:** keep one `units_per_pixel` for a scene.
- **Filter or samples left on:** blurred edges; count unique colours.
- **Colour management:** AgX or Filmic changes every colour; use `Standard`.
- **Smooth resizing:** upscale by whole numbers with `upscale_nearest`.
