#!/usr/bin/env python3
"""Summarise or compare kungfu registry indexes (index.db).

  python3 scripts/index-summary.py index.db             # Markdown table of skills
  python3 scripts/index-summary.py index.db --expect 4  # ...and fail unless it lists 4
  python3 scripts/index-summary.py --same old.db new.db # exit 0 if they list the same skills

`kungfu registry build-index` stamps every build with the time, so --same
compares the skill rows only, ignoring build and publish times.

Exit status: 0 for success/equal, 1 for different indexes or a wrong count,
and 2 for an unreadable index or invalid arguments.
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

COLUMNS = "name, version, description, checksum, download_url, verified, verified_at, verified_by"


def rows(path: str) -> list[tuple]:
    try:
        if not Path(path).is_file():
            raise FileNotFoundError("not a regular file")
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            return con.execute(f"SELECT {COLUMNS} FROM skills ORDER BY name").fetchall()
        finally:
            con.close()
    except (OSError, sqlite3.DatabaseError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("index", nargs="+")
    parser.add_argument("--expect", type=int, help="number of skills the index must list")
    parser.add_argument("--same", action="store_true", help="compare two indexes")
    args = parser.parse_args()

    if args.same and len(args.index) != 2:
        parser.error("--same takes two indexes")
    try:
        if args.same:
            return 0 if rows(args.index[0]) == rows(args.index[1]) else 1
        found = rows(args.index[0])
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print("## Index\n")
    print("| Skill | Version | Verified | Package |")
    print("|---|---|---|---|")
    for name, version, _desc, _sum, url, verified, _at, by in found:
        mark = f"yes ({by})" if verified else "no"
        print(f"| `{name}` | {version} | {mark} | `{url}` |")
    print(f"\n{len(found)} skills.\n")
    if args.expect is not None and len(found) != args.expect:
        print(f"Expected {args.expect} skills; kungfu skipped some. Check their frontmatter.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
