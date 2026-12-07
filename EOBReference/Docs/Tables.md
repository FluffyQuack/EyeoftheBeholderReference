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
| `gMonsterRectsA`, `B`, `C` | `6930`, `69C0`, `6A50` | 48 each read | the six rectangles each monster shape loader cuts from its sheet, (x in columns, y, width in columns, height); A's and B's tables run to 18 entries, the loaders read six (5.12.8). The level file's loader byte indexes `LoadLevel`'s handler array A, B, C (level 1: kobold B, leech A; level 4: spider C, its sheet `SPIDER1`) |
| `gMonsterTypes` | `1A3B` | 594 | 22 monster types of 27 bytes (`src/EOB.H` `MonsterType`); the view reads `m0E` bit 1 (steps with a mirrored picture) and `m15` (1: types 1, 9 and 20, the front, back and attack shapes drawn lower) |
| `gMonsterYAdjust` | `7015` | 3 | by shrink steps, how much lower an `m15` 1 type is drawn: 20, 12, 4 |
| `gIconPictureIndex` | `181F` | 90 | an item's icon to its picture: 0 to 13 on `ITEML1`, 15 to 37 on `ITEMS1` (5.12.9) |
| `gCellPosL1`, `gCellPosS1` | `64F8`, `6534` | 60, 120 | the `ITEML1` and `ITEMS1` (and `THROWN`) pictures' places, (x in columns, y) |
| `gCellDX`, `gCellSize1`, `gCellSize2` | `65AC`, `65B0`, `65B8` | 4, 8, 8 | per size, the y below a picture's place (0, 24, 40, 56) and its (width in columns, height): 64 × 24 to 16 × 8, and half as wide on `ITEMS1` |
| `gItemScaleFrame` | `6F98` | 16 | per view row (farthest first) and position, the item size drawn, -1 none: the largest only in the party's own row's far quarters |
| `gNicheItemY` | `6FA8` | 6 | per view row, the foot of an item in a wall niche (37, 49, 56) |
| `gItemJitter` | `6FAE` | 16 | an item's offset by its index: x from `index & 7` (times 2), y from `(index >> 1) & 7` |

The anchors of the party's own cell (slot 16) lie past `gViewPosX`/`Y`'s end: `DrawSlotItems` reads them from ds:1E75 on (the bytes of
`gDoorButtonXBias` and `g1E77`), (50, 120) and (126, 120) for the far quarters, with 0x58 and 0x7C added.

The view's piece list (`BuildViewBlockMap`'s 25 placements, whitepaper 5.12.4) is code, not a table: `View.md` (R2) transcribes it from
`src/EOV4.C`.

### Step 4, the state, the fiber and the clocks

