# Contributing to kungfu-registry

Thanks for helping. This is a public registry of Agent Skills for [kungfu](https://github.com/agentskillspro/kungfu), the tool that scans, sandboxes and serves `SKILL.md` skills. Every skill here is validated and security-scanned by kungfu and read by a maintainer before it's merged. A skill can be a single Markdown file, so you don't need to know Rust to contribute.

Looking for something to work on? See [`good first issue`](https://github.com/agentskillspro/kungfu-registry/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) and [`skill-request`](https://github.com/agentskillspro/kungfu-registry/issues?q=is%3Aissue+is%3Aopen+label%3Askill-request). Comment on an issue to claim it.

## Add a skill

The skills already in [`skills/`](skills/) are good models: [`commit-message`](skills/commit-message/SKILL.md) is a typical instructions-only skill, and [`hello-world`](skills/hello-world/SKILL.md) is the smallest one that passes every check.

### 1. Folder layout

```
skills/
  <name>/
    SKILL.md          # required: frontmatter and instructions
    scripts/          # optional: scripts the skill uses
    references/       # optional: longer docs the agent reads when needed
    assets/           # optional: templates and data files
    skill.wasm        # optional: a WebAssembly module kungfu runs in its sandbox
    LICENSE           # optional: the full licence text, if the licence needs it
```

Nothing else may go in the folder. Each file must be under 2 MB, and the whole skill under 5 MB. No symlinks. Don't add `metadata.json`: the Verify skill workflow writes it (see step 5). Binary files are committed as ordinary Git files, not with Git LFS.

### 2. Frontmatter

Every `SKILL.md` needs `name`, `description` and `license`:

```markdown
---
name: summarize-changes
description: Summarize a git diff or a set of commits for a reviewer. Use when the user asks what changed, wants a PR description, or needs a changelog entry.
license: Apache-2.0
version: 1.0.0
author: your-github-handle
tags: [git, review]
capabilities:
  network: none
---

# Summarize changes

## Instructions

...what the agent should do, step by step...

## Examples

...one or two worked examples...
```

`name` rules (kungfu's validator enforces most of these, and the registry adds the rest):

- lowercase letters, numbers and single hyphens; at most 64 characters; starts with a letter;
- no leading, trailing or double hyphens;
- must not contain `anthropic` or `claude`, and must not start with `openai-` or `test-`;
- must equal the folder name.

`description` is required, at most 1,024 characters (blank lines in a block scalar count too), with no XML tags. A literal block (`description: |`) keeps its line breaks, blank lines included; a folded block (`description: >`) joins lines with spaces but keeps a blank line as a line break. Say what the skill does **and when to use it**: agents decide whether to load a skill from its description.

`license` is required: an [SPDX identifier](https://spdx.org/licenses/) for an open source licence, such as `Apache-2.0` or `MIT`. See [Licence](#licence).

`version`, `author` and `tags` are optional, and `kungfu validate` recommends them. Bump `version` when you change a published skill: kungfu installs by version, and the index publishes `packages/<name>-<version>.zip`.

kungfu also recommends `## Instructions` and `## Examples` sections in the body.

Skills that run code can also declare kungfu's runtime and capability settings. Declare only what the skill needs: reviewers reject over-broad requests. Instructions-only skills should say `network: none`.

```yaml
runtime:
  type: wasm            # the sandboxed WebAssembly runtime
  module: skill.wasm
  timeout_ms: 30000
  max_memory_mb: 128
capabilities:
  network: none         # none, outbound or full
  allowed_hosts: []     # hosts the skill may contact, if it needs the network
  env_vars: []          # environment variables the skill may read
  filesystem: []        # read-only paths
```

### 3. Check it locally

Install kungfu. It isn't on crates.io or npm yet, so build it from source with one of:

```sh
brew install agentskillspro/tap/kungfu                                          # macOS, Linux (builds from source)
cargo install --locked --git https://github.com/agentskillspro/kungfu kungfu-skills   # the command is `kungfu`
```

Then, from the root of your fork:

```sh
python3 scripts/check-skills.py skills/<name>   # the registry's layout and frontmatter rules
kungfu validate skills/<name>                   # the Agent Skills format
kungfu scan skills/<name>                       # security scan; exits 3 on critical findings
kungfu scan skills/<name> --format json         # the same, with rule ids and snippets
```

A clean scan is required. If the scanner flags something you believe is a false positive, say so in the PR and explain why; don't work around the rule. Try the skill with an agent too: give it two or three prompts that should trigger it and one that shouldn't.

### 4. Open a pull request

Title it `Add skill: <name>` and fill in the checklist. The [PR validation](.github/workflows/pr-validation.yml) workflow then, for each skill the PR adds or changes:

1. runs `scripts/check-skills.py`: the folder layout, that the frontmatter `name` matches the folder and avoids reserved names, that `description` is set and within 1,024 characters with no XML tags, and `license` is set, size limits, and that the PR doesn't edit generated files (`index.db`, `packages/`, `metadata.json`);
2. runs `kungfu validate`;
3. runs `kungfu scan --fail-on critical`.

The results are in the summary of the workflow run (open the **Checks** tab, then **PR validation**), and the full output, including scanner warnings, is in the job log. The workflow has a read-only token, so it doesn't comment on the PR.

Then a maintainer reviews the instructions, the declared capabilities and any code.

### 5. After merge

The [Rebuild index](.github/workflows/rebuild-index.yml) workflow scans the skills on `main` again, rebuilds `index.db` and `packages/`, and commits them, so the skill can be installed with `kungfu install` within a few minutes.

A merged skill starts as **unverified**. A maintainer marks it **verified** after reviewing and trying it, by running the [Verify skill](.github/workflows/verify-skill.yml) workflow (`gh workflow run verify-skill.yml -f skill=<name> -f action=verify`). That writes `skills/<name>/metadata.json` on `main` and rebuilds the index. If a later PR changes a verified skill, the PR check says so, and a maintainer reviews the change and verifies it again.

## Licence

The registry itself (workflows, scripts, configuration, docs, and the skills its maintainers wrote) is licensed under the [Apache License 2.0](LICENSE).

Accepted skill `license` identifiers are `Apache-2.0`, `MIT`, `BSD-2-Clause`,
`BSD-3-Clause`, `ISC`, `MPL-2.0`, `CC0-1.0` and `CC-BY-4.0`. If you need another
SPDX identifier, ask in your pull request before adding it.

Each skill is licensed under the licence named in its `license` field. By contributing a skill, you confirm that you wrote it or have the right to contribute it under that licence, and that the licence allows the registry to redistribute it. If you're unsure, use `Apache-2.0`. Contributions to anything other than a skill are made under Apache-2.0.

## Other ways to help

- **Request a skill** with the "Request a skill" issue form.
- **Report a problem** with an existing skill with the "Report a problem with a skill" form.
- **Improve the checks**: `scripts/check-skills.py` and the workflows in `.github/workflows/`.
- **Answer questions** in [Discussions Q&A](https://github.com/agentskillspro/kungfu-registry/discussions/categories/q-a).

## Releasing

Skills are versioned on their own, in their `SKILL.md`. To tag a release of the registry as a whole, add a `## [X.Y.Z] - YYYY-MM-DD` section to [CHANGELOG.md](CHANGELOG.md) (moving the entries out of `[Unreleased]`), then tag the commit `vX.Y.Z` and push the tag. The release workflow creates the GitHub release with that section as its notes, and fails if the section is missing.

## Security

Never report a security problem in a public issue, pull request or discussion. Open this repository's **Security** tab and choose **Report a vulnerability** instead. That includes a skill in this registry that tries to exfiltrate data, inject instructions, or get past kungfu's scanner or sandbox. Problems with kungfu itself go to the [kungfu repository](https://github.com/agentskillspro/kungfu)'s Security tab.

## More

- AgentSkillsPro [contributing guide](https://github.com/agentskillspro/.github/blob/main/CONTRIBUTING.md) and [Code of Conduct](https://github.com/agentskillspro/.github/blob/main/CODE_OF_CONDUCT.md)
- [Call for contributors](https://github.com/agentskillspro/.github/discussions/3) and the [Open Source Mentorship Programme](https://github.com/agentskillspro/.github/discussions/2)
- The [AgentSkillsPro roadmap board](https://github.com/orgs/agentskillspro/projects/1)
