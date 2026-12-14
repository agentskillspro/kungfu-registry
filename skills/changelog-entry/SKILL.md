---
name: changelog-entry
description: Add an entry to a project's CHANGELOG for a change, a pull request or a release, in the format the file already uses (Keep a Changelog by default). Use when the user asks to update the changelog, write release notes for a version, or record what a PR changed for users.
version: 1.0.0
author: kungfu-registry maintainers
license: Apache-2.0
tags: [changelog, release, writing]
capabilities:
  network: none
---

# Changelog entry

Record a change the way the project's users need to read it: what is different for them, not how the code was written.

## Instructions

1. **Find the changelog.** Look for `CHANGELOG.md`, `CHANGES.md`, `HISTORY.md` or `NEWS.md` at the root of the repository. If there is none, ask before creating one; if the user agrees, create `CHANGELOG.md` in the Keep a Changelog format with an `## [Unreleased]` section.
2. **Learn its format from the file itself.** Note the heading style for versions and dates, the section names (Keep a Changelog uses `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`), how entries link to issues or PRs, and whether entries credit authors. Follow what is there, even if it differs from the default below.
3. **Work out what changed** from the diff, the PR description or the commits since the last release (`git log <last-tag>..HEAD --oneline`). Read the change itself when a commit subject is vague.
4. **Write for users.** One entry per user-visible change:
   - start with what the user can now do, or what is now different: "Add `--dry-run` to `deploy`", "Fix crash when the config file is empty";
   - leave out refactors, test-only changes and CI changes unless they affect users;
   - name the affected command, option, API or setting;
   - link the issue or PR the way the file already does.
5. **Put it in the right place.** New entries go under `## [Unreleased]`, in the right section, unless the user is cutting a release.
6. **Cutting a release:** rename `[Unreleased]` to the version and today's date (`## [1.4.0] - 2026-03-02`), add a fresh empty `[Unreleased]` section above it, and update the comparison links at the bottom of the file if it has them. Use the version the user gives you; if they don't give one, suggest one from the changes (a breaking change means a new major version under semantic versioning) and ask.
7. **Call out what needs action.** Breaking changes, removals and security fixes should say what the user has to do, in the entry itself.
8. **Don't rewrite history.** Leave entries for released versions alone unless the user asks you to correct one.

## Examples

Adding two entries to an existing Keep a Changelog file:

```markdown
## [Unreleased]

### Added

- `deploy --dry-run` prints the plan without changing anything ([#211](https://github.com/example/app/pull/211)).

### Fixed

- `app init` no longer fails when the config file exists but is empty ([#208](https://github.com/example/app/issues/208)).
```

Cutting the release later:

```markdown
## [Unreleased]

## [1.4.0] - 2026-03-02

### Added

- `deploy --dry-run` prints the plan without changing anything ([#211](https://github.com/example/app/pull/211)).
```

A breaking change, with what the user has to do:

```markdown
### Removed

- **Breaking:** `settings.ini` is no longer read. Run `app migrate-config` once to convert it to `config.toml`.
```
