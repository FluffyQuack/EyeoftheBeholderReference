# The copy of eob-decomp

`../eob-decomp/` is a one-time copy of eob-decomp, the matching decompilation of *Eye of the Beholder*'s three programs, made for this
reference on 2026-12-07 (`../../../Docs/Port-Plan.md`, *Decided*: the port is a reimplementation written by hand, and eob-decomp is its
reference, never compiled into it).

## What was copied

* **Source**: eob-decomp, from the clone at `H:\projects\codework\others-github\eob-decomp`.
* **Commit**: `4bb11bbdd23bdd887da3e2444e0096be871f3140` (2026-12-03, "Merge docs/view-clip-comments: a door empties the corner slots
  (whitepaper 5.12.11) …"), with a clean working tree.
* **How**: `git archive` of that commit, of the paths below, so the copy is exactly the committed files: **538 of the commit's 874**.
* **Copied**: `src/` (the decompiled programs and drivers, `src/EOB.H`), `docs/` (the whitepaper `docs/design/WHITEPAPER.md`, the level
  maps `docs/maps/`, the process and reference documents), `re/` (`symbols.toml`, `globals.toml`, `datamap.toml`, `fields.toml`,
  `renames.toml`, `units.toml`, `inputs.toml`), `tools/` (the format readers in `tools/re/`, the oracle in `tools/oracle/`, the map
  generator, the matcher and the rest), `README.md` and `LICENSE`.
* **Left out** (336 files): `port/` and `ports/` (its own portable build and the Tandy DOS build: not a base for this port,
  `Initial-Findings.md` §4.2), `tests/` (its golden sessions and unit tests, recorded on the 1.9 files), `work/` (its agents' work
  records), and the repository's own files (`Makefile`, `pyproject.toml`, `uv.lock`, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`,
  `SECURITY.md`, `.github/`, `.gitignore`, `.gitattributes`, the empty `eob/` note).
* **The licence** (`../eob-decomp/LICENSE`): MIT for eob-decomp's own work (tools, documents, runtime); the decompiled program is derived
  from the game and the licence grants no rights in it. This repository is private, as the other games' references are.

`../Vectors/decomp/files.csv` lists every copied file with its SHA-1 (text files hashed with LF line endings). `../Tools/decomp_copy.py`
checks the copy against it: nothing missing, nothing added, nothing changed.

## The rule

The copy is **read, never edited**. A correction to eob-decomp's reading found by this project goes into `Reference-Corrections.md`
(made when the first one is found), not into the copy. Later upstream changes are not merged; a specific upstream fix is taken by a
recorded re-copy of the affected files, in its own session, with the list written again (`decomp_copy.py --write`) and a line added here.

## Which copy describes which game

eob-decomp targets the unofficial fan patch "1.9"; the port's base is v1.7 (`Clone_Decisions.md` row 1). The code is the same: the patch
changed 69 bytes of `EOB.EXE`'s DGROUP data and no code, plus `LEVEL1-4.MAZ`, `LEVEL9.MAZ` and `ITEM.DAT` (`GameLayout.md` §2). So every
address in the copy is v1.7's address, and every function v1.7's function; only some initial values and some level and item data differ.
