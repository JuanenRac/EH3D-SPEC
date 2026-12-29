# EH3D-SPEC - tools/make_registry.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""Writes registry/registry.json from the tables of chapters 5 and 7, which are what counts."""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PATH = os.path.join(ROOT, "registry", "registry.json")


def section(chapter, title):
    """The table rows of a section, as lists of cells."""
    with open(os.path.join(ROOT, "spec", chapter), encoding="utf-8") as handle:
        text = handle.read().split("\n## " + title, 1)[1].split("\n## ", 1)[0]
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")]
            for line in text.splitlines() if line.startswith("| ")]
    return [row for row in rows[1:] if not row[0].startswith("---")], text


def words(cell):
    return re.findall("`([^`]+)`", cell)


def registry():
    codes, _ = section("05-limits-and-codes.md", "5.2")
    branches, _ = section("07-registry.md", "7.1")
    artifacts, _ = section("07-registry.md", "7.2")
    _, labels = section("07-registry.md", "7.4")
    return {
        "specification": "1.2",
        "codes": [{"code": words(row[0])[0], "title": row[1],
                   "level": "warning" if row[2].startswith("Warning") else "error",
                   "refuses_file": words(row[0])[0] <= "EH3D-PKG-013",
                   "writing_only": row[2].startswith("Writing only")} for row in codes],
        "branches": [{"id": name, "format": row[1] if row[1][0].isdigit() else None,
                      "status": "in use" if row[1][0].isdigit() else row[1], "chapter": words(row[3])[0]}
                     for row in branches for name in words(row[0])],
        "artifacts": [{"name": words(row[0])[0], "versions": [int(part) for part in row[1].split(",")],
                       "meaning": row[2]} for row in artifacts],
        "labels": [word for word in words(labels) if word.startswith("eh3d-")],
        "algorithms": [word for word in words(labels) if not word.startswith("eh3d-")],
    }


def text():
    return json.dumps(registry(), indent=1, ensure_ascii=False) + "\n"


def main():
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text())
    return 0


if __name__ == "__main__":
    sys.exit(main())
