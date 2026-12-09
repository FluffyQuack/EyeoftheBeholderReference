# Eye of the Beholder — the unofficial patch 1.9.2

What the fan patch "Eye of the Beholder Unofficial Patch v1.9.2" (15 June 2025) changes, byte by byte, against the GOG and Steam v1.7
that the port is built on. The patch's files are in the git-ignored `../FanPatch/` (game files: never committed); its `README.TXT` is
quoted in §2. The baseline is the port's `final/Data/EOB/` (the pristine v1.7 files, `install_data.py`) and the owner's Steam install.

Method: every file compared byte for byte; `EOB.EXE` diffed and each changed byte placed on eob-decomp's DGROUP map (`ds:XXXX` is file
offset `0x23AE0 + XXXX`, `GameLayout.md` §3); the PAKs unpacked with eob-decomp's `pak.py` and `wwfmt.py`; the levels and items read
and the level scripts disassembled with eob-decomp's `tools/maps/level.py` and `analyze.py`, run once on each version's PAKs, and a
reachability fill like `tools/maps/render.py`'s (every door openable, every wall a script opens open) to see which cells the party can
reach. Tags as in the whitepaper: **[V]** read from the bytes or the code, **[I]** inferred.

## 1. The files

| File | Changed? | v1.7 (GOG/Steam) SHA-1 | 1.9.2 SHA-1 | What changed |
|---|---|---|---|---|
| `EOB.EXE` | yes, **data only** | `61a22a94…` | `5644c5cb…` | 70 bytes in 31 runs (69 against the CD's v1.7): 7 spell names (§3.2), the nine pool characters (§3.3), the copy-protection byte (§3.1) |
| `START.EXE` | yes | `897c34e6…` | `3ab5d6f2…` | one byte: "Version 1.7" → "Version 1.9" (§4) |
| `EOBDATA3.PAK` | yes | `f0920111…` | `9b1c0319…` | `LEVEL1.MAZ`, `LEVEL2.MAZ`, `LEVEL3.MAZ` (§5); the directory's terminator |
| `EOBDATA4.PAK` | yes | `536d7ef9…` | `80469e95…` | `LEVEL4.MAZ` (§5); the directory's terminator |
| `EOBDATA6.PAK` | yes | `3610cb42…` | `ad9a299e…` | `ITEM.DAT` (§6), `LEVEL9.MAZ` (§5); the directory's terminator |
| `EOBDATA.SAV`, `LEVELS.TMP` | not part of the patch | — | — | the patch author's own saved game, shipped by mistake (§7) |
| `EOBDATA1.PAK`, `2`, `5`, `INTRO.EXE`, the four `.OVL` drivers, `FONT6.FNT`, `FONT8.FNT`, `EYE.PAK` | no | | | identical to v1.7 |

Every other member of the three changed PAKs is byte-identical, and the order of the members is the same. **No level script
(`LEVELn.INF`) is changed, and no art, palette, sound or text file.** The three PAK directories' last four bytes (the terminator
`pak.py` keeps, whitepaper 4.1, which describes the patched files: "zero (EOBDATA3, 4, 6)") are `0A0F0806`, `0D061280` and `99D60400`
in v1.7 and `00000000` in 1.9.2: the patch's packer writes zero there; the game does not read them [V].

So everything the patch does is in three places: seven strings and nine character records in `EOB.EXE`, five mazes, and `ITEM.DAT`.

## 2. The README against the bytes

| README line | Where it is | § |
|---|---|---|
| Fixed all faulty items and identifications | `ITEM.DAT`: names, identified flags, magic flags, values, a few placements | 6 |
| Fixed issues with bone sets that sometimes were left behind after resurrections | **not found**: the bones records are unchanged but for two names, and the code that removes bones is unchanged | 6.7 |
| Fixed poisons being clearly marked as poisons | `ITEM.DAT`: every potion of poison is now unidentified and their icons are mixed with the healing potions' | 6.4 |
| Fixed some minor bugs | the mazes (a broken lock, a door that draws no leaf, a door button on the wrong side, a dead-end alcove on level 9), item values | 5, 6 |
| Fixed the recruitable NPC Beohram not being a paladin | `EOB.EXE`, `gCharPool[1]`; and six of the other eight pool characters changed too | 3.3 |
| Removed the hyphens from the "protect evil" cleric spells | `EOB.EXE`; also "Neutral-Poison" and "Protect-Lightning", which the README does not name | 3.2 |
| Removed the prefix from the "acid arrow" mage spell | `EOB.EXE`: "M's Acid Arrow" → "Acid Arrow" | 3.2 |
| Restored blocked rooms and passages | the mazes of levels 1, 2, 3 and 9, `ITEM.DAT` (a stone item for a portal that had none) | 5, 6.5 |
| Unified formatting for the magical weapons and armors | `ITEM.DAT`'s name table: "Dagger 'Guinsoo' +4", "Long Sword 'Severious' +5" and so on | 6.1 |
| Unified wording for the "cure/cause wounds" cleric spells | `EOB.EXE`: "Cure Light Wnds" → "Cure Light", "Cause Light Wnds" → "Cause Light" | 3.2 |

