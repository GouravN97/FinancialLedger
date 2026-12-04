#!/usr/bin/env python3
"""Fail if a note in brain/ lacks front matter or has a broken [[wikilink]].

Links resolve the way Obsidian resolves them: by file name or by path inside
the vault, ignoring case, `|alias` and `#heading`. Links inside code are not
links. Templates hold placeholder links, so only their front matter is checked.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from frontmatter import read_front_matter

REPO_ROOT = Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"\[\[([^\[\]\n]*)\]\]")
CODE_RE = re.compile(r"^(```|~~~).*?^\1|`[^`\n]*`", re.MULTILINE | re.DOTALL)


def check(root: Path) -> list[str]:
    brain = root / "brain"
    files = [p for p in brain.rglob("*")
             if p.is_file() and not any(part.startswith(".") for part in p.relative_to(brain).parts)]
    notes = sorted(p for p in files if p.suffix.lower() == ".md")
    if not notes:
        return ["brain/: no notes found"]

    targets = set()
    for path in files:
        relative = path.relative_to(brain)
        targets |= {path.name.lower(), relative.as_posix().lower()}
        if path.suffix.lower() == ".md":
            targets |= {path.stem.lower(), relative.with_suffix("").as_posix().lower()}

    problems = []
    for note in notes:
        label = note.relative_to(root).as_posix()
        try:
            read_front_matter(note)
        except ValueError as err:
            problems.append(f"{label}: {err}")
        if "templates" in note.relative_to(brain).parts:
            continue
        text = CODE_RE.sub("", note.read_text(encoding="utf-8-sig"))
        for raw in LINK_RE.findall(text):
            # "\|" is how an alias separator is written inside a table
            target = raw.replace("\\|", "|").split("|")[0].split("#")[0].strip()
            if not target and raw.startswith("#"):
                continue  # a heading in the same note
            if target.lower() not in targets:
                problems.append(f"{label}: broken wikilink [[{raw}]]")
    return problems


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    problems = check(Path(args[0]) if args else REPO_ROOT)
    for problem in problems:
        print(problem)
    print(f"brain check: {'FAIL' if problems else 'PASS'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
