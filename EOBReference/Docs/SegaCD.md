# The Sega CD version, against the DOS game

*Eye of the Beholder* for the Sega CD (FCI and Sega, USA, 1994, `GM T-75014 -00`) differs from the DOS game the port follows (v1.7,
eob-decomp), and this document says how, from its code and data (2026-12-08). The disc, its files, the disassembly and the decompilation
are in `../SegaCD/`, which never goes into git; `../SegaCD/README.md` explains them. This document holds no game data, only facts about it.

Addresses are the programs' own as they run: `SPROG` (the sub CPU's program, most of the game) at 8000h, `MPROG` (the main CPU's) at
FF1000h. A function at an address is `FUN_000xxxxx` in `../SegaCD/Disassembly/Ghidra/SPROG.c` (or `FUN_00ffxxxx` in `MPROG.c`), and the
same address in IDA's listing. The tags:
- **[V]**: verified in the code or the data;
- **[I]**: inferred from it;
- **[?]**: a guess.

It comes from reading the code and data; nothing was checked by playing the game.

## In short

| Question | Answer |
|---|---|
| More cutscenes, all voiced? | **Yes.** VISUAL (13 MB) holds 56 scene slots (43 distinct scenes), and about 35 of the CD's audio tracks are voice clips played in step with them. The intro, every NPC meeting and the endings are scenes. DOS has a separate silent intro (INTRO.EXE), text over portraits for NPCs, and a short animation with text for the ending. [V] |
| Voiced NPCs? | **Yes.** Each NPC meeting plays a scene with its voice, and most menus add **Once more**, which plays the scene again. [V] |
| Music in the game? | **Yes, CD audio, looping:** 5 dungeon tracks shared by groups of levels (1–3, 4–6, 7–9, 10–11, 12), one extra track for a part of level 5, and tracks for the camp, character generation and the ending. It can be turned off in the options. DOS plays no music in the dungeon. [V] |
| A map? | **Yes, a map item on each level.** Picking it up marks that level's map as found. The map screen shows a **pre-drawn picture of the whole level** with the party blinking on it. There is no record of visited cells, so it is not an automap. On a floor whose map is not yet found, the screen marks **where the map item lies**. Every floor can be browsed (Upper / Lower). DOS EOB1 has no map. [V] |
| Controls without a mouse? | **A pointer moved with the D-pad** (5 speeds; holding C speeds it up), or the **Sega Mega Mouse** in port 2. A acts as the left button and B as the right. The D-pad walks while Start, Y or Z is held, or permanently after a toggle. A "snap" mode jumps the pointer between buttons. 3- and 6-button pads both work. There is no keyboard. [V] |

The game underneath is DOS's. All 12 mazes are byte-identical, and the level scripts match instruction for instruction. The items, the
item types, the spells, the NPCs' statistics and the rules all carry over. The monsters match too, except for one value. The changes are
in presentation, the controls, saving and some additions (below).

## The machine and the programs

| Program | CPU | Runs at | Role |
|---|---|---|---|
| IP (boot area) | main | FF0000h | Loads MPROG and relays the sub CPU's commands to it (jump table FF0584h) |
| `MPROG` | main | FF1000h | The screen (VDP), the pads and mouse, FM and PSG sound effects; it draws display lists that the sub CPU leaves in Word RAM |
| SP (boot area) | sub | 6000h | Loads SPROG and MPROG; its level-2 interrupt enters SPROG (8004h) each frame with the input |
| `SPROG` | sub | 8000h | The game: rules, levels, scripts, saving, CD audio, PCM, cutscenes (main loop A38Eh) |

The game logic runs on the sub CPU, the CD unit's 68000. The C source fragments left in SPROG (2C35Ah: `/* add: 19930905 by Marshall */`,
"FROM: vgrafmaz.c", "vparty.c", `ONBOARD_BOAT`, "IBM main()") suggest that FCI built it from a C version of the game rather than porting
Westwood's DOS code. [?] Some names don't fit EOB1 (boat, mountain top), so the fragments may come from another FCI game.

## Music and sound

