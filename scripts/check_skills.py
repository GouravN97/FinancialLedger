#!/usr/bin/env python3
"""Fail if a skill's SKILL.md lacks valid front matter (SK-1).

A skill is a folder holding SKILL.md, either directly under skills/
(skills/local-check/) or one level down in a group folder that has no
SKILL.md of its own (skills/brain/brain-refine/).

Required: `name`, equal to the skill's folder name, and a non-empty `description`.
"""

from __future__ import annotations

import sys
from pathlib import Path

from frontmatter import read_front_matter

REPO_ROOT = Path(__file__).resolve().parents[1]


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def skill_folders(skills: Path) -> list[Path]:
    """Skill folders, expanding group folders such as skills/brain/ one level."""
    found = []
    for folder in sorted(p for p in skills.glob("*") if p.is_dir()):
        children = sorted(p for p in folder.glob("*") if p.is_dir() and (p / "SKILL.md").is_file())
        if not (folder / "SKILL.md").is_file() and children:
            found += children  # a group folder
        else:
            found.append(folder)  # a skill, or a broken one reported below
    return found


def check(root: Path) -> list[str]:
    skills = root / "skills"
    folders = skill_folders(skills)
    if not folders:
        return ["skills/: no skill folders found"]
    problems = []
    for folder in folders:
        skill = folder / "SKILL.md"
        label = f"{folder.relative_to(root).as_posix()}/SKILL.md"
        if not skill.is_file():
            problems.append(f"{label}: file is missing")
            continue
        try:
            fields = read_front_matter(skill)
        except ValueError as err:
            problems.append(f"{label}: {err}")
            continue
        name = _unquote(fields.get("name", ""))
        if name != folder.name:
            problems.append(f"{label}: name is {name!r}, expected {folder.name!r}")
        if not _unquote(fields.get("description", "")).strip():
            problems.append(f"{label}: description is missing or empty")
    return problems


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    problems = check(Path(args[0]) if args else REPO_ROOT)
    for problem in problems:
        print(problem)
    print(f"skill check: {'FAIL' if problems else 'PASS'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
