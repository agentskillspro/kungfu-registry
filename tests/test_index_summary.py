"""Test index summaries, row comparisons and unreadable index errors."""

import importlib.util
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "index-summary.py"
spec = importlib.util.spec_from_file_location("index_summary", SCRIPT)
index_summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(index_summary)


class IndexSummaryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def database(self, name, *skills):
        path = self.root / name
        with closing(sqlite3.connect(path)) as con, con:
            con.execute(
                "CREATE TABLE skills (name TEXT, version TEXT, description TEXT, "
                "checksum TEXT, download_url TEXT, verified INTEGER, "
                "verified_at TEXT, verified_by TEXT)"
            )
            con.executemany(
                "INSERT INTO skills VALUES (?, '1', 'example', 'hash', 'package.zip', 0, NULL, NULL)",
                [(skill,) for skill in skills],
            )
        return path

    def run_summary(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            capture_output=True, text=True, check=False,
        )

    def test_expect_two_and_display_verification_per_skill(self):
        path = self.database("skills.db", "bravo", "alpha")
        with closing(sqlite3.connect(path)) as con, con:
            con.execute("UPDATE skills SET verified = 1, verified_by = 'reviewer' WHERE name = 'alpha'")

        result = self.run_summary(path, "--expect", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = [line for line in result.stdout.splitlines() if line.startswith("| `")]
        self.assertEqual(rows, [
            "| `alpha` | 1 | yes (reviewer) | `package.zip` |",
            "| `bravo` | 1 | no | `package.zip` |",
        ])

    def test_same_ignores_insertion_order_but_compares_checksums(self):
        first = self.database("first.db", "alpha", "bravo")
        second = self.database("second.db", "bravo", "alpha")
        self.assertEqual(self.run_summary("--same", first, second).returncode, 0)

        with closing(sqlite3.connect(second)) as con, con:
            con.execute("UPDATE skills SET checksum = 'changed' WHERE name = 'bravo'")
        self.assertEqual(self.run_summary("--same", first, second).returncode, 1)

    def test_invalid_indexes_are_errors_in_display_and_comparison(self):
        missing = self.root / "missing.db"
        corrupt = self.root / "corrupt.db"
        corrupt.write_bytes(b"not a SQLite database")
        no_table = self.root / "no-table.db"
        with closing(sqlite3.connect(no_table)) as con, con:
            con.execute("CREATE TABLE unrelated (value TEXT)")
        valid = self.database("valid.db")
        for path in (missing, corrupt, no_table):
            for args in ((path,), ("--same", path, valid), ("--same", valid, path)):
                with self.subTest(path=path.name, args=args):
                    result = self.run_summary(*args)
                    self.assertEqual(result.returncode, 2, result)
                    self.assertTrue(result.stderr.startswith("error:"), result.stderr)
                    self.assertIn(str(path), result.stderr)
                    self.assertEqual(result.stdout, "")
                    with self.assertRaises(ValueError):
                        index_summary.rows(str(path))
        self.assertFalse(missing.exists())

    def test_two_missing_indexes_are_not_equal(self):
        result = self.run_summary("--same", self.root / "a.db", self.root / "b.db")
        self.assertEqual(result.returncode, 2)
        self.assertIn("error:", result.stderr)

    def test_valid_empty_index_still_displays_and_compares(self):
        first = self.database("first.db")
        second = self.database("second.db")
        result = self.run_summary(first, "--expect", "0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("0 skills.", result.stdout)
        self.assertEqual(result.stderr, "")
        self.assertEqual(self.run_summary("--same", first, second).returncode, 0)

    def test_different_indexes_and_wrong_counts_still_exit_one(self):
        empty = self.database("empty.db")
        populated = self.database("populated.db", "example-skill")
        self.assertEqual(self.run_summary("--same", empty, populated).returncode, 1)
        result = self.run_summary(populated, "--expect", "2")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Expected 2 skills", result.stderr)
        self.assertIn("example-skill", result.stdout)
