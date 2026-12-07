"""Validator checks. Each module has `check(project, index, report)`.

Order matters only for readability of the output: structural checks first, references last.
"""

from checks import (assets, duplicates, engine, events, focus, gfx, localisation, prefixes,
                    references, registers, world)

ALL = (
    ("registers", registers.check),
    ("duplicates", duplicates.check),
    ("prefixes", prefixes.check),
    ("localisation", localisation.check),
    ("gfx", gfx.check),
    ("focus", focus.check),
    ("events", events.check),
    ("references", references.check),
    ("engine", engine.check),
    ("assets", assets.check),
    ("world", world.check),
)
