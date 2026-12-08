# Eye of the Beholder — scenarios

The scenarios the port's play checks run (`../../../Docs/Port-Plan.md`, *Verification*, *The working rule* 5): each a drive file in the
framework's format (`Framework/Source/Port/Port-Drive.h`: keys by name, `hold:`/`release:`, `ticks:N` in the game's 18.2 Hz ticks,
`wait:MS`, `shot:NAME`, `quit`), played by the port with `-eobdrive` and, for comparison, by hand in the original under DOSBox. With
loose fidelity (`Clone_Decisions.md` row 2) the comparison is by screenshots and by eye; step 19 would turn them into traces.

## 1. The list (R3, 2026-12-07)

Written as drive files (`../Vectors/Scenarios/<name>.txt`) when the step that first plays them is reached: the port's drive file and its
key names exist from step 1, and a scenario's keys can only be checked against a port that reaches its screens. Written so far (2026-12-07, the port's
step 14): `title`, `new_party`, `walk_level1`, `items`, `fight`, `spell`, `camp`, `save_load`, `owner_save`, `intro`, `panels`, `panels_item` and `panels_letter`. A drive file plays alone, so a scenario that starts from another begins with that one's
commands; the pointer's commands (`mouse:X,Y`, `click:X,Y`, `rclick:X,Y`, in the game's 320 × 200 pixels) came with step 8.

| Scenario | From | What it does | What it checks | Step |
|---|---|---|---|---|
| `title` | the start | the title picture and the menu, each entry highlighted | the title menu | 6 |
| `new_party` | `title` | START A NEW PARTY; four characters made with fixed choices (race, class, alignment, portrait, name), rolls kept; PLAY | character generation, the play screen's first frame | 6 |
| `walk_level1` | `new_party` | on level 1 from the start cell (490, facing north): steps forward, back and sideways, turns both ways, a blocked step into a wall ("You can't go that way."), the first door (cell 1AEh) opened by its lever (on the wall at 1ADh, reached from 1CDh) and walked through | movement, `MoveParty`'s scripts, doors, wall clicks | 8 |
| `items` | `new_party` | at the start (1EAh), one of the two rocks at the party's feet picked up ("Rock taken."), put in a backpack slot of the first member's inventory and taken out, dropped in the cell ahead (facing east) and picked up, thrown at the wall to the west (a throw at the cave-in ahead is taken by its wall instead: "Fallen rocks block the way."), picked up again at the party's feet, put in the off hand; the character sheet opened | items, the inventory, throwing | 9 |
| `fight` | `walk_level1` | the first kobold met beyond the first door (1AEh): it swings at the party a while (a hit taken), then both hands of the front rank strike until it dies | monsters, combat, the hit flash | 10 |
| `spell` | `title` | a party made with a mage (B) and a cleric (C); at the camp two Magic Missiles memorised, Bless and Cure Light Wounds prayed for, the party rested ("C gained Bless.", "B memorized Magic Missile.", "All characters are fully rested."); Magic Missile cast from B's spell book at the cave-in ahead, Cure Light Wounds from C's holy symbol on A | the camp, memorising and praying, resting, the spell panel, casting, a target picked | 11 |
| `camp` | `title` | the same party; the camp's Preferences (bar graphs off), Game Options, Drop Character refused ("You cannot have less than four characters."), Load Game's Yes/No box answered No, Exit | the camp's menus, their keys, the boxes | 11 |
| `save_load` | `new_party` | two steps; saved at the camp ("Game saved."), a turn, loaded at the camp (facing as saved), Quit Game | `EOBDATA.SAV` written and read in the original's format; the camp's Game Options | 12 |
| `stairs` | a saved game on level 1 by the stairs | down to level 2 and back | level loading, the level states | 7, 8 |
| `owner_save` | the saved game in `Data/EOB/` (the owner's own, or `save_load`'s) | LOAD GAME IN PROGRESS from the title menu; a turn, a step, the camp opened and left | an existing save loads, its faces (OUTTAKE's for the characters who joined) | 12 |
| `intro` | the start, with `-eobintro` (a driven run skips the intro without it) | the Westwood card; a key (its wait ends, the AND card comes); ESC among the cards; the title menu | the intro's skip rules (whitepaper 5.15.2): a key ends one wait, ESC the rest, the running card finishing first; in the original, the oracle's `intro-skip` session | 14 |
| `panels` | `new_party`, with `-eobstart:4:190:2` (level 4, north of the injured dwarf, facing south) | a step into 1B0h; Talk (its MORE box), Tend his wounds, the long answer over a MORE box, yes; the play screen | overlay 5's encounter panel: the OUTTAKE figure, TEXT.DAT's messages, the menus by mouse, the scroll hook's MORE, Taghor joining (his face, his record's 3 of 58 hit points) | 14 |
| `panels_item` | `new_party`, with `-eobstart:5:14F:1` (level 5, Armun's cell, facing east) | a step east and back into 14Fh; by Enter: Hear proposal over four MORE boxes, Help him, the gift, Dohrum's question, yes | the item panel: the first entry confirmed by key, the items laid on the floor, Dohrum joining | 14 |
| `default_party` | the start, with the Sega CD's files installed (`SegaCD.md`) | START A DEFAULT PARTY, the title menu's third entry; the play screen; the first member's inventory | the Sega CD's default party (the port's `SegaCD-Plan.md`, S3): its four characters, their faces and DOS's starting items | 18g |
| `scenes_meeting` | `new_party`, with `-eobstart:4:190:2 -eobscenes` and the Sega CD's files | the Sega CD's intro (35h) shot and skipped; a step into the injured dwarf's cell: scene 8 and the menu, Talk (scene 1, skipped; DOS's text and MORE), scene 8 again, Tend his wounds (scene 0Ch, then the offer's Yes, No and Once more), Once more (0Ch again), Yes (scene 17h, then Next and Once more), Next: Taghor joins | the port's cutscenes in the game (`SegaCD-Plan.md`, S8): the intro's place, a scene for each message, Once more and Next | 18g |
| `map_sega` | `new_party`, with `-eobstart:1:367:0 -eobmap:sega` and the Sega CD's files | level 1's map item seen ahead (`shot:ahead`), stepped onto, taken by a click on its quarter (`shot:taken`, "Obtained map of this level!"); M opens the Sega CD's map (`shot:segamap`), Lower (floor 2, not found: the item's place marked), Exit | the port's Sega CD map (`SegaCD-Plan.md`, S4): the item in the view, the pickup, the map screen | 18g |
| `map_explorer` | `new_party` | level 1's first corridor and the first door (as `walk_level1`); M opens the explorer's map (`shot:map`); a note written ("Lever"), a stroke drawn in red with the right button held (`hold:0x02`); zoomed in, level 2 shown (not yet explored), back; M shuts it | the port's explorer's map (`SegaCD-Plan.md`, S5): what the view saw drawn, the marks, the floors, the play screen after it | 18g |
| `panels_letter` | `new_party` | the Commission and Letter of Marque taken from the first member's pack (slot 2) into the off hand, the inventory closed, the hand right-clicked; its two pages read by Enter | `UseItemPanel`: TEXT.DAT's message 46 in the view, the view's MORE box, the play screen restored | 14 |

Each check of the plan's *additions change nothing* rule (step 16) plays its scenarios twice, with the Classic view and 0 ms animations
and with the 3D view and 200 ms ones, and compares the port's state digests at every game tick.
