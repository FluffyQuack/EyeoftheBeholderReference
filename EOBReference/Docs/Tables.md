# Eye of the Beholder — the executable's tables

The port reads the game's static tables from the player's `EOB.EXE` instead of transcribing them (`../../../Docs/Port-Plan.md`,
*Implementation conventions*): the text stays out of the source, and v1.7's and 1.9's values come with their files.

## 1. Where a table is

`ds:XXXX` is file offset `0x23AE0 + XXXX` in `EOB.EXE` (`GameLayout.md` §3), in every version: the 1.9 patch changed values, not places.

## 2. The index

`../Vectors/tables/tables.csv`, written by `../Tools/tables.py --write` from eob-decomp's `src/`: every initialised DGROUP definition
(518, 35,270 bytes), one row each:

| Column | What |
|---|---|
| `name` | eob-decomp's name |
| `ds`, `file` | its DGROUP address and its file offset in `EOB.EXE` |
| `bytes` | the distance to the next indexed definition: its size, plus any pad byte and any unnamed data (string pools) after it |
| `declared` | the size its type and dimensions give, where the element's size is plain (blank for structs: their sizes are in `src/EOB.H`) |
| `type`, `dims` | as eob-decomp declares it |
| `crc32` | of v1.7's `bytes` bytes: the port's tests check that a table was read from the right place |
| `where` | the definition's file and line in `../eob-decomp/src/` |

`py -3 Tools/tables.py` checks the index against the source and v1.7's `EOB.EXE`; `py -3 Tools/tables.py --dump NAME` prints a table's
bytes.

## 3. Things to know when reading one

* **Declared sizes that understate a table.** eob-decomp sometimes declares only the first element of a table its code indexes past:
  `gViewPosX[1]` (`ds:1D61`) and `gViewPosY[137]` (`ds:1D63`) are **one** table of 138 interleaved (x, y) words, indexed
  `(slot * 5 + position) * 2` for x and `+ 1` for y (whitepaper 5.12.8). 26 rows have `bytes` larger than `declared` by more than a pad
  byte; for each the port reads the extent the code uses, and this section lists it when a step meets it.
* **Far pointers** (`char far`, `void far`, `struct … far`) hold segment:offset values of the load module (relocated by DOS at load).
  The port does not read them as data: what they point to is named by the definition's initialiser in `src/`.
* **Structs** are byte-packed (Turbo C++ without `-a`); their layouts are `src/EOB.H` and `../eob-decomp/re/fields.toml`.

## 4. The tables by step

Filled in as the steps need them: the table, what it is (with the whitepaper's section), and how the port reads it.

### Step 3, the level viewer

| Table | `ds` | Size | What |
|---|---|---:|---|
| `gWallVmpSet` | `1879` | 70 | per wall type, its `.VMP` wall set (0 none); the level script redefines types (5.12.2) |
| `gWallDecorHead` | `18BF` | 70 | per wall type, its first decoration record (5.12.6) |
| `gWallHandlerIndex` | `1905` | 70 | per wall type, its script handler |
| `gWallTypeFlags` | `194B` | 70 | per wall type: bit 0 passable, 2 monsters may pass (stored toggled), 3 door, 4 open, 5 closed, 7 see past (5.12.2) |
| `gNearSideByDir` | `1991` | 4 | per facing, the cell side facing the party |
| `gViewCellOffsets` | `199D` | 72 | per facing, the 18 view cells' offsets from the party's cell (5.12.2) |
| `gViewRelativePos` | `1A2B` | 16 | a cell position rotated into the party's frame (5.12.8) |
| `gViewPosX`/`gViewPosY` | `1D61` | 276 | per slot, five (x, y) anchors: the four quarters and the centre (5.12.8) |
| `gMonsterShrinkSteps` | `6FBE` | 3 | per row, the monster shrink steps (5.12.8) |
| `gMonsterFramesMirrorStep`, `gMonsterFrames` | `6FC1`, `6FE1` | 32 each | the monster drawing by walk phase and facings (5.12.8) |
| `gMonsterDrawOrder` | `7001` | 20 | per facing, the order of a cell's five positions (5.12.8) |
| `gWallXBias` | `70CC` | 36 | per slot, the decorations' x bias (5.12.6) |
| `gDoorStepBase` | `714E` | 32 | per wall type 0 to 31, its door family's first type (3, 8, 13 or 18 for types 3 to 22; 0 for types 0 to 2 and 23 to 29; **30 and 31 hold themselves**, `1E` and `1F`, in v1.7), so a door's position is `type - gDoorStepBase[type]`, 0 closed to 4 open (5.12.7; `src/EOV4.C:982`) |
| `gDoorRects` | `6840` | 96 | the eight door styles' leaves on `DOOR.CPS`, three distances each, nearest first: (x in columns, y, width in columns, height) (5.12.7; `LoadDoorShapes`, ovl3:03A2) |
| `gDoorButtonRects` | `68A0` | 96 | their buttons, the same way |
| `gDoorButtonPos` | `6900` | 48 | per style and distance, where the button is drawn, (x, y) in the view; the second style a level loads takes the first's (QUIRK ovl3:0597) |
| `gDoorClipY` | `6F4E` | 31 | rows a door is clipped to, indexed by a level's row plus the distance (`SetRegionColumnExtent`, ovl4:021E) |
| `gDoorClipTopRow`, `gDoorClipBottomRow` | `6F6D`, `6F79` | 12, 13 | per level (indexed 1 to 12), the top and bottom rows' index; level 12's top reads the bottom table's first byte (28) |
| `gDoorYLevels1to3` … `gDoorYLevel12` | `70F0` | 22 | a door's y by distance: levels 1-3 (+0, the leaf's foot), 4-6 (+4, its foot), 7-9 (+8, the leaf's top), 10-11 (+12, the upper panel's top; +15, the lower's), 12 (+18, the foot). The port reads the six as one block |
| `gDoorClipLeftX`/`gDoorClipRightX` | `7106` | 72 | per view slot, (left, right) pixels the sliding leaves (levels 4-6) are clipped to: one interleaved table, as `gViewPosX`/`Y`; slot 13's are 40 and 136 |
| `gDoorShapeSet` | `716E` | 32 | per wall type, the first of its three door shape slots: 0, or 3 for types 13 to 22 and 31 |
| `gDoorLiftStep` … `gDoorSplitFrom30` | `718E` | 24 | by distance, how far a door moves a step and the fixed offset of types 30 and 31 (stuck doors): lift (levels 1-3, 7-9, 12), slide (4-6), split (10-11). The port reads the six as one block |

The view's piece list (`BuildViewBlockMap`'s 25 placements, whitepaper 5.12.4) is code, not a table: `View.md` (R2) transcribes it from
`src/EOV4.C`.
