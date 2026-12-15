# The 1954 territory data

Who owns every state of the game's map on 1 January 1954, written **without state or province IDs**.
`tools/gen_states.py --vanilla "<game path>"` reads the installed game's `history/states`, its English
state names and victory point names, resolves these files against them and writes the mod's
`history/states`. Anything it cannot resolve is reported, never guessed.

Why no IDs: these files were first written in a session that could not read the game. A rule finds its
states by the game's own English names (state names, victory point names) and by the owner on the
game's 1936 start. Every name is a **candidate**: the generator reports a rule that matches nothing
(`UNMATCHED_RULE`), and a session that can read the game then corrects the names or fills in `ids`.

`python3 tools/territory_lint.py` checks the structure of every file here (no game needed).

## Files

| File | Holds |
|---|---|
| `europe.json` | Europe and the Soviet Union |
| `asia_pacific.json` | South, East and South-East Asia, Oceania and the Pacific |
| `africa_mideast_americas.json` | Africa, the Middle East and the Americas |
| `balkans.json` | Bulgaria and its neighbours in detail, including the new states cut from the game's |
| `../economy_1954.json` | Factories, dockyards and population growth per country |

Files are read in the order above except that `balkans.json` is read **first**: its rules win.

## A region file

```json
{
  "region": "europe",
  "notes": "free text",
  "defaults": [
    {"owner_1936": "FRA", "owner": "FRA", "note": "France and every French possession no rule names"}
  ],
  "rules": [
    {
      "id": "sov_kaliningrad",
      "real_world": "Northern East Prussia with Königsberg, Soviet since 1945 as Kaliningrad Oblast",
      "match": {"owner_1936": ["GER"], "names": ["Ostpreussen", "East Prussia"], "cities": ["Königsberg"]},
      "owner": "SOV",
      "add_cores": ["SOV"],
      "drop_cores": ["GER"],
      "source": "Potsdam Agreement, 2 August 1945"
    }
  ],
  "splits": [],
  "capitals": [
    {"tag": "GER", "city": "Bonn", "cities": ["Bonn", "Cologne", "Köln"], "names": ["Rhineland", "Rheinland"]}
  ]
}
```

### `defaults`
One entry per owner on the game's 1936 start (the top-level `owner` of a state's history, before any
dated block). Every state of that owner that no rule or split names goes to `owner`. Optional
`add_cores` / `drop_cores` apply to all of them. A 1936 owner with no default and a state no rule
names is the error `UNRESOLVED_STATE`. Each 1936 owner has a default in **one** file only.

### `rules`
First match wins, in file order (after `balkans.json`). Fields:

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Unique in all files, `[a-z0-9_]+` |
| `real_world` | yes | The land in plain words and why it has this owner on 1 January 1954. A session with the game uses this to find the right state when no candidate name matches |
| `match.owner_1936` | no | Only states owned by one of these tags on the 1936 start |
| `match.names` | one of these three | Candidate English state names. Compared without case or accents. Give every spelling the game might use (`"Ostpreussen"`, `"East Prussia"`) |
| `match.cities` | one of these three | Candidate English victory point names. The rule matches the state that contains such a victory point |
| `match.ids` | one of these three | State IDs. **Leave empty unless you have read them in the game.** |
| `owner` | yes | Tag of the owner on 1 January 1954: a tag of `docs/design/world_1954.md` |
| `controller` | no | If another country holds it (default: the owner) |
| `add_cores`, `drop_cores`, `add_claims`, `drop_claims` | no | Changes to the game's 1936 cores and claims. Cores are otherwise kept as the game has them. Give the new owner a core only where the land is part of its homeland |
| `demilitarized` | no | `true` for a demilitarised zone |
| `optional` | no | `true` if the state may not exist in this game version: no error when nothing matches |
| `diverged` | no | `true` when the mod's lore, not real history, sets this owner |
| `source` | yes | The treaty or event and its date, or the lore file for a diverged rule |

A state matches a rule if its 1936 owner passes `owner_1936` **and** (its name is in `names` **or** it
holds a victory point in `cities` **or** its ID is in `ids`).

### `splits`
A new state cut from one of the game's states, using only provinces that exist (no bitmap change).

```json
{
  "id": "bul_sofia",
  "real_world": "The game's Sofia state, cut into the capital, the Pirin country and Pernik",
  "from": {"owner_1936": ["BUL"], "names": ["Sofia"], "cities": ["Sofia"]},
  "targets": [
    {"keeps_id": true, "name": "Sofia", "seeds": ["Sofia"], "owner": "BUL"},
    {"key": "BUR_STATE_GORNA_DZHUMAYA", "name": "Gorna Dzhumaya", "seeds": ["Blagoevgrad", "Gorna Dzhumaya"],
     "owner": "PIR", "add_cores": ["PIR", "BUL"], "category": "rural"}
  ],
  "source": "docs/design/map.md §3 and §4",
  "diverged": true
}
```

- `from` must resolve to exactly one state (same matching as a rule).
- Exactly one target has `"keeps_id": true`: it keeps the game's state ID, so everything that names the
  ID still works. The others get new IDs after the game's highest, in file order, and need a `key`
  (`BUR_STATE_<NAME>`, the localisation key of the name).
- `seeds` are candidate victory point names; `seed_provinces` are province IDs (only from the game).
  Every land province of the source state goes to the target with the nearest seed (distance between
  province centres on `map/provinces.bmp`). A target with no seed found is reported
  (`UNRESOLVED_SEED`) and left out; its land stays with the nearest other target.
- A target also takes `owner`, `controller`, `add_cores`, `drop_cores`, `add_claims`, `demilitarized`
  and an optional `category` (a state category of the game).
- Victory points, naval bases and forts follow their province. Factories and resources stay with the
  `keeps_id` target unless a target lists `"buildings"` / `"resources"`. Manpower is shared by the
  number of provinces.

### `capitals`
One entry for every tag that owns land in 1954: the real capital of 1 January 1954 (`city`), then
candidates to find its state: victory point names (`cities`), state names (`names`), `ids` (only from
the game). The capital must lie in a state the tag owns after the rules are applied
(`CAPITAL_NOT_OWNED` otherwise).

## `economy_1954.json`

```json
{
  "default_manpower_factor": 1.2,
  "countries": {
    "BUL": {"civilian": 9, "military": 4, "dockyards": 1, "manpower_factor": 1.17,
            "source": "population 6.2 m (1936) to 7.3 m (1954); industry per docs/design/systems.md"}
  }
}
```
`civilian`, `military` and `dockyards` are the country's totals at game scale on 1 January 1954. The
generator scales the game's own buildings in the country's 1954 states to these totals (largest
remainder, never above a state's slots; it raises the state category where needed and reports it).
`manpower_factor` multiplies the game's 1936 state manpower. A country not listed keeps the game's
buildings and gets the default factor.

## Rules for whoever edits these files
- Real history for 1 January 1954 except where `docs/WORLD_1954.md` and `docs/design/map.md` diverge;
  mark those `"diverged": true`.
- Only tags of `docs/design/world_1954.md` may own land. A territory whose 1954 status the spec does not
  cover goes to the country that administered it, with a `note`.
- No guessed IDs. Names are candidates and may be wrong; `real_world` and `source` must be right.
