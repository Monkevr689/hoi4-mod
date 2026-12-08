# art_raw: the owner's source art

Source images supplied by the project owner on 5 December 2026. They are **not loaded by the game and
not shipped**: the validator ignores this folder and `tools/package.py` leaves it out. The game files
are made from them by `tools/import_art.py` (cutting) and `tools/gen_art.py` (writing), and are listed
in `docs/ASSETS.md` as `final`, "Owner's art".

| File | Size | What it is | Becomes |
|---|---|---|---|
| `icons_focus.webp` | 1536 × 1024 | 6 panels × 9 icons on black (crown, law, the left, order, economy, war) | 54 focus icons, 95 × 85, `gfx/interface/goals/BUR/` |
| `icons_spirits.webp` | 2000 × 667 | 3 panels × 9 icons on black | 27 national spirit icons, 64 × 64, `gfx/interface/ideas/BUR/` |
| `icons_tech.webp` | 1536 × 1024 | 6 panels × 9 icons on black (infantry, armour, air, navy, electronics and industry, nuclear and intelligence) | 54 technology icons, 64 × 64, `gfx/interface/technologies/BUR/`; 5 also as spirit icons |
| `banners.webp` | 1536 × 1024 | 6 torn-paper collages, 2 columns × 3 rows (crown, parliament, the left, authority, industry, war) | superevent pictures, 900 × 420 (one in use: The Iron Rose) |
| `photo_pexels_11478664.avif` | 1125 × 750 | Photograph of a warship lit at night, from Pexels (photo 11478664), free to use under the Pexels licence | not used yet (no event fits it; it is on the contact sheet) |

Four further photographs the owner sent (a MiG-21, the National Assembly building in Sofia, the
Shipka memorial, the Alexander Nevsky Cathedral) are **not** in this folder: their sources and
licences are unknown, and the repository is public. They go in once the owner names the source and
the licence allows it (a Wikimedia Commons file, for example, needs its author and licence credited
in `docs/ASSETS.md` and in the release notes).

**Single pictures (drop-ins).** A picture saved here under a name from `docs/ART_PROMPTS.md` (for
example `BUR_evt_press.png`) replaces that placeholder the next time `tools/gen_art.py` runs: it is cut
to the game's size, icons lose their black background, and the advisor portrait is cut from the large
one. `python3 tools/import_art.py --drops` lists the pictures found and what each replaces. A
photograph of a real person needs its source and licence added to this file.

The names of the icons, in reading order, are in `tools/import_art.py` (`FOCUS`, `SPIRIT`, `TECH`,
`BANNERS`). To add a sheet with the same grid: put it here, add its file name and its names there, and
run `gen_art.py` and `gen_gui.py`.

**Icon sheets (3 × 3).** Icons are prompted nine at a time (`docs/ART_PROMPTS.md`, "Icon sheets"). Save
the sheet under its name (for example `BUR_sheet_ideology_icons_1.png`): each cell becomes one icon, in
reading order. A single picture named after one icon still wins over the sheet.

**After each upload** run `python3 tools/art_batch.py`: it imports everything here, rewrites
`docs/ASSET_REGISTER.md` and `CREDITS.md`, and draws a contact sheet in `docs/art/CONTACT_SHEET.jpg`. A
file whose name matches nothing is listed and left alone.
