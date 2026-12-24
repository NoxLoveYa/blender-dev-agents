# Sky, sun, clouds, fog

HDRI files, licences and HDRI lighting per style: `blender-asset-libraries`. Render engines and colour management: `blender-render`.

## Sky Texture node (5.3.1)

World Properties > Surface: Background, Color = Sky Texture. In a script, a new world already has a node tree (`World.use_nodes` is deprecated and slated for removal in 6.0).

```python
from math import radians
w = scene.world or bpy.data.worlds.new("World"); scene.world = w
nt = w.node_tree
sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_elevation = radians(12); sky.sun_rotation = radians(200)
nt.links.new(sky.outputs["Color"], nt.nodes["Background"].inputs["Color"])
```

| Property | Default | Notes |
|---|---|---|
| `sky_type` | `MULTIPLE_SCATTERING` | values `SINGLE_SCATTERING`, `MULTIPLE_SCATTERING`, `PREETHAM`, `HOSEK_WILKIE`. Tutorials call the first two "Nishita"; the node now names them this way |
| `sun_elevation` | 15 degrees | radians; 5 to 15 golden hour, 60 to 70 noon |
| `sun_rotation` | 0 | compass angle of the sun, radians |
| `sun_disc`, `sun_size`, `sun_intensity` | on, 0.0095 rad (about 0.55 deg), 1.0 | |
| `altitude` | 100 m | camera altitude; raises haze for mountains |
| `air_density`, `aerosol_density`, `ozone_density` | 1.0 each | `dust_density` was renamed `aerosol_density` (the old name raises AttributeError) |
| `turbidity`, `ground_albedo` | 2.2, 0.3 | Preetham and Hosek-Wilkie options |

Outputs: `Color`; input: `Vector`. The read-only `sun_direction` stayed (0, 0, 1) in a headless run; do not read it back from a script. Ready-made look: the Physical Atmosphere add-on (paid, 5.2 listed) exists, but the node is enough.

## The sun lamp

- `bpy.data.lights.new("Sun", 'SUN')`; `angle` default about 0.53 degrees (0.0092 rad); a larger angle gives softer shadows. A new lamp via the API starts at `energy` 10: set it by eye against the sky (start 2 to 5, unverified).
- Match the lamp's direction to the sky's sun by looking at both in a render preview: rotate the lamp about Z until the shadow side agrees (sun rotation and lamp azimuth mapping not verified here).
- EEVEE can extract the sun from the world instead: World Properties > Sun (`world.sun_threshold`, `sun_angle`, `use_sun_shadow`, `sun_shadow_maximum_resolution`; property names verified). Set the threshold to 0 for a manual lamp.
- Colour: sunrise and sunset warm; noon near white; shadows take the sky's blue. Do not add a second sun.

## Time of day starting values (unverified, tune by eye)

| Time | Sun elevation | Mood |
|---|---|---|
| Dawn / dusk | 2 to 8 degrees | warm orange, long shadows, low contrast |
| Golden hour | 8 to 20 | warm key, cool shadows |
| Midday | 55 to 70 | white, harsh, short shadows |
| Night | below 0 | moon as a faint blue Sun lamp, no sun disc (`sun_disc False`), stars via an image |

## Styles

| Style | Sky |
|---|---|
| PS1 | vertex-colour gradient dome; cloud sprites; linear fog colour matched to the horizon |
| N64 / PS2 | skybox 512 to 1024 px; fog colour matches the sky |
| Dreamcast / GameCube, toon | flat gradient, painted or cel clouds |
| Flat low-poly | solid colour or gradient dome |
| Hand-painted | painted saturated sky, soft clouds, bloom |
| Ghibli | painted gradient, soft painted clouds (Lightning Boy) |
| Spider-Verse | flat gradient with halftone |
| Realistic game / photoreal | Sky Texture or HDRI, volumetric clouds |

Gradient dome in Blender: world nodes `Texture Coordinate(Generated) -> Separate XYZ(Z) -> Color Ramp -> Background`. Dome meshes for engines: a UV sphere with a vertex-colour or texture gradient and flipped normals (`bpy.ops.mesh.flip_normals`).

## Clouds: pick by style and engine

