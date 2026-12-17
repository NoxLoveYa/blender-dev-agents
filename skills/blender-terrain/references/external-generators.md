# Gaea and World Machine round trips

Facts from the vendors' docs (read 2026-12-17) plus the Blender side verified in 5.3.1 headless (`displacement-heightmaps.md`). Neither tool was run.

## When to leave Blender

Use Gaea or World Machine when you need real hydraulic erosion, river networks, sediment and snow masks, or an exact large landscape (tens of km). Blender (A.N.T., geometry nodes) is enough for stylized, small or parametric terrain.

## Gaea (QuadSpinner)

- Formats (their file-format page): OpenEXR 32-bit ("best general-purpose choice for high precision heightfields"), TIFF 32/16/8, PNG 32/16/8, RAW `.raw` / `.r16` / `.r32` (headerless), Gaea RAW `.graw`, JPEG and WebP and BMP 8-bit for colour only: never for height. Mesh formats: OBJ, FBX, Collada, glTF/glb, XYZ.
- Heightmap exports are normalised 0..1 unless normalisation is turned off. Blender page assumptions (Gaea defaults): footprint 5000 x 5000 m, black = 0 m, white = 2500 m.
- Export: mark a node for export (right-click > Mark for Export, or F3), then Build; every marked node writes a file.
- Licence: the free tier is described as Community / non-commercial in some sources and priced at $99 in another; read the current licence before a paid project (conflicting sources).

### Into Blender (from their Blender page)

1. Export the Height map, 32-bit EXR if possible, else 16-bit PNG.
2. Scene Properties > Units: Metric, Meters.
3. Shift+A > Mesh > Plane, N > Item > Dimensions X = 5000, Y = 5000, Ctrl+A > Scale.
4. Subdivision Surface (or Adaptive Subdivision in Cycles) until the detail is enough.
5. Material: Image Texture (Color Space Non-Color) -> Displacement (Height) -> Material Output Displacement. Material Properties > Settings > Displacement: `Displacement and Bump` (Cycles). In script: `mat.displacement_method = "BOTH"`.
6. Displacement node: Midlevel 0.0, Scale = height range in metres (2500).
- Mesh route: import OBJ/FBX; if the mesh is 0..1 in X and Y set Scale X = Y = footprint, Z = range, then Ctrl+A > Scale.

### Out of Blender to Gaea or any engine

Gaea reads heightfields in the same formats (their page prefers 32-bit EXR, TIFF, R32, PFM, Gaea RAW for fidelity). Write the Blender shape with `displacement-heightmaps.md` (EXR 32-bit in metres or normalised plus the range). That Gaea's file-input node accepts it unchanged is likely but untested `(unverified)`.

## World Machine

- Device: Height Output (also called File Output). Default format 16-bit PNG named `<project>_<name>_<res>.png`; formats include RAW16 (`.r16`), TIFF, Terragen, BT, and more. Height Output saves height only; colours go through a Bitmap Output device. Export everything: File > Export Terrain Files...; or Write to Disk per device; `Output File on every Build` for auto export.
- Its metadata input embeds extents in Terragen, PNG and BT formats.
- A Scene Output device exports a terrain mesh with materials and objects as glTF (from the search listing of their help; not read in full `(single source)`).
- Unity round trip (their page): export RAW16 `.r16`, in Unity Import Raw choose depth Bit16 and byte order Windows; **Unity reads the origin flipped: add a Flipper device (Y axis) before Height Output, or use Unity's flip option**. Unreal: 16-bit grayscale PNG or `.r16` is read directly (see `game-export.md`).
- Blender import: same as Gaea: 16-bit PNG or EXR into Displacement, with the real height range in the Scale. World Machine heights come with a range you must read from the build (terrain extents and height scale in the project), not from the file.

## Tiled builds

Both tools can export tiles (World Machine tokens `<tile>` in the file name; Gaea tiled build). Import tiles as separate Blender planes with the offsets in the file names; make sure neighbours share the border row (see `game-export.md`).

## What to keep with every exchange

A sidecar text file: width and depth in m, min and max height in m, pixel size, bit depth, byte order, orientation, tool and version. R16 and PNG keep none of it.

## Learn

Gaea docs: "Import a Gaea terrain into Blender" https://docs.gaea.app/guides/use-in/apps/blender.html; "Formats" https://docs.gaea.app/using/advanced-topics/technical-information/file-formats.html. World Machine help: Height Output https://help.world-machine.com/topic/device-fileoutput/ and Export to Unity https://help.world-machine.com/topic/export-to-unity/. Video: "Quick Gaea 2.0 to Blender Workflow" https://www.youtube.com/watch?v=DcJmrgPHqGI (title and description only).
