# Lighting and the world (5.3)

Properties verified in headless 5.3.1. Exposure numbers are starting points calibrated on a mid-grey (0.5) sphere on a mid-grey floor, Eevee, AgX: they land the sphere near 0.55 to 0.6 display value. Adjust with `view_settings.exposure` (stops), not by rescaling every light.

## Light objects

```python
import bpy
def add_light(kind, energy, loc, rot=(0, 0, 0), **props):
    d = bpy.data.lights.new(kind, kind)          # SUN POINT SPOT AREA
    d.energy = energy
    for k, v in props.items(): setattr(d, k, v)
    o = bpy.data.objects.new(kind, d); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o
```

- **API trap:** `lights.new()` sets `energy = 10` for every type. A Sun at 10 W/m^2 is blown out (the UI default is 1). Always set energy.
- Units: Sun in W/m^2 (start 3), Point / Spot / Area in watts (area 500 W at 6 m is a good key).
- Softness: Point and Spot `shadow_soft_size` (radius, m); Sun `angle` (rad, real sun 0.53 deg = 0.0093); Area `size` / `size_y`. Bigger = softer shadows.
- Area: `shape` = `SQUARE RECTANGLE DISK ELLIPSE`, `size`, `size_y`, `spread` (rad, 180 deg = wide). Spot: `spot_size` (rad), `spot_blend` (0.3 soft edge).
- Per light: `use_shadow`, `exposure` (stops), `normalize`, `color`, `use_custom_distance` + `cutoff_distance` (Eevee only reads far lights up to it). Cycles-only: `light.cycles.max_bounces`, `is_portal`, `is_caustics_light`, `use_multiple_importance_sampling`.
- Ray visibility per object (lights included): `visible_camera`, `visible_diffuse`, `visible_glossy`, `visible_transmission`, `visible_volume_scatter`, `visible_shadow`.

## Rigs (start values, set `energy` explicitly)

| Rig | Lights | Notes |
|---|---|---|
| Outdoor | Sun 3 at 45 deg elevation, angle 0.0093; sky world (below) | a second Sun at strength 0.3 opposite as fill |
| Three-point (subject about 2 m) | key Area 500 W, 3 m square, 6 m away, 55 deg above, 35 deg to the side; fill Area 150 W, 4 m square, opposite side; rim Spot 600 W behind, 60 deg cone | 500 / 150 / 600 W gave about 0.6 mean display value; 800 / 200 / 1000 W clipped in Standard |
| Product | big Area (6 m) above and two strips (`size` 0.5, `size_y` 4) either side + HDRI at strength 0.3 | strips draw highlights on glossy edges |
| Toon / flat | one Sun, `angle` near 0, no fill; world colour as ambient | shadows are the style: keep one light direction |
| Low-poly | one Sun + world colour; no fill | world `color` (0.05..0.4 grey) is the ambient |

## Light linking and holdouts

- Light linking: `light_obj.light_linking.receiver_collection = coll` (the light only lights objects in `coll`); `blocker_collection` stops shadows of those objects. Set back to `None` to clear. The properties were set and read back here; the visual effect in each engine is (unverified): render a test before relying on it.
- `obj.is_shadow_catcher = True` (Cycles only) on the floor, plus `view_layer.cycles.use_pass_shadow_catcher` for a separate pass, with `render.film_transparent = True` to composite onto a photo.
- `obj.is_holdout = True` cuts the object out of the render (alpha 0) while it still blocks light.

## World: HDRI chain

Texture Coordinate (Generated) -> Mapping (Rotation Z) -> Environment Texture -> Background (Color, Strength) -> World Output.

```python
import math, bpy
w = bpy.context.scene.world; nt = w.node_tree; nt.nodes.clear()
tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
env, bg = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeBackground")
out = nt.nodes.new("ShaderNodeOutputWorld")
env.image = bpy.data.images.load(bpy.path.abspath("//hdri/studio_2k.hdr"))   # colour space stays Linear Rec.709
env.interpolation, env.projection = "Linear", "EQUIRECTANGULAR"
mp.inputs["Rotation"].default_value[2] = math.radians(90)   # turns light and reflections together
bg.inputs["Strength"].default_value = 1.0
for a, b in ((tc.outputs["Generated"], mp.inputs["Vector"]), (mp.outputs["Vector"], env.inputs["Vector"]),
             (env.outputs["Color"], bg.inputs["Color"]), (bg.outputs["Background"], out.inputs["Surface"])):
    nt.links.new(a, b)
```

- Strength 1.0 first; lower to darken, raise to brighten. A Sun lamp on top of an HDRI adds light: align it to the HDRI's sun by rotating Mapping Z.
- **Hide the background, keep the light** (pick one):
  1. `render.film_transparent = True`, save RGBA PNG or EXR.
  2. Cycles only: `w.cycles_visibility.camera = False` (fields: `camera diffuse glossy transmission shadow scatter`).
  3. Any engine: HDRI Background -> Mix Shader input 1, plain Background -> input 2, Light Path `Is Camera Ray` -> Mix `Fac`, Mix -> World Output. The camera sees the plain colour; light and reflections use the HDRI.
- Eevee reads the world through probes: `w.probe_resolution` (`'1024'`) and sun extraction `w.sun_threshold` (10), `sun_angle`, `use_sun_shadow`.
- Toon: HDRI for reflections only, flat light: Cycles `w.cycles_visibility.diffuse = False`, keep `glossy`, strength 0.1 to 0.3 (start), or the Light Path mix above. Low-poly: skip the HDRI, set `w.color` and use a Sun.
- Libraries and licences: `blender-asset-libraries` (Poly Haven HDRIs are CC0; the MCP `import_asset(source="polyhaven", asset_type="hdris")` becomes the world lighting).

## Procedural sky

`ShaderNodeTexSky` types in 5.3: `SINGLE_SCATTERING`, `MULTIPLE_SCATTERING`, `PREETHAM`, `HOSEK_WILKIE` (the old Nishita name is gone: assigning it raises TypeError). Settings: `sun_elevation`, `sun_rotation` (rad), `sun_disc`, `sun_size`, `sun_intensity`, `altitude`, `air_density`, `aerosol_density`, `ozone_density`. Since 5.3 the sun disc contributes to lighting: scenes are brighter than in 5.2; turn `sun_disc` off to restore. 5.0 removed the `sun_direction`, `turbidity` and `ground_albedo` node inputs.

## Checks

- `look` a Workbench or Eevee preview before any Cycles run; fix direction and balance first.
- Clipped highlights: raise nothing, lower `exposure`; check the `False Color` view once.
- Light not visible in Eevee: `use_shadow`, `cutoff_distance`, and `eevee.light_threshold` (far dim lights are culled).
