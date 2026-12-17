"""Standard-library regression tests for registry layout and configuration."""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_skills", ROOT / "scripts/check-skills.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class CheckSkillTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.skills = Path(tmp.name)
        patcher = patch.object(checker, "SKILLS", self.skills)
        patcher.start()
        self.addCleanup(patcher.stop)

    def skill(self, name="example-skill", **overrides):
        path = self.skills / name
        path.mkdir()
        fields = {"name": name, "description": "Synthetic example", "license": "MIT"}
        fields.update(overrides)
        text = "\n".join(f"{k}: {v}" for k, v in fields.items() if v is not None)
        (path / "SKILL.md").write_text(f"---\n{text}\n---\n# Example\n", encoding="utf-8")
        return path

    def assert_error(self, name, message):
        self.assertTrue(any(message in e for e in checker.check_skill(name)),
                        checker.check_skill(name))

    def test_valid_skill(self):
        path = self.skill()
        (path / "assets").mkdir()
        (path / "assets" / "sample.txt").write_text("synthetic", encoding="utf-8")
        self.assertEqual(checker.check_skill(path.name), [])

    def test_bad_names(self):
        for name in ("Uppercase", "two--hyphens", "1first", "a" * 65):
            with self.subTest(name=name):
                self.assert_error(name, "folder name must")

    def test_reserved_names(self):
        for name in ("openai-demo", "test-demo", "demo-claude", "anthropic-demo"):
            with self.subTest(name=name):
                self.skill(name)
                self.assert_error(name, "reserved prefix")

    def test_mismatched_name(self):
        path = self.skill()
        (path / "SKILL.md").write_text(
            "---\nname: different\ndescription: Example\nlicense: MIT\n---\n",
            encoding="utf-8",
        )
        self.assert_error(path.name, "must equal the folder name")

    def test_missing_fields(self):
        for field in ("description", "license"):
            with self.subTest(field=field):
                path = self.skill("missing-" + field, **{field: None})
                self.assert_error(path.name, f"frontmatter {field} is missing")

    def test_unexpected_entries(self):
        path = self.skill()
        (path / "extra.txt").touch()
        (path / "extra-dir").mkdir()
        self.assert_error(path.name, "unexpected file")
        self.assert_error(path.name, "unexpected folder")

    def test_symlink(self):
        path = self.skill()
        (path / "assets").mkdir()
        try:
            (path / "assets" / "link").symlink_to(path / "SKILL.md")
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"Symlinks unavailable: {exc}")
        self.assert_error(path.name, "symlinks are not allowed")

    def test_file_size(self):
        path = self.skill()
        (path / "assets").mkdir()
        with (path / "assets" / "large.bin").open("wb") as stream:
            stream.truncate(checker.MAX_FILE_BYTES + 1)
        self.assert_error(path.name, "larger than 2 MB")

    def test_total_size(self):
        path = self.skill()
        (path / "assets").mkdir()
        for i in range(3):
            with (path / "assets" / f"{i}.bin").open("wb") as stream:
                stream.truncate(checker.MAX_FILE_BYTES)
        self.assert_error(path.name, "skill is larger than 5 MB")

    def test_missing_frontmatter(self):
        path = self.skill()
        (path / "SKILL.md").write_text("# No frontmatter", encoding="utf-8")
        self.assert_error(path.name, "must start with YAML frontmatter")

    def test_generated_paths(self):
        for name in ("index.db", "packages/demo.zip", "skills/demo/metadata.json"):
            self.assertTrue(any(pattern.match(name) for pattern, _ in checker.GENERATED))
        self.assertFalse(any(pattern.match("skills/demo/SKILL.md")
                             for pattern, _ in checker.GENERATED))


@unittest.skipIf(sys.version_info < (3, 11), "tomllib requires Python 3.11")
class RegistryConfigTests(unittest.TestCase):
    def test_constants_match_registry(self):
        import tomllib

        with (ROOT / "config/registry.toml").open("rb") as stream:
            cfg = tomllib.load(stream)["skills"]
        self.assertEqual(checker.SKILLS.name, cfg["directory"])
        self.assertEqual(checker.NAME_RE.pattern, cfg["name_pattern"])
        self.assertEqual(checker.MAX_NAME, cfg["max_name_length"])
        self.assertEqual(checker.RESERVED_PREFIXES, tuple(cfg["reserved_prefixes"]))
        self.assertEqual(checker.RESERVED_WORDS, tuple(cfg["reserved_words"]))
        self.assertEqual(checker.ALLOWED_FILES, set(cfg["allowed_files"]))
        self.assertEqual(checker.ALLOWED_DIRS, set(cfg["allowed_dirs"]))
        self.assertEqual(checker.MAX_FILE_BYTES, cfg["max_file_mb"] * 1024**2)
        self.assertEqual(checker.MAX_SKILL_BYTES, cfg["max_skill_mb"] * 1024**2)


if __name__ == "__main__":
    unittest.main()
