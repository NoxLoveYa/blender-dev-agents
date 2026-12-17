# Workbench and review renders

Workbench draws without light paths: a small frame takes about 0.02 s (480x270 here). Use it for review sheets, silhouettes, wireframes, thumbnails and pixel-sharp previews. Engine id `BLENDER_WORKBENCH`; settings live on `scene.display` and `scene.display.shading`. All values below ran in headless 5.3.1.

## Settings

| Goal | Settings |
|---|---|
| Flat, texture colour (the QA default) | `shading.light='FLAT'`, `shading.color_type='TEXTURE'`, `view_settings.view_transform='Standard'`, `look='None'` |
| Shaded with form | `shading.light='STUDIO'`, `studio_light='Default'`, `show_shadows=True`, `shadow_intensity=0.5`, `show_cavity=True`, `cavity_type='BOTH'` |
| Silhouette / readability | `light='FLAT'`, `color_type='SINGLE'`, `single_color=(0.8,0.8,0.8)`, `show_object_outline=True`, `object_outline_color=(0,0,0)` |
| Wireframe | `shading.type='WIREFRAME'` (render output changes: verified by pixel difference) |
| Anti-aliasing | `scene.display.render_aa` (`'8'` used here); hard pixel art: `render.filter_size = 0.0` |
| Background | `shading.background_type` = `'THEME'`, `'WORLD'`, `'VIEWPORT'` + `background_color`; or `render.film_transparent=True` |
| Other colour types | `color_type` = `MATERIAL OBJECT RANDOM VERTEX TEXTURE SINGLE` (VERTEX shows vertex colours, RANDOM separates objects) |
| DoF / scene lights | `shading.use_dof`; `use_scene_lights_render`, `use_scene_world_render` use the scene lights and world |

`TEXTURE` falls back to the material's viewport colour (`material.diffuse_color`) when a material has no image. Always `view_transform='Standard'` for review renders, or AgX changes every colour you are checking.

## Review render as code (restores everything)

```python
import bpy
from mathutils import Vector

def snapshot(pairs):
    out = []
    for o, p in pairs:
        v = getattr(o, p)
        if not isinstance(v, (str, bool, int, float)) and hasattr(v, "__len__"):
            v = tuple(v)                     # copy: colours are live references
        out.append((o, p, v))
    return out

def restore(saved):
    for o, p, v in saved:
        setattr(o, p, v)

def review_render(objs, path, direction=(0, -1, 0), size=512, wire=False):
    s = bpy.context.scene; d = s.display.shading
    saved = snapshot([(s.render, "engine"), (s.render, "resolution_x"), (s.render, "resolution_y"),
                      (s.render, "filepath"), (s.render, "film_transparent"), (s.view_settings, "view_transform"),
                      (s.view_settings, "look"), (d, "light"), (d, "color_type"), (d, "type"),
                      (d, "show_object_outline"), (s, "camera")])
    bpy.context.view_layer.update()          # matrix_world is stale after scripted moves
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p[i] for p in pts) for i in range(3))); hi = Vector((max(p[i] for p in pts) for i in range(3)))
    centre, radius = (lo + hi) / 2, (hi - lo).length / 2
    cd = bpy.data.cameras.new("_review"); cd.type = "ORTHO"; cd.ortho_scale = radius * 2.1
    cd.clip_start, cd.clip_end = 0.01, radius * 10
    co = bpy.data.objects.new("_review", cd); s.collection.objects.link(co)
    dv = Vector(direction).normalized()      # from the subject towards the eye
    co.location = centre + dv * radius * 4
    co.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    try:
        s.camera = co; s.render.engine = "BLENDER_WORKBENCH"
        s.render.resolution_x = s.render.resolution_y = size
        s.render.film_transparent = False; s.render.filepath = path
        s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"
        d.light = "FLAT"; d.color_type = "TEXTURE"; d.show_object_outline = True
        d.type = "WIREFRAME" if wire else "SOLID"
        bpy.ops.render.render(write_still=True)
    finally:
        restore(saved)
        bpy.data.objects.remove(co); bpy.data.cameras.remove(cd)
    return path
```

Tested: the engine, view transform, camera and resolution are back after the call, the temporary camera is gone, the wire image differs from the solid one. The bounding sphere makes every view the same scale, so sheets compare cleanly.

## Standard review sheet

Directions (from subject to eye): front `(0,-1,0)`, back `(0,1,0)`, left `(-1,0,0)`, right `(1,0,0)`, top `(0,0,1)`, three-quarter `(1,-1,0.7)`. Add one `wire=True` pass for topology and one `STUDIO` pass for form. File names `<asset>_<view>.png`. Compare by pixels, not bytes (PNG metadata differs per run).

Skip reference planes and guide objects when building `objs`. In the live Blender the MCP `look(mode="angles", views=[...], shading="wireframe")` does the same and restores its own changes; use the function above when the images must be files.

## Traps

- Orthographic framing uses `ortho_scale` = the largest extent in the view: a bounding sphere is safe but wastes space for thin objects.
- Setting `location` in a script does not update `matrix_world` until `bpy.context.view_layer.update()`: bounds and framing come out wrong without it.
- A scene with `use_compositing` and effects still runs them under Workbench; disable for review (`render.use_compositing=False`) or the effects colour the check.
