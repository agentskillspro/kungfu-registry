"""Unit tests for scripts/check-skills.py.

Run from the repository root with:

    python3 -m unittest discover tests

Only the standard library is used. Each test builds skill folders in a
temporary directory and points the script's SKILLS constant at it, so the
real skills/ tree is never touched.
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    tomllib = None

ROOT = Path(__file__).resolve().parent.parent


def load_check_skills():
    """Import scripts/check-skills.py, whose name is not a valid module name."""
    path = ROOT / "scripts" / "check-skills.py"
    spec = importlib.util.spec_from_file_location("check_skills", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


check_skills = load_check_skills()


class CheckSkillTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.skills = Path(self.tmp.name) / "skills"
        self.skills.mkdir()
        original = check_skills.SKILLS
        check_skills.SKILLS = self.skills
        self.addCleanup(setattr, check_skills, "SKILLS", original)

    def make_skill(self, name="example-skill", *, fields=None, raw=None):
        """Create skills/<name>/SKILL.md; a field value of None omits the field."""
        folder = self.skills / name
        folder.mkdir(parents=True, exist_ok=True)
        if raw is None:
            values = {
                "name": name,
                "description": "Does an example thing.",
                "license": "Apache-2.0",
            }
            if fields:
                values.update(fields)
            lines = ["---"]
            lines += [
                f"{key}: {value}"
                for key, value in values.items()
                if value is not None
            ]
            lines += ["---", "", "# Example", ""]
            raw = "\n".join(lines)
        (folder / "SKILL.md").write_text(raw, encoding="utf-8")
        return folder

    def assert_has_error(self, errors, text):
        self.assertTrue(
            any(text in error for error in errors),
            f"expected an error containing {text!r}, got {errors!r}",
        )

    def assert_only_error(self, errors, text):
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(text, errors[0])

    def test_valid_versions(self):
        for version in (None, "1.2.3", "1.2.3-rc.1", "0.0.0", "1.2.3-alpha-beta.2"):
            with self.subTest(version=version):
                self.make_skill(fields={"version": version})
                self.assertEqual(check_skills.check_skill("example-skill"), [])

    def test_invalid_versions(self):
        for version in ("1.0 beta", "v2", "1.0.0/x", "", "1.2", "1.2.3+build", "1.2.3-"):
            with self.subTest(version=version):
                self.make_skill(fields={"version": version})
                self.assert_only_error(
                    check_skills.check_skill("example-skill"), "version"
                )

    def test_version_error_is_sanitized(self):
        version = "v2|`::bad"
        self.make_skill(fields={"version": version})
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, check_skills.safe(version))
        self.assertNotIn(version, errors[0])

    def test_valid_skill(self):
        folder = self.make_skill()
        (folder / "LICENSE").write_text("Apache-2.0\n", encoding="utf-8")
        for dirname, filename in [
            ("scripts", "run.py"),
            ("references", "guide.md"),
            ("assets", "logo.txt"),
        ]:
            subdir = folder / dirname
            subdir.mkdir()
            (subdir / filename).write_text("content\n", encoding="utf-8")
        self.assertEqual(check_skills.check_skill("example-skill"), [])

    def test_bad_folder_names(self):
        bad_names = [
            "Example-skill",  # uppercase
            "1example",  # must start with a letter
            "-example",  # leading hyphen
            "example-",  # trailing hyphen
            "example--skill",  # double hyphen
            "example_skill",  # underscore
            "example.skill",  # dot
            "a" * (check_skills.MAX_NAME + 1),  # too long
        ]
        for name in bad_names:
            with self.subTest(name=name):
                errors = check_skills.check_skill(name)
                self.assert_only_error(errors, "folder name must be")

    def test_reserved_prefixes(self):
        for name in ["openai-example", "test-example"]:
            with self.subTest(name=name):
                self.make_skill(name)
                errors = check_skills.check_skill(name)
                self.assert_only_error(errors, "reserved prefix")

    def test_reserved_words(self):
        for name in ["my-claude-skill", "anthropic-tools"]:
            with self.subTest(name=name):
                self.make_skill(name)
                errors = check_skills.check_skill(name)
                self.assert_only_error(errors, "reserved prefix")

    def test_name_frontmatter_mismatch(self):
        self.make_skill(fields={"name": "other-skill"})
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "must equal the folder name")

    def test_missing_description(self):
        self.make_skill(fields={"description": None})
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "description is missing")

    def test_missing_license(self):
        self.make_skill(fields={"license": None})
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "license is missing")

    def test_missing_frontmatter(self):
        self.make_skill(raw="# Example\n\nNo frontmatter here.\n")
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "must start with YAML frontmatter")

    def test_unclosed_frontmatter(self):
        raw = "---\nname: example-skill\ndescription: Does a thing.\n"
        self.make_skill(raw=raw)
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "must start with YAML frontmatter")

    def test_missing_skill_md(self):
        folder = self.skills / "example-skill"
        folder.mkdir()
        (folder / "LICENSE").write_text("Apache-2.0\n", encoding="utf-8")
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "SKILL.md is missing")

    def test_skill_must_be_a_folder(self):
        (self.skills / "plain-skill").write_text("not a folder\n")
        errors = check_skills.check_skill("plain-skill")
        self.assert_only_error(errors, "must be a folder")

    def test_unexpected_file(self):
        folder = self.make_skill()
        (folder / "notes.txt").write_text("hello\n", encoding="utf-8")
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "notes.txt: unexpected file")

    def test_unexpected_folder(self):
        folder = self.make_skill()
        docs = folder / "docs"
        docs.mkdir()
        (docs / "guide.md").write_text("hello\n", encoding="utf-8")
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "docs/: unexpected folder")

    def test_symlink_inside_skill(self):
        folder = self.make_skill()
        assets = folder / "assets"
        assets.mkdir()
        try:
            (assets / "link.md").symlink_to(folder / "SKILL.md")
        except OSError as exc:  # e.g. no symlink permission on Windows
            self.skipTest(f"cannot create symlinks: {exc}")
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "symlinks are not allowed")

    def test_symlinked_skill_folder(self):
        folder = self.make_skill()
        try:
            (self.skills / "linked-skill").symlink_to(
                folder, target_is_directory=True
            )
        except OSError as exc:
            self.skipTest(f"cannot create symlinks: {exc}")
        errors = check_skills.check_skill("linked-skill")
        self.assert_only_error(errors, "must be a folder")

    def test_file_over_2_mb(self):
        folder = self.make_skill()
        assets = folder / "assets"
        assets.mkdir()
        with open(assets / "big.bin", "wb") as f:
            f.truncate(check_skills.MAX_FILE_BYTES + 1)
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "larger than 2 MB")

    def test_skill_over_total_size_limit(self):
        folder = self.make_skill()
        assets = folder / "assets"
        assets.mkdir()
        # Three files under the per-file limit, over the total limit.
        for index in range(3):
            with open(assets / f"part-{index}.bin", "wb") as f:
                f.truncate(1_900_000)
        errors = check_skills.check_skill("example-skill")
        self.assert_only_error(errors, "larger than 5 MB in total")

    def test_all_skills_lists_folders_sorted(self):
        self.make_skill("zeta-skill")
        self.make_skill("alpha-skill")
        self.assertEqual(
            check_skills.all_skills(), ["alpha-skill", "zeta-skill"]
        )

    def test_all_skills_without_skills_dir(self):
        check_skills.SKILLS = self.skills / "does-not-exist"
        self.assertEqual(check_skills.all_skills(), [])

    def test_is_verified(self):
        folder = self.make_skill()
        self.assertFalse(check_skills.is_verified("example-skill"))
        metadata = folder / "metadata.json"
        metadata.write_text('{"verified": true}', encoding="utf-8")
        self.assertTrue(check_skills.is_verified("example-skill"))
        metadata.write_text('{"verified": false}', encoding="utf-8")
        self.assertFalse(check_skills.is_verified("example-skill"))
        metadata.write_text("not json", encoding="utf-8")
        self.assertFalse(check_skills.is_verified("example-skill"))


class FrontmatterTest(unittest.TestCase):
    def test_parses_fields_and_strips_quotes(self):
        text = (
            "---\n"
            'name: "example-skill"\n'
            "description: 'Does a thing: with a colon.'\n"
            "license: Apache-2.0\n"
            "---\n"
            "# Body\n"
        )
        self.assertEqual(
            check_skills.frontmatter(text),
            {
                "name": "example-skill",
                "description": "Does a thing: with a colon.",
                "license": "Apache-2.0",
            },
        )

    def test_no_frontmatter(self):
        self.assertIsNone(check_skills.frontmatter("# Body\n"))
        self.assertIsNone(check_skills.frontmatter(""))

    def test_unclosed_frontmatter(self):
        self.assertIsNone(check_skills.frontmatter("---\nname: example\n"))


class HelperTest(unittest.TestCase):
    def test_safe_escapes_log_and_table_syntax(self):
        self.assertEqual(
            check_skills.safe("a|b `code` ::command::"),
            "a\\|b 'code' : :command: :",
        )

    def test_safe_replaces_non_printable_and_truncates(self):
        self.assertEqual(check_skills.safe("a\x00b\n"), "a?b?")
        self.assertEqual(len(check_skills.safe("x" * 300)), 200)

    def test_generated_patterns(self):
        generated = [
            "index.db",
            "packages/example-skill.tar.gz",
            "skills/example-skill/metadata.json",
        ]
        for path in generated:
            with self.subTest(path=path):
                self.assertTrue(
                    any(
                        pattern.match(path)
                        for pattern, _ in check_skills.GENERATED
                    )
                )
        allowed = [
            "skills/example-skill/SKILL.md",
            "skills/example-skill/scripts/metadata.json",
            "index.db.bak",
            "metadata.json",
        ]
        for path in allowed:
            with self.subTest(path=path):
                self.assertFalse(
                    any(
                        pattern.match(path)
                        for pattern, _ in check_skills.GENERATED
                    )
                )

    def test_recheck_all_patterns(self):
        self.assertTrue(
            check_skills.RECHECK_ALL.match("scripts/check-skills.py")
        )
        self.assertTrue(
            check_skills.RECHECK_ALL.match(
                ".github/workflows/pr-validation.yml"
            )
        )
        self.assertFalse(
            check_skills.RECHECK_ALL.match("skills/example-skill/SKILL.md")
        )


@unittest.skipUnless(tomllib, "tomllib needs Python 3.11+")
class RegistryConstantsTest(unittest.TestCase):
    """The script's constants must match config/registry.toml."""

    @classmethod
    def setUpClass(cls):
        with open(ROOT / "config" / "registry.toml", "rb") as f:
            cls.config = tomllib.load(f)
        cls.skills = cls.config["skills"]

    def test_version_pattern(self):
        self.assertEqual(
            check_skills.VERSION_RE.pattern, self.skills["version_pattern"]
        )

    def test_name_rules(self):
        self.assertEqual(
            check_skills.NAME_RE.pattern, self.skills["name_pattern"]
        )
        self.assertEqual(check_skills.MAX_NAME, self.skills["max_name_length"])
        self.assertEqual(
            check_skills.RESERVED_PREFIXES,
            tuple(self.skills["reserved_prefixes"]),
        )
        self.assertEqual(
            check_skills.RESERVED_WORDS, tuple(self.skills["reserved_words"])
        )

    def test_layout_rules(self):
        self.assertEqual(
            check_skills.SKILLS, ROOT / self.skills["directory"]
        )
        self.assertEqual(
            check_skills.ALLOWED_FILES, set(self.skills["allowed_files"])
        )
        self.assertEqual(
            check_skills.ALLOWED_DIRS, set(self.skills["allowed_dirs"])
        )
        self.assertEqual(
            set(self.skills["required_fields"]),
            {"name", "description", "license"},
        )

    def test_size_limits(self):
        self.assertEqual(
            check_skills.MAX_FILE_BYTES,
            self.skills["max_file_mb"] * 1024 * 1024,
        )
        self.assertEqual(
            check_skills.MAX_SKILL_BYTES,
            self.skills["max_skill_mb"] * 1024 * 1024,
        )

    def test_generated_paths_match_index_config(self):
        index = self.config["index"]
        for path in [index["path"], f"{index['packages']}/example.tar.gz"]:
            with self.subTest(path=path):
                self.assertTrue(
                    any(
                        pattern.match(path)
                        for pattern, _ in check_skills.GENERATED
                    )
                )


if __name__ == "__main__":
    unittest.main()
