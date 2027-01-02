# Changelog

All notable changes to this registry (its workflows, scripts and the skills
it ships) are documented in this file. Each skill also carries its own
version in its `SKILL.md`.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

No versions have been tagged yet. The current state of the registry:

### Added

- Unit tests for `scripts/index-summary.py` (#18).
- Skills: `commit-message`, `changelog-entry`, `pr-description`,
  `hello-world` and `medical-qa-research`.
- Pull request validation: `scripts/check-skills.py` layout and frontmatter
  rules, then `kungfu validate` and `kungfu scan` on each changed skill, with
  unit tests for the checker.
- The Rebuild index workflow, which publishes `index.db` and `packages/` on
  `main` so kungfu can use the repository as a standard registry.
- The Verify skill workflow, which records a maintainer's review in a
  skill's `metadata.json`.

### Fixed

- `scripts/check-skills.py` now enforces the 1,024-character description
  limit and the no-XML-tags rule, including descriptions written as YAML
  block scalars (#8).
- `scripts/index-summary.py` reports a missing or unreadable index instead of treating it as empty (#19).

### Changed

- The README Skills table now lists `medical-qa-research` (#17).

- `check-skills.py` accepts only listed SPDX licence identifiers in `license` (#20).

- The repository now serves kungfu; the earlier OpenSkills commands and
  Git LFS storage for the index are gone.

[Unreleased]: https://github.com/agentskillspro/kungfu-registry/commits/main