**CD audio** goes through the sub CPU's CD BIOS wrappers (8086h–81F2h) [V]:
- **814Eh:** MSCPLAYR (13h), which plays a track on repeat. All the music uses it.
- **8166h:** MSCSEEK1 (19h), a seek that stays paused on the track, used by the voices.
- **8198h:** MSCPAUSEOFF (04h).
- **8144h:** MSCSTOP (02h).
- **81A2h and 81B2h:** FDRCHG, the volume (a fade).
- **81E2h:** DRVINIT, called once.

| Track | Seconds | Use |
|---|---|---|
| 7 | 200 | Levels 1–3 (the music table at 4059Eh: 7 7 7 6 6 6 4 4 4 5 5 10, by level) |
| 6 | 188 | Levels 4–6 |
| 12 | 117 | Level 5 inside x 14–19, y 7–14 (and cell 17,6): B278h switches 6 and 12 as the party crosses the area; the dwarves' camp [?] |
| 4 | 153 | Levels 7–9 |
| 5 | 172 | Levels 10–11 |
| 10 | 174 | Level 12 |
| 11 | 56 | The camp menu (C57Ch), after loading a game (BEBEh), and when music is switched back on |
| 8 | 167 | Character generation (19420h) |
| 2 | 297 | The ending (17024h with scenes 37h and 38h) |
| 9 | 126 | The intro's voice (scene 35h) |
| 13–56 | 7–145 | Voice clips, from the scene-to-track table at 42C78h (below): 35 in use |
| 3, 25, 26, 30, 32, 42, 45, 46, 47, 50 | | No caller found [I]. Track 3 (185 s) sounds by its length like music, and is perhaps the title's, though no code plays a track at the title [?] |

The dungeon music (B244h) starts with the game, on a level change (from the script handler 154C0h), after a special scene, and on leaving
the camp. The music switch is 3D3CCh; turning it off stops the CD. [V] DOS has AdLib music only in the intro and character generation, and
an ambient sound on levels 1–3.

**Sound effects** [V]:
- **The DOS calls survive:** `PlaySound` is 29D18h and 29D9Ah, and `PlaySoundAtCell` is 29D30h. The cell version's volume falls off within
  4 cells (table 45B8Ch), not DOS's 16.
- **Each frame one pending effect is sent to the main CPU:** 29E7Ah maps the DOS sound number through the byte table 45B9Ah to an effect
  in FMSE, copies it to Word RAM and sends a command.
- **The main 68000 plays the effects itself** on the YM2612 and the PSG (FFDCE2h–FFDDB8h). No Z80 code is loaded; FMSE is effect data
  (140 entries, 4D00h bytes), not a sound driver.
