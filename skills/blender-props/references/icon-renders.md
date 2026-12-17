# Item icons: transparent renders, one per prop

The script below ran on Blender 5.3.1 headless (EEVEE and Workbench, 128 px, items appended from another .blend). It replaces the Blender Internal recipe of a 2017 tutorial (ambient occlusion factor, Alpha = Transparent, Gather samples), which does not exist in 5.x. Scene-wide render presets: `blender-render`.

## Recipe

1. New file. Append the items from the character or prop file (File > Append > Object; script below). Set every item's location to 0 (Alt+G) so each frames the same way.
2. One camera, orthographic, front view; frame by the item's bounding box so a helmet and a pair of legs both fill the picture. UI shortcut: Numpad 1, then View > Align View > Align Active Camera to View (Ctrl+Alt+Numpad 0, `view3d.camera_to_view`, needs a 3D viewport).
3. Resolution square (800 x 800 in the tutorial; 128 to 512 px is usual for inventory icons).
4. Light: one Sun plus a grey world (Background node colour 0.6, strength 0.8). With no light the render is black.
5. Transparent background: Render Properties > Film > Transparent (`render.film_transparent = True`), PNG with RGBA.
6. Render one item at a time (`hide_render` on the others) and save `icon_<name>.png`. Keep the .blend: the camera and light stay set up for the next item.

```python
def icon_render(objs, path, size=512, engine='BLENDER_EEVEE', pad=1.15):
    sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o not in objs
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    centre = sum(pts, Vector()) / len(pts); radius = max((p - centre).length for p in pts)
    cam = bpy.data.objects.get("IconCam") or bpy.data.objects.new("IconCam", bpy.data.cameras.new("IconCam"))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2 * radius * pad
    cam.location = centre + Vector((0, -10 - radius, 0)); cam.rotation_euler = (math.radians(90), 0, 0); sc.camera = cam
    # sun and world as above, then:
    r = sc.render; r.engine = engine; r.film_transparent = True
    r.resolution_x = r.resolution_y = size; r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = path
    bpy.ops.render.render(write_still=True)

with bpy.data.libraries.load(src_blend, link=False) as (f, t):        # append by name
    t.objects = [n for n in f.objects if n in ("plate_body", "helmet")]
for o in t.objects: bpy.context.scene.collection.objects.link(o)
```

## Checked results

- Both engines wrote RGBA PNGs with alpha 0 in the corners and alpha 1 in the middle.
- EEVEE showed the node materials' colours (a red and a blue item read red and blue); Workbench with default settings drew both grey, so use EEVEE for coloured icons.
- 5.x EEVEE has no ambient-occlusion checkbox; shading depth comes from the light and `fast_gi_*` / `use_raytracing` settings on `scene.eevee`. For a flat icon look keep the light simple.

## Traps

- No light: black icon. No `film_transparent`: a grey or sky background in the PNG.
- A perspective camera makes tall items (swords) distort; keep orthographic for icons.
- Items not moved to the origin leave off-centre icons when you reuse one camera position.
- Frame by the bounding box, not by eye, or the items differ in size across a set.
