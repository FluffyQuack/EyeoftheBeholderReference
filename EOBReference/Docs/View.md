# Eye of the Beholder — the original view's geometry

Where the original view puts things on screen, as the input of the 3D camera's calibration (`../../../Docs/Port-Plan.md`, *The 3D
view*). The rules of the view are the whitepaper's 5.12; this document adds the measurements the port needs and the camera they imply.

Coordinates are the view's: pixels from the top left of the 176 × 120 view (the screen's top left), x right, y down, in the 320 × 200
screen's pixels (which the original's monitor showed **taller than wide**, by 1.2: 320 × 200 at 4:3).

## 1. The wall pieces (R2)

`BuildViewBlockMap` (`src/EOV4.C`, ovl4:044B) places every wall piece at a fixed block position (x and y in 8-pixel blocks; a negative x
starts off the view's left edge). The nine pieces of a wall set (`Art.md` §1):

| Piece | Blocks (w × h) | Pixels | Where (block x, y), by slot | Pixel extent |
|---|---|---|---|---|
| `front1`: the front wall one row ahead | 16 × 12 | 128 × 96 | slot 13 at (3, 1); 12 at (-13, 1); 14 at (19, 1) | slot 13: x 24–152, y 8–104 |
| `front2`: two rows ahead | 10 × 8 | 80 × 64 | slot 9 at (6, 2); 8 at (-4, 2); 10 at (16, 2) | slot 9: x 48–128, y 16–80 |
| `front3`: three rows ahead | 6 × 5 | 48 × 40 | slot 3 at (8, 3); 1, 2, 4, 5 at (-4, 3), (2, 3), (14, 3), (20, 3) | slot 3: x 64–112, y 24–64 |
| `side0`: the party's own row's side walls | 3 × 15 | 24 × 120 | slot 15 at (0, 0); 17 mirrored at (19, 0) | x 0–24, full height |
| `side1`: one row ahead | 3 × 12 | 24 × 96 | slot 12 at (3, 1); 14 mirrored at (16, 1) | x 24–48, y 8–104 |
| `side2`: two rows ahead, inner | 2 × 8 | 16 × 64 | slot 8 at (6, 2); 10 mirrored at (14, 2) | x 48–64, y 16–80 |
| `side3`: three rows ahead, inner | 1 × 5 | 8 × 40 | slot 2 at (8, 3); 4 mirrored at (13, 3) | x 64–72, y 24–64 |
| `side2out`: two rows ahead, outer | 2 × 6 | 16 × 48 | slot 7 at (0, 3); 11 mirrored at (20, 3) | |
| `side3out`: three rows ahead, outer | 3 × 5 | 24 × 40 | slot 0 at (-2, 3); 6 mirrored at (21, 3); slots 1, 5 at (2, 3), (17, 3) (and a doorway's jamb) | |

The background (the floor and ceiling, 22 × 15 blocks) fills the view under everything, mirrored on odd parity (whitepaper 5.12.4).

## 2. What the pieces say about the camera

The inner side pieces join the front walls edge to edge: `side0` runs from the view's edge to `front1`'s edge (x 24), `side1` from there to
`front2`'s (48), `side2` to `front3`'s (64), `side3` to the next boundary's (72). So the four wall boundaries ahead of the party appear
with **half-widths 64, 40, 24 and 16 pixels**, centred on x = 88.

* **The floor fits one projection exactly.** The bottom edges of the three front walls (104, 80, 64) lie on `y = 40 + half-width`: a
  horizon at **y = 40** (a third of the way down the view), and the floor half a cell's width below the eye (in the screen's pixels).
* **The tops do not quite** (8, 16, 24 against 40 − 0.5·w for a wall as tall as it is wide), because the top block row of the front pieces
  is partly transparent (`Art.md` §1): the walls' height is drawn, not projected. `front1` is 128 × 96: **the wall is 0.75 cell high** in
  the screen's pixels, **0.9 cell** on the 4:3 monitor (96 × 1.2 = 115.2 against 128).
* **The widths are not one pinhole.** A pinhole puts a boundary at distance z at half-width F·0.5/z; with the boundaries a cell apart
  (z₁, z₁ + 1, …) the best fit is **z₁ ≈ 1.2 to 1.4 cells, F ≈ 155 to 170 pixels per cell**, with a worst error of about 5 pixels (the
  art's perspective is drawn, not computed). So the eye stands **behind the middle of the party's cell**, about 0.8 cell back from the
  boundary ahead, close to the cell's back wall.

The port's camera (step 3) is fitted to these numbers, with the choice between square and tall pixels made with the presentation (the
plan presents at 4:3, so tall). The calibration test compares the projected rest-pose rectangles with the table in §1.

**The port's camera (step 3, `Source/EOB/EOB-Camera.h`)**: focal length 160 pixels a cell, the first boundary 1.25 cells from the eye
(the eye 0.75 cell behind the cell's middle), eye 0.6 cell above the floor, walls 0.9 cell high, tall pixels. The nearest wall projects
exactly onto `front1`'s 24–152 × 8–104; the boundaries two, three and four rows ahead at half-widths 35.6, 24.6 and 19.3 (the art's 40,
24, 16). The port's `Camera` test checks it.

## 3. Things in the cells

From the tables (`Tables.md`, step 3's): each of the 18 slots has five anchors, the four quarters of the cell and its centre
(`gViewPosX`/`gViewPosY`, plus `0x58` for x and `0x7C` for y as `DrawSlotItems` adds them; `DrawSlotMonsters` adds `0x7F` for y). For
the cell straight ahead (slot 13) they are (66, 89), (110, 89), (61, 102), (115, 102) and the centre (88, 94); three rows ahead (slot 3),
(80, 61), (96, 61), (78, 65), (98, 65) and (88, 63) (whitepaper 5.12.8). They are the floor positions of the things in a cell. Through the port's camera they are not the cell's quarters: the
positions straight ahead project back to about 0.22 cell either side of the middle and 0.04 and 0.38 cell into the cell (the near half),
the item and monster anchors being where their pictures stand, not the quarters' middles. Step 3's items and monsters take them up.
