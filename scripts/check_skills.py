#!/usr/bin/env python3
"""Fail if a skills/*/SKILL.md lacks valid front matter (SK-1).

Required: `name`, equal to the folder name, and a non-empty `description`.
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


def check(root: Path) -> list[str]:
    folders = sorted(p for p in (root / "skills").glob("*") if p.is_dir())
    if not folders:
        return ["skills/: no skill folders found"]
    problems = []
    for folder in folders:
        skill = folder / "SKILL.md"
        label = f"skills/{folder.name}/SKILL.md"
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
