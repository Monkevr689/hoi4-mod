"""descriptor.mod, the replace_path register and the vanilla override register
(docs/REPLACED_PATHS.md and docs/FILE_STRUCTURE.md §5), and file naming."""

from __future__ import annotations

# Folders where our new script files must be named BUR_*. Files that override vanilla keep the
# vanilla name and must be in the override register instead.
PREFIXED_FOLDERS = ("common/", "events/", "interface/")
UNPREFIXED_OK = ("common/countries/",)  # graphical/colour files are named after the country


def check(project, index, report) -> None:
    has_game_files = bool(project.mod_files)
    desc = project.descriptor
    registers = project.doc_registers()

    if not desc.present:
        if has_game_files:
            report.error("DESCRIPTOR", "descriptor.mod", 0, "descriptor.mod is missing")
    else:
        for err in desc.parse_errors:
            report.error("PARSE_ERROR", desc.path, err.line, f"{err.code}: {err.message}")
        for field in ("name", "version", "supported_version"):
            if field not in desc.values:
                report.error("DESCRIPTOR", desc.path, 1, f"descriptor.mod has no '{field}'")
        if "path" in desc.values:
            report.warning("DESCRIPTOR", desc.path, 1,
                           "the descriptor inside the mod folder should not set 'path' "
                           "(only the launcher's .mod file does)")
        for rp, line in desc.replace_paths:
            if registers is not None and rp not in registers["replace_path"]:
                report.error("REPLACE_PATH_UNREGISTERED", desc.path, line,
                             f"replace_path '{rp}' is not in the register (docs/REPLACED_PATHS.md, \"In use\")")
            if not any(rel.startswith(rp + "/") for rel in project.mod_files):
                report.warning("REPLACE_PATH_EMPTY", desc.path, line,
                               f"replace_path '{rp}' removes vanilla files but the mod ships none there")

    overrides = registers["override"] if registers else set()
    for rel in project.mod_files:
        if project.has_vanilla and project.overrides_vanilla(rel) and not project.is_replaced(rel):
            if registers is not None and rel not in overrides:
                report.error("OVERRIDE_UNREGISTERED", rel, 0,
                             "overrides a vanilla file but is not in the override register "
                             "(docs/FILE_STRUCTURE.md §5)")
            continue
        if not rel.startswith(PREFIXED_FOLDERS) or rel.startswith(UNPREFIXED_OK):
            continue
        if not rel.endswith((".txt", ".gui", ".gfx")) or rel in overrides:
            continue
        name = rel.rsplit("/", 1)[-1]
        if not project.is_ours(name):
            report.warning("FILE_NAME_PREFIX", rel, 0,
                           "files we add are named BUR_*; if this overrides a vanilla file, "
                           "list it in the override register")

    for entry in sorted(overrides) if has_game_files else []:
        if entry not in project.mod_files and "/" in entry and "." in entry.rsplit("/", 1)[-1]:
            report.warning("OVERRIDE_REGISTER_STALE", "docs/FILE_STRUCTURE.md", 0,
                           f"override register lists '{entry}', which is not in the mod (yet)")
