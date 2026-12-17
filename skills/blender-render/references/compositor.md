# Compositor (5.3)

Everything ran in headless 5.3.1 (renders compared by pixels). The compositor changed twice: 5.0 removed the old node-tree API, 5.3 replaced the single tree with a **Scene effects stack**.

## What changed

| Version | Change |
|---|---|
| 5.0 | `scene.node_tree` is gone (AttributeError). `scene.use_nodes` is deprecated. The tree is a node group: `scene.compositing_node_group`. No Composite node: the tree ends in a Group Output. Deprecated nodes removed (`CompositorNodeComposite`, `CompositorNodeMixRGB`, ... raise "Node type undefined"). File Output node got `directory` / `file_name`. New Convert to Display node. |
| 5.3 | Effects stack: `scene.compositor_effects`, each effect is its own node group; the first receives the Combined pass. Properties > Compositor tab; add Shift+A, duplicate Shift+D (manual). Built-in assets incl. Bloom. If a tree has no Viewer node the Group Output is the viewer. Default tree: Group Input -> Group Output. |
| 6.0 (announced) | `scene.compositing_node_group` and `scene.use_nodes` are slated for removal (DeprecationWarning in 5.3). Prefer the effects stack for new work. |

## Scene effects from Python

```python
import bpy, os
s = bpy.context.scene
ver = "%d.%d" % bpy.app.version[:2]
lib = os.path.join(os.path.dirname(bpy.app.binary_path), ver, "datafiles", "assets", "nodes",
                   "compositing_nodes_essentials.blend")
with bpy.data.libraries.load(lib, assets_only=True, link=False) as (src, dst):
    dst.node_groups = ["Bloom", "Vignette"]          # see list below
fx = s.compositor_effects.new("Bloom")               # appended to the end of the stack
fx.node_group = bpy.data.node_groups["Bloom"]
fx.enable_for_render = True; fx.enable_for_preview = True
fx2 = s.compositor_effects.new("Vignette"); fx2.node_group = bpy.data.node_groups["Vignette"]

def effect_input(fx, name):                          # per-effect values live on fx.properties
    ident = next(i.identifier for i in fx.node_group.interface.items_tree
                 if getattr(i, "in_out", None) == "INPUT" and i.name == name)
    return getattr(fx.properties.inputs, ident)
effect_input(fx, "Strength").value = 1.5             # menu inputs take the label: "Fog Glow"

bpy.ops.scene.move_compositor_effect_to_index(name="Vignette", index=0)   # reorder
s.compositor_effects.remove(fx)                      # or .clear()
```

- Essentials assets (18): Bloom, Vignette, Film Grain, Chromatic Aberration, Sepia, Split Toning, Tune Image, Unsharp Mask, Sensor Noise, Retime, 3D to Screen Space, Screen to 3D Space, Project with Depth, Transform and Project, Combine / Separate Cylindrical, Combine / Separate Spherical. Path above is the Windows install; adapt `os.path` for other layouts. Bloom inputs: Type (default `Bloom`), Quality, Threshold 1.0, Smoothness 0.1, Strength 1.0, Size 0.5, ...
- Verified: a custom effect (Group Input -> Invert -> Group Output) and the Bloom asset both change the rendered pixels; an effect with `enable_for_render = False` renders identical to no effect.
- Your own effect group: `bpy.data.node_groups.new(name, "CompositorNodeTree")`, an `Image` INPUT and an `Image` OUTPUT socket on `.interface` (`new_socket(name, in_out=..., socket_type="NodeSocketColor")`), nodes between `NodeGroupInput` and `NodeGroupOutput`; set `group.allow_usage_in_scene_compositor_effect = True` to list it as an effect.
- Other operators: `scene.add_compositor_effect_node_group_asset`, `scene.duplicate_compositor_effect(name=)`, `scene.remove_compositor_effect(name=)`, `scene.set_active_compositor_effect(name=)`.

## Classic tree (works in 5.3, deprecated)

```python
import bpy
ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl = ng.nodes.new("CompositorNodeRLayers"); out = ng.nodes.new("NodeGroupOutput")
pz = ng.nodes.new("CompositorNodePixelate"); pz.inputs["Size"].default_value = 8
ng.links.new(rl.outputs["Image"], pz.inputs["Color"]); ng.links.new(pz.outputs[0], out.inputs[0])
bpy.context.scene.compositing_node_group = ng       # DeprecationWarning, still renders
```