| Method | Style | Engine | Notes |
|---|---|---|---|
| Sprites or cards | PS1, N64, toon | any | alpha texture, billboard or a plane under the dome |
| Plane with Noise -> Color Ramp -> Alpha | toon, stylised | EEVEE or Cycles | set the blend mode to alpha blend or hashed; cheap (Kitani, CGbox) |
| Mesh clouds | cartoon, hand-painted | any | subdivided ico sphere + Displace (Voronoi, strength -0.5), Solidify for outline (CGbox) |
| Volume cube | realistic | Cycles best | Cube with Principled Volume or Volume Scatter and a Noise texture density (Kitani); EEVEE is cruder |
| Mesh to Volume + Volume Displace | realistic, shaped clouds | Cycles | Volume object (Add > Volume > Empty), modifier Mesh to Volume on a cloud mesh, Volume Displace with a Clouds texture (Kitani, Inspire Mari); modifiers present in 5.3.1; settings unverified |
| Volume Cube geometry node | procedural | Cycles/EEVEE | `GeometryNodeVolumeCube` inputs `Density, Background, Min, Max, Resolution X, Resolution Y, Resolution Z` (verified), density from Noise; heavier at high resolution (tenp-kukan) |
| Voronoi multiply | blobby cumulus | any volume | gradient 1..N multiplied by Voronoi (Distance) layers, inverted at the end (Render Everything) |

Material for volume clouds (verified sockets): Principled Volume inputs `Color, Color Attribute, Density, Density Attribute, Anisotropy, Absorption Color, Emission Strength, Emission Color, Blackbody Intensity, Blackbody Tint, Temperature, Temperature Attribute, Weight`; chain `Texture Coordinate(Object) -> Mapping -> Noise Texture(3D) -> Color Ramp -> Principled Volume(Density, Anisotropy about 0.3) -> Material Output(Volume)`. Material Output inputs: `Surface, Volume, Displacement, Thickness`. A higher noise Scale makes finer clouds; Color Ramp tightens the shape; Density 1 to 3 starts (single-source numbers, tune).

EEVEE clouds look flat without light: turn on volumetric shadows (`scene.eevee.use_volumetric_shadows`) and light them from below and behind with a large area light; Cycles gives true multiple scattering (CGbox, Klala).

Cycles volume quality: `scene.cycles.volume_max_steps` (1024) and `volume_step_rate` (1.0) count only with `volume_biased` on (default off); a higher step rate is faster, a lower one more detailed (source).

## Fog and atmosphere

World fog (any engine, verified link): `Volume Scatter -> World Output(Volume)`; inputs `Color, Density, Anisotropy, IOR, Backscatter, Alpha, Diameter, Weight`. Start Density at about 0.005 to 0.02 and raise until distant mountains fade (starting value, unverified).

EEVEE volume settings (5.3.1 names): `volumetric_start` 0.1, `volumetric_end` 100, `use_volume_custom_range`, `volumetric_tile_size` (`'1','2','4','8','16'`; default `'8'`), `volumetric_samples` 64, `volumetric_sample_distribution` 0.8, `volumetric_ray_depth` 16, `use_volumetric_shadows`, `volumetric_shadow_samples`, `volumetric_light_clamp`; world flag `use_eevee_finite_volume`. Smaller tile size = sharper and slower; set `volumetric_end` to the scene's depth so samples are not wasted.

Local fog: a cube with Volume Scatter (low density) around a valley or doorway, or a Principled Volume with a Z gradient for height fog. God rays: Sun lamp through a Volume Scatter fog in EEVEE with volumetric shadows, or Cycles.

Mist pass (fade by depth without a volume): `world.mist_settings` (`use_mist`, `start`, `depth`, `height`, `intensity`, `falloff` `QUADRATIC`/`LINEAR`/`INVERSE_QUADRATIC`) and `view_layer.use_pass_mist = True`, then use it in the compositor (`blender-render`). Retro styles: linear fog in the engine, same colour as the horizon.

Atmospheric perspective: distant objects lighter and bluer with lower contrast; build it with fog, not by painting each object.

## Traps

- HDRI and Sky Texture together: two suns. Pick one.
- Sun lamp energy from a lamp made by script (10) blowing out a Sky Texture scene.
- Volumetric clouds in EEVEE at low `volumetric_samples`: banding; raise samples or lower tile size.
- Using `World.use_nodes`: deprecated; the node tree is already there.
- Painting a sky that conflicts with the lighting direction.
