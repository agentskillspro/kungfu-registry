---
name: commit-message
description: Write a clear git commit message for staged or recent changes, following the repository's own conventions (Conventional Commits, a ticket prefix, or plain imperative subjects). Use when the user asks for a commit message, asks you to commit, or wants an existing message reworded.
version: 1.0.0
author: kungfu-registry maintainers
license: Apache-2.0
tags: [git, commits, writing]
capabilities:
  network: none
---

# Commit message

Write a commit message that tells a reviewer, and someone reading `git log` a year from now, what changed and why.

## Instructions

1. **Look at the change, not the conversation.** Read the staged diff (`git diff --staged`; if nothing is staged, `git diff`, and say which one you used). Base the message on what the diff actually does. If the diff mixes unrelated changes, say so and suggest splitting it into separate commits before writing anything.
2. **Match the repository's conventions.** Read the last 20 subjects (`git log --oneline -20`) and any `CONTRIBUTING.md` or commit-lint config. If the project uses Conventional Commits (`feat:`, `fix(parser):`), a ticket prefix (`ABC-123:`), or sign-off lines, use them the same way. If there is no clear convention, use a plain imperative subject.
3. **Subject line:**
   - imperative mood: "Add", "Fix", "Remove", not "Added" or "Adds";
   - at most 72 characters, 50 if the project's history keeps them that short;
   - no trailing full stop;
   - specific: name the thing that changed ("Fix off-by-one in pagination cursor", not "Fix bug").
4. **Body** (skip it only for trivial changes such as a typo fix):
   - a blank line after the subject;
   - wrap at 72 characters;
   - explain *why* the change was needed and any effect that isn't obvious from the diff: behaviour changes, migrations, performance, compatibility;
   - don't narrate the diff line by line;
   - reference issues the way the project does ("Fixes #123", "Refs: ABC-123").
5. **Breaking changes:** say so explicitly. With Conventional Commits, use `!` after the type and a `BREAKING CHANGE:` footer.
6. **Keep trailers intact.** Preserve any `Co-authored-by:`, `Signed-off-by:` or similar lines the user or project requires, at the end, after a blank line.
7. **Check the message against the diff** before you finish: every claim in it should be visible in the change.
8. **Committing:** if the user asked you to commit, run `git commit` with the message. Otherwise show the message and let them commit.

Don't put credentials, internal hostnames or personal data from the diff into the message.

## Examples

A bug fix in a project with no special convention:

```
Fix pagination skipping the last item on each page

The cursor was advanced by page_size + 1 after each page, so one item
was never returned. Advance by page_size and add a test that walks a
list of 25 items in pages of 10.

Fixes #482
```

The same change in a project that uses Conventional Commits:

```
fix(api): stop pagination skipping the last item on each page
```

A breaking change:

```
feat(config)!: read settings from config.toml instead of settings.ini

settings.ini is no longer read. Run `app migrate-config` once to convert
an existing file.

BREAKING CHANGE: settings.ini is ignored; use config.toml.
```