| Table | `ds` or address | Size | What |
|---|---|---:|---|
| `rand`'s state | `8784` | 4 | the C runtime's generator, 1 in the image (5.16.1) |
| `g8484` | `8484` | 3 | `RandomByte`'s state, 34h 12h 76h (5.16.1) |
| `gMiddleButtonBits` | `8132` | 2 | what a held middle button makes of the buttons: 2, the right one |
| `gEffects` | `5BA8` | 256 | the 16 timed effects, 16 bytes each: the handler's far pointer (eight handlers of unit 1414), the period, the expiry, the argument, `sub`, `active`. The periods: blink 9, projectiles 3, the four monster groups 20 (expiries 0, 7, 14, 14), the six characters' effects 50, the door 5, the animated walls 10, food 1080, the monsters' draw offsets 25 (5.16.3) |
| `DispatchWallHandler`'s template | `5A18` | 40 | ten far handlers (122E): door button, wall script, type up, type down, force door, unpryable door, three empty, niche |
| `RunCellScript`'s template | `5A4D` | 104 | the 26 opcodes' far handlers, opcode FFh first (5.5) |
| `kKeyBitMasks` | `1AAD:000C` | 8 | a key code's bit in a bitmap byte |
| `kExtendKeys` and its maps | `1AAD:004C` | 48 | the E0 scancodes the INT 9 handler searches (16 found; the 17th byte, the map's first, never matches), each one's key code at +10h and the keypad key it folds onto at +20h (3.6.3) |
| `kScanToKey` | `1AAD:0186` | 89 | scancodes 00h to 58h to key codes (3.6.3) |
| `kKeyBitTable1`, `2` | `1AAD:01DF`, `01EF` | 16 each | the key codes Caps Lock and Num Lock shift |
| `kSpecialKeys` | `1AAD:0219` | 9 | the modifier keys the readers skip (the last, 80h, never matches) |
| `kUnshiftedCodes`, `kShiftedCodes` | `1AAD:02DB`, `0319` | 62 each | `TranslateKey`'s ASCII for key codes 00h to 3Dh |
| `kKeypadCodes`, `kCtrlFnCodes` | `1AAD:0357`, `037A` | 35, 20 | key codes 4Bh to 6Dh, without and with Num Lock |
| `kScanList677`, `kModeList685` | `1AAD:0677`, `0685` | 14 each | `GetKeyState`'s keys and the key that shares each one's place |

The keyboard driver keeps its tables in its own code segment: `1AAD:xxxx` is file offset 2800h + 1AAD0h + xxxx. The bytes eob-decomp
names `kKeyFlag204` to `207` are the held-key bitmap's bytes 5 to 8 (`kKeyDownBits`, 1AAD:01FF, is 16 bytes), so the modifiers the
handler puts in an event come from the keys held.

### Step 5, 2D drawing

| Table | `ds` or address | Size | What |
|---|---|---:|---|
| `gRegions` | `009F` | 224 | 14 regions of 16 bytes: left and width in 8-pixel columns, top and height in lines, the text window's two colours and cursor. 0 the screen (0, 0, 40, 200; colours 0Fh and 0Ch), 5 the maze view (0, 0, 22, 120), 6 the title menu's window (10, 168, 21, 24) |
| `gPanels` | `017F` | 128 | the eight option lists, 16 bytes each: x and y from the window's corner, width, rows, the selected row, the normal and selected colours; panel 6 is the title menu's (3 rows, colours 0Fh and 06h). eob-decomp's 15th region place is this table's first record |
| `gOptionNames` | `65DE` | 12 | the title menu's three entries, far pointers into DGROUP (segment 212Eh before relocation): "LOAD GAME IN PROGRESS", "START A NEW PARTY", "EXIT TO DOS", each ended by CR |
| `gHoverSelectsOption` | `5D1A` | 2 | 1: the option lists draw the selected row in its colour

### Step 6, the game's start

Character generation's (overlay 0) and the rules it rolls with. The names are far pointers into DGROUP, read as strings.

| Table | `ds` or address | Size | What |
|---|---|---:|---|
| `gRaceNames`, `gClassNames`, `gAlignmentNames` | `11AD`, `11DD`, `1240` | 12, 15, 9 pointers | "HUMAN MALE" to "HALFLING FEMALE" (a race's sex is its parity), "FIGHTER" to "THIEF" and the multi-classes, "LAWFUL GOOD" to "CHAOTIC EVIL"
| `gAbilityAbbrevs[8..13]` | `117D` | 6 pointers | STR, INT, WIS, DEX, CON, CHA
| `gClassSlotCount`, `gClassCombatGroup`, `gClassBaseBits` | `115F`, `116E`, `1231` | 15 each | per class its classes' count, whether it is a fighter's (strength held to 18 by `BuildAbilityLimits`), its class bits (bit 2: a spell book)
| `gClassSlotBaseClass` | `35D4` | 15 × 4 | per class the base classes of its three slots
| `gHitDie` | `174B` | 3 × 15 | per slot and class the hit die (d10 fighter, d4 mage, 0 no slot)
| `gConHitPointBonus` | `1778` | 24 | per constitution less one, the hit points a die (-3 to +7)
| `gDexArmourAdjust` | `349E` | 25 words | per dexterity, the armour class's adjustment (+5 to -6)
| `gArmourSlots` | `553E` | 5 | the inventory slots `ComputeArmourClass` reads
| `gSelectFrameColours`, `gSelectFrameRects` | `1CE7`, `5482` | 32, 14 × 4 words | the selection frame's colour cycle (0Fh, B0h to BCh, 0Ch, then 0 ending it) and its 14 rectangles (6 to 9 the four boxes)
| `gNodeTemplate` | `3A62` | 60 | the bare button `InitRowNode` copies: kind 0, flags 1100h, colours 0Ch, 0, 0Fh, 0, 0Fh, 0, 8, 0
| `gChargenPos`, `gMemberPortraits` | `5E44`, `5EAC` | 4 × 4 words, 4 | the names' and boxes' places; each member's face (-1 none)
| `gRaceAbilityBonus`, `gRaceMinAbilities`, `gRaceMaxAbilities` | `5EB1`, `5F35`, `5F7D` | 6 × 6 each | per race the abilities' adjustments and limits
| `gClassStartLevels`, `gClassMinAbilities` | `5EF9`, `5FC5` | 15 × 4, 15 × 6 | per class its slots' starting levels and its class count (5,000 experience is divided by it); the abilities' minimums
| `gMemberBoxX`, `gMemberBoxY` | `6079`, `607D` | 4 each | the boxes' corners
| `gRaceClassMasks`, `gClassAlignmentMasks` | `6081`, `6099` | 6, 15 longs | the classes a race may take, the alignments a class may take
| `gStartItems`, `gClassStartItems` | `60D5`, `6101` | 11 × 2 words, 15 × 4 | the starting items (item, slot) and each class's four entries of them (-1 reads the long before, harmlessly)
| strings | `613D` to `626C` |  | "Your party is complete...", the blank name, the AC, HP and LVL labels, "Select the box...", "Entering game. Please wait.", the three "SELECT" headings, the name's prompt
| `gRowNodeDefs` | `206B:0000` | 41 × 8 | the buttons' boxes (x in columns, y, width, height) and keys: PLAY 1Ah (P), OK 19h (O), DELETE 21h (D)
| `gPanelIconRects`, `gPanelIconDefs` | `2080:0000`, `2084:0000` | 15 × 4, 17 × 9 | CHARGENB's 17 buttons: their cells and where they are drawn
| `gHpBarColours` to `gMemberBlockY` | `5D1C` to `5D51` | 54 | the play screen's member blocks (unit 1547): x by member & 1, y by member >> 1; the portraits at (8, 11), (80, 11), (8, 63) ..., the hands' boxes, the hit points' lines, the blocks' columns on page 2 (1, 10) and on the screen (23, 32) |
| `gCompassRowHeights`, `gCompassRowTops`, `gDecorateCellRects` | `65C0`, `65C3`, `65C6` | 3, 3, 6 × 4 | DECORATE's compass rows and the teleporter's six cells |

`206B:0000` and the like are far data in EOB.EXE's image: file offset 2800h + 206B0h. `gStatMin` and `gStatMax` (ds:DD04, ds:DC98) are
six words each, and MODIFY's seventh field (the hit points) reads the word after each, where the dice's limits are kept.

### Step 7, levels and scripts

The cell scripts' (unit 122E). Their handlers' template (`5A4D`) and the wall handlers' (`5A18`) are step 4's rows.

| Table | `ds` or address | Size | What |
|---|---|---:|---|
| `gLaunchPositions` | `5A40` | 8 | `LAUNCH`'s place in the cell, indexed by two of its bytes (`v2 * 2 + v3`) |
| `ShowTextOp`'s control buffer | `5A48` | 5 | 06h, 21h, 02h, 21h, 0: the text's two attributes, set from the script's two bytes and then back to the saved ones |
| `gIconPictureIndex` | `181F` | 90 | an item icon's picture; `STEAL ITEM` takes only items whose picture is 0Fh or more (the small ones, ITEMS1) |

### Step 8, moving in the dungeon

The original's view (overlay 4) and its data, besides the step 3 rows the viewer already read.

| Table | `ds` or address | Size | What |
|---|---|---:|---|
| `gRightSideByDir`, `gLeftSideByDir` | `1995`, `1999` | 4 each | per facing, the cell side on the party's right and left |
| `gViewSlotCenterX`, `gViewSlotRow` | `19E5`, `1A09` | 18 words, 18 | per view slot, its cell's middle in the view and its row (0 the farthest) |
| `gSpanWallClip`, `gSpanDoorClip` | `6B82`, `6CC6` | 18 × 18, 18 × 18 × 2 | per slot and each of the 18 cells' front wall: how a wall narrows the slot's visible columns (-40 not at all, -41 wholly; positive the right edge, negative the left) and a door's (left, right) |
| `gItemClipSlot` | `6F86` | 18 | per slot, the slot whose span an item behind a door is clipped to |
| `gWallFaces`, `gWallOffsets` | `7018`, `70A8` | 36 far pointers, 36 | per slot two faces: far pointers to `gViewFrontSide`, `gViewRightSide` or `gViewLeftSide` (ds:A9C6, EFB9, EFD0) or null; the decoration entry plus one, negative mirrored |
| `gProjectileX` to `gProjectileFlip` | `71A6` to `7262` | 72, 16, 72, 20, 4, 4, 16 | the flying things' places, sizes, order and mirroring; `gProjectileX` is indexed up to 71 and runs on into the next bytes |
| `gTeleporterLeftOffset`, `gTeleporterTopY` | `7272`, `7275` | 3 each | per distance, the teleporter's sparkles' base |
| `gViewDrawOrder` | `7278` | 18 | the slots in the order drawn, far to near |
| `gCompassX`, `gCompassY` | `728A`, `7290` | 3 words each | the compass's three parts |
| `gHitFlashRemap` | `1CD3` | 16 | the colours a monster that is hit flashes in |
| `gItemThrownShape` | `1D07` | 90 | per item picture and side (going away; coming at +45), its THROWN row, -1 none |
| `gCellBytes` | `20AB:0000` | 6 × 26 | per teleporter picture, its 13 sparkles' (x, y) |
| `gViewPosX`, `gViewPosY` | `1D61`, `1D63` | 138 words | the step 3 rows' anchors; the slots past 13's fourth place read on past them, slot 13's centre (index 138) being `gDoorButtonXBias` (`1E75`, 0), so the port reads 180 words |
| the nodes | `3A62` to `506A` | 94 × 60 | `gNodeTemplate`, then the screens' buttons (`g3A9E` to `g502E`), each with its callback's far pointer at +30 (`RunCampMenu` through overlay 1's stub, `2102:0020`) |
| `gTable1a` to `gTable5` | `5102`, `506A`, `52DA`, `51D2`, `528E`, `53C6`, `5446`, `5462` | 52, 38, 59, 47, 19, 32, 7, 7 far pointers | the nodes `BuildList1` to `BuildList5` link; the play screen's is `gTable1b` (`gTable1a` with the spell panel's) |
| `gForceDoorRoll` | `59B0` | 20 words | by strength, the 1d20 that forces a door |
| `gDoorFirstWallType`, `gDoorButtonIndex` | `59D8`, `59F8` | 32 each | a door's type to its closed type, and to its button's shape |
| `gOppositeSide` | `547E` | 4 | per direction, the side facing back (`StepIfOpen`) |

### Step 9, items and the inventory

The inventory, the character sheet, the item names and the flight of thrown things (0BD2, 0ACD, 1547, 1414).

| Table | `ds` or address | Size | What |
|---|---|---:|---|
| `gStatNames`, `gBaseClassNames` | `1195`, `1219` | 6 far pointers each | the character sheet's ability names, and each class slot's name |
| `gMageSpellNames`, `gClericSpellNames` | `1278`, `12E0` | 26, 25 far pointers | a scroll's spell, 0 none |
| `gInvSlotX`, `gInvSlotY` | `17CE`, `1804` | 27 words, 27 | a member's 27 item slots on the inventory |
| `gInvSlotKind`, `gInvSlotBoxSize` | `3875`, `3890` | 27, 3 | each slot's kind (0 a slot, 1 the quiver, shown by its count, 2 a ring) and each kind's box |
| `gSlotItemMask` | `1C8D` | 35 words | per slot, the item types' slot bits (ItemType +0) it takes |
| `gHandSplitY` | `36B0` | 6 words | per member, the y between its two hands' boxes on the members' panel |
| `gViewToCellPos` | `1A1B` | 16 | per facing and throwing box, the place in the cell a thrown thing starts from |
| `gNextPosByDir` | `5CAB` | 16 | per direction and place, a thing in flight's next place (80h: in the next cell) |
| `gInfoBoxLeft` to `gInfoBoxBottom` | `5D39` to `5D48` | 3 words, 3, 3 words, 3 | the character sheet's three boxes |
| `gFoodBarColours` | `5D29` | 3 | the food bar by hunger |
| `gRingNames`, `gPotionNames`, `gWandNames` | `37B4`, `37E1`, `3837` | 45, 86, 62 | NUL-separated, walked by `SkipStrings` (0D1C:07A7) for "Ring of …", "Potion of …", "Wand of …" |
| `gPotionFeelings` | `3893` | 103 | NUL-separated, "%s feels %s!" by the potion |
| `gWandSpells` | `38FA` | 7 | a wand's spell by its kind |

### Step 10, monsters and combat

The monsters (08E6), the party's attacks, experience and saving throws (0DE8, 0A72, 0D1C).

| Table | `ds` or address | Size | What |
|---|---|---:|---|
| `gHitGainPerStep`, `gHitLevelsPerStep` | `3610`, `3614` | 4, 4 | by combat group (`gClassCombatGroup`), the to-hit gained every so many levels |
| `gStrHitBonus`, `gStrPctHitSteps`, `gStrPctHitBonus` | `3439`, `3430`, `3435` | 26, 5, 4 | the strength's to-hit bonus, and exceptional strength's steps and bonuses (the fifth step reads `gStrHitBonus[0]`) |
| `gStrDamageBonus`, `gStrPctDamageSteps`, `gStrPctDamageBonus` | `345C`, `3453`, `3458` | 24, 5, 4 | the same for damage; strengths 24 and 25 read on into `gDexMissileBonus` |
| `gDexMissileBonus` | `3474` | 21 words | the dexterity's bonus to hit with thrown and shot things |
| `gSaveTables` | `3406` | 6 far pointers | per base class, its saving throws' table in the block `337A` to `3406` (rows of `gSaveRowLength`, by level over `gSaveLevelStep`, capped at `gSaveMaxLevel`) |
| `gSaveMaxLevel`, `gSaveLevelStep`, `gSaveRowLength` | `341E`, `3424`, `342A` | 6 each | |
| `gConSaveBonus` | `54F6` | 20 | the constitution's bonus to some saves |
| `gExpTables` | `35BC` | 6 far pointers | per base class, its experience thresholds (longs, -1 ends) in the block `34D0` to `35BC` |
| `gDirCellOffset` | `1790` | 4 | a step's change to a cell's number |
| `gLauncherAmmoType` | `5536` | 8 | a launcher's ammunition's item type, by the launcher's type less 7 |
| `gFrontLeftPosByDir` to `gProjectileHitOrder` | `31F2` to `3303` | 08E6's data | the monsters' quarters and searches, the bosses' spells, the turns by mode, the front halves, the sides and members a swing picks, the targets of a blow and a thing in flight |

`DirectionFromPoints` (17A6:0314) picks its direction from 16 bytes at `7FBC` by the four bits of where the second cell lies; the
port keeps them in its code.

### Step 11, magic, the camp and the rest

The spells (0EF3), the camp (overlay 1) and the rest (overlay 6).

| Table | `ds` or address | Size | What |
|---|---|---:|---|
| `gSpells` | `1344` | 53 × 13h | the mage spells 1 to 25, then the cleric spells (`gClericSpells`, `151F`, is `gSpells[25]`) and three more: a far name, flags, the apply, hit and end callbacks (far pointers, resolved by the port's handler registry), a sound |
| `gEffectModes` | `56E7` | 12 × 4 | per mode of a thing in flight, its spell and three bytes copied into the record |
| `gModeRampIndex`, `gDepthFirstDrawSlot`, `gAnimTable` | `55E6`, `55EF`, `5615` | 9, 38, 3 far pointers | the bursts' templates; `gAnimTable` points into `gDepthFirstDrawSlot`, past its end |
| the flashes' tables | `5621` to `56E6` | | a member's flash (`5621` to `564A`) and the view's (`564B` to `56E6`): two bits a frame per pass, the shifts and places |
| `gInFrontRank`, `gBurningHandsShapes`, `gBurningHandsX`, `gBurningHandsY` | `5717`, `571B`, `5721`, `572D` | 4, 6, 6 words, 6 | members 4 and 5 read `gInFrontRank` on into `gBurningHandsShapes` |
| `gConeOfColdColours`, `gConeOfColdCells` | `5737`, `5763` | 22 words, 4 far pointers | the cone's frames; its cells' deltas are bytes inside the colours' block |
| `gSpellCells`, `gSpellLabels`, `gBurstFloorY` | `5773`, `5787`, `579B` | 5 × 4, 5 × 8, 4 words | the spell panel's level tabs and their labels |
| `gMenus` | `628C` | 7 × 5 | the camp's menus: header (a `gCampStrings` message), text window, first button, count, colour |
| `gMageSpellLevels`, `gClericSpellLevels` | `62AF`, `62C9` | 26, 25 | each spell's level, 0 ending |
| `gMemberBoxes`, `gMemberBoxColumn`, `gMemberBoxTop` | `62E2`, `62F2`, `62F8` | 2 × 4 words, 6, 6 | the reserve members' boxes, the portraits' places |
| `gClericSpellsPerLevel`, `gClericWisdomBonus`, `gPaladinSpellsPerLevel`, `gMageSpellsPerLevel` | `62FE`, `6330`, `6358`, `6394` | 50, 40, 60, 55 | the spells allowed at each spell level, by the caster's level (rows of five); the cleric's bonus by wisdom - 12 |
| `gKeyRemapFrom`, `gKeyRemapTo` | `6457`, `6459` | 2, 2 | the camp menu's Esc (6Eh) made its Exit button |
| `gButtonDefs` | `208E:0000` | 36 × 9 | the camp menus' buttons: label, box (columns and lines), key word, flags (1 framed, 2 selectable, 4 centred) |
| `gCampStrings` | `2003:0000` | 1585 | the camp's 60 messages, NUL-separated; 11h to 14h are the preferences' labels, rewritten in place |

The spell-slot screen's arrays (`FD9A` to `FE2B`: `gSpellLevels`, `gLevelSpellLists`, `gSpellsTakenByTab`, `gSpellCopyPairs`) are
bss, read one through another: `gSpellCopies` (`FDEA`) is `gSpellCopyPairs` a word early and `gSpellsTakenByLevel` (`FDE6`)
`gSpellsTakenByTab` a byte early.
