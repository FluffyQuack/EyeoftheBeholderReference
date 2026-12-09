# Eye of the Beholder — session log

The dated evidence trail of the reference, one entry per session, newest last.

## 2026-12-07 — R0 and R1

* **R0.** The workspace: `.gitignore` (the game's files and the tools' dumps kept out), `.gitattributes`, `Docs/README.md`,
  `Clone_Decisions.md` (rows 1–17, the plan's decisions of 2026-12-07). The copy of eob-decomp at `4bb11bbd`, 538 files
  (`eob-decomp_Import.md`), its list `Vectors/decomp/files.csv`; `Tools/decomp_copy.py`: 538 files, 0 problems.
* **R1.** `Tools/install_data.py` and `Vectors/install/manifest.csv` (1.7 CD, 1.7 GOG/Steam and 1.9.2 hashes, from EOB64's
  `src/frontend/hashes.inc` and the owner's install). Run on the owner's Steam install with its `back\` folder: the GOG/Steam
  `EOB.EXE` (`61a22a94…`), the pristine v1.7 PAKs from `back\` (the PAKs in `GAME\EYE\` are the owner's graphics mod, all six unknown),
  the owner's save; 16 files into `final/Data/EOB/`.
* **R1.** `GameLayout.md` §1–§3 (from the port's `Initial-Findings.md` §3): DGROUP is file offset `0x23AE0`, checked on "M's Acid
  Arrow" at `ds:2A54`. `Tools/tables.py` indexes 518 initialised DGROUP definitions of `src/` into `Vectors/tables/tables.csv` with
  v1.7's CRCs; `Tables.md`. Found: `gViewPosX[1]`/`gViewPosY[137]` are one interleaved table; `gDoorStepBase` is per wall type (32
  bytes), not per family.

## 2026-12-07 — R2 and R3

* **R2, formats.** `Tools/formats.py` (eob-decomp's `pak.py` and `wwfmt.py`, imported from the copy): `Vectors/formats/files.csv`, the
  195 files of v1.7's six PAKs and the two fonts with raw and decoded sizes and CRCs; 131 LCW, 5 LZW, 59 not packed. `EOBTITLE.CMP`'s
  stream runs to 74,627 bytes past its 64,000: cut at its size, as the game's decoder does. `EOBDATA4.PAK`'s seven doubled `.COL`
  entries are the same bytes. `GameLayout.md` §4.
* **R2, art.** `Tools/art.py` writes 421 PNGs into the git-ignored `Work/art/`: each wall set's background and its six sets of nine
  pieces, each decoration sheet's records, every picture. Looked at BRICK's: sets 1 and 2 walls, 3 the door frame (front pieces only),
  4 and 5 the staircases, 6 a carved arch; the background has no flat floor. `Art.md`.
* **R2, view.** From `BuildViewBlockMap`'s 25 placements: every piece's screen rectangle; the four boundaries ahead at half-widths 64,
  40, 24, 16; the floor's edges on `y = 40 + half-width` exactly (horizon 40, floor half a cell below the eye); the widths best fitted by
  a pinhole with the first boundary 1.2–1.4 cells from the eye (worst error ~5 px). `View.md`.
* **R3.** `Scenarios.md`: the nine scenarios, their checks and the steps that write them.

## 2026-12-07 — the port's step 2

* **eob-decomp's data is 1.9.2's** where the patch changed it (`re/inputs.toml` pins the patched `EOBDATA6.PAK`, 316,962 bytes): the
  whitepaper's `ITEM.DAT` figures are 1.9.2's. v1.7's, counted with eob-decomp's `eobfmt.items`: 448 records, 95 names, 363 on the maps.
  `GameLayout.md` §2.
* `gDoorStepBase`'s entries 30 and 31 are `1E` and `1F`, not 0. `Tables.md` §4.
* The port's readers check every file against `Vectors/formats/files.csv` and every table against `Vectors/tables/tables.csv`, with 0
  failures (the port's `Docs/Port-Findings.md`, step 2).

## 2026-12-07 — the port's step 3, first part

* The port's camera fixed (`View.md` §2): focal 160, first boundary 1.25 cells, eye 0.6, walls 0.9. The item and monster anchors straight
  ahead lie in the cell's near half (`View.md` §3).
* Every level's mazes use only types their level defines, apart from 1, 2 and level 1's 53 (the port's `Docs/Port-Findings.md`, step 3).
* Level 1's start faces type 69 (no wall set, decoration 39): the cave-in, drawn over the cells beyond (`Art.md` §3).
* The door tables (`Tables.md` §4) and what each level's doors are (`Art.md` §4), read for the port's door leaves.
* The monster and item tables (`Tables.md` §4), read for the port's monsters and items: the loader byte indexes the handler array A, B,
  C; the party's own cell's item anchors lie past `gViewPosX`/`Y`'s end, at (50, 120) and (126, 120); the kinds drawn lower (`m15` 1)
  are types 1, 9 and 20.

## 2026-12-07 — the port's step 4

* The tables the state, the input and the handlers start from (`Tables.md` §4): the generators' states, `gEffects`, the wall handlers'
  and the opcodes' templates (far pointers into 1414 and 122E, which the port resolves to its handlers), the keyboard driver's tables in
  its code segment.
* The keyboard driver's held-key bitmap is 16 bytes, and its "flags" at 1AAD:0204 to 0207 are the modifier keys' bytes of it; its Caps
  Lock test reads an unset CH (the port's `Docs/Port-Findings.md`, step 4).

## 2026-12-07 — the port's step 5

* The drawing tables (`Tables.md` §4): `gRegions` is 14 records and `gPanels` follows it at ds:017F, so a region number past 13 reads a
  panel; the title menu's entries are far pointers into DGROUP.
* MCGA.OVL read for the port's `EOB-Draw`: the cutters' formats, the clipping, the line's order, two defects (a 4-bit shape cut at an odd
  left edge loses two pixels a row; `CopyRegion` with no rows copies 65,536), the port's `Docs/Bug-Fixes.md`. EOB.EXE has no palette fades.

## 2026-12-07 — the port's step 6 (character generation)

* Overlay 0's tables and the rules' (`Tables.md` §4, step 6), and the buttons' (1658, 16A5): a list's first dispatch after a change walks
  the list with its head argument and tests the key and click from the last node only (the port's `Docs/Bug-Fixes.md` 3).
* Read as the original reads: MODIFY's hit points use the words after `gStatMin` and `gStatMax`; a class's -1 starting item reads
  `gStartItems[-1]`; `EditTextField`'s cursor never blinks.

## 2026-12-07 — the port's step 7

* `LoadLevel`'s part in the state and the level states (LEVELS.TMP: the maze's sides LCW-packed into 4B0h, then the 30 monsters), read
  for the port's `EOB-Map`; the port's encoder writes a stream the original's decoder reads.
* The cell scripts (122E) read for the port's `EOB-Script`: an instruction-length walk written from the handlers decodes the twelve files'
  script areas as whitepaper 5.5.2 and 5.5.6 count them (52,449 bytes, 7,054 instructions, the opcodes' counts), and level 1's stairs
  (cell 2F2h) run as 5.5.5 describes them (`Tables.md` §4, step 7).

## 2026-12-07 — the port's step 8

* Overlay 4's slot drawers, `BlitSpriteDefault`'s shrink (17A6:0FFA) and the level's shape cutting read for the port's `EOB-ViewClassic`;
  the play screen (0ACD), its button lists (0CF7), the wall handlers (122E) and the effect tick (1414) for `EOB-MapScreen` (`Tables.md` §4,
  step 8). `gViewPosX`/`gViewPosY`'s readers run past its 138 words into `gDoorButtonXBias` and on.
* The first scenario drive files (`Vectors/Scenarios/`): `title`, `new_party`, `walk_level1`. Level 1's first door is opened by the lever
  on 1ADh's south wall, whose script toggles it.

## 2026-12-07 — the port's step 9

* The item units read for the port's `EOB-Inventory`: 0BD2 (names, the slots, using, throwing), 0ACD's item and member buttons,
  `RedrawMember`'s inventory and character sheet (1547:0991) and the flight of thrown things (1414:003E to 0285); their tables
  (`Tables.md` §4, step 9). Slot 16 is the quiver, a list shown by its count. The play screen's list has the view's box before the
  floor's and the throwing boxes, so a click on a wall whose handler takes it never throws.
* The `items` scenario's drive file (`Vectors/Scenarios/items.txt`), from `new_party`: level 1's start cell has two rocks.

## 2026-12-07 — the port's step 10

* The monster unit 08E6 and the combat unit 0DE8 read for the port's `EOB-Combat`, with 1414's members' timed effects and 0A72's rules;
  their tables (`Tables.md` §4, step 10). Modes 5 and 6 take their turns from `gTurnForMode1To3`'s last two bytes (`gTurnForMode5To6[mode]`
  reads past its three). `RunRecordAttack` tests members 5 and 6 for the back rank: the seventh record's status byte is the high byte of
  `gLevelTimerSteps` (ds:FB33).
* The `fight` scenario's drive file (`Vectors/Scenarios/fight.txt`), from `walk_level1`'s moves: the wandering kobold of 18Fh meets the
  party at the first door. Level 1's monsters: kobolds (type 0) and, further on, type 1.

## 2026-12-07 — the port's step 11

* Unit 0EF3 (the spells), overlay 1 (the camp menu) and overlay 6 (the rest) read for the port's `EOB-Magic` and `EOB-Camp`, with
  08E6's monster helpers and 0D1C's turning undead; their tables (`Tables.md` §4, step 11). The spell-slot screen's bss arrays alias one
  another (`gSpellCopies` is `gSpellCopyPairs` a word early). `CampLoop`'s ring of sustenance test (ovl6:0653) has the same `< 0` as
  `DecayMemberState`'s, so resting never eats; the port fixes both (its `Bug-Fixes.md`, 4 and 8).
* The `spell` and `camp` scenarios' drive files (`Vectors/Scenarios/`), from `title`: the party is made in them (the plan's saved game
  waits for step 12). A new party starts with 5000 experience: its mage is level 3 and memorises two first-level spells and one second.

## 2026-12-07 — the port's step 12

* Overlay 3's `SaveGame` and `LoadGame` read for the port's `EOB-Save`. The owner's `EOBDATA.SAV` (level 12, six characters, two of them
  joined, with negative `portraitIndex`) reads into the port's structs and writes back the same bytes but for the portraits' far
  pointers (+33h of each record) and the item types' padding byte (+0Dh). `gLevelFlags` and `gGameFlags` are 13 longs from ds:FBD4.
* The `save_load` and `owner_save` drive files (`Vectors/Scenarios/`). `save_load` writes over the save in `Data/EOB/`: the port keeps
  the file it first replaces as `EOBDATA.BAK`.

## 2026-12-07 — the port's step 13

* `src/E_TEXT.ASM` (the AdLib driver) and `src/E1948.ASM` (the PC speaker's) read for the port's `EOB-Sound`. The AdLib driver's
  segment is the load module's first 64 KB (file offset 2800h of `EOB.EXE` v1.7): its F-number table at 3E4Eh, its command jump table at
  4F94h (80h → 4271h ... 88h → 4311h), its voice records at 3B93h (ten of 43h bytes); the port runs the interpreter on a copy of it.
  `ADLIB.DAT`'s map sends game sound 20 (character generation's music) to driver sound 66, a conductor that sets BDh to C0h and the
  tempo to A8h, starts eight tracks and sets the script flag (03A0h) when it ends, 101.8 s in. 146 of the file's 148 sounds key notes.
* The PC speaker's game sounds are `PCGAMESN.DAT` (`PCSOUND.DAT` is the intro's); its sound 1 is 110, 220 and 440 Hz from
  `gNoteTablePc` (ds:88BA). The digitised samples are not played by anything (whitepaper 5.14.5).
* No scenario was added: the existing ones play with sound, and the framework's `-soundwav:PATH` writes it to a WAV to check unheard.

## 2026-12-07 — the port's step 14, the intro

* `INTRO.EXE` (v1.7) read for the port's `EOB-Intro`: an MZ header of E00h bytes, DGROUP at paragraph 0E9Fh (file offset F7F0h); the
  overlay's tables there as `src/IOV0.C` names them (`gWestwoodDelay` 140, `gLogoDelays` 50, 100, 50, 140, `gKingStep` -4, -8, -2, -2, 1, 0,
  0, 0, the zoom rectangles at 1D04h). Region 0 of its region table (ds:01B4) is `EOB.EXE`'s (0, 0, 40, 200).
* `SOUND.DAT`'s block is 0x32DB bytes, more than `EOB.EXE`'s loader reads (0x32C8) but within the room its driver segment has (0x352E), and
  `I_TEXT.ASM`'s three changes from `E_TEXT.ASM` change nothing, so the intro's music runs on the game's driver.
* The `intro` drive file (`Vectors/Scenarios/`), played with `-eobintro`.

## 2026-12-07 — the port's step 14, overlay 5

* `src/EOV5.C`'s data read from `EOB.EXE` v1.7 at the addresses it gives (ds:7298 to 7D00), with the port's tables: `gCharPool`'s nine
  records, `gYesNoMenu`, `gOuttakeCellRects`, `DrawCharPortrait`'s templates (ds:7B77), `gMenuRowX`, `gMenuRowYOffset`, `gStrCancel`, the
  menus' 24 strings (ds:7BA6) and `gPortalAnimScript`.
* The `.INF` trigger table is a u16 count, then five-byte entries (cell, flag, offset). A byte scan of the scripts for `E6` followed by a
  mode and an opcode, placed by that table, gives candidates for the `OVERLAY` calls, not a list (a disassembler would settle which are
  real). Verified: level 4's 1B0h (mode 0, the injured dwarf) and level 5's 14Fh (mode 1, Armun, entered facing east) open their panels;
  level 12's 21Ch, read by hand, runs mode 9 (the ending) on entry when a monster is in 23Ch.
* GOG's crack (file offset 39C47h) is the `jz` after `FindWordPanel`'s `strcmp`: GOG's game asks the word and takes any answer.
* The `panels`, `panels_item` and `panels_letter` drive files (`Vectors/Scenarios/`); the first two with `-eobstart:`.

## 2026-12-08 — the Sega CD version

* The owner's Sega CD disc (`EOBReference/SegaCD/`, kept out of git by the submodule's local exclude) extracted with MAME's `chdman`: its
  37 files, the boot area, the audio tracks as WAV. The IP runs at FF0000h (the boot area from 200h) and copies `MPROG`'s first E700h bytes
  to FF1000h; the SP runs at 6000h and loads `SPROG` to 8000h. All four disassembled by IDA Pro 9.0 and decompiled by Ghidra 11.4.2
  (`SegaCD/README.md`).
* `SegaCD.md`: how it differs from DOS. Checked by hand: the music table (4059Eh), the scene-to-voice table (42C78h), the NPC records
  (44428h), the 16 added item records (41840h), level 1's maze inside `L1` (section 6, byte for byte), the IP's copy of `MPROG`
  (FF06C4h), the hidden scene viewer (16ED4h calls the scene player 17024h).
* `Tools/install_segacd.py` and `Vectors/segacd/manifest.csv` (the port's `SegaCD-Plan.md`, S1): the owner's disc, from its `.cue` or
  `.chd`, into the port's `final/Data/EOB/SegaCD/`; its 93 files' hashes, the tracks' without their two-second pregaps.
* `Vectors/Scenarios/default_party.txt` (the port's `SegaCD-Plan.md`, S3): START A DEFAULT PARTY from the title menu.
* `Vectors/Scenarios/map_explorer.txt` (the port's `SegaCD-Plan.md`, S5): the explorer's map opened, written and drawn on.
* `Tools/segacd_art.py`: the Sega CD's art formats (the decompressor, CREDIT, MAP, VISUAL and its script's 40 opcodes) read and drawn; `SegaCD.md`'s *The art's formats* (the port's `SegaCD-Plan.md`, S6).

## 2026-12-09 — the fan patch

* **`FanPatch.md`**: the unofficial patch 1.9.2's files (the owner's copy, in the git-ignored `../FanPatch/`) compared with v1.7's.
  `EOB.EXE`: 70 bytes, all data (seven spell names, six of the nine `gCharPool` characters) and the copy-protection byte, which is the
  CD's: the patch's executable is built on the CD's and turns the manual check back on over GOG's or Steam's game. `START.EXE`: the
  version string. The mazes of levels 1, 2, 3, 4 and 9 (level 1's and 3's north-west rooms joined to the level; level 1's and 3's locks
  had keyholes on a cell with no script); `ITEM.DAT` 448 → 432 records (names, poison potions unidentified, the Stone Gem that level
  7's portal to level 2 wanted, the Stone Ring's value). Regressions: records 11–16 key 0 (the whitepaper's open question: v1.7 had -2),
  three items moved into rock (level 12's Skull Key among them), level 9's (11,10) trap script orphaned. The README's "bones left
  behind" fix is not in the files. eob-decomp's `EOB.EXE` is an earlier 1.9 (1.9.2's characters, v1.7's spell names).
  `GameLayout.md` §2's 1.9.2 row corrected.
