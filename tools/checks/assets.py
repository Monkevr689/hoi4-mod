"""Asset register (docs/ASSETS.md): registered files exist with the registered size, and every
image the mod ships under gfx/ is registered (so no placeholder can slip through unlisted)."""

from __future__ import annotations

from burlib import assets, images

IMAGE_EXTS = (".dds", ".tga", ".png")


def check(project, index, report) -> None:
    rows = assets.read_register(project.mod_root)
    if rows is None:
        return
    reg = "docs/ASSETS.md"
    registered = set()
    for row in rows:
        if row.status not in assets.STATUSES:
            report.error("ASSET_REGISTER", reg, row.line, f"'{row.name}' has unknown status '{row.status}'")
            continue
        if row.path is None:
            report.error("ASSET_REGISTER", reg, row.line, f"'{row.name}' has no path")
            continue
        registered.add(row.path)
        if row.status == "needed":
            continue
        target = project.mod_root / row.path  # may be a root file such as thumbnail.png
        if not target.is_file():
            report.error("ASSET_MISSING", reg, row.line, f"'{row.path}' is marked {row.status} but is not in the mod")
            continue
        if row.size and row.path.lower().endswith(IMAGE_EXTS):
            size = images.image_size(target)
            if size is None:
                report.error("ASSET_SIZE", row.path, 0, "image header could not be read")
            elif tuple(size) != row.size:
                report.error("ASSET_SIZE", row.path, 0,
                             f"image is {size[0]}x{size[1]}, register says {row.size[0]}x{row.size[1]}")
    for rel in project.mod_files:
        if rel.startswith("gfx/") and rel.lower().endswith(IMAGE_EXTS) and rel not in registered:
            report.warning("ASSET_UNREGISTERED", rel, 0, "image is not listed in docs/ASSETS.md")
