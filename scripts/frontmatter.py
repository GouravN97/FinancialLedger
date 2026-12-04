"""Minimal front matter reader for the CI checks (standard library only).

It understands the subset used in this repository: `key: value` lines,
with indented lines (lists, block text) belonging to the key above.
"""

from __future__ import annotations

import re
from pathlib import Path

KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(?:\s+(.*))?$")


def read_front_matter(path: Path) -> dict[str, str]:
    """Return the top-level keys of a file's front matter.

    Raises ValueError if the front matter is missing or malformed.
    """
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0].rstrip() != "---":
        raise ValueError("missing front matter (the first line must be ---)")
    fields: dict[str, str] = {}
    current = None
    for number, line in enumerate(lines[1:], start=2):
        if line.rstrip() == "---":
            if not fields:
                raise ValueError("front matter is empty")
            return fields
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t" or line.startswith("- "):
            if current is None:
                raise ValueError(f"line {number}: value without a key")
            fields[current] = f"{fields[current]} {line.strip()}".strip()
            continue
        match = KEY_RE.match(line)
        if not match:
            raise ValueError(f"line {number}: expected 'key: value'")
        current = match[1]
        if current in fields:
            raise ValueError(f"line {number}: duplicate key {current!r}")
        fields[current] = (match[2] or "").strip()
    raise ValueError("front matter is not closed with ---")
