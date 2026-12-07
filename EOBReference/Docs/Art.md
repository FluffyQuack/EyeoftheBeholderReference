# Eye of the Beholder — the art

What each piece of the game's art is, as the 3D view needs to know it. `../Tools/art.py` writes every piece as PNG into `../Work/art/`
(git-ignored: derived from the game's files); this document records what the dumps show. The formats are the whitepaper's 5.12.3 to
5.12.10 and `GameLayout.md`.

## 1. Wall sets (R2, 2026-12-07)

Five wall sets, one per group of levels: BRICK (1–3), BLUE (4–6), DROW (7–9), GREEN (10, 11), XANATHA (12). Each has a `.VCN` (8 × 8
blocks of 4 bits, two 16-colour tables into the level's `.PAL`), a `.VMP` (a 22 × 15 background and six sets of nine pieces), a `.PAL`, a
`.DAT` (decorations) and one or more decoration sheets (`.CPS`). `Work/art/walls/<SET>_sets.png` shows a set's six sets of nine pieces,
one row each; `View.md` §1 says where each piece goes.

* **The nine pieces of a set**: three **front walls** (one, two and three rows ahead: 128 × 96, 80 × 64, 48 × 40 pixels), unskewed, and
  six **side pieces**, drawn in perspective for the left side (the right side is their mirror). The front walls are the 3D view's
  textures: `front1` is the most detailed, and the others are the same drawing smaller.
* **The front pieces' top block row is partly transparent** (bit 15 of the block word: drawn over the background with colour 0 clear):
  the wall's top edge meets the ceiling picture there.
* **What the six sets are**, from BRICK's dump and the level scripts' use of them (whitepaper 5.12.2): **set 1** a plain wall, **set 2** a
  variant of it, **set 3** a door frame (front pieces only, the opening transparent; its side pieces are empty), **sets 4 and 5** the
  two staircases (wall types 23 and 24 on levels 1 to 11: a doorway with steps down or up), **set 6** a special wall (on BRICK an ornate
  carved arch). The other four wall sets' sets are to be checked the same way in the viewer (step 3).

## 2. The floor and ceiling

The background (`Work/art/walls/<SET>_background.png`) is one 176 × 120 picture: the ceiling's perspective above the horizon (y = 40,
`View.md` §2), a dark band at the far distance, the floor below, drawn through colour table A; on odd parity it is mirrored left to right.
**There is no flat floor or ceiling drawing** (`Clone_Decisions.md` row 5: derived first). What can be derived: the floor's and ceiling's
pixels un-projected through the calibrated camera into a cell's square (each cell ahead covers a trapezoid of the picture: the nearest
one, between y ≈ 104 and 120, is the sharpest); the far rows give little. Step 3 tries this against plain tiles made from the
picture's colours, and the owner chooses.

## 3. Decorations

A wall set's `.DAT` holds decoration records of ten entries; `Work/art/decor/<SHEET>.png` shows every record (a row) with its ten entries
cut from one sheet (a cell each; dark grey where the entry is FFh). **Entries 1, 2 and 3 are front-facing drawings at the three
depths** (the first record of BRICK.DAT: 72 × 25, 48 × 17 and 32 × 11 pixels; whitepaper 5.12.6), entries 4 to 9 skewed side drawings,
entry 0 the party's own row. A record belongs to the sheet the level script names before the wall types that use it (BRICK's records
are split among BRICK1, BRICK2 and BRICK3), so a record cut from the wrong sheet shows nonsense: the viewer cuts each from its own.

Open (step 3): whether every record that appears on a front wall has an entry 1; how the side-only ones (if any) are treated.

The port (step 3) paints each type's chain's entry 1 into the wall's texture where `DrawSlotDecorations` puts it for the wall straight
ahead (slot 13). A type with no wall set and decorations (set 0) is its decorations alone: level 1's start faces type 69, decoration 39,
the cave-in.

## 4. Doors

`DOOR.CPS` (one sheet for every level, through the level's palette) holds the eight door styles' leaves at three distances and their
buttons (whitepaper 5.12.7): portcullises, stone slabs, the beholder-eye door, the demon-face doors, and others. The cut rectangles are
tables of `LoadDoorShapes` (ovl3:03A2), listed in `Tables.md` §4.

What each level loads (its level file's four bytes at +26: style into slot, style into slot) and how `DrawSlotDoor` moves it:

| Levels | Styles (slots 0-2, 3-5) | The door |
|---|---|---|
| 1 | 0, none | a riveted leaf rising into the frame (levels 1 to 3 and 12: up 8, 12, 18 pixels a step by distance) |
| 2, 3 | 0, 1 | the same, and a second kind (types 13 to 22) |
| 4 to 6 | 2, none | two leaves, the second mirrored, sliding apart 4, 6, 9 a step; the button rides on the second |
| 7 to 9 | 3, 4 | the spider leaf rising behind a lintel (style 4, drawn first and unclipped) |
| 10, 11 | 5, 6 | jaws: an upper panel rising 7, 11, 14 a step and a lower one sinking 3/8 of that |
| 12 | 7, none | the eye door, rising |

Level 1's door of type 13 (two sides) uses slots 3 to 5, which level 1 does not load, so the original draws whatever they hold: empty
in a new game (`InitGameTables` clears `gDoorShapes`), level 2's second style after a visit there. The port draws no leaf for it. Types 30 and 31 are doors on levels 2 and 5 (defined there
with flag 8: shown 4 pixels up, a stuck door) and plain walls elsewhere.

The port (step 3) stands the nearest drawing (row 2) in the cell's middle at that distance's scale, cuts it where the original clips it
and at the cell's sides, floor and ceiling, and paints a button family's button onto the frame's texture where the original draws it.

## 5. Monsters, items, thrown objects

One `.CPS` sheet per monster kind (`KOBOLD`, `LEECH`, …, `SPIDER1`, `XANATH1`), six shapes each (front, two side walk phases, back, two
attack frames), cut by one of three loaders' rectangle tables (whitepaper 5.12.8); `ITEML1` and `ITEMS1` (the items at four sizes),
`THROWN` (thrown items and spells), `DECORATE` (the compass, the damage burst, the teleporter's sparkle), `ITEMICN` (the inventory's
icons). `Work/art/pictures/` has every sheet through `EOBPAL.COL`, and the ones in a level's PAK also through the level's palette.
