# Eye of the Beholder — reference

The facts *Eye of the Beholder* (Westwood Associates for SSI, 1991, DOS) needs for its reimplementation on the Fluffy Framework. The
port's plan is `../../../Docs/Port-Plan.md`; its phase R (R0 to R3) is this workspace's first job.

This reference does not start from nothing. **eob-decomp** is a matching decompilation of all three of the game's programs, every function
and global named, with a whitepaper that explains each system and cites its evidence. Its one-time copy is `../eob-decomp/`
([`eob-decomp_Import.md`](./eob-decomp_Import.md)), read and never edited. The port is a reimplementation with loose fidelity
(`Clone_Decisions.md` row 2): it is written from eob-decomp's code and whitepaper and plays as the original does, so this reference is
lighter than the other games': no oracle (that is the plan's optional step 19), but the files, the formats, the art and the view's
geometry, which the port's tests read.

This file is the index: which document is authoritative for what, and how far each has got. **The whitepaper**
(`../eob-decomp/docs/design/WHITEPAPER.md`, cited as "whitepaper 5.12.4") owns the game's rules; a document here owns a fact only where
it adds to or corrects the whitepaper.

## Which document owns what

| Document | Owns | State |
| --- | --- | --- |
| [`eob-decomp_Import.md`](./eob-decomp_Import.md) | The copy of eob-decomp: its commit, what was taken and left out, the rule that it is not edited, which game it describes | Done (R0) |
| [`GameLayout.md`](./GameLayout.md) | The install, the versions, the executable's layout, and every format's layout and reader | Done (R0–R2): §1–§3 the files, versions, executable; §4 the formats and their vectors |
| [`Tables.md`](./Tables.md) | The tables the port reads from `EOB.EXE`: where, how big, what, by step | The index done (R1); step 3's tables listed |
| [`Art.md`](./Art.md) | What each piece of art is: the `.VMP` rectangles of each wall set, the decorations' entries, the doors, the monsters' shapes, the items; the art questions of the 3D view | R2 done: the wall sets, the floor and ceiling, the decorations; doors and monsters listed, their rectangles when step 3 reads them |
| [`View.md`](./View.md) | The original view's geometry: each wall piece's screen rectangle at each slot, the floor, item and missile positions; the camera they imply | R2 done |
| [`Scenarios.md`](./Scenarios.md) | The scenarios (drive files) the port's play checks run | R3: the list; each drive file written at the step that first plays it |
| [`SegaCD.md`](./SegaCD.md) | How the Sega CD version (1994) differs from the DOS game: music, voices, cutscenes, the map, the controls, saving, the data; its disc and disassembly are in the git-ignored `../SegaCD/` | Done (2026-12-08) |
| [`FanPatch.md`](./FanPatch.md) | Every change the unofficial patch 1.9.2 makes against v1.7: the executable's strings and pool characters, the mazes of levels 1–4 and 9, `ITEM.DAT`; its regressions; which of it eob-decomp's data carries. Its files are in the git-ignored `../FanPatch/` | Done (2026-12-09) |
| [`Clone_Decisions.md`](./Clone_Decisions.md) | **Not an owner**: every deliberate-deviation question, with the owner's decision | Rows 1–17 decided 2026-12-07 |
| [`Session_Log.md`](./Session_Log.md) | The dated evidence trail, one entry per session | Current |

## Elsewhere in the repository

| Path | What |
| --- | --- |
| [`../../../Docs/Port-Plan.md`](../../../Docs/Port-Plan.md) | The plan: phase R, the steps |
| [`../../../Docs/Initial-Findings.md`](../../../Docs/Initial-Findings.md) | The survey the plan rests on |
| `../eob-decomp/` | The one-time copy of eob-decomp, read and never edited |
| `../Tools/` | The tools: `decomp_copy.py` (the copy's check), `install_data.py` (the game's files into the port), `install_segacd.py` (the Sega CD's files and CD audio into the port, `SegaCD.md`), `tables.py` (the executable's tables), `formats.py` (the formats' vectors; `--extract` every file), `art.py` (the art dumps), `segacd_art.py` (the Sega CD's art: CREDIT, MAP and VISUAL's scenes, `SegaCD.md`) |
| `../Vectors/` | What the tools write and the port's tests read: `decomp/files.csv`, `install/manifest.csv`, `segacd/manifest.csv`, `tables/tables.csv`, `formats/files.csv` |
| `../Work/` | What the tools write from the game's files (dumps, art): git-ignored, never committed |

## Running the checks

From `Reference/EOBReference/`:

```
py -3 Tools/decomp_copy.py
py -3 Tools/tables.py
py -3 Tools/formats.py
py -3 Tools/install_data.py "<the install>" --check
```
