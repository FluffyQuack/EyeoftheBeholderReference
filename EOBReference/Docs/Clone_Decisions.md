# Eye of the Beholder — clone decisions

**Not an owner.** Every question where the port might deliberately differ from the original, or where the original leaves a choice open,
in one table: what the original does (with a link to the document that owns the fact), a recommendation, and the owner's decision. Rows
are added as the reference finds them, and each is raised with the owner before the port step it gates.

Rows 1 to 17 are the plan's (`../../../Docs/Port-Plan.md`, *Decided* and *Step 0*), decided 2026-12-07. Later rows are the reference's
and the port's findings. A bug of the original's that the port fixes (row 13) is listed in the port's `Docs/Bug-Fixes.md`, not here.

| # | Question | What the original does | Recommendation | Decided |
|---|---|---|---|---|
| 1 | The base version | Steam's and GOG's install is v1.7 (`EOB.EXE` with GOG's one-byte crack); eob-decomp targets the 1.9 fan patch, whose code is the same (`GameLayout.md` §2) | v1.7 | **Decided 2026-12-07**: v1.7 first; the 1.9 patch's files recognised and played later |
| 2 | Fidelity | — | — | **Decided 2026-12-07**: loose: a reimplementation that plays as the original does, not a byte-level match; matching at run time is the plan's optional step 19 |
| 3 | The order of the work | — | — | **Decided 2026-12-07**: the 3D level viewer first; then the game with the original's view; then the 3D view and the animations in the game |
| 4 | The level viewer | — | — | **Decided 2026-12-07**: stays a feature of the finished port |
| 5 | Art the original lacks for 3D (floor, ceiling, side-only decorations) | The original draws the floor and ceiling as one perspective picture, mirrored every other step (whitepaper 5.12.4) | Derived first | **Decided 2026-12-07**: derived from the original's pixels first; new drawings only where that looks bad |
| 6 | The copy protection | The manual look-up in overlay 5; GOG's crack skips it (`GameLayout.md` §2) | Skipped | **Decided 2026-12-07**: skipped |
| 7 | How the blocking code runs | Nested loops that wait (menus, camp, message boxes, `WaitTicks`) | A fiber | **Decided 2026-12-07**: a fiber, after Alone in the Dark's `AITD-Task` |
| 8 | Graphics modes | VGA (MCGA.OVL), EGA, CGA and Tandy, with their own art (`.VCN`/`.VMP` against `.ECN`/`.EMP`, `.CPS` against `.EGA`) (whitepaper 5.12.13, 5.13.11) | VGA; the others as options | **Decided 2026-12-07**: VGA; EGA, Tandy and CGA as options are an optional goal (plan step 20), after Prince's video modes |
| 9 | Sound | AdLib, PC speaker, Tandy (whitepaper 5.14) | AdLib through `ymfm` | **Decided 2026-12-07**: AdLib through `ymfm`'s OPL2 and the digitised samples; the PC speaker as an option, after Prince's `P_PlaySpeaker`; Tandy not ported |
| 10 | The default view | The pictures of the original's view | 3D, Classic as an option | **Decided 2026-12-07**: as recommended |
| 11 | Movement and rotation | Instant steps and 90° turns (whitepaper 5.4.1) | Animated | **Decided 2026-12-07**: about 200 ms a step and a turn, eased, adjustable (0 the original's instant steps); one key queued; a camera bump on a blocked step; the game clock stopped during the animation; `MoveParty` run at its end |
| 12 | How far the 3D view shows | Three rows ahead (whitepaper 5.12.2) | The original's three rows, with fog | **Decided 2026-12-07**: unlimited by default; distance fog as an option |
| 13 | The original's bugs | — | Crashes fixed, quirks kept | **Decided 2026-12-07**: fixed freely, gameplay bugs included, each recorded in the port's `Docs/Bug-Fixes.md`; a toggle back only where the owner asks |
| 14 | Render-side smoothing of monsters, doors and missiles | Monsters move a cell at a time, doors in five steps, missiles cell by cell | On | **Decided 2026-12-07**: on by default, with an option |
| 15 | Names | — | Prefix `EOB`, `Reference/EOBReference/` | **Decided 2026-12-07**: as recommended |
| 16 | Saves | `EOBDATA.SAV` and `LEVELS.TMP` in the game's folder (whitepaper 5.11) | The original's formats | **Decided 2026-12-07**: the original's formats, converted to and from the port's structs; kept in the port's data folder |
| 17 | The 3D view's resolution; the game's files | — | The window's resolution with nearest filtering; the files copied by the install tool | **Decided 2026-12-07**: as recommended; the install tool copies pristine or modded files into `final/Data/EOB/`, naming them by hash; finding the install by itself is a late addition |
