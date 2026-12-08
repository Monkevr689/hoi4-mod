# Iron Rose 0.9.0 — Art Pipeline

## What changed
- **An asset register.** `docs/ASSET_REGISTER.md` lists every image the mod shows, with its file, size,
  format, status and licence: 114 temporary pictures (marked), 141 pictures from the owner's art, 22
  original interface textures, the 4 pictures of the game itself that our own content still uses (the
  1936 bookmark picture and three decision icons), and the 4 kinds of image still missing.
- **Credits.** `CREDITS.md` is now in the download, beside INSTALL.txt. It says who made what, and that
  the mod contains no file from the game or from any other mod.
- **Icons are prompted nine at a time.** The 14 ideology icons have two prompts, each for a 3 × 3 sheet.
  Save the sheet under its name in `art_raw/`, and each cell becomes one icon.
- **One command for each batch of art.** `tools/art_batch.py` says what each file in `art_raw/` is, imports
  it, and draws a contact sheet (`docs/art/CONTACT_SHEET.jpg`) with the new pictures first. A file whose
  name matches nothing is listed instead of being silently ignored. Black backgrounds are removed from the
  edge of each icon inwards, so black inside an icon stays.
- Nothing in the game itself changed in this version: no new art arrived since 5 December, so no picture
  was replaced.

## Still missing (art)
- **Bulgarian flags for each ideology:** the lore has no flag designs yet. This needs a design decision
  first.
- **A flag for the Free Territory of Pirin:** the country does not exist in the game yet (Stage 1).
- **The 1954 bookmark picture and the loading screens:** the game still shows its 1936 ones. Their sizes
  must be read from the game files first.

## Untested
- Nothing in this build has been run in the game. Everything from 0.8.0 still applies, above all the
  debug previews of the superevents and the context paragraph.

## Three things to look at in game
1. **The start screen:** the bookmark still shows the game's 1936 picture. Tell me if anything else on that
   screen is from 1936.
2. **The ideology icons** in the politics view and the tooltips: they are still provisional (a small rust
   corner). Check that they show at all and are not stretched.
3. **error.log:** any line naming a `.dds` file of ours, or `GFX_BUR_`, means a picture did not load.

## What I need from you
- **Pictures:** the prompts in `docs/ART_PROMPTS.md`. For the ideology icons, the two sheet prompts at the
  end. Upload the results to `art_raw/` on `main` under the names given; I run `tools/art_batch.py` and send
  the contact sheet.
- **Flag designs**, if you want Bulgaria's flag to change with its government: a sentence per ideology is
  enough to write the prompts.
- **The sources of the four photographs** (MiG-21, National Assembly, Shipka memorial, Alexander Nevsky
  Cathedral). They stay out until their licence is known.
- **The game files**, for Stages 1–3 and the sound: see 0.8.0.
