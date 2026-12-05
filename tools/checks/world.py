"""The 1954 world specification (docs/design/world_1954.md): tags, ideology and sub-ideology keys,
popularity splits, elections and blocs. The history-file generator trusts what passes here."""

from __future__ import annotations

import re

from burlib import worldspec

TAG_FORMAT = re.compile(r"^[A-Z][A-Z0-9]{2}$")


def check(project, index, report) -> None:
    spec = worldspec.read_spec(project.mod_root)
    if spec is None:
        return
    path = worldspec.SPEC_PATH
    cfg = project.config.get("world_spec", {})
    home_tags = set(cfg.get("home_tags", ["BUL"]))
    home_only = set(cfg.get("home_only_subideologies", []))

    for line, message in spec.problems:
        report.error("SPEC_TABLE", path, line, message)
    if not spec.rows and not spec.problems:
        report.error("SPEC_TABLE", path, 0, "no country tables found (header: "
                     + " | ".join(worldspec.COLUMNS) + ")")

    ideologies = worldspec.read_ideologies(project.mod_root)
    if not ideologies:
        report.error("SPEC_SOURCE", path, 0,
                     f"{worldspec.IDEOLOGY_PATH} is missing or defines no ideologies; "
                     "ideology keys cannot be checked")
        ideologies = None
    owner = {}  # sub-ideology -> ideology
    for ideology, subs in (ideologies or {}).items():
        for sub in subs:
            owner[sub] = ideology
    registered = worldspec.read_registered_tags(project.mod_root)

    seen: dict[str, int] = {}
    leaders = {"NATO leader": [], "Soviet bloc leader": []}
    for row in spec.rows:
        where = (path, row.line)
        # tag
        if not TAG_FORMAT.match(row.tag):
            report.error("SPEC_TAG", *where, f"'{row.tag}' is not a three-character tag")
        elif row.tag in seen:
            report.error("SPEC_TAG", *where, f"{row.tag} is already listed on line {seen[row.tag]}")
        else:
            seen[row.tag] = row.line
        if row.status not in worldspec.TAG_STATUSES:
            report.error("SPEC_TAG", *where, f"{row.tag}: tag status '{row.status}' is not one of "
                         + ", ".join(worldspec.TAG_STATUSES))
        elif row.status == "new" and registered is not None and row.tag not in registered:
            report.error("SPEC_TAG", *where, f"new tag {row.tag} is not registered in "
                         f"{worldspec.MAP_PATH} §2")
        # plain fields
        for name, value in (("Country", row.country), ("Leader", row.leader)):
            if not value:
                report.error("SPEC_FIELD", *where, f"{row.tag}: {name} is empty")
        if row.elections not in worldspec.ELECTIONS:
            report.error("SPEC_FIELD", *where, f"{row.tag}: Elections must be yes or no, not '{row.elections}'")
        if row.bloc not in worldspec.BLOCS:
            report.error("SPEC_FIELD", *where, f"{row.tag}: Bloc '{row.bloc}' is not one of "
                         + ", ".join(worldspec.BLOCS))
        elif row.bloc in leaders:
            leaders[row.bloc].append(row)
        # ideologies
        if ideologies is not None:
            if row.ruling not in ideologies:
                report.error("SPEC_IDEOLOGY", *where, f"{row.tag}: unknown ruling ideology '{row.ruling}'")
            if row.sub_ideology not in owner:
                report.error("SPEC_IDEOLOGY", *where, f"{row.tag}: unknown sub-ideology '{row.sub_ideology}'")
            elif row.ruling in ideologies and owner[row.sub_ideology] != row.ruling:
                report.error("SPEC_IDEOLOGY", *where,
                             f"{row.tag}: sub-ideology '{row.sub_ideology}' belongs to "
                             f"'{owner[row.sub_ideology]}', not to the ruling '{row.ruling}'")
            if row.sub_ideology in home_only and row.tag not in home_tags:
                report.error("SPEC_IDEOLOGY", *where,
                             f"{row.tag}: '{row.sub_ideology}' is a Bulgarian sub-ideology and is "
                             "never given to a foreign leader")
            for key in row.popularity:
                if key not in ideologies:
                    report.error("SPEC_IDEOLOGY", *where, f"{row.tag}: unknown ideology '{key}' in Popularity")
        # popularity
        for problem in row.popularity_problems:
            report.error("SPEC_POPULARITY", *where, f"{row.tag}: {problem}")
        for key, value in row.popularity.items():
            if value <= 0:
                report.error("SPEC_POPULARITY", *where,
                             f"{row.tag}: '{key}' is {value}; leave out ideologies with no support")
        total = sum(row.popularity.values())
        if row.popularity and total != 100:
            report.error("SPEC_POPULARITY", *where, f"{row.tag}: popularity adds up to {total}, not 100")
        if row.popularity and row.popularity.get(row.ruling, 0) <= 0:
            report.error("SPEC_POPULARITY", *where,
                         f"{row.tag}: the ruling ideology '{row.ruling}' has no popularity")
        if not row.popularity and not row.popularity_problems:
            report.error("SPEC_POPULARITY", *where, f"{row.tag}: Popularity is empty")

    # blocs: one leader each at most, and a leader for any bloc that has members
    for bloc in ("NATO", "Soviet bloc"):
        heads = leaders[bloc + " leader"]
        if len(heads) > 1:
            for row in heads[1:]:
                report.error("SPEC_FIELD", path, row.line,
                             f"{row.tag}: {bloc} already has a leader ({heads[0].tag})")
        members = [r for r in spec.rows if r.bloc == bloc]
        if members and not heads:
            report.error("SPEC_FIELD", path, members[0].line, f"{bloc} has members but no leader")
