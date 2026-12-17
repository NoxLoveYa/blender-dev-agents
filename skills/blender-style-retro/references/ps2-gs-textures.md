# PS2 Graphics Synthesizer: texture formats, filtering, colour blend

Hardware facts from the public PS2Tek document (GS Textures page). They explain why PS2 textures look the way they do; recommended sizes stay in `ps2.md`.

## Formats and sizes

- Colour formats: 32-bit, 24-bit, 16-bit and a 16-bit variant (PSMCT32, PSMCT24, PSMCT16, PSMCT16S), plus palette-indexed 8-bit and 4-bit (PSMT8, PSMT4) and three formats (PSMT8H, PSMT4HL, PSMT4HH) that keep 8-bit or 4-bit indices in the unused bits of a 32-bit pixel. The palette (CLUT) can be 32 or 16 bit.
- Width and height are powers of two, at most 1024 each. So an artist's 256 or 512 atlas is normal, a 2048 one is not possible in one piece.
- A 4-bit or 8-bit palette texture limits colours to 16 or 256: paint with a limited palette when you want that look.

## Filtering

- Texture filter modes: nearest, bilinear, and four mip-map variants (nearest or bilinear inside a level, nearest or bilinear between levels). Mip-map levels can be computed automatically or set by hand, with K and L parameters to bias the level of detail.
- So PS2 sits between PS1 and later consoles: smooth up close, mip-mapped in the distance. Closest filtering reads as PS1; use Linear in Blender.

## Colour blend

- Texture and vertex colour combine with one of four functions: Modulate, Decal, Highlight, Highlight2. Modulate is texel x vertex colour shifted right by 7 bits, so a vertex colour of 128 leaves the texel unchanged and values up to 255 can brighten it to about twice. It is the same convention as the PS1 (`psx.md`). Decal ignores the vertex colour.
- Arithmetic for Blender: Image Texture colour x Color Attribute x 2.0 (0.5 grey vertex colour is neutral). Not run here.

## Perspective correction depends on the coordinate type

The GS takes either ST plus Q coordinates, or plain UV texel coordinates. Perspective correction needs the Q divide, and the document states it is not possible with UV coordinates. So a PS2 game is perspective-correct when it submits ST/Q, and affine (PS1-like warp) if it submits UV. Which one a given game uses is not stated there: keep the "no warp" rule for PS2 unless the reference game shows warping.

Sources: https://israpps.github.io/ps2tek/PS2/GS/Textures.html (community document, Unlicense).
