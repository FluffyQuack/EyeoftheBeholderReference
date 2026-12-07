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