- **Sounds the map drops:** sound 20 (DOS's character-generation music) is replaced by track 8, and sound 30 (the ambient noise of
  levels 1–3) maps to nothing [I: no ambient sound]. Sound 22 (a character's death) maps to nothing too: the damage routine (2352Eh)
  instead plays a **PCM death cry**, one of two samples, perhaps chosen by sex [I], when hit points fall below −9.
- **The PCM chip:** PCM (64 KB) is loaded into the RF5C164's wave RAM at boot and holds 8 samples. Only the death cry was found using it;
  samples 3–8 have no caller found [I].
- **The effect switch** is 3D3CEh.

## Cutscenes and voices

**VISUAL** is 56 scene slots, numbered 1–38h. [V]
- **Size:** each slot is 3C000h bytes, except 35h (34000h) and 36h (24000h), from table 42B98h.
- **Loading:** a scene is loaded to 80000h, the Word RAM.
- **Script:** each scene runs a script of (length, tick, opcode, arguments) records, through 17260h and the 40 handlers (opcodes 0 to
  27h) at 42AF4h to 42B93h. The format is under *The art's formats* below.
  - **Opcode 24h** seeks the scene's voice track and holds it paused.
  - **Opcode 1Eh** releases it at a scripted tick, so the voice keeps step with the animation.
- **Filler:** slots 17, 26, 29–31 and 45–52 are copies of scene 3.

| Scene | When | Voice track |
|---|---|---|
| 35h, then 36h | The intro, on starting a new or default party (A6F8h): 17024h runs 35h's script after 120 frames and, unless it is skipped, copies 36h's data back from 4B000h to the Word RAM and runs 36h (the cave-in) | 9 |
| 1–28 (most) | The NPC meetings and the special scenes (below) | 13–37, 55, 56 (table 42C78h) |
| 32–43 | The six bones NPCs raised by the clerics on level 4: each one's offer to join (20h+2n) and refusal (21h+2n) [I for which is which] | 38–54 |
| 37h | The ending after the final event (event 9, 27220h) | music 2 |
| 38h | The ending after killing monster type 21, as in DOS (1CF94h) | music 2 |

- **The two endings** end in the staff credits (2850Ch) and then the "Search results" screen (below), in the order 28F78h calls them
  (2850Ch's endless loop in Ghidra's output is its removed blocks). [V]
- **CREDIT** (250 KB, 9 compressed screens) is the logo sequence before the title (A9AEh). No CD track plays during it. [V]
- **WARNING** (4.6 MB) is named nowhere in the code [V]: padding [I].
- **A hidden scene viewer:** at the title, Left Right Left Right C C C (codes at 405B8h, read by BC22h) opens 16ED4h, which plays any scene
  by number with its voice. [V for the call, I for the button order] A B A B A A A shows the credits.
- **DOS's equivalents:**
  - **Intro:** INTRO.EXE, with AdLib music and no voice.
  - **Ending:** a short animation (`EndingAnimation`, panel 9) or the kill of type 21, then the text of `WinnerPanel`.

## The art's formats

`Tools/segacd_art.py` reads all of them and draws CREDIT's screens, MAP's pictures and VISUAL's scenes (a scene's first frame, or its
frames played from its script) into the git-ignored `Work/segacd/`. [V unless marked]

