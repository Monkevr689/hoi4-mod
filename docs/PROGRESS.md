# Progress

Update this file at the end of every session. A new session must be able to continue from here alone.

## Current state

- **Phase:** 0 — Design. **Status:** draft complete, **awaiting owner approval**.
- **Game version:** not yet checked (expected 1.20.x). Must be verified before any game code (Phase 1.1).
- **Vanilla access:** none yet. The game is on the owner's computer; this cloud container cannot see it.
- **Git:** local repository on branch `main`. **No remote configured** — work exists only in this
  container until a remote is added.

## Done (Phase 0)

- `CLAUDE.md` — project rules and conventions.
- `docs/DESIGN.md` — master design, decisions log D-001 to D-013, five open questions.
- `docs/design/` — ideologies, parliament, eras, wars and expansion, systems, map.
- `docs/lore/` — README (canon summary), timeline 1943–1954, world, factions, characters, secrets,
  geography.
- `docs/ROADMAP.md`, `docs/FILE_STRUCTURE.md`, `docs/WRITING_GUIDE.md`, `docs/ASSETS.md`.

## Waiting on the owner

1. Approval of Phase 0 (or requested changes).
2. Answers to the five open questions (`docs/DESIGN.md` §19):
   DLC baseline; real people's voices; one culprit or random; how shrunken; game-overs and the bomb.
3. A git remote to push to (for example an empty private GitHub repository).
4. For Phase 1: access to the installed game (Remote Control folder on the owner's computer, or
   another way to read vanilla files), so the version and syntax can be checked.

## Next steps (once approved)

1. Fold the owner's answers into the design and lore; update the decisions log.
2. Phase 1.1: read the game version and vanilla files; resolve every *(verify)* item in the docs.
3. Phase 1.2: build `tools/validate.py` and the other tools.

## Known issues

- None (no code yet).

## Change log

| Date | Session | Summary |
|---|---|---|
| 2026-12-05 | 1 | Phase 0 design package written |
