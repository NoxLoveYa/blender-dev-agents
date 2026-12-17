# HD-2D dioramas (id `pixel-3d`, second half)

Pixel sprites standing in a modern 3D diorama: flat sprites (paper-cut-out feel), a low-poly 3D world, and effects on
top: tilt-shift blur, depth of field, bloom, volumetric fog, point lights that cast sprite shadows. Octopath Traveler
(2018) started it; Triangle Strategy, Live A Live and the Dragon Quest III remake follow (Wikipedia). The camera is
restricted so sprites never show their edge.

## Parts

| Part | How | Verified |
|---|---|---|
| World | low-poly 3D, 256-512 px textures or palette (`lowpoly-flat.md`) | modelling rules |
| Sprite | alpha-cut plane, Closest filter, upright, faces the screen | script |
| Camera | perspective, tilted down 40-60 degrees, yaw fixed or limited | script |
| Depth of field | `camera.data.dof.use_dof`, `focus_object`, `aperture_fstop` | properties set |
| Tilt-shift | compositor: blur grows with distance from a horizontal band | rendered, measured |
| Bloom | compositor Glare, `Type = 'Bloom'` | rendered, brightness rose 0.48 to 0.55 |
| Fog, particles | world volume, particles | not covered (unverified) |
| Sprite shadows | point or sun light shadows through the alpha cut-out | not tested (unverified) |

## Script (verified in 5.3.1)

```python
import bpy

def make_sprite(name, image, px_per_m=32.0, camera=None):
    """Upright pixel sprite: alpha-cut plane, origin at the feet, yaw follows the camera.
    Returns the root Empty (move this one)."""
    w, h = image.size
    hw, hh = w / px_per_m / 2, h / px_per_m
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-hw, 0, 0), (hw, 0, 0), (hw, 0, hh), (-hw, 0, hh)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for loop, co in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = co
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out, em, tr = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent')
    mix, tex, rnd = N.new('ShaderNodeMixShader'), N.new('ShaderNodeTexImage'), N.new('ShaderNodeMath')
    tex.image, tex.interpolation = image, 'Closest'
    rnd.operation = 'ROUND'                              # alpha 0 or 1: a cut-out, no soft edge
    L.new(tex.outputs['Alpha'], rnd.inputs[0])
    L.new(rnd.outputs[0], mix.inputs['Fac'])
    L.new(tr.outputs['BSDF'], mix.inputs[1])
    L.new(tex.outputs['Color'], em.inputs['Color'])
    L.new(em.outputs['Emission'], mix.inputs[2])
    L.new(mix.outputs['Shader'], out.inputs['Surface'])
    mat.surface_render_method = 'DITHERED'
    me.materials.append(mat)
    root = bpy.data.objects.new(name + "_root", None)
    obj = bpy.data.objects.new(name, me)
    obj.parent = root
    for o in (root, obj):
        bpy.context.scene.collection.objects.link(o)
    if camera:
        c = root.constraints.new('COPY_ROTATION')
        c.target = camera
        c.use_x = c.use_y = False
        c.use_z = True                                   # yaw only: sprites stay upright
    return root

def hd2d_compositor(scene, max_blur=8.0, focus=0.5, band=0.15, bloom=0.5):
    """Tilt-shift blur (sharp band around `focus`, 0 bottom .. 1 top) followed by a Bloom glare."""
    ng = bpy.data.node_groups.new("HD2D", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    N, L = ng.nodes, ng.links
    rl, co, sep = N.new("CompositorNodeRLayers"), N.new("CompositorNodeImageCoordinates"), N.new("ShaderNodeSeparateXYZ")
    sub = N.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = focus
    ab = N.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'
    rm = N.new("ShaderNodeMapRange")
    rm.inputs['From Min'].default_value, rm.inputs['From Max'].default_value = band, 0.5
    rm.inputs['To Min'].default_value, rm.inputs['To Max'].default_value = 0.0, max_blur
    bl, gl, go = N.new("CompositorNodeBokehBlur"), N.new("CompositorNodeGlare"), N.new("NodeGroupOutput")
    gl.inputs['Type'].default_value = 'Bloom'
    gl.inputs['Strength'].default_value = bloom
    L.new(rl.outputs["Image"], co.inputs["Image"])
    L.new(co.outputs["Normalized"], sep.inputs["Vector"])
    L.new(sep.outputs["Y"], sub.inputs[0]); L.new(sub.outputs[0], ab.inputs[0]); L.new(ab.outputs[0], rm.inputs["Value"])
    L.new(rm.outputs["Result"], bl.inputs["Size"])
    L.new(rl.outputs["Image"], bl.inputs["Image"])
    L.new(bl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs[0], go.inputs["Image"])
    scene.compositing_node_group = ng
    return ng

def camera_dof(cam_obj, focus_obj, fstop=2.8):
    d = cam_obj.data.dof
    d.use_dof, d.focus_object, d.aperture_fstop = True, focus_obj, fstop
```

Measured with a 160x120 test: the top 12 rows' horizontal contrast fell from 0.048 to 0.018 while the middle band
stayed 0.063 to 0.062; sprite height was `image_px / px_per_m` (32 px at 32 px per metre = 1.0 m), feet at z 0.

## Build steps

1. Fix the sprite scale: `px_per_m` (32 is a common choice) for the whole scene; every sprite and tile uses it.
2. Paint sprites with transparent backgrounds at the final pixel size; load with `Closest`.
3. Place sprites with `make_sprite(...)`; the root's Z rotation follows the camera, so sprites are **screen-parallel**
   (the normal is opposite the camera's horizontal view direction), the way these games draw them. Do not use Track To
   on the object: it tilts the sprite when the camera pitches.
4. Camera: perspective, 35-50 mm, pitch 40-60 degrees (starting values, not from a source);
   `camera_dof(cam, hero_root, 2.8)`.
5. `hd2d_compositor(scene)` for tilt-shift plus bloom; tune `band` (sharp half-height) and `max_blur`.
6. Light: warm key, cool fill, a few point lights near props; shadows on (check sprite shadows).
7. Render at 1920x1080 or low-res plus nearest upscale if the **world** should be pixel-low too.

## Traps

- A sprite lit as a 3D surface goes dark and loses its cut-out feel: keep it emissive.
- Smooth or mipmapped sprite textures blur the pixels: `Closest`, no mipmaps in the engine.
- Camera yaw changes show the sprite's flat side: restrict rotation or accept the cut-out look.
- Blended alpha sorts wrongly with water or fog; `DITHERED` is crisp and stays correct.
- Bloom on a pure sRGB image washes colours: threshold above the sprite whites.
- Mixed pixel densities (a 16 px sprite beside 64 px tiles) break the illusion; one `px_per_m`.
