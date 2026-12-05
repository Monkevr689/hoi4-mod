# Progress

Update this file at the end of every session. A new session must be able to continue from here alone.

## Current state

- **Phase:** 1 — The mod loads. **Status:** started. Phase 0 approved by the owner on 2026-12-05.
- **Milestone in progress:** 1.2 Tooling (the parts that do not need the game install).
- **Game version:** not yet checked (expected 1.20.x). Must be verified before any game code (1.1).
- **Vanilla access:** none yet. The game is on the owner's computer; this cloud container cannot see it.
  No computer is attached to the session (Remote Control lists no folders).
- **Git:** local repository on branch `main`. **No remote configured** — work exists only in this
  container until a remote is added.

## Owner decisions (2026-12-05)

The owner accepted all five recommendations. Recorded in `docs/DESIGN.md` decisions log:

| Decision | Summary |
|---|---|
| D-013 | No DLC required. Own systems for everything core; fixed equipment archetypes instead of designers |
| D-014 | Boris III may be given invented letters, notes and quotations; no invented scandals. Strict rule for everyone else, Simeon above all |
| D-015 | One canonical culprit for the Tsar's death; the four 1947 losses stay |
| D-016 | A few signposted early game-overs (Soviet occupation, royal state destroyed in civil war, nuclear catastrophe), each with a warning and a last-chance choice |
| D-017 | Threshold capability on assertive paths; a device only on the most extreme sub-ideologies; the engine's nuclear strike never used against populated places |

## Done

**Phase 0 (approved):** `CLAUDE.md`; `docs/DESIGN.md` (decisions D-001 to D-017); `docs/design/`
(ideologies, parliament, eras, wars and expansion, systems, map); `docs/lore/` (README, timeline,
world, factions, characters, secrets, geography); `docs/ROADMAP.md`, `docs/FILE_STRUCTURE.md`,
`docs/WRITING_GUIDE.md`, `docs/ASSETS.md`.

**Phase 1:** owner decisions folded into every affected document.

## Waiting on the owner

1. **Access to the installed game** (blocks 1.1 and everything after 1.2). Either share the Hearts of
   Iron IV folder through Remote Control in the Claude desktop app (Settings → Claude Code → Remote
   Control) so this session can read it, or give a path that the tools can read with `--vanilla`.
2. **A git remote** (for example an empty private GitHub repository) so the work survives the container.

## Next steps

1. Finish 1.2: `tools/validate.py` with tests, `tools/package.py`, `tools/map_backup.py`,
   `tools/gen_placeholders.py`.
2. 1.1 as soon as the game is reachable: record the version, resolve every *(verify)* item.
3. 1.3 onward: no game script is written before 1.1 is done.

## Known issues

- None (no game code yet).

## Change log

| Date | Session | Summary |
|---|---|---|
| 2026-12-05 | 1 | Phase 0 design package written |
| 2026-12-05 | 1 | Phase 0 approved; decisions D-013 to D-017 folded in; Phase 1 started |