The patch also does three things the README does not say, two of them regressions against v1.7: it **turns the copy protection back
on** (§3.1), it **breaks the spell-made items' records** (§6.2), and it **puts three items inside solid rock** (§6.6).

## 3. `EOB.EXE`

### 3.1 No code; the copy protection

The 70 changed bytes are all in DGROUP's initialised data (`ds:2A54` to `ds:7A58`) but one, file offset `0x39C47` (`ds:16167`, in the
overlay data): `EB` in GOG's and Steam's v1.7, `74` in 1.9.2. That is the one byte by which GOG's and Steam's executable differs from
the CD's (`GameLayout.md` §2, `jz` → `jmp` in the "find the word" panel, `FindWordPanel`, ovl2:09ED, whitepaper 3.3.1). The patch's executable was built
from the CD's v1.7, so **installing it over GOG's or Steam's game brings back the manual-word check** on the first way down from
level 1 (three wrong answers end the game) [V for the byte, I that the patch author started from the CD's file]. The
rest of the executable, all code and every other table, is v1.7's, so eob-decomp's code and addresses hold for 1.9.2 unchanged.

### 3.2 The spell names

The two name tables (`gMageSpellNames`, `gClericSpellNames`, `src/D07C8.C`) are edited in place: a shortened string is padded with
NULs, so no other address moves [V].

| `ds:` | v1.7 | 1.9.2 | List |
|---|---|---|---|
| `2A54` | `M's Acid Arrow` | `Acid Arrow` | mage 10 |
| `2B19` | `Cure Light Wnds` | `Cure Light` | cleric 2 |
| `2B29` | `Cause Light Wnds` | `Cause Light` | cleric 3 |
| `2B47` | `Protect-Evil` | `Protect Evil` | cleric 5 |
| `2BD9` | `Neutral-Poison` | `Neutral Poison` | cleric 17 |
| `2BE8` | `Protect-Evil 10'` | `Protect Evil 10'` | cleric 18 |
| `2BF9` | `Protect-Lightning` | `Protect Lightning` | cleric 19 |

These are the names of the camp's spell menus and of the scrolls ("Cleric Scroll of Cure Light").

### 3.3 The pool characters (`gCharPool`, `ds:7298`)

The other 61 bytes are in the nine ready-made characters (243-byte `CharRec`s, `src/EOV5.C`, whitepaper 5.1.2), the ones met in the
dungeon. Race is `race * 2 + sex`; class 0 fighter, 1 ranger, 2 paladin, 3 mage, 4 cleric, 5 thief.

| # | Name | v1.7 | 1.9.2 |
|---|---|---|---|
| 0 | Anya | human female fighter 4, INT 5 | **INT 8** |
| 1 | Beohram | human male **fighter** 7, 78,000 XP, 55 HP | human male **paladin 8**, 150,000 XP, **95 HP**, cleric spell slot 1 holds spell 24 (Lay on Hands) |
| 2 | Kirath | **half-elf** male mage 7, 70,000 XP, 20 HP | **elf** male **mage 11**, 375,000 XP, **32 HP** |
| 3 | Ileria | **half-elf male** cleric 6, 20,000 XP, WIS 9 | **human female** cleric 6, **53,000 XP**, **WIS 14** |
| 4 | Tyrra | **human** female ranger 6, 53,000 XP, 45 HP, CHA 7 | **elf** female **ranger 10**, 600,000 XP, **98 HP**, **CHA 9** |
| 5 | Tod Uphill | halfling male thief 5, 11,583 XP, 32 HP | **thief 4**, **5,000 XP**, **30 HP** |
| 6 | Taghor | dwarf male fighter 5, 3 of 45 HP | 3 of **58 HP** |
| 7 | Dohrum | dwarf male fighter 3 | unchanged |
| 8 | Keirgar | dwarf male fighter 5, 8,000 XP, 3 of 45 HP | **20,000 XP**, **10 of 72 HP** |

Both the score and its "base" copy change where a score changes (`+11/+12`, `+13/+14`, `+19/+1A`), and both the current and the
maximum hit points (but Taghor's current 3, left as the wounded dwarf's). What the edits do, checked against the game's experience
tables (`gExpTables`, ds:34D0 to ds:358C) [V]:

* **Every level now agrees with its experience.** In v1.7 Ileria's 20,000 XP is a level-5 cleric's (level 6 starts at 27,500) and
  Keirgar's 8,000 a level-4 fighter's (level 5 starts at 16,000); in 1.9.2 every one of the nine is inside its level's band, and the
  raised ones sit exactly on the threshold (Beohram 150,000 = paladin 8, Kirath 375,000 = mage 11, the mage maximum, Tyrra 600,000 =
  ranger 10, Tod 5,000 = thief 4).
* **The races match the bones.** Ileria's bones on level 7 are "Human Bones" and she is female in the story; Kirath's and Tyrra's
  bones are renamed "Elf Bones" in the same patch (§6.7).
* **Beohram meets the paladin's rules** (human, lawful good, CHA 17, STR 12, WIS 13, CON 9: `gClassMinAbilities`, whitepaper 5.1.3) and is
  given a Lay on Hands slot; at level 8 a paladin has spell slots only from level 9 (whitepaper 5.9.2), but `CampLoop` gives a paladin Lay on Hands back in a
  first-level slot every 8 hours of rest (5.8.1). His bones set on level 9
  carried a Paladin Holy Symbol in v1.7 already.
* **Beohram, Kirath and Tyrra are now much stronger** (levels 8, 11 and 10), Tod slightly weaker. Where the new numbers come from is not
  said [?].

The pool characters' carried items (Taghor: items 36, 41, 43; Dohrum: 36, 48, 55, 55, 41, 43, indices into `ITEM.DAT`) are not
changed in the executable, but item 48 is changed in `ITEM.DAT`, so **Dohrum now carries a Potion of Cure Poison instead of a Potion of
Healing** (§6.3).

## 4. `START.EXE`

One byte at file offset `0x1DDE`: the banner "Eye of the Beholder Version 1.7" reads "Version 1.9". The launcher is otherwise v1.7's.
It is the file eob-decomp pins as `START1.EXE` (SHA-256 `60d20ac9…`, §8).

## 5. The mazes

Wall kinds named below (whitepaper 5.3.2; the level's own definitions from its `LEVELn.INF`, unchanged): 0 open, 1 and 2 plain wall
(two brick variants), 3–7 door family A (closed 3, with a button), 8–12 family B (closed 8, no button: opened by a lever, key or
script), 13–17 family C, 18–22 family D, 23 and 24 the staircase pictures, 26 a floor decoration (decoration 28 on levels 1–3, the one
at level 1's "it smells terrible here" cell), 28 the pressure-plate floor picture (decoration 29), 29 a wall niche, 31 a stuck door
(levels 2 and 5 define it: force it open), 52 (`0x34`) the teleporter sparkle (`DrawSlotTeleporter` draws it on any face of kind 52,
`src/EOV4.C:1251`), 53 and 32 keyholes (handler 2), 58 a wall decoration that does nothing (decoration 35), 60 a lever, 64 a wall picture
the party walks through (an illusion), 67 the same with a decoration. A door's button shows on the face that looks at the party, so a
door with kind 3 on one face and 8 on the other opens by its button from one side only.

The maps below are the patched areas, v1.7 on the left and 1.9.2 on the right: `#` rock, `.` floor the party can reach, `,` floor it
cannot, `D` a door, `S` a staircase cell (one with a level-change script), `T` a teleporter, `*` a wall with a working face (button,
lever, keyhole, niche, writing). x runs across, y down; a cell is `(x,y)`.

### 5.1 Level 1: the north-west rooms joined to the level

```
     0   2   4   6   8   10  12  14  16  18  20  22  24  26           0   2   4   6   8   10  12  14  16  18  20  22  24  26
   0 # # # # # # # # # # # # # # # # # # # # # # # # # # # #        0 # # # # # # # # # # # # # # # . # # # # # # # # # # # #
   1 # . . * # # # # # # # # # # # # # # # # # # # # # # # #        1 # . . * # # # # # # # # # # # . . . . # # # # # # # # #
   2 # . # # # # # # # # # # # # # # # # # # # # # # # # # #        2 # . # # # # # # # # # # # # # . # # . . . . . . . . . #
   3 # . D . # # # # # # # # # # # # # # # # # # # # # # # #        3 # . D . # # # # # # # . . # # . # # . # . # # # # # # #
   4 # . # . # . . * # # # # # # # # # # # # # # # # # # # #        4 # . # . # . . D . . . . . . . . . . . . . . # # # # # #
   5 # . # . D . . * # # # # # # # # # # # # # # # # # # # #        5 # . # . D . . * # # # # # # # # # # # # . . # # # # # #
   6 # # # # # # # # # # # # # # # # # # # # # # # # # # # #        6 # # # # # # # # # # # # # # # # # # # # D # # # # # # #
   7 # # # # # # # # # # # # # # # # # # # # . . # # # # # #        7 # # # # # # # # # # # # # # # # # # # # . . # # # # # #
   8 # # # # # # # # # # # # # # # # # # # # . . # # # # # #        8 # # # # # # # # # # # # # # # # # # # # . . # # # # # #
```

In v1.7 the rooms at (1–7, 1–5) are cut off from the rest of level 1. Their only way in is the staircase up from level 2's north-west
corner, whose script (level 2, cell (1,5)) lands the party on (1,4). The level-1 script still holds what was there: a lock at (1,4) that
wants the Silver Key and opens the door (2,3); two step scripts at (1,1) and (1,2) that switch the wall (2,1) west between kinds 69
and 49, the same cave-in trick as at the party's start ((10,15), (11,15)); a lever on (7,4) and a niche on (7,5) that nothing uses; and a
staircase pillar at (1,5) with no script [V]. The lock never worked: a keyhole runs the script of the cell it is on (`WallScriptAction`,
122E:05DF), and the keyhole (kind 53) is on (2,4), whose cell has no script, while the lock's script is on (1,4), a floor cell [V].

1.9.2 (54 cells changed):

* A corridor along y = 4 from the door (7,4) to (21,4), with dead-end branches north to (15,0), (18,1), (11–12,3) and a passage along
  y = 2 to (26,2); it ends at a new door (20,6) into the kobolds' room at (20–21, 7–8), the room the party reaches in its first
  minutes. That door has its button on the north face only (kind 3 north, 8 south), so **it opens from the new corridor and not from the
  kobolds' room**: the rooms are still entered from level 2's staircase, and now lead out into level 1.
* The lever on (7,4) becomes the door (7,4) (kind 3 both faces). The door (2,3) changes from family B to A (buttons on both faces) and
  the useless keyhole on (2,4) is removed (now a decoration, kind 58): the Silver Key lock's script is left behind, still unreachable.
* **The door (4,5) changes from family C (13) to A (3)** (both faces). Level 1 loads no leaf for family C's slots (`Art.md` §4: the
  original draws whatever those slots hold, nothing in a new game), so this was a door frame with no door [V].
* The staircase pillar (1,5) is removed (open floor); the arrival cell (1,4) gets the pressure-plate floor picture (kind 28; no script
  runs on stepping there).
* The new corridor has eight floor decorations (kind 26: (15,0), (18,2), (20,2), (24,2), (11,3), (12,3), (21,4), (21,5)) and wall
  decorations (kind 58) on (2,2) S, (7,3) S, (2,4) N, (4,4) S, (7,5) N, (4,6) N, (19,6) E, (21,6) W; (6,6) swaps its brick variants.
* `ITEM.DAT` puts a Dagger and Iron Rations in the old niche (7,5) (§6.5).

### 5.2 Level 2: the north-west staircases, an illusion passage

```
     0   2   4   6   8   10  12         0   2   4   6   8   10  12
   0 # # # # # # # # # # # # #        0 # # # # # # # # # # # # #
   1 # # # # # # # * # # # # #        1 # # # # # # # * # # # # #
   2 # # # . . # . . . # # # #        2 # # # . . # . . . # # # #
   3 # S . . . D . . . # . . #        3 . S D . . D . . . # . . #
   4 # # # . . # # D # # . # .        4 # # # . . # # D # # . # .
   5 # S . . . D . . . # . # .        5 . S D . . D . . . # . # .
   6 # # # . . # . . . # . # .        6 # # # . . # . . . # . # .
   7 # # * # # # . . . # . # *        7 # # * # # # . . . # . # *
   8 # # . * # # # # # # . # .        8 # # . * # # # # . # . # .
   9 # # D # # . . # # # . # .        9 # # D # # . . . . # . # .
  10 # . . . D . . # # # * # .       10 # . . . D . . # # # * # .
  11 # . . . # . . # # . . . .       11 # . . . # . . # # . . . .
```

* **The two staircases (1,3) down to level 3 and (1,5) up to level 1** were pillars with the staircase picture on all four faces
  (kinds 24 and 23). In 1.9.2 the picture moves one cell west, onto the east face of (0,3) and (0,5), and the staircase cells
  themselves show the teleporter sparkle on every face (kind 52, passable). Their scripts are unchanged: stepping in while facing west
  changes level [V]. A stuck door (kind 31, force it open) is added in front of each, at (2,3) and (2,5).
* The doors into the staircase room: (5,3) keeps its button on the east face only (west face now kind 8), and (5,5), a family-D door
  with no button that the item plate (5,4) opens, gets a button on its west face (kind 3; east face kind 8).
* **A new way through the illusion walls**: (8,8) becomes a wall picture the party walks through (kind 64), (7,9) the same with a
  decoration on its east face (kind 67), and the rock (8,9) floor, joining (5–6,9) to (8,7). Kinds 64 and 67 are level 2's illusion
  walls, already used at (16–30,27).
* Floor decorations (kind 26) on (6,6), (7,6), (8,6); wall decorations (kind 58) on (2,2) S, (2,4) N and S, (2,6) N.

### 5.3 Level 3: the north-west corner opened to the level

```
     0   2   4   6   8   10         0   2   4   6   8   10
   0 # * # # # # # # # # #        0 # # # # # # # # # # #
   1 # . D . . . . # . . .        1 # . # . D . . # . . .
   2 # . # . . . . # . # .        2 # . # # # . . D . # .
   3 # . # # # # # # . # *        3 * . D . # # # # . # *
   4 # # # # . . . . . . .        4 # . # # . . . . . . .
   5 # # # # T # . * # # #        5 # # # # T # . * # # #
   6 # . . * . # # # S # #        6 # . . * . # # # S # #
```

In v1.7 the column (1,1–3) is where level 2's north-west staircase lands (cell (1,2)), with a staircase-up pillar at (1,3) that has no
script, and a door (2,1) opened by a gem lock whose script is on the floor cell (1,1) while its keyhole (kind 32) is on (1,0): the same
broken pattern as level 1's [V]. Beyond it, (3–6, 1–2) is closed. 1.9.2 (16 cells changed):

* The keyhole on (1,0) and the staircase pillar (1,3) are removed; (1,4) and (0,3) are opened (floor and a decorated face, kind 34, a gem
  socket picture with no script).
* The door (2,1) becomes kind 31 on both faces. **Level 3 defines no kind 31** [V]: the four wall-kind tables are global and
  `DefineWallType` (ovl3:01C8) only writes the kinds a level defines, so on level 3 kind 31 keeps level 2's stuck door when the party
  came from level 2, and is a solid wall with no picture after a saved game on level 3 is loaded [I, from the code; not tried].
* New doors: (2,3) (button on its east face only), (4,1) and (7,2) (buttons on their west faces), and a teleporter-sparkle pillar (3,3)
  (kind 52) with no script. **(7,2) joins the corner to level 3's main corridor at (8,1–4)**, one way: its east face has no button.
* Wall decorations (kind 58) on (4,0) S, (7,1) S, (2,2) S, (4,2) N, (7,3) N, (2,4) N; (3,2) and (4,2) become rock with faces.

### 5.4 Level 4: the "access control" door

The door (14,1) had a button on its west face (kind 3) and none on its east face (kind 8); in 1.9.2 both faces are kind 8, so it opens
only by the "access control lever" at (14,2) east, as the writing beside it says [V]. One cell changed.

### 5.5 Level 9: a dead-end alcove moved

```
     6   8   10  12  14  16         6   8   10  12  14  16
   9 # * * * * * # # * # #        9 # * * * * * # # * # #
  10 # . . . . . # # . # #       10 # . . . . # # # . # #
  11 . . . . . . . . . . ,       11 . . . . . . . . . . ,
  12 * . . . . . # # . . #       12 * . . . . . # # . . #
  13 # * * * * * # # . # .       13 # * * * * * * . . # .
  14 # * # * # * . . . # D       14 # * # * # * . . . # D
```

(11,10) was an alcove behind an illusion wall (kind 64) off the dart-trap corridor, with a step script (a dart trap) [V]; 1.9.2 makes it
rock, so **that trap's script can no longer run**. A new illusion alcove (13,13) opens off (13,14), with a niche on its west wall
((12,13) east face, kind 29) that now holds the Drow Key, moved from (9,15) (§6.5). Three cells changed.

## 6. `ITEM.DAT`

### 6.1 The file

v1.7: 448 records and 95 names (9,601 bytes). 1.9.2: 432 records and 98 names (9,482 bytes) [V]. The executable's file table (`gFiles`, whitepaper 3.5) says 9,601 for it, v1.7's size, in both executables: the patch did not
update it, and the game reads the counts from the file [V: the field is not among the changed bytes]. The records are **renumbered from record 63 on**:
the placed items (key > 0) are re-sorted, fourteen inaccessible or removed records are gone, and the free records (key -1) are fewer.
Records 0 to 62, the ones the level scripts and the executable name by number, keep their numbers (§6.3).

The name table is rewritten: names capitalised ("Leather armor" → "Leather Armor", "Short sword", "Lock picks", "Cleric Holy symbol",
"Leather boots", "Stone dagger"); British spellings ("Stone Sceptre", "Sceptre of Kingly Might", "Ornate Robe of Defence"); the
named weapons given their weapon ("Dagger 'Guinsoo' +4", "Dagger 'Backstabber'", "Axe 'Drow Cleaver'", "Short Sword 'Slicer'",
"Long Sword 'Severious' +5", "Dagger 'Flicka' +5"; "'Night Stalker'" becomes "Long Sword 'Shadower' +3" and "'Slasher'" becomes
"Long Sword 'Carver'"); "Adamantite" → "Adamantine" (the long sword) or "Drow Mithral" (the darts); "Dwarf Helmet" → "Dwarven Helmet",
"Fancy Robe" → "Ornate Robe", "Key" → "Fancy Key", "Gem" → "Red Gem" (value 1) and "Blue Gem" (value 2), "Wand of Slivias" (a
misspelling) dropped for "Wand", "Spell Book" → "Spellbook", "Wand of Fireballs" → "Wand of Fireball". New names: "Suspicious Scroll",
"Odd Mage Scroll of Ice Storm", "Kenku Fake Bracers", "Bracers of Protection", "Drow Bracers of Protection", "Ring of Protection +3",
"Poison Mithral Dart", "Kenku Leader Egg", "Old Boots", "Gold Necklace", "Mossy Rock", "Stone Gem", "Elf Bones", "Orb" [V].

### 6.2 Regression: the spell-made items

Records 11 to 16 ("NULL") are the six slots for the items Shocking Grasp, Vampiric Touch and Flame Blade create. v1.7's file gives
them key **-2** (free spell item); 1.9.2's gives them key **0** [V]. `CreateItemRecord` (0EF3:0418) takes the first of records 11 to 16
with key -2 and, finding none, falls through to **record 17**, which it overwrites; `FreeItemRecord` (0EF3:03D8) later sets record 17's
key to -2, never 11 to 16 [V, `src/E0EF3.C:584`]. So with 1.9.2's data:

* only one spell-made item can exist at a time (two share record 17) [I];
* **record 17 is the Jeweled Key template** that level 9's "one key for one gem" trade (cell (18,19), script `NEW ITEM 17` at (18,18))
  copies; once a touch spell or Flame Blade has been cast, the trade hands out a copy of the spent spell item instead of the key [I].
  Other Jeweled Keys lie on levels 7 and 8, so the game is not blocked by it.

This answers the whitepaper's open question (5.2.1 and its list of open questions, "whether the original data had -2 in those records, and the patch changed it, is
not known"): the original had -2, and the patch changed it. The whitepaper's statements about records 11 to 16 describe the patched
file.

### 6.3 The templates (records 0–62)

Records the game copies by number: the starting kit (1–10, `GiveStartingEquipment`), the Commission (35), the pool characters' items
(§3.3), the monsters' drops (the level files' monster records), and the scripts' `NEW ITEM` and `LAUNCH` operands. Changed ones [V]:

| # | v1.7 | 1.9.2 | Used by |
|---|---|---|---|
| 1, 5, 6, 9 | Leather armor, Short sword, Lock picks, Leather boots | capitalised | starting kit |
| 8 | Cleric Holy symbol | Cleric Holy Symbol, **flag magic** (shows under Detect Magic) | starting kit |
| 11–16 | NULL, key -2 | NULL, key 0 | spell-made items (§6.2) |
| 17 | Jeweled Key | + magic | level 9 gem trade |
| 19 | Gem (value 2) | Blue Gem | level 3's four gem locks, `NEW ITEM` ×5 |
| 20 | Skull Key | + magic | level 12, the stone golem at (3,12) (always) |
| 23 | Ring of Sustenance, icon 81 | icon 80 | none |
| 26 | Adamantite Dart +5 | Drow Mithral Dart +5 | none |
| 32 | "Wand of Slivias" (unidentified) | "Wand" | none |
| 33 | Dwarf Bones (type 33, value 7) | named "Stone Holy Symbol", still bones type and value 7 | none [I: the name slot was reused] |
| 34 | Key | Fancy Key | none |
| 39 | Adamantite Dart **+4** | Drow Mithral Dart, **value 0** | none |
| 43 | Dwarf Helmet | Dwarven Helmet | Taghor, Dohrum; level 4 script; level 5 dwarves (50%) |
| 45 | Adamantite Long Sword +1 | Adamantine Long Sword +1 | level 7 skeleton lords and drow (50%) |
| 47 | Cursed Longsword -2 | Cursed Long Sword -2 | none |
| 48 | **Potion of Healing** | **Potion of Cure Poison** (value 8) | Dohrum's pack; level 4's four-plate reward (`NEW ITEM 48` ×4 at (3,7)) |
| 49 | 'Guinsoo' +4 | Dagger 'Guinsoo' +4 (unidentified: "Dagger") | level 1's dagger quest (12,24) |
| 50 | Gem (value 1) | Red Gem | levels 3 and 8 scripts |
| 51 | Orb of Power | unidentified name "Orb" | level 9 script |
| 53 | Rock +1 | Igneous Rock +1 | level 9 rock trap (`LAUNCH 53`) |
| 56 | Fancy Robe | Ornate Robe | none |
| 59 | **Mage Scroll of Detect Magic** | **Silver Key** | level 1, the kobold at (11,19) (always) |

Template 52 (the Dwarven Healing Potion, placed on level 11) is now unidentified ("Potion").

### 6.4 Poison

In v1.7 the three potions of poison lie **identified** (flag 40h: their name reads "Potion of Poison" on the floor) and all share icon
42 with Vitality and Invisibility, while every Healing, Extra Healing and Cure Poison potion is icon 41. In 1.9.2 there are nine potions
of poison, **all unidentified** ("Potion"), spread over icons 40, 41 and 42, and some healing potions are unidentified too, on all three
icons [V]:

| Placed potions | v1.7 | 1.9.2 |
|---|---|---|
| Poison | 3, identified, icon 42 | 9, unidentified, icons 40 (2), 41 (3), 42 (4) |
| Healing | 7, identified, icon 41 | 8: 3 identified (icons 41, 42), 5 unidentified (40, 41, 42) |
| Extra Healing | 7, identified, icon 41 | 8, identified, icons 40, 41 (6), 42 |
| Cure Poison | 6, identified, icon 41 | 1, identified, icon 41 |
| Vitality | 3 (one unidentified), icon 42 | 3, identified, icon 42 |
| Giant Strength, Speed, Invisibility | 2, 2, 4 | the same |

So a potion's colour no longer tells poison from healing, and the free Cure Poison potions are mostly gone (§6.5, level 4).

### 6.5 The placed items, level by level

Placed items per level, v1.7 → 1.9.2: 14 → 15, 28 → 26, 38 → 38, 33 → 30, 28 → 28, 44 → 45, 38 → 37, 31 → 30, 41 → 32, 16 → 17,
23 → 23, 29 → 29 (363 → 350) [V]. Below, every change; "q0–q3" is the item's quarter of the cell, "niche" a wall niche. Renames of
§6.1 are listed only where they are the whole change at a place worth knowing; "+ magic" is flag 80h added (the item shows under
Detect Magic), "now unidentified" flag 40h removed.

**Level 1**
* (7,5) niche, new (§5.1): Dagger, Iron Rations.
* (12,24) niche: Cleric Scroll of Bless → Mage Scroll of Detect Magic (the scroll the kobold at (11,19) dropped in v1.7; it now drops
  the Silver Key, template 59). The Bless scroll goes to level 2.
* (20,7) Rations and (20,17) Rock removed.
* (25,18) Dart +2: + magic (it is a +2 dart).
* (30,28): an Arrow, level 2's (30,28) arrow with its level byte changed to 1: **inside rock** (§6.6).

**Level 2**
* (19,23), the foot of the stairs from level 1: the Silver Key removed (now the level-1 kobold's drop), replaced by a Rock.
* (19,10): Rations removed; Leather Boots moved from q0 to q2; Potion of Giant Strength (from (30,17) niche) and Cleric Scroll of Slow
  Poison added.
* (30,17) niche: Potion of Giant Strength → Cleric Scroll of Bless (from level 1).
* (23,18) niche: Cleric Scroll of Slow Poison (from level 7 (3,12)).
* (15,27): Mage Scroll of Shield → Potion of Vitality.
* (6,11): Potion of Healing → Potion of Poison, unidentified. (21,21): Potion of Vitality → Potion of Poison. (2,30): Potion of Healing
  now unidentified.
* (9,16) and (21,30) Rocks, (30,28) Arrow removed. (3,15) Gold Key + magic.

**Level 3**
* (12,2): Cleric Scroll of Cause Light Wnds → Cleric Scroll of Neutral Poison.
* (11,22): Cleric Scroll of Flame Blade → Potion of Poison.
* (12,14) Mage Scroll of Detect Magic moved to (13,14), **inside rock** (§6.6).
* (28,13): one Potion of Healing now unidentified; healing potions' icons 41 → 42 at (28,13) and (9,21).
* The four gem-lock niches (10,3), (3,6), (13,10), (6,13): Gem → Blue Gem; (10,15): Gem → Red Gem.

**Level 4**
* (21,3) and (21,4) niches (two each) and (24,15) (two): **six Potions of Cure Poison removed**.
* (3,19): Potion of Healing → Potion of Cure Poison; (24,14): Potion of Healing (moved from (3,19)) and Cleric Scroll of Neutral Poison
  added.
* (10,20) Cleric Scroll of Slow Poison and (27,24) Cleric Scroll of Create Food added.
* (22,6): Mace → Short Sword. (30,12) Rock moved to level 2. (24,6) "Ring +3" identifies as "Ring of Protection +3".

**Level 5**
* (1,1): Cleric Scroll of Hold Person → Potion of Poison.
* (5,6): Cleric Scroll of Aid → Cleric Scroll of Neutral Poison.
* (10,13) Potion of Poison now unidentified. (19,30) Boots → "Old Boots".

**Level 6**
* (12,18), new: **Wand of Curing** (unidentified "Staff", 10 charges), in the room the kenku-egg quest (13,17) opens.
* (22,30): Cleric Scroll of Flame Blade → Potion of Healing (unidentified).
* (26,28): Bracers → "Kenku Fake Bracers" (unidentified "Bracers of Protection", value 0, + magic).
* (3,28) niche: Adamantite Dart +4 → "Poison Mithral Dart +4" (+ magic). (15,5), (29,8): Kenku Egg → "Kenku Leader Egg" when identified.
* (12,28) Mace +3 now unidentified. (19,22) Key moved to (17,22).

**Level 7**
* (17,5): Cleric Scroll of Bless → Cleric Holy Symbol (+ magic); Necklace of Adornment → "Gold Necklace" (no longer a ring-of-adornment
  necklace by name).
* (29,4) Holy Symbol removed; (3,12) Cleric Scroll of Slow Poison moved to level 2.
* (12,16): Arrow → Potion of Extra Healing and Potion of Healing (unidentified).
* (4,26): Potion of Healing → Potion of Poison.
* (24,22) 'Slicer' +3 now unidentified. Jeweled Keys (19,23), (25,27) and Ruby Key (27,27) + magic.

**Level 8**
* (12,9): Cleric Scroll of Hold Person → Cleric Scroll of Flame Strike (unidentified). (21,15): Cleric Scroll of Raise Dead → Mage
  Scroll of Acid Arrow. (21,21): Mage Scroll of Shield → Mage Scroll of Detect Magic.
* (5,15) Cleric Scroll of Protect-Evil removed.
* (1,28): Scepter of Kingly Might (a +0 mace) → Sceptre of Kingly Might **+2** (+ magic).
* (18,8): 'Night Stalker' +3 → Long Sword 'Shadower' +3. Keys at (15,13), (25,16), (21,21) + magic.

**Level 9**
* (7–11,9) and (7–11,13): **ten Adamantite Darts +4 removed**. They lay inside the dart traps' launcher walls (solid rock) and the
  traps' scripts delete items of their type there before each volley (`DRAIN` type 4 and 15); nobody could take them.
* (11,11), Beohram's bones set: the Paladin Holy Symbol moved to (22,11) (now identified); a Dagger added.
* (9,15) Drow Key moved to the new niche (12,13) (§5.5).
* (13,19): Cleric Scroll of Flame Blade → Cleric Scroll of Flame Strike (unidentified). (12,21) Raise Dead scroll now unidentified.
* (8,28): Cleric Scroll of Raise Dead → "Odd Mage Scroll of Ice Storm" (unidentified "Suspicious Scroll", plain-scroll icon 88).
* (14,20): Mage Scroll of Armor → Potion of Healing (unidentified). (14,23): Spear → Potion of Poison. (15,6) Potion of Poison now
  unidentified.
* The three Orbs of Power (24,18): unidentified name "Orb".

**Level 10**
* (24,28) niche, new: **Stone Gem** (stone item, value 8). Level 7's portal at (15,28) to level 2 (7,2) wants a stone item of value 8,
  and **no item in v1.7 has that value**, so that portal could never be used; 1.9.2's Stone Gem opens it [V]. Stone values: 1 Holy
  Symbol, 2 Necklace, 3 Orb, 4 Dagger, 5 Medallion, 6 Sceptre, 7 Ring, 8 Gem.
* (4,11): Arrow → Mossy Rock +2. (3,12): Tyrra's bones renamed "Elf Bones"; the Skull Key there + magic. (27,25) Potion of Poison now
  unidentified.

**Level 11**
* (13,29), new: Wand of Curing (unidentified "Staff").
* (25,1) Cleric Scroll of Raise Dead removed; (5,6) Raise Dead scroll now unidentified.
* (16,27), Kirath's set: bones renamed "Elf Bones"; the Stone Holy Symbol moved in from (17,27); "Robe of Defense" → "Ornate Robe of
  Defence", "Bracers +2" → "Bracers of Protection +2".
* (28,30) Orb of Power: value 1 → 0 (as every other Orb of Power).
* (1,1) 'Slasher' +4 → Long Sword 'Carver' +4, now unidentified. Rocks +2 (25,1), (9,11) → Mossy Rock +2, + magic. (24,17) Dwarven
  Healing Potion now unidentified.

**Level 12**
* (28,18) niche, the seven stone items: **the Stone Ring's value 6 → 7**. In v1.7 it had the Sceptre's value, so it worked the
  Sceptre's portals and not the Ring's [V].
* (23,2) Wand of Magic Missile: 20 charges → 10.
* (7,16) niche Skull Key moved to (16,7): **x and y swapped, into rock** (§6.6).
* Orbs of Power: unidentified name "Orb". (7,17) Necklace → Gold Necklace. (19,13) "Wand of Fireballs" → "Wand of Fireball".

### 6.6 Regressions: items put where nobody can reach them

Three items that v1.7 places on reachable floor or in a working niche are, in 1.9.2, in a solid cell with no opening and no script
that opens it [V, from the maze and every level script]:

| Item | v1.7 | 1.9.2 |
|---|---|---|
| Arrow | level 2 (30,28), floor | level 1 (30,28), rock: its level byte changed |
| Mage Scroll of Detect Magic | level 3 (12,14), floor | level 3 (13,14), rock |
| Skull Key | level 12 (7,16), a niche pillar | level 12 (16,7), rock: x and y swapped |

The Skull Key is the one that matters: level 12 has three Skull Key locks, and in 1.9.2 the only Skull Keys left are level 10's and
the stone golem's drop [I: whether the locks are all needed was not checked].

### 6.7 The bones

The bones items (type 33, value = pool index + 1; `AddCharPanel`, ovl5:0828, removes the matching ones when the character joins,
whitepaper 5.1.2) are, in both versions: Halfling Bones value 6 on level 1, Human Bones 1 on level 3, 4 on level 7, 2 on level 9, and
5 on level 10 and 3 on level 11, which 1.9.2 renames "Elf Bones" to match Tyrra and Kirath's new race (§3.3). Their values, places and
flags are unchanged [V]. The removal itself (`RemoveCarriedItems`, 0D1C:01CA) is code and unchanged: it removes the matching bones
from the members' packs, and clears the item on the mouse pointer only if it is of the bones type and only after a carried match was
found, so bones held on the pointer alone stay behind [V, `src/E0D1C.C:262`]. **No change in the patch addresses that**: the README's
"bone sets left behind after resurrections" is not visible in these files.

## 7. The shipped saved game

`EOBDATA.SAV` (33,101 bytes) and `LEVELS.TMP` (24,480 bytes) are a saved game: the party CELESTIA (human female paladin 9), GARRICK
(human male ranger 9), MALACHAR (human male mage 11) and SARIEL (human female cleric 10), with Keirgar's record in slot 4 (not in the
party), on level 12, cell (15,11), facing west [V]. Copying the patch's files over a game **replaces the player's own saved game**
with it. It is not part of the fixes.

## 8. eob-decomp's version

eob-decomp says it targets the fan patch "1.9" (its `README.md`) and pins its inputs in `re/inputs.toml`. Against 1.9.2 [V, SHA-256]:
`EOBDATA3.PAK`, `EOBDATA4.PAK`, `START1.EXE` (= 1.9.2's `START.EXE`), the drivers, fonts and the other PAKs match; **`EOB.EXE` and
`EOBDATA6.PAK` do not**. Its source shows why for the executable: `gCharPool` has 1.9.2's characters (`src/EOV5.C:173`), but the spell
names are v1.7's ("M's Acid Arrow", "Cure Light Wnds", "Protect-Evil": `src/D07C8.C:377-385`). So eob-decomp's "1.9" is an earlier
release of the same patch, with the character fixes and without the spell renames; its `ITEM.DAT` has 1.9.2's counts (432 records,
98 names, 350 placed, the same per level: whitepaper 5.2.1 and 5.3.4), so its `EOBDATA6.PAK` differs elsewhere [?]. For the port this means:
eob-decomp's code is v1.7's (no version of the patch changes code); its `gCharPool` figures, its `ITEM.DAT` figures and its decoded
maps of levels 1 to 4 and 9 are the patch's, not v1.7's (`GameLayout.md` §2 already warns for the items and mazes).