Do not mix the two: the effect tests above ran with `scene.compositing_node_group = None`; what happens with both set is (unverified).

## Node facts (5.3)

- Math and mixing use the shader nodes inside a compositor tree: `ShaderNodeMix`, `ShaderNodeMath`, `ShaderNodeValToRGB`, `ShaderNodeMapRange`, `ShaderNodeClamp`, `ShaderNodeGamma` (each created fine). `CompositorNodeGamma` cannot be created any more.
- Many settings became **menu sockets**: set `node.inputs["Type"].default_value = "Fog Glow"`. Glare Type: `Bloom`, `Ghosts`, `Streaks`, `Fog Glow`, `Simple Star`, `Sun Beams`, `Kernel`; Quality `High`/`Medium`/`Low`; outputs `Image`, `Glare`, `Highlights`. There is no `glare_type` property.
- Scale: inputs `Type` (`Relative`, `Absolute`, `Scene Size`, `Render Size`), `X`, `Y`, `Frame Type` (`Stretch`, `Fit`, `Crop`), `Interpolation` (`Nearest`, `Bilinear`, `Bicubic`, `Anisotropic`). Pixel-art upscale: Scale, `Interpolation = "Nearest"`.
- Pixelate: inputs `Color`, `Size` (int px). Blur: `Type` (`Flat`, `Tent`, `Quadratic`, `Cubic`, `Gaussian`, `Fast Gaussian`, `Catrom`, `Mitch`). Alpha Over: `Type` (`Over`, `Disjoint Over`, `Conjoint Over`). Tonemap: `R/D Photoreceptor`, `Rh Simple`.
- Others present: Kuwahara (painterly), Posterize (`Steps`), Color Balance, Curve RGB, Hue Sat, Bright/Contrast, Lens Distortion, Denoise, Defocus, Bokeh Blur, Crop, Set Alpha, Convert to Display (inputs `Image`, `Invert`; `view_settings`, `display_settings`), Viewer.
- Render Layers outputs are the enabled passes. Cycles with Z, Normal, Material Index, Diffuse Color on: `Image`, `Alpha`, `Depth`, `Normal`, `Material Index`, `Diffuse Color`, `Noisy Image`. Eevee: `Image`, `Alpha`, `Depth`, `Normal`, `Diffuse Color` (5.0 renamed `Z`, `DiffCol`, `IndexMA`). Enable passes on the view layer: `use_pass_z`, `use_pass_normal`, `use_pass_mist`, `use_pass_diffuse_color`, `use_pass_material_index`, `use_pass_object_index`, `use_pass_cryptomatte_object`, `use_pass_ambient_occlusion`, `use_pass_position`, `use_pass_vector`; Cycles: `view_layer.cycles.use_pass_shadow_catcher`. Mist: `world.mist_settings.start`, `depth`, `falloff`.

## File Output node (5.x)

```python
ng = bpy.context.scene.compositing_node_group       # the classic tree above (File Output also works inside an effect group)
fo = ng.nodes.new("CompositorNodeOutputFile")
fo.directory = r"D:\out\passes"; fo.file_name = "shot_"      # default is "{blend_name}" in 5.3
fo.format.media_type = "IMAGE"                               # default is a multilayer type: set this first
fo.format.file_format = "OPEN_EXR"
fo.file_output_items.new("RGBA", "Image")                    # one item per input socket
```

`base_path` and `file_slots` no longer exist.

## Render and viewport switches

`render.use_compositing` (False skips the compositor and effects), `render.compositor_device` (`CPU`/`GPU`, default GPU), `render.compositor_precision` (`AUTO`/`FULL`), `render.compositor_denoise_device`, `compositor_denoise_preview_quality`, `compositor_denoise_final_quality` (`HIGH` / `BALANCED` / `FAST`). Viewport: `scene.display.shading.use_compositor` = `DISABLED`, `CAMERA`, `ALWAYS`. Workbench renders also run the compositor: turn it off for review sheets.

## Recipes

- Bloom without Cycles cost: Bloom effect, Threshold 1.0, Strength 0.5 to 1 (start). Emissive neon needs emission above 1 (the view clips under Standard).
- Pixel look: render at target size, then Pixelate, or render at 2x and Scale with Nearest.
- Grade: Tune Image or Color Balance effect after Bloom, Vignette last; Film Grain and Chromatic Aberration only for realistic or film looks.
