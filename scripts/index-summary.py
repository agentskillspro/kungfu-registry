#!/usr/bin/env python3
"""Summarise or compare kungfu registry indexes (index.db).

  python3 scripts/index-summary.py index.db             # Markdown table of skills
  python3 scripts/index-summary.py index.db --expect 4  # ...and fail unless it lists 4
  python3 scripts/index-summary.py --same old.db new.db # exit 0 if they list the same skills

`kungfu registry build-index` stamps every build with the time, so --same
compares the skill rows only, ignoring build and publish times.
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

COLUMNS = "name, version, description, checksum, download_url, verified, verified_at, verified_by"


def rows(path: str) -> list[tuple]:
    if not Path(path).is_file():
        return []
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return con.execute(f"SELECT {COLUMNS} FROM skills ORDER BY name").fetchall()
    except sqlite3.DatabaseError:
        return []
    finally:
        con.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("index", nargs="+")
    parser.add_argument("--expect", type=int, help="number of skills the index must list")
    parser.add_argument("--same", action="store_true", help="compare two indexes")
    args = parser.parse_args()

    if args.same:
        if len(args.index) != 2:
            parser.error("--same takes two indexes")
        return 0 if rows(args.index[0]) == rows(args.index[1]) else 1

    found = rows(args.index[0])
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
