# Eye of the Beholder — game layout

The install, the versions and every format the port reads. §1 and §2 were moved here from the port's `Docs/Initial-Findings.md` §3
(R0, R1); the formats (§3 on) are written in R2 from the dumpers' output (`../Tools/formats.py`).

## 1. The install

Steam's *Forgotten Realms: The Archives – Collection One* and GOG's release hold the same files (`../Vectors/install/manifest.csv`).
The game is in `GAME\EYE\` of the install (Steam: `games\Eye of the Beholder ENG\GAME\EYE\`); the rest is a DOSBox set-up and the
All-Seeing Eye automap tool (`ASE\`).

| File | What it is | The port |
|---|---|---|
| `START.EXE` | the launcher: asks for graphics and sound, runs `INTRO.EXE` and `EOB.EXE` with the choices and the password "homie" (whitepaper 3.2) | not read |
| `INTRO.EXE` | the intro | read (the intro's tables, step 14) |
| `EOB.EXE` | the game: the title menu, character generation, the game, the ending | read: its tables (`Tables.md`) |
| `MCGA.OVL`, `EGA.OVL`, `CGA.OVL`, `TGA.OVL` | the four graphics drivers (whitepaper 2.5) | read where a driver's tables are needed (CGA's dither tables, step 20) |
| `EOBDATA1.PAK` – `EOBDATA6.PAK` | the data (§3) | read |
| `FONT6.FNT`, `FONT8.FNT` | the two fonts | read |
| `EYE.PAK` | the CD's install archive (PKWARE DCL), never read by the game; holds the pristine `EOB.EXE` | not read |
| `EOBDATA.SAV`, `LEVELS.TMP` | the saved game and its level states (whitepaper 5.11) | read and written |

`../Tools/install_data.py` copies what the port reads into its `final/Data/EOB/`, naming each file's version by hash; given the
install and a folder of pristine backups, it prefers the known (pristine) copy of each file (the owner's install has a graphics mod in
`GAME\EYE\` and the pristine PAKs in `GAME\EYE\back\`).

## 2. The versions

| Version | `EOB.EXE` SHA-1 | Notes |
|---|---|---|
| 1.7 (CD) | `f2bb352f…` | the original, recoverable from `EYE.PAK` |
| **1.7 (GOG and Steam)** | `61a22a94…` | the CD's with **one byte** changed: file offset `0x39C47`, `74`→`EB` (`jz`→`jmp`) in the copy-protection overlay. **The port's base** (`Clone_Decisions.md` row 1) |
| 1.9.2 (unofficial patch) | `5644c5cb…` | 69 bytes changed against the CD's v1.7 (70 against GOG's), **all in DGROUP data**: seven spell names ("M's Acid Arrow" → "Acid Arrow", "…Wnds", the hyphens) and the nine pool characters (`gCharPool`, DGROUP+`0x72A9` to `0x7A57`); **no code changes**; built on the CD's executable, so the copy-protection byte is the CD's (`74`) and the check is back on over GOG's or Steam's game. Every change: `FanPatch.md` |

The 1.9.2 patch also changes `LEVEL1-4.MAZ` and `LEVEL9.MAZ` ("restored blocked rooms") and `ITEM.DAT`, so `EOBDATA3.PAK`, `4` and `6`
differ from 1.7's; `EOBDATA1`, `2` and `5` are the same; `START.EXE` says "Version 1.9" (eob-decomp calls it `START1.EXE`). `INTRO.EXE`,
the four drivers and the fonts are the same in all three. Evidence: EOB64's `docs/01-sources-and-versions.md` §3 and
`docs/data/eob1_EOB.EXE_diffs.txt`, and the hashes checked against the owner's install (2026-12-07).

**So eob-decomp's code is v1.7's code**, function for function and address for address (`eob-decomp_Import.md`).

**But eob-decomp's data is 1.9.2's** where the patch changed it (found in step 2, 2026-12-07). Its pinned inputs
(`../eob-decomp/re/inputs.toml`) are the patched `EOBDATA3.PAK`, `EOBDATA4.PAK` and `EOBDATA6.PAK` (`EOBDATA6.PAK` 316,962 bytes, the
manifest's 1.9.2 row), so the whitepaper's figures for `ITEM.DAT` and the patched mazes are 1.9.2's. The executable agrees with v1.7's
files: its file table records `ITEM.DAT` at 9,601 bytes (whitepaper 3.4, which reads the mismatch as the table's). **v1.7's `ITEM.DAT`**
(9,601 bytes; counted with eob-decomp's `eobfmt.items`): **448 records and 95 names** (1.9.2: 432 and 98); **363 records on the maps**
(1.9.2: 350), by level 1 to 12: 14, 28, 38, 33, 28, 44, 38, 31, 41, 16, 23, 29 (1.9.2: 15, 26, 38, 30, 28, 45, 37, 30, 32, 17, 23, 29).
`ITEMTYPE.DAT` is 57 types in both. A number the whitepaper takes from `ITEM.DAT`, `LEVEL1-4.MAZ` or `LEVEL9.MAZ` is checked against
v1.7's file before the port relies on it.

## 3. The executable

`EOB.EXE` is an MZ executable (header `0x280` paragraphs, `0x2800` bytes) with a 201,552-byte load image, followed by Borland's VROOMM
overlay data ("FBOV", whitepaper 2.3). DGROUP is paragraph `212E` of the load module, so **`ds:XXXX` is file offset `0x23AE0 + XXXX`**
(checked: "M's Acid Arrow" at `ds:2A54`, file `0x26534`, as EOB64's diff places it). DGROUP's initialised data ends at `ds:8A56`; the rest
of it (the live records) is zeros in the file (whitepaper 3.4.1). `Tables.md` lists what the port reads from it.

## 4. The formats (R2)

The layouts are the whitepaper's 4.1 to 4.4 and eob-decomp's readers (`../eob-decomp/tools/re/pak.py`, `wwfmt.py`, `eobfmt.py`), which
`../Tools/formats.py` and `../Tools/art.py` use. `../Vectors/formats/files.csv` lists every file of the six PAKs and the two fonts
(195), v1.7's, with its raw size and CRC-32, its packed format and its decoded size and CRC-32: 131 files of format 4 (LCW), 5 of
format 1 (12-bit LZW: the EGA wall-set sheets `BRICK1-3.EGA`, `BLUE.EGA`, `DROW.EGA`), 59 not packed. What the port's readers must
know beyond the whitepaper:

* **`EOBTITLE.CMP`'s stream runs past its size** (to 74,627 bytes; its declared size is 64,000): a decoder stops at the declared size,
  as the game's does (1D9A:0013), and the picture is damaged after its first 99 rows in every known copy (whitepaper 4.2).
* **An LCW fill or copy can run past the declared size** in that file: the port's decoder clamps every command to the space left.
* **`ITEMRMP.EGA`** has no Westwood header: its 1,600 bytes are the table itself (100 rows of 16 colours).
* **`EOBDATA4.PAK` lists seven `.COL` files twice** (`ORB`, `PALETTE`, `TITLE-V`, `TOWRMAGE`, `WESTWOOD`, `WTRDP2`, `ZOOMTUNL`),
  and the two copies of each are the same bytes, so which one a reader takes does not matter. `EOBPAL.COL` is in both `EOBDATA2.PAK`
  and `EOBDATA4.PAK`.
* `.VMP`/`.EMP` are not packed: a u16 count (2,916) and the words.
* `.PAL`/`.COL` are 768 bytes of 6-bit VGA values; some `.PAL` entries have the top two bits set, which the DAC ignores (mask with
  `0x3F`).