**The decompressor** (9FCCh, the block, and A1C8h, the decoder), CREDIT's and MAP's; VISUAL is not compressed.
- A block: a little-endian word (the code's length + 2, never read), the code's length (little-endian), the code.
- A code's first byte b:
  - below 80h: a copy from the output, offset = b << 4 | n >> 4 (11 bits, n the next byte), (n & 0Fh) + 2 bytes; zeros while the source
    lies before the output's start. QUIRK (A2B4h, `lea -$800(a2),a2`): when the count is above the offset, the copy takes `offset` bytes,
    then the rest from 800h bytes before where it started, which is not an LZ77 overlap; the pictures come out clean with it.
  - 80h to BFh: (b & 3Fh) + 1 literal bytes.
  - C0h to FFh: a fill: n = b & 7, or (b & 7) << 8 | the next byte when bit 5 is set; a pattern of ((b >> 3) & 3) + 1 bytes follows,
    written n + 2 times.
- CREDIT's 9 screens unpack to 8C00h each and MAP's 13 pictures to 2420h each, their DMA lengths.

**The screen** (MPROG FF1966h, its registers at FF3F44h): plane A at C000h, B at E000h, the window at F000h, planes 64 × 64 cells, H40;
the sprites at DC00h, the horizontal scroll at D800h. The main CPU's display list (FF5E42h, opcodes 0 to 2Eh) writes name-table rectangles
(4 by rows, 0Eh by columns, 5 one entry), DMAs (0Ah), palettes (1: a line from MPROG's palette table at FF4E2Ch; 14h: eight palettes from
the Word RAM into its entries 1Fh to 26h, colour 0 cleared), sprites (13h), scrolls (18h, 19h) and registers (29h, 2Ah). Each palette
line fades by a level from -8 to +8 added to each 3-bit component (FF209Ch).

**CREDIT** (A9AEh): ten offsets, entries 0 to 8 compressed (9 is 0); a screen is 320 × 224, 1120 tiles row by row DMA'd to tile 1 on a
name table counting from 1, palette line 0 from the table entry the word at 404B6h + 2n names. A9AEh shows screens 1 to 7 with an
interlaced slide-in (AE0Ch), then 8, the title card; 0 is never shown.

**MAP** (289B6h, 28BB8h): a picture on a VDP plane, not the graphics ASIC. Twenty offsets:
- entries 0 and 1, one uncompressed block of 5500h bytes DMA'd to tile 1: three one-tile marker sprites (tiles 1 to 3), then the
  parchment, 26 × 26 tiles from tile 4 on plane B at cell (3, 0), palette 37h;
- entry 2 the picture of a map not found, entries 3 to 14 levels 1 to 12: each 17 × 17 tiles (136 × 136 pixels) DMA'd to tile 2A8h, on
  plane A at cell (5, 6), palette 38h, colour 0 clear over the parchment.
- A level's cell (x, y) is the picture's pixel (8 + 4x, 8 + 4y), the screen's (48 + 4x, 56 + 4y), as the markers' x * 4 + 30h,
  y * 4 + 38h. Level 1's picture's open cells match LEVEL1.MAZ's (cell = y * 32 + x). What its coloured dots stand for is [?].

**VISUAL**: slot n's size is the long at 42B94h + 4n (entry 0 is 0), its offset the sum of those before it; 43 scenes differ, the rest
are copies. A scene starts with four offsets from its start:
- +0 the palettes (2 to 11 of them; opcode 14h copies eight into the table's entries 1Fh to 26h);
- +4 the cels, 8 bytes each to a word FFFFh: an offset from +8, the width and the height in tiles;
- +8 the cels' tiles, row by row (a sprite reads them by columns, as the hardware does);
- +C the script: records of words (length in bytes, tick, opcode, arguments), a length of 0 ending it. 17260h runs every record whose
  tick the timer has reached, the timer being SP's word 763Eh counted by the level-2 interrupt, 60 a second [I], in order: a fade that
  waits (0Ah to 0Dh, 19h) holds the records after it, those of its own tick too, until it ends, as the main CPU's wait is inside the
  record's routine [I]. The intro relies on it: its 0Bh at tick 900 fades the picture out, and the records of the same tick then put up
  the next picture and its palettes while the screen is black (run in the same frame, the next picture showed through the fade-out).
- At a scene's start (1735Ch, 17024h) lines 0 and 1 take the scene's first two palettes and line 3 MPROG's 1Eh (the subtitles); the
  window shows from line 144 (184 for 35h and 36h), the subtitle box 38 × 6 tiles from tile 51Ch at row 20 (22 for the intro).

The script's opcodes. A cel is one of the 12h-byte slots at 39ED0h:
- **00** defines cel i (flag, tile, x, y, and the plane for a name table or the size for a sprite); tile -1 is the previous cel's tile
  plus its width × height, -2 the previous cel's tile; the flag is written and never read. **01** writes the cel's name table, **02** DMAs
  its tiles to (tile & 7FFh) × 32, **03**, **04**, **05** the display list's 4, 0Eh and 5 given whole. **06** does nothing.
- **07** a sprite at the cel's x × 8, y × 8, **08** hides one, **12h** a sprite of a cel's tile at a given x, y, **17h** a sprite given
  whole, **1Ah** hides all, **1Bh**, **1Ch** move a group of sprites to a place or by a step, **1Dh** changes a sprite's tile and moves it.
- **09** a Japanese subtitle, **25h** an English one (Shift-JIS; the language flag at 36978h picks).
- **0A** fades every line in (to 0), **0B** out (to -8), **0C** in, **0D** to white (+8), a step every argument frames, the script held
  until the fade ends; **11h** fades one line without waiting (line 4 a palette-mixing mode, 5 and 6 flags); **19h** waits for the fades;
  **0E** puts the scene's palette b in line a; **26h** reloads the palettes from the scene's palette n.
- **0F**, **10h** the vertical and horizontal scroll of planes A and B: a target, a step and a delay (the VBlank moves it by the step
  every delay frames; delay 0 jumps, FF1B5Ah).
- **13h** the main CPU's command 6 (a name table from a list); **14h**, **15h**, **16h** DMA, name tables and sprites for a run of cels;
  **18h** a cel's name table at a given x, y.
- **1Eh** starts the voice (BIOS 04h, PAUSEOFF [I]); **24h** seeks the voice, the track the word at 42C78h + 2 × the argument (BIOS 19h,
  MSC_SEEK1, paused), waits for it and sets the timer to 0; **23h** fades the CD out (BIOS 86h, d1 = 5 [I]).
- **1Fh** twinkles: five random sprites every five frames (1805Eh). **20h** defines a talking frame (frame, cel, 0 a name table or else a
  DMA; frame 100 sets the set of sequences), **21h** the mouth's random animation on or off (the sequences at 42CF0h, (frame, hold)
  pairs, 18126h). **22h** a zoom drawn by the graphics ASIC, 90 frames rendered to 86A00h and DMA'd to VRAM 2AA0h. **27h** a sound
  effect through 29D9Ah [I].

## NPC meetings

The special events keep DOS's panel numbers: 271BCh is DOS's `CharOverlay` (ovl5:1A82). Cases 0–7 are the NPC meetings. [V]

- **Each case plays its scenes** through 17024h, and its menu loops: `do { play(scene); choice = menu() } while (choice == Once more)`. The
  menus come from 27596h, 28302h, 2780Ah, 27DFAh, 27E9Eh and 27FF6h. [V]
- **The menu choices are DOS's,** plus **Yes** and **Once more** (44CA4h–44E56h). [V]
- **The NPCs** are the same nine, with the same abilities, hit points, race, class, alignment, levels and experience as DOS: Anya,
  Beohram, Kirath, Ileria, Tyrra, Tod Uphill, Taghor, Dohrum, Keirgar. Their records are at 44428h, 240 bytes each against DOS's 243, with
  the name at +2. [V]
- **The flags they use** are DOS's game flags (18 and 27). [V]
- **Case 10, DOS's find-the-word copy protection, is skipped** (`if (param_1 != 10)`), and the scripts of levels 1 and 6 drop the
  `OVERLAY 0A` instruction that calls it. [V]
- **DOS** shows the text of TEXT.DAT over a portrait, with no voice and no replay.

## The map

**The map items.** The game adds 16 item records (448–463) to ITEMDAT's 448 (the loader 10488h copies them from 41840h). [V]
- **Records 448–459** are one **Map** per level: name 97 "Map", type 36, level and value 1–12. Each lies on a fixed cell, for example
  level 1's at cell 839, level 5's at 42 and level 12's at 670.
- **Records 460–463** are four extra Cure Poison potions on level 4.
- **Renames:** the same loader renames items 22, 27, 28, 29 and 59 from "Scroll" to "Letter" (name 96). The name table is DOS's 95 names
  plus "", "Letter" and "Map".
- **The item array** has 519 slots, against DOS's 500.

**Picking one up.** The floor pickup (15A06h) checks the name 97. On a match it removes the item from the floor without putting it in the
hand, sets bit *level* of the found-maps mask 3D3BCh, plays a sound and prints "Obtained map of this level!" (42942h). [V] No script is
involved.

**The map screen** loads the file MAP (289B6h) and draws one whole picture (28BB8h) [V]:
- **Its content:** the level's picture (12 of them, about 1.2 KB each) when that map has been found, otherwise a blank one.
- **The party** blinks on it at 4 pixels a cell (2883Ch), when the floor shown is the current one.
- **The map item's place** is marked on a floor whose map is not yet found.
- **No per-cell record:** nothing per cell is set while walking or read while drawing, so the picture shows the whole level once found.
- **Items, doors and stairs** appear only as the artist drew them [I].
- **Browsing:** Upper / Lower (44EB4h) steps through all 12 floors ("Floor1"–"Floor12"), found or not.
- **Opening it:** from a button on the play screen (15F10h) [I].

## Controls

**The hardware.** [V]
- **Port 1** takes a 3- or 6-button pad: MPROG FF33C6h detects which at boot, and FF197Ah reads it each frame.
- **Port 2** takes the **Sega Mega Mouse**, read each frame by its handshake (FF2424h, FF30C8h). FF24A4h applies an acceleration table of
  5 speeds.
- **No keyboard** and no other device.
- **The pointer:** the main CPU moves a pointer (FF597Ah) with the D-pad (FF23BEh, diagonals included). Its 5 speeds are 1, 2, 2, 2 and 3
  pixels a frame, or 4, 4, 5, 6 and 7 with C held. The mouse moves the same pointer.
- **Passing the input:** the vertical blank handler (FF19BAh) writes the pointer, the pad and the buttons to A1201Ch–A1201Fh, then raises
  the sub CPU's interrupt.

**The buttons.** SPROG turns presses into events (974Eh, 97C0h), a ring of 64 events (x, y, button) like DOS's mouse and key events. [V]
- **A** is the left click and **B** the right; the mouse's two buttons arrive as A and B.
- **The click regions** are DOS's node records (id, x, y, width, height, routine, argument) with a new mask of the buttons each accepts.
  The hit test is 29FA4h. X, Y and Z are never region buttons.
- **D-pad** (16CB4h), when it walks:
  - up is forward, down is back, left and right turn;
  - **with Y held, left and right strafe**.
- **The hands** (16270h): A takes or swaps the item and B uses it or attacks, as DOS's left and right clicks do.
- **A name** with B starts swapping members, as in DOS.
- **Camp** is the button at (289,177).

**The control mode** (3D3BEh, an option) [V]:

| Mode | The D-pad | Walking |
|---|---|---|
| 0 | Moves the pointer | While Start, Y or Z is held |
| 1 | Start switches it between pointer and walking (3D3D2h) | When switched |
| 2 ("snap") | Jumps the pointer to the nearest button in that direction (2A442h); C jumps it to the first hand when a monster is near, otherwise to the view's centre; after an attack it moves to the next member's hand (2A73Ah) | While Start, Y or Z is held |

DOS uses the mouse and the keyboard: the keypad moves, F1–F6 attack, and keys open the inventory, camp and so on. The Sega CD routes
everything through the pointer, except walking.

## The screen

- **The display** is 320 × 224. The play screen keeps DOS's 320 × 200 layout below an 8-line band: the hit test subtracts 8 from y. [V]
- **The 3D view** is 176 × 120 at (0,8), with DOS's floor, throw and centre regions. [V]
- **The panels:**
  - six 63 × 50 member panels at x 184/256, y 2/58/114;
  - DOS's six movement arrows at (8–69, 128–164);
  - an inventory of 27 boxes with previous and next buttons;
  - a spell panel (tabs and six rows). [V]
- **The art** (PLAYFLD, CGBUTTON, FONT8SH, FONTK12) is VDP tiles, not DOS's 320 × 200 pictures [I]. The walls (`L1`–`L12`'s other
  sections, VISUAL) are redrawn.

