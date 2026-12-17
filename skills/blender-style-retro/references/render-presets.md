# Render presets for the retro eras (Blender 5.3)

All code below ran in Blender 5.3.1 headless (`blender -b --factory-startup --python x.py`); numbers in the table
that are not in code are starting points.

## Per era

| Era | Resolution | `filter_size` | Image Texture | Fog | Post |
|---|---|---|---|---|---|
| PS1 | 320x240 | 0 | `Closest` | short, grey or sky colour | dither (`textures.md`), x3-x4 nearest |
| N64 | 320x240 | 0 | `Linear` | strong, hides the horizon | x3-x4 nearest, optional 0.5 px soften |
| PS2 | 640x448 | 0.5-1 | `Linear` | optional | Glare `Bloom`, x2 |
| DC / GC | 640x480 | 0.5-1 | `Linear` | soft | outline or cel (toon skill) |
| Low-poly anime | 320x240 or 640x480 | 0 | `Closest` or `Linear` | none | x2-x4 nearest |

Common: engine `BLENDER_EEVEE`, view transform `Standard`, look `None`, 1 sample, shadows off, 8-bit PNG.

## Script: preset, unlit material, nearest upscale

```python
import bpy

def psx_render_preset(scene, res=(320, 240), samples=1):
    r = scene.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x, r.resolution_y = res
    r.resolution_percentage = 100
    r.filter_size = 0.0            # no pixel filter: hard edges
    r.dither_intensity = 0.0       # Blender's own output noise off
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_depth = '8'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_shadows = False
    scene.eevee.use_raytracing = False

def make_psx_material(name, image, vcol="Color", gain=2.0, fog=None):
    """texture (Closest) x vertex colour x gain -> Emission. gain=2: vertex colour 0.5 is neutral
    (the console's 0x80); gain=1 is a plain multiply. fog=(start, end, (r, g, b)) in metres."""
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out, emi = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeEmission')
    tex = N.new('ShaderNodeTexImage')
    tex.image, tex.interpolation = image, 'Closest'   # use 'Linear' for N64 / PS2 / DC / GC
    vc = N.new('ShaderNodeVertexColor')
    vc.layer_name = vcol
    mul = N.new('ShaderNodeMix')
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    L.new(tex.outputs['Color'], mul.inputs['A'])
    L.new(vc.outputs['Color'], mul.inputs['B'])
    boost = N.new('ShaderNodeMix')
    boost.data_type, boost.blend_type = 'RGBA', 'MULTIPLY'
    boost.inputs['Factor'].default_value = 1.0
    boost.inputs['B'].default_value = (gain, gain, gain, 1.0)
    L.new(mul.outputs['Result'], boost.inputs['A'])
    last = boost
    if fog:
        start, end, rgb = fog
        zd = N.new('ShaderNodeCameraData')
        rng = N.new('ShaderNodeMapRange')            # clamp is on by default
        rng.inputs['From Min'].default_value, rng.inputs['From Max'].default_value = start, end
        fm = N.new('ShaderNodeMix')
        fm.data_type = 'RGBA'
        fm.inputs['B'].default_value = (*rgb, 1.0)
        L.new(zd.outputs['View Z Depth'], rng.inputs['Value'])
        L.new(rng.outputs['Result'], fm.inputs['Factor'])
        L.new(last.outputs['Result'], fm.inputs['A'])
        last = fm
    L.new(last.outputs['Result'], emi.inputs['Color'])
    L.new(emi.outputs['Emission'], out.inputs['Surface'])
    return mat

def _load_bytes(path):
    """PNG -> float array (h, w, 4) holding the stored bytes / 255, no colour conversion."""
    import numpy as np
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'Non-Color'
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(img)
    return px

def _save_bytes(px, path):
    h, w = px.shape[:2]
    out = bpy.data.images.new("psx_out", w, h)
    out.colorspace_settings.name = 'Non-Color'
    out.pixels = px.ravel().tolist()
    out.filepath_raw, out.file_format = path, 'PNG'
    out.save()
    bpy.data.images.remove(out)

def upscale_nearest(path_in, path_out, k):
    import numpy as np
    px = _load_bytes(path_in)
    _save_bytes(np.repeat(np.repeat(px, k, axis=0), k, axis=1), path_out)
```

