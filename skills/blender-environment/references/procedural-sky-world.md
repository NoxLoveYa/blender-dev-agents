# Procedural world sky: horizon mask, clouds, stars, glow

A sky built only from procedural nodes in the World shader, so every value stays editable and no image is needed. Method from a 2024 Blender 4.1 / Cycles tutorial by Francesco Milanese (a night sky in the style of an old adventure game; the creator's page carries the transcript, our excerpt stopped before the stars and horizon sections); the node checks below were run on 5.3.1. Other sky routes (Sky Texture, dome meshes, volume clouds): `sky-atmosphere.md`.

## Setup

World Properties > Surface, Shader Editor set to World, viewport in Rendered mode. The default world is white at strength 1. `world.node_tree` always exists in 5.x (no `use_nodes` line, `blender-scripting/references/api-changes.md`).

## Horizon mask (verified)

`Texture Coordinate(Generated) -> Mapping(Type Point, Rotation Y 90 deg) -> Gradient Texture(Linear) -> Color Ramp`

Measured with Cycles on 16 x 16 frames (20 mm lens, centre pixel of the ramp output, ramp black 0 to white 1):

| View | Rotation Y +90 deg | Without Mapping: `Separate XYZ(Generated).Z -> Color Ramp` |
|---|---|---|
| Straight up | 0.997 | 0.997 |
| Horizon | 0.04 | 0.04 |
| 45 deg below the horizon | 0.0 | 0.0 |
| Straight down | 0.0 | 0.0 |

So the gradient reads 0 at the horizon and below and rises to 1 at the zenith, which is the mask clouds and stars need. Move the black stop of the Color Ramp right to push the transition higher, or the white stop left to reach full strength sooner. Rotation Y -90 deg flips it (1 below the horizon, 0 at the zenith). Check once with a tiny render; the Blender camera looks along its local -Z, so rotation 0 looks down and X 180 deg looks up.

## Layers

1. **Clouds:** two noise textures over the whole sky fill it with cloud everywhere. Multiply the cloud Color Ramp by the horizon-mask Color Ramp: `Mix(data_type RGBA, blend Multiply, Factor 1)` with the mask on `A`, the clouds on `B` (5.x Mix sockets: `Factor`, `A`, `B`, output `Result`). Group the result (Ctrl+G) as `CLOUDS`.
2. **Stars:** a separate group `STARS` (small Voronoi or noise thresholded to points). Combine with another `Mix` in blend `Mix` mode: stars in `A`, clouds in `B`; drive `Factor` from the cloud mask so clouds cover stars (our choice, the source does not state the factor).
3. **Horizon glow:** a third layer added the same way, strongest where the mask is near 0 (a ramp inverted from the horizon mask).
4. **Glow on bright stars** comes from the compositor Glare node, not from the world shader.

Plug the final colour into `Background (Color)` -> `World Output`.

## Check

- Render 16 x 16 frames toward the zenith and the horizon and print the centre pixel (as in the table); a sky that is the same colour everywhere means the mask has no effect.
- Use the `W` input of 4D noises as a seed so a cloud layout can be reproduced.

## Game target

The world shader exists only inside Blender. For an engine, bake it to an equirectangular image or a cube map (`blender-asset-libraries/references/hdri-lighting.md` for how images feed lighting), or build a gradient dome mesh (`sky-atmosphere.md`).
