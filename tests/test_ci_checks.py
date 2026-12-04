"""Tests for the CI check scripts (SK-1 and the brain check)."""

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "scripts"


def run(script, root):
    return subprocess.run([sys.executable, str(SCRIPTS / script), str(root)],
                          capture_output=True, text=True, timeout=30, check=False)


def write(root, relative, text):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.mark.parametrize("script", ["check_skills.py", "check_brain.py"])
def test_this_repository_passes(script):
    proc = run(script, REPO_ROOT)
    assert proc.returncode == 0, proc.stdout + proc.stderr


@pytest.mark.parametrize("text", [
    "# no front matter\n",
    "---\nname: other\ndescription: x\n---\n",
    "---\nname: demo\n---\n",
    "---\nname: demo\ndescription:\n---\n",
    "---\nname: demo\ndescription: x\n",
])
def test_bad_skill_fails(tmp_path, text):
    write(tmp_path, "skills/demo/SKILL.md", text)
    assert run("check_skills.py", tmp_path).returncode == 1


def test_missing_skill_file_fails(tmp_path):
    (tmp_path / "skills" / "demo").mkdir(parents=True)
    assert run("check_skills.py", tmp_path).returncode == 1


def test_skills_in_a_group_folder_are_checked(tmp_path):
    write(tmp_path, "skills/brain/brain-query/SKILL.md", "---\nname: brain-query\ndescription: x\n---\n")
    assert run("check_skills.py", tmp_path).returncode == 0
    write(tmp_path, "skills/brain/brain-refine/SKILL.md", "---\nname: wrong\ndescription: x\n---\n")
    proc = run("check_skills.py", tmp_path)
    assert proc.returncode == 1 and "skills/brain/brain-refine/SKILL.md" in proc.stdout


@pytest.mark.parametrize("text", [
    "# no front matter\n",
    "---\ntype: x\n---\n[[does-not-exist]]\n",
])
def test_bad_note_fails(tmp_path, text):
    write(tmp_path, "brain/note.md", text)
    assert run("check_brain.py", tmp_path).returncode == 1


def test_links_with_alias_heading_and_code_pass(tmp_path):
    write(tmp_path, "brain/a/target.md", "---\ntype: x\n---\n")
    write(tmp_path, "brain/note.md",
          "---\ntype: x\n---\n[[Target|name]] [[a/target#part]] `[[not-a-link]]`\n")
    proc = run("check_brain.py", tmp_path)
    assert proc.returncode == 0, proc.stdout
