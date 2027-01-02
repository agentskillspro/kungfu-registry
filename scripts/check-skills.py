#!/usr/bin/env python3
"""Check the layout and frontmatter of skills in this registry.

kungfu itself checks the Agent Skills format (`kungfu validate`) and safety
(`kungfu scan`). This script adds the registry's own rules: one folder per
skill, the folder name equals the frontmatter `name`, a `license` is set, only
known files and folders, no symlinks, size limits, and no edits to generated
files.

Usage:
  python3 scripts/check-skills.py                   # every skill
  python3 scripts/check-skills.py skills/<name> ... # some skills
  python3 scripts/check-skills.py --pr              # CI: the skills a PR changes

With --pr, the files changed are those between HEAD^1 and HEAD (the merge
commit GitHub creates for a pull request). Names of the skills to scan are
written, one per line, to the file given by --list-out. A Markdown report is
appended to $GITHUB_STEP_SUMMARY when it is set.

Only the standard library is used, so it runs anywhere Python 3.9+ does.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

# kungfu's own rule (lowercase letters, digits, single hyphens, at most 64
# characters), plus the registry's: start with a letter.
NAME_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
MAX_NAME = 64
MAX_DESCRIPTION = 1024
XML_TAG_RE = re.compile(r"</?[A-Za-z][^>]*>")
RESERVED_PREFIXES = ("openai-", "test-")
RESERVED_WORDS = ("anthropic", "claude")

ALLOWED_LICENSES = {
    "Apache-2.0", "MIT", "BSD-2-Clause", "BSD-3-Clause",
    "ISC", "MPL-2.0", "CC0-1.0", "CC-BY-4.0",
}

ALLOWED_FILES = {"SKILL.md", "skill.wasm", "metadata.json", "LICENSE", "LICENSE.txt", "LICENSE.md"}
ALLOWED_DIRS = {"scripts", "references", "assets"}
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_SKILL_BYTES = 5 * 1024 * 1024

# Paths a pull request must not change: CI generates the first two, and the
# "Verify skill" workflow writes the third.
GENERATED = [
    (re.compile(r"^index\.db$"), "index.db is rebuilt by CI after merge"),
    (re.compile(r"^packages/"), "packages/ is rebuilt by CI after merge"),
    (re.compile(r"^skills/[^/]+/metadata\.json$"),
     "metadata.json is written by the Verify skill workflow"),
]
# Changing these re-checks every skill, so a change to the checks is tested.
RECHECK_ALL = re.compile(r"^(\.github/workflows/|scripts/)")


def safe(text: str) -> str:
    """Make untrusted text safe to print in a log or a Markdown table."""
    text = "".join(c if c.isprintable() else "?" for c in text)
    return text.replace("|", "\\|").replace("`", "'").replace("::", ": :")[:200]


def frontmatter(text: str) -> dict[str, str] | None:
    """Top-level `key: value` pairs from YAML frontmatter.

    Deliberately simple: kungfu parses the YAML properly in `kungfu validate`.
    Here we only need a few scalar fields.
    """
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields: dict[str, str] = {}
    index = 1
    while index < len(lines):
        line = lines[index]
        index += 1
        if line.strip() == "---":
            return fields
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*?)\s*$", line)
        if not m:
            continue
        value = m.group(2)
        if value[:1] in (">", "|"):
            parts = []
            while index < len(lines) and (
                lines[index].startswith((" ", "\t")) or not lines[index].strip()
            ):
                parts.append(lines[index].strip())
                index += 1
            if value.startswith(">"):
                # Folded: single line breaks become spaces, but a blank line
                # stays a line break, so it still counts towards the limit.
                folded = ""
                for part in parts:
                    if not part:
                        folded += "\n"
                    elif folded and not folded.endswith("\n"):
                        folded += " " + part
                    else:
                        folded += part
                value = folded.strip()
            else:
                # Literal: keep every line, blank ones included.
                value = "\n".join(parts).strip()
        elif len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        fields[m.group(1)] = value
    return None  # no closing ---


def check_skill(name: str) -> list[str]:
    """Errors for skills/<name>; an empty list means it passes."""
    errors: list[str] = []
    if len(name) > MAX_NAME or not NAME_RE.match(name):
        return ["folder name must be lowercase letters, digits and single hyphens, "
                "start with a letter, and be at most 64 characters"]
    if name.startswith(RESERVED_PREFIXES) or any(w in name for w in RESERVED_WORDS):
        errors.append("name uses a reserved prefix (openai-, test-) or word (anthropic, claude)")

    path = SKILLS / name
    if path.is_symlink() or not path.is_dir():
        return errors + ["must be a folder (not a file or symlink)"]

    total = 0
    for entry in sorted(path.rglob("*")):
        rel = entry.relative_to(path)
        if entry.is_symlink():
            errors.append(f"{safe(str(rel))}: symlinks are not allowed")
            continue
        top = rel.parts[0]
        if len(rel.parts) == 1:
            if entry.is_dir() and top not in ALLOWED_DIRS:
                errors.append(f"{safe(top)}/: unexpected folder (allowed: {', '.join(sorted(ALLOWED_DIRS))})")
            elif entry.is_file() and top not in ALLOWED_FILES:
                errors.append(f"{safe(top)}: unexpected file (allowed: {', '.join(sorted(ALLOWED_FILES))})")
        elif top not in ALLOWED_DIRS:
            continue  # already reported
        if entry.is_file():
            size = entry.stat().st_size
            total += size
            if size > MAX_FILE_BYTES:
                errors.append(f"{safe(str(rel))}: larger than {MAX_FILE_BYTES // 1024 // 1024} MB")
    if total > MAX_SKILL_BYTES:
        errors.append(f"skill is larger than {MAX_SKILL_BYTES // 1024 // 1024} MB in total")

    skill_md = path / "SKILL.md"
    if not skill_md.is_file():
        return errors + ["SKILL.md is missing"]
    try:
        fields = frontmatter(skill_md.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        return errors + ["SKILL.md is not UTF-8"]
    if fields is None:
        return errors + ["SKILL.md must start with YAML frontmatter between two --- lines"]
    if fields.get("name") != name:
        errors.append(f"frontmatter name '{safe(fields.get('name', ''))}' must equal the folder name '{name}'")
    description = fields.get("description", "")
    if not description:
        errors.append("frontmatter description is missing")
    elif len(description) > MAX_DESCRIPTION:
        errors.append(
            f"frontmatter description is {len(description)} characters; "
            f"the limit is {MAX_DESCRIPTION}"
        )
    if XML_TAG_RE.search(description):
        errors.append("frontmatter description must not contain XML tags")
    if not fields.get("license"):
        errors.append("frontmatter license is missing (for example: license: Apache-2.0)")
    elif fields["license"] not in ALLOWED_LICENSES:
        errors.append(
            f"frontmatter license '{safe(fields['license'])}' is not accepted; "
            "use an SPDX identifier listed in CONTRIBUTING.md"
        )
    return errors


def is_verified(name: str) -> bool:
    try:
        meta = json.loads((SKILLS / name / "metadata.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(meta, dict) and meta.get("verified") is True


def changed_paths() -> list[str]:
    out = subprocess.run(
        ["git", "diff", "--name-only", "-z", "--no-renames", "HEAD^1", "HEAD"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout
    return [p.decode("utf-8", "replace") for p in out.split(b"\0") if p]


def all_skills() -> list[str]:
    return sorted(p.name for p in SKILLS.iterdir()) if SKILLS.is_dir() else []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("paths", nargs="*", help="skill folders (default: all)")
    parser.add_argument("--pr", action="store_true", help="check the skills changed by HEAD")
    parser.add_argument("--list-out", help="write the names of skills to scan here")
    args = parser.parse_args()

    problems: list[str] = []  # not tied to one skill
    if args.pr:
        paths = changed_paths()
        for p in paths:
            for pattern, why in GENERATED:
                if pattern.match(p):
                    problems.append(f"{safe(p)}: don't change this in a pull request ({why})")
        names = sorted({p.split("/")[1] for p in paths if p.startswith("skills/") and p.count("/") >= 2})
        for p in paths:
            if p.startswith("skills/") and p.count("/") == 1:
                problems.append(f"{safe(p)}: put each skill in its own folder, skills/<name>/SKILL.md")
        if any(RECHECK_ALL.match(p) for p in paths):
            names = sorted(set(names) | set(all_skills()))
    elif args.paths:
        names = []
        for p in args.paths:
            parts = Path(p).parts
            names.append(parts[1] if len(parts) >= 2 and parts[0] == "skills" else Path(p).name)
    else:
        names = all_skills()

    results: dict[str, list[str]] = {}
    removed: list[str] = []
    for name in names:
        if args.pr and not (SKILLS / name).exists() and not (SKILLS / name).is_symlink():
            removed.append(name)
            continue
        results[name] = check_skill(name)

    failed = bool(problems) or any(results.values())
    for p in problems:
        print(f"error: {p}")
    for name, errs in results.items():
        label = safe(name)
        if errs:
            for e in errs:
                print(f"error: skills/{label}: {e}")
        else:
            print(f"ok: skills/{label}")
    for name in removed:
        print(f"note: skills/{safe(name)} is removed by this change")
    reverify = [n for n in results if args.pr and is_verified(n)]
    for name in reverify:
        print(f"note: skills/{safe(name)} is verified; a maintainer should re-verify it after merge")
    if not names and not problems:
        print("note: no skills to check")

    if args.list_out:
        ok = [n for n, errs in results.items() if not errs and NAME_RE.match(n)]
        Path(args.list_out).write_text("".join(f"{n}\n" for n in ok), encoding="utf-8")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("## Layout and frontmatter\n\n")
            for p in problems:
                f.write(f"- :x: {p}\n")
            if results:
                f.write("\n| Skill | Result |\n|---|---|\n")
                for name, errs in results.items():
                    cell = "pass" if not errs else "<br>".join(f"fail: {e}" for e in errs)
                    f.write(f"| `{safe(name)}` | {cell} |\n")
            for name in removed:
                f.write(f"\n- `{safe(name)}` is removed by this change.\n")
            for name in reverify:
                f.write(f"\n- `{safe(name)}` is marked verified. After merge, a maintainer "
                        "should review the change and run the Verify skill workflow again.\n")
            if not names and not problems:
                f.write("No skills changed.\n")
            f.write("\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
