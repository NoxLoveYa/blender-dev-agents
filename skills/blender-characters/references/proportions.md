# Proportions: heads tall and landmarks

First numbers to block out with. A reference beats every row: measure it with `measure-reference.md`.

## 1. Heads tall, published ranges

Head = chin to crown. Body height H = n x head height. Sources: drawing-proportion guides and anime proportion guides
(web, several agree within half a head).

| Figure | Heads tall | Notes |
|---|---|---|
| Realistic adult | 7.5 (real people 6.5 to 7.5) | 1.75 m adult -> head about 0.233 m |
| Idealised / "model" | 8 | drawing canon |
| Heroic | 8.5 or more, extra length in the legs | superheroes, action games |
| Anime adult (shounen, shoujo) | 7 to 8 (teen 6 to 6.5) | a low-poly PSX anime character used 7.0 |
| Child | 4 to 5 (anime elementary school child) | big head, short limbs |
| Stylised / cartoon game | 2 to 6 | Pixar-like and Overwatch-like around 4 to 6 `(rule of thumb)` |
| Chibi, mascot | 2 to 4 (super-deformed 2 to 3) | huge head, tiny hands and feet |
| PS1 / PS2 game human | 6 to 7 | N64 figures are chunkier |

- Pick the number with the owner before any block, write it as a contract: `H = 1.75 m`, `head = H / n`.
- Total height is a contract (capsule height in the engine). Gain a longer neck or bigger head by moving rings inside
  H, never by growing the model.

## 2. Landmark fractions (realistic, 7.5 heads, starting guess)

General figure-drawing canon (not from our research; verify against the owner's reference):

| Landmark | Fraction of H from the floor |
|---|---|
| crown | 1.00 |
| chin | 0.87 (H - 1 head) |
| nipple line | about 0.75 |
| navel / elbow line | about 0.62 |
| crotch (about the half-way mark) | about 0.50 |
| fingertips (arm hanging) | about 0.38, mid-thigh |
| knee | about 0.28 |

- Arm span about equals H; the wrist hangs near the crotch; the arm is about 3 heads long (fingertip to shoulder).
- Anime adult example (one measured reference): crotch 0.493, knee 0.344, shoulder line 0.828.
  Anime legs are longer and the knee higher than the realistic canon.
- Foot length, bare: about 0.15 of H `(rule of thumb)`. Shoe length, width and toe height: `shoes.md`.
- Anime head itself (width, depth, eye, nose and mouth levels): `blender-characters/references/measured-anime-head.md`.

## 3. How to block with the numbers

1. Create guide Empties at the landmark heights (or Add > Image > Reference planes, front and side; operator `object.empty_image_add` verified, menu path `(unverified)`).
2. Mirror modifier on, block the big masses: head, ribcage, pelvis, limbs as 8-sided tubes. See `blockout-base-mesh.md`.
3. Check front and side silhouettes at the same scale as the reference. Change the biggest difference first.
4. Print Dimensions (N panel, Item). H must equal the contract.

## 4. Traps

- A spec table alone makes a stick figure; copy the main reference's ratios.
- Hair inflates the head and shoulder width: measure the skull and deltoids without hair.
- Chibi: place the eyes below the middle of the head and keep the face small relative to the skull; hands as mittens.
- Realistic: asymmetry and age change landmarks by a few percent; do not mirror a perfect face.