Use: `psx_render_preset(scene)`; add a Color Attribute named `Color` on each mesh
(`mesh.color_attributes.new("Color", 'BYTE_COLOR', 'CORNER')`, default white is `(1,1,1,1)` and needs `gain=1`);
render with `bpy.ops.render.render(write_still=True)`; `upscale_nearest(path, path_x4, 4)`.

Verified results: 320x240 render with 3 unique colours (hard edges, no anti-aliasing); upscale byte-exact; fog 3 m
pure texture, 12.5 m a linear-light mix, 25 m pure fog colour (start 5, end 20).

## Unlit, painted-light material that exports as glTF unlit (Kingdom Hearts / FFX look)

Plain `Emission` renders flat but exports as an emissive PBR material. The glTF exporter writes `KHR_materials_unlit`
only for the light-path trick (`Light Path > Is Camera Ray` as Mix Shader factor, Emission in the second slot).

```python
def make_unlit_material(name, image, interpolation='Linear'):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out, mix = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeMixShader')
    emi, clear = N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent')
    lp, tex = N.new('ShaderNodeLightPath'), N.new('ShaderNodeTexImage')
    tex.image, tex.interpolation = image, interpolation
    L.new(tex.outputs['Color'], emi.inputs['Color'])
    L.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    L.new(clear.outputs['BSDF'], mix.inputs[1])      # non-camera rays: invisible, casts no light
    L.new(emi.outputs['Emission'], mix.inputs[2])
    L.new(mix.outputs['Shader'], out.inputs['Surface'])
    return mat
```

Verified in 5.3.1 (`Standard` view): a two-colour texture rendered the exact texture values with no light and with a
sun plus a point light added; `export_scene.gltf` wrote `extensionsUsed: ["KHR_materials_unlit"]`. Per-scene
brightness (the games' only light control) = Emission `Strength`.

## Alternative: render big, pixelate in the compositor

Render at k times the size and add a Pixelate node: output is flat k x k blocks, equal to a true low-res render except
about 2% of pixels on edges (measured, k = 4). Keep the snapping `Cell` (`psx-effects.md`) based on the **low-res** width.

```python
def pixelate_output(scene, k):
    ng = bpy.data.node_groups.new("Pixelate", 'CompositorNodeTree')
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers')
    px = ng.nodes.new('CompositorNodePixelate')
    go = ng.nodes.new('NodeGroupOutput')
    px.inputs['Size'].default_value = k
    ng.links.new(rl.outputs['Image'], px.inputs['Color'])
    ng.links.new(px.outputs[0], go.inputs['Image'])
    scene.compositing_node_group = ng
```

## Blender 5.3 traps (all hit while testing)

- **Compositor:** there is no Composite node; the node group's `NodeGroupOutput` with an `Image` socket is the output
  (`scene.compositing_node_group`, deprecated; the other routes are in `blender-scripting/references/api-changes.md`).
- Compositor **menu sockets** take strings: Scale `inputs['Interpolation'].default_value = 'Nearest'` (not
  `'Closest'`; `'Closest'` is the Image Texture node's word). The compositor cannot enlarge the frame: it scales
  inside the render size, so upscale outside or use Pixelate.
- Materials and worlds already have a node tree: drop `mat.use_nodes = True` (`blender-scripting/references/api-changes.md`).
- `scene.view_settings.view_transform` accepts `'Standard'`, `'AgX'`, `'Khronos PBR Neutral'`, `'Filmic'`, `'Raw'`;
  its enum list is empty in the RNA of a fresh scene, so test by assigning inside `try`.
- Byte images: `image.pixels = floats` writes plain bytes; switching `colorspace_settings.name` on a generated image
  **resets it to black**. Set the colour space first, then the pixels (as above).
- The Vulkan driver crashed once on the first headless EEVEE render: retry once (`blender-scripting/references/api-changes.md`).
