# PS2 scenes, shadows and post-processing

Complements `ps2.md` (characters, textures, render recipe). Ranges are what one PS2-graphics talk (WUSHIN, `SOURCES.md`) suggests; they are reference points, not rules. Property names checked on Blender 5.3.1 headless.

## Scene tricks

- Ground details: cut a hole in the ground mesh and put a second mesh with its own texture under it (a puddle, a manhole, a pond edge). Two cheap meshes beat one complex shader.
- Make every ground, wall and road texture tileable; spend the saved texture budget on the character atlas (`ps2.md`: usual range 256 to 512, 1,024 for a detailed modern atlas).
- Bake or paint light and shadow into the textures; one dominant colour per region keeps the look readable at 480 lines.
- Many surfaces in the originals use 64 to 256 px maps: when one environment texture looks too sharp, drop it a size before touching the model.

## Shadows

Real games used a blob shadow (a dark soft disc under the character) or a shadow map, and kept the number of shadow casters small. In Blender: keep one shadow-casting light (key light), set `light.use_shadow = False` on fills (`ps2.md`), and fake blob shadows with a plane under the feet whose texture is a soft round gradient `(not built here)`. Soft area-light shadows and ambient occlusion do not "improve" the look; they date it.

## Post-processing: usual do and don't

| Effect | Verdict | In Blender 5.3 |
|---|---|---|
| Depth of field | fine | `camera.dof.use_dof`, `focus_distance`, `aperture_fstop` |
| Bloom | fine, basic | compositor Glare, Type Bloom (`ps2.md`) |
| Motion blur | fine | `scene.render.use_motion_blur` |
| Film grain | suits the look | a faint noise layer mixed in the compositor `(not built here)` |
| Ambient occlusion | avoid | keep EEVEE Raytracing and Fast GI off (`scene.eevee.use_raytracing`, `use_fast_gi`) |
| Heavy anti-aliasing | avoid | `render.filter_size` low, one sample (`render-presets.md`) |
| Aggressive colour grading | avoid | View Transform Standard, no strong Look |

## Traps

- A clean, shadowed, AO-lit scene with a PS2-resolution texture still reads as a modern render with low-res textures: the missing piece is baked light and flat colour regions.
- Bloom and film grain together at full strength smear small textures; start low.