## Saving

**Five slots** (3698Ch, filled by D17Eh). [V]
- **Slot 0** is a file `EOB_DATA_01` in the console's internal backup RAM (the sub CPU's BRAM calls, `jsr $5F16`: init, status, search,
  read, write, delete, verify).
- **Slots 1–4** are `EOB_DATA_02`–`05` on a RAM cartridge, written by the main CPU (`jsr $FFFDAE`, MPROG FF2558h–FF25E6h) [V; I that
  this is the cartridge's driver].
- **A save** takes 125 blocks (8,000 bytes), which is about the whole internal RAM. "Save area not available" appears when no slot can
  hold one.
- **Loading at the title** lists the slots when a cartridge is present, and otherwise reads slot 0.

**The format** (F91Ch) [V]:
- byte 0 is a version (88h) and byte 1 a checksum ("Wrong save data version." otherwise);
- then a header of 60h bytes (3D378h), the six 240-byte characters, and blocks of 60h, 4E2h, A23h (packed, unpacked by FF9Ch) and 9D8h.

The header carries the options (control mode, speeds, music, effects, walking), and loading restores them. DOS writes one EOBDATA.SAV of
33,101 bytes with no version or check.

## The title, character generation, the camp

**The title menu** (B304h) offers Load, New party and **Start a default party**, which takes the place of DOS's Exit to DOS. [V]

**The default party** (1B862h, the records at 434FAh) is four ready-made characters [V]:

| Name | Race | Class | Alignment | STR INT WIS DEX CON CHA | AC | HP |
|---|---|---|---|---|---|---|
| FIGHTER | human male | fighter | neutral good | 18 14 15 18 14 16 | 6 | 30 |
| THIEF | gnome female | fighter/thief | true neutral | 16 16 14 16 15 10 | 8 | 16 |
| MAGE | elf male | mage | lawful evil | 13 17 13 14 15 12 | 10 | 15 |
| CLERIC | half-elf female | cleric | neutral good | 14 18 17 13 14 16 | 10 | 22 |

**Character generation** keeps DOS's flow (race, class, alignment, abilities) and its rules. [V]
- **Name entry** uses an on-screen grid (19278h): upper case, lower case, NEXT, BS and END.
- **Names hold at most 7 characters**, against DOS's 10.
- A converter for half-width kana (1A9EEh) is left over from a Japanese version.

**The camp** (C57Ch) is one screen of 8 buttons and Exit [V]:
- the buttons are Rest, Memorize, Pray, Scribe, Options, Save, Load and Drop;
- DOS has three menus (Camp, Game Options, Preferences) and a Quit, which the Sega CD lacks.

Resting follows DOS's CampLoop, with DOS's questions and the warning "Your party needs to rest to gain spells". [V]

**The options** (40AC6h) [V; the labels are graphics, so I]:
- pad or mouse, each with 5 speeds;
- music on or off, effects on or off;
- the control mode.

## The game data against DOS

| Data | Against DOS |
|---|---|
| Mazes | Each `Ln` file is a table of 9 big-endian section offsets. Section 6 is `LEVELn.MAZ`, **identical** for all 12 levels. Section 4 has the size of the wall set's `.DAT`, but different bytes. The rest is Sega art. [V] |
| Level scripts | Section 7 is `LEVELn.INF` in DOS's little-endian layout, padded to 7,600 bytes. Its header, its 30 monster placements and its wall records are byte-identical; the two monster speed periods are recoded as an index (35, 25, 15 → 0, 1, 2). All 12 scripts match DOS instruction for instruction, with these exceptions [V]: <br>• levels 1 and 6 drop `OVERLAY 0A` (the copy protection); <br>• sound numbers are renumbered (4Fh → 7Ch/7Dh, 0Eh → 85h); <br>• typos are fixed ("veritcal", "gaultlet", "dwarvish" → "dwarven"), and "hives" becomes "hive" |
| Items | ITEMDAT's 448 records are ITEM.DAT's (big-endian), and its types are ITEMTYPE.DAT's 57. The names are DOS's ("Mouse Pointer", "'Drow Cleaver'" and "'Night Stalker'" included). The additions are the maps and potions above. [V] |
| Monsters | The type table at 48004h is 22 rows of 28 bytes (DOS: 27, with the undead byte and the experience moved). Every value matches except **the mind flayer's attack, 5d8 against DOS's 5d20**. [V] |
| Spells | Both lists match EOB.EXE's. [V] |
| Characters | A 240-byte record with DOS's offsets up to +22h, then an **arrow count** at +24h (levels at +25h, experience at +28h). The quiver appears to be kept as a count. [V for the field, I for its use] |

## The ending and the Beholder Bonus

Both versions keep DOS's 12 "special quests": each level's script sets game flag N for level N's quest (3D3B4h holds the flags). DOS's
`WinnerPanel` (ovl5:160A) prints its congratulations and a password when all twelve are set. [V]

The Sega CD's ending (28F78h, then 29466h) shows **"Search results"**, which DOS does not have [V]:
- the play time;
- the enemies killed (3D3CAh);
- the steps taken (3D3C6h);
- the arrows the party carries;
- the maps found, out of 12;
- the special searches, out of 12.

With all 12 quests done it prints the Beholder Bonus lines and a **6-letter code**, but no names: the string drawn in their place is
empty. [V]
- **Letters 1–5:** `alphabet[(hit points of party member k + {0,13,3,7,0}[k]) & 31]`, from members 0–4.
- **Letter 6:** a check letter, from the sum of the other five.
- **The alphabet:** "A15BZFQ3CDXYEKNM279GHIUSJLR84P6T" (45278h).
- **DOS instead:** prints `Password: %04x`, from the characters of the names.

## For the port

Nothing here changes the port, which follows DOS. A few of these could be added as options, if the owner wants them; none is planned:
- the map items and their whole-level map;
- music in the dungeon, from the owner's own disc;
- strafing with a modifier;
- the "Search results" screen.

The Sega CD's mind flayer damage (5d8) and its dropped copy protection are differences, not DOS bugs, so they don't belong in
`../../../Docs/Bug-Fixes.md`.
