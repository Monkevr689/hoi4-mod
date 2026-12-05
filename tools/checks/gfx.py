"""GFX: every sprite we reference is defined, and every texture file a sprite or script names exists."""

from __future__ import annotations

from burlib import pdx
from checks.common import script_files

IMAGE_EXTS = (".dds", ".tga", ".png")


def _texture(project, report, path_text, rel, line, ours: bool) -> None:
    where, actual = project.find_file(path_text)
    if where is None:
        if ours or project.has_vanilla:
            report.error("GFX_TEXTURE_MISSING", rel, line, f"texture file '{path_text}' does not exist")
        else:
            report.unresolved("texture file", path_text)
    elif actual != path_text.replace("\\", "/").lstrip("/"):
        report.warning("GFX_TEXTURE_CASE", rel, line,
                       f"'{path_text}' only matches '{actual}' ignoring case; breaks on Linux and macOS")


def _sprite(project, index, report, name, rel, line) -> None:
    if index.has("gfx", name):
        return
    seen = report.__dict__.setdefault("_gfx_seen", set())
    if (name, rel) in seen:  # one report per missing sprite per file
        return
    seen.add((name, rel))
    if "BUR_" in name or project.has_vanilla:
        report.error("GFX_MISSING", rel, line, f"sprite '{name}' is not defined in any .gfx file")
    else:
        report.unresolved("sprite", name)


def check(project, index, report) -> None:
    # 1. Textures of the sprites we define.
    for d in index.mod_defs("gfx"):
        for tex, line in d.extra.get("textures", []):
            _texture(project, report, tex, d.path, line, ours=True)

    # 2. Sprite names and image paths used in script and .gui files.
    for rel, root in script_files(project, index, include_gui=True):
        for pair, _parents in pdx.walk(root):
            for s in pdx.scalar_values(pair.value):
                text = s.text
                if text.startswith("GFX_"):
                    _sprite(project, index, report, text, rel, s.line)
                elif text.lower().endswith(IMAGE_EXTS) and "/" in text:
                    _texture(project, report, text, rel, s.line, ours=True)

    # 3. Sprite names the engine derives from a short name, e.g. idea `picture = x` -> GFX_idea_x.
    #    The prefixes live in validate_config.json ("gfx_derived") and are confirmed in Phase 1.1.
    derived = project.config.get("gfx_derived", {})
    for kind, field_prefix in derived.items():
        field, prefix = field_prefix["field"], field_prefix["prefix"]
        for d in index.mod_defs(kind):
            p = d.node.get(field) if d.node is not None else None
            if p is None or not isinstance(p.value, pdx.Scalar) or p.value.text.startswith("GFX_"):
                continue
            _sprite(project, index, report, prefix + p.value.text, d.path, p.line)
