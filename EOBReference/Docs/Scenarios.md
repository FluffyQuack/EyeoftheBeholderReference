# Eye of the Beholder — scenarios

The scenarios the port's play checks run (`../../../Docs/Port-Plan.md`, *Verification*, *The working rule* 5): each a drive file in the
framework's format (`Framework/Source/Port/Port-Drive.h`: keys by name, `hold:`/`release:`, `ticks:N` in the game's 18.2 Hz ticks,
`wait:MS`, `shot:NAME`, `quit`), played by the port with `-eobdrive` and, for comparison, by hand in the original under DOSBox. With
loose fidelity (`Clone_Decisions.md` row 2) the comparison is by screenshots and by eye; step 19 would turn them into traces.

## 1. The list (R3, 2026-12-07)

Written as drive files (`../Vectors/Scenarios/<name>.txt`) when the step that first plays them is reached: the port's drive file and its
key names exist from step 1, and a scenario's keys can only be checked against a port that reaches its screens. Written so far (2026-12-07, the port's
step 10): `title`, `new_party`, `walk_level1`, `items` and `fight`. A drive file plays alone, so a scenario that starts from another begins with that one's
commands; the pointer's commands (`mouse:X,Y`, `click:X,Y`, `rclick:X,Y`, in the game's 320 × 200 pixels) came with step 8.

| Scenario | From | What it does | What it checks | Step |
|---|---|---|---|---|
| `title` | the start | the title picture and the menu, each entry highlighted | the title menu | 6 |
| `new_party` | `title` | START A NEW PARTY; four characters made with fixed choices (race, class, alignment, portrait, name), rolls kept; PLAY | character generation, the play screen's first frame | 6 |
| `walk_level1` | `new_party` | on level 1 from the start cell (490, facing north): steps forward, back and sideways, turns both ways, a blocked step into a wall ("You can't go that way."), the first door (cell 1AEh) opened by its lever (on the wall at 1ADh, reached from 1CDh) and walked through | movement, `MoveParty`'s scripts, doors, wall clicks | 8 |
| `items` | `new_party` | at the start (1EAh), one of the two rocks at the party's feet picked up ("Rock taken."), put in a backpack slot of the first member's inventory and taken out, dropped in the cell ahead (facing east) and picked up, thrown at the wall to the west (a throw at the cave-in ahead is taken by its wall instead: "Fallen rocks block the way."), picked up again at the party's feet, put in the off hand; the character sheet opened | items, the inventory, throwing | 9 |
| `fight` | `walk_level1` | the first kobold met beyond the first door (1AEh): it swings at the party a while (a hit taken), then both hands of the front rank strike until it dies | monsters, combat, the hit flash | 10 |
| `spell` | a saved game with a mage and a cleric | a spell memorised at camp, rest, cast (Magic Missile; Cure Light Wounds) | the camp, resting, casting, the spell's animation | 11 |
| `save_load` | `walk_level1` | saved at the camp menu, the game quit, loaded from the title menu | `EOBDATA.SAV` and `LEVELS.TMP` | 12 |
| `stairs` | a saved game on level 1 by the stairs | down to level 2 and back | level loading, the level states | 7, 8 |
| `owner_save` | the owner's own `EOBDATA.SAV` | loaded; a few steps | an existing save loads | 12 |

Each check of the plan's *additions change nothing* rule (step 16) plays its scenarios twice, with the Classic view and 0 ms animations
and with the 3D view and 200 ms ones, and compares the port's state digests at every game tick.
