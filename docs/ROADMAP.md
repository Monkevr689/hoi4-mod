# Roadmap

Each phase ends with: validators clean, a **test checklist** for the owner, a request for `error.log`
(and screenshots for UI or map work), an updated `docs/PROGRESS.md`, a commit, and a **stop for
approval**. Milestones inside a phase are committed separately.

"Done" means done: no empty focuses, no placeholder event text, no missing localisation, no dead-end
branches. Placeholder art is allowed if marked and registered in `docs/ASSETS.md`.

---

## Phase 0 — Design (approved)

**Deliverables:** `CLAUDE.md`, `docs/DESIGN.md`, `docs/design/*`, `docs/lore/*`, this roadmap,
`docs/FILE_STRUCTURE.md`, `docs/WRITING_GUIDE.md`, `docs/PROGRESS.md`, `docs/ASSETS.md`.
**Exit:** approved by the owner, with all five open questions answered (decisions D-013 to D-017).

## Phase 1 — The mod loads

**Goal:** the game starts on 1 January 1954 with the "Regency" bookmark, Bulgaria first, the 1954
world on the map, no crash for a year of game time, and no errors from our files in `error.log`.

| Milestone | Content |
|---|---|
| 1.1 Access and version | Read the installed game version and vanilla files (owner's machine or a given path). Record the version. Confirm engine details flagged "verify" in the design (namespace casing, scripted GUI properties, superevent support, demilitarised zones, `load_focus_tree`, language slots, how vanilla equipment behaves with and without DLC, how to keep nuclear bombs out of Bulgarian hands) |
| 1.2 Tooling | `tools/validate.py` (braces, duplicates, localisation and BOM, GFX, focus prerequisites, references), `tools/package.py`, `tools/map_backup.py`, map validators that apply to state work |
| 1.3 Skeleton | `descriptor.mod` with justified `replace_path` entries; start and end dates in defines; game rules cleaned of vanilla-only rules |
| 1.4 Ideology skeleton | The 14 ideology groups and all sub-ideologies with keys, colours, names, rules; placeholder-free localisation (decision D-007) |
| 1.5 The 1954 world | Specification first (`docs/design/world_1954.md`, checked by the validator), then generated from it: country tags (new ones registered), history files for every country (government, ideology popularity, leader, basic diplomacy, NATO as a faction, the Balkan Pact and other pacts as scripted relations), state ownership, cores and claims |
| 1.6 Bulgaria's states | The state plan in `docs/design/map.md` §4, as far as vanilla provinces allow; Pirin, the Varna district, the Rhodope DMZ, Southern Dobruja, the Western Outlands |
| 1.7 Forces and technology baseline | 1954 orders of battle for Bulgaria, neighbours and great powers in Europe (vanilla equipment as proxies); 1945-level technology grants; minimal forces elsewhere |
| 1.8 Bookmark and presentation | Bookmark with Bulgaria first and supporting actors listed; country and state names; placeholder flags (14 ideology variants for Bulgaria) and portraits; loading screen placeholder |
| 1.9 Test | Validators clean; test checklist; owner sends `error.log` and screenshots |

**Test checklist (preview):** game launches with the mod only; bookmark shows "The Regency", Bulgaria
first; date 1 January 1954; borders match the 1954 map (screenshot of the Balkans and of Europe);
Bulgaria's states and names; the Varna district and Pirin displayed correctly; no crash after one year
at full speed; `error.log` attached.

## Phase 2 — Ideologies, characters, parliament

| Milestone | Content |
|---|---|
| 2.1 Ideologies complete | Rules, modifiers, AI, popularity drivers (the monthly Political Climate pulse), icons (placeholder) |
| 2.2 Characters | The full Bulgarian cast (leaders, advisers, ministers, generals) and leaders for neighbours and great powers for every ideology a path can produce; in-world descriptions |
| 2.3 National meters | The six meters and secondary values, dynamic modifiers, thresholds, tooltips |
| 2.4 Assembly core | Party data, seats, hemicycle generator and GUI, party list, cabinet panel |
| 2.5 Bills and votes | Bill framework, prediction, lobbying tools, vote resolution, sanction; the Regency Crisis bills |
| 2.6 Elections and government | Electoral law variants, campaigns, results, government formation, confidence, dissolution, the GNA, suspension and restoration |
| 2.7 Test | Debug decisions to exercise every tool; checklist; `error.log`; screenshots of every screen |

## Phase 3 — The Regency Crisis, start to finish

| Milestone | Content |
|---|---|
| 3.0 Supporting systems | Treasury and trade routes, intelligence (core operations, foreign networks), the State Archive GUI, great power posture, superevent frame |
| 3.1 Prologue and Act I | The last week; the death; the regency routes; the funeral; the autopsy; the Soviet demand; first investigation rungs |
| 3.2 Act II | Coalition politics, Pirin, Bled, the Fund, Simeon's education, Varna, the Arsenal, elections, conspiracies |
| 3.3 Act III | The coming of age and its six routes |
| 3.4 Act IV | Consolidation, the five civil war scenarios, the Settlement and path loading |
| 3.5 Regency focus tree | Seven branches, about 110–130 focuses |
| 3.6 Archive and presentation | About 30 Archive documents; news events; loading tips; 6 superevents |
| 3.7 AI and test | AI weights; full playthrough checklists for at least five different outcomes |

**Exit:** a campaign can be played from 1 January 1954 to the Settlement through every route, reaching
each of the Era I outcomes in the Settlement table. After the Settlement, Bulgaria continues on the
shared branches until its path is built in Phase 4; this is stated in the Settlement event, not hidden.

## Phase 4 — Political paths, one at a time

| Milestone | Content |
|---|---|
| 4.0 Foundations | Cold War technology and equipment (1950–1975), the shared branches (economy, army, foreign policy, society, intelligence), Era II fixed crises (the Ides of March 1957, the Exarch, the Varna Crisis) |
| 4.1 … 4.14 | One path per milestone. Each: political branch, sub-ideology choices, leaders and ministers, 30–60 events, decisions, foreign policy, Archive documents, path transitions, content through 1969 |

**Proposed order** (most likely paths first; the owner may reorder): Constitutional Monarchism;
Agrarianism (both wings); Royal Authoritarianism; Military Junta; Liberal Democracy; Marxism-Leninism;
Social Democracy; National Conservatism; National Communism; Christian Democracy; Technocracy;
Federalism; Libertarian Socialism; Fascism.

**Per-path exit:** the path is playable from its entry to 1969 with no hollow focus; a checklist per
path; `error.log`; approval before the next path.

## Phase 5 — Balkan wars, peace, detailed map

| Milestone | Content |
|---|---|
| 5.1 Province work | Backups, new provinces for Bulgaria and the contested regions, passes, railways, supply, ports, victory points; validators; owner-side nudge |
| 5.2 The Pirin plebiscite (full) | Commission tracks, campaign, outcomes |
| 5.3 War framework | Causes, build-up, intervention ladder, volunteers, war AI |
| 5.4 Wars | Macedonia, Western Outlands, Thrace, Dobruja, and ambitious variants |
| 5.5 Peace conferences | Terms, mediators, treaties as Archive documents |
| 5.6 Integration | Status ladder, Local Consent, policies, recognition, sanctions, autonomy debates |
| 5.7 Wars against Bulgaria | Soviet, Balkan Pact and Turkish scenarios |
| 5.8 Test | War playtests on several paths; map screenshots; `error.log` |

## Phase 6 — Late game, endings, AI, balance, polish

| Milestone | Content |
|---|---|
| 6.1 Era IV | The lease expiry, the nuclear question, the great power confrontation, Helsinki |
| 6.2 Endings | At least two per ideology plus cross-path endings; epilogues; sealing of the Archive |
| 6.3 AI | Bulgaria, neighbours, great powers, war AI; observer-mode runs |
| 6.4 Balance | Meters, Treasury, war difficulty, vote margins |
| 6.5 Polish | Text pass, tooltips, achievements (optional), asset list final, release packaging |
| 6.6 Release candidate | Full test plan; `error.log` clean; Workshop package |

## What the owner provides

- Access to the installed game (Phase 1 onward), the `error.log` after each test, screenshots for UI
  and map work, and the in-game map tool outputs in Phase 5.
- Approval at each phase end and each path milestone.
- Art, if and when available, to replace placeholders listed in `docs/ASSETS.md`.
