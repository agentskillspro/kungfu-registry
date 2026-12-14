# Contributing to kungfu-registry

Thanks for helping. This is a public registry of Agent Skills for [kungfu](https://github.com/agentskillspro/kungfu), the tool that scans, sandboxes and serves `SKILL.md` skills. Every skill here is validated and security-scanned by kungfu and read by a maintainer before it's merged. A skill can be a single Markdown file, so you don't need to know Rust to contribute.

> **Status, December 2026.** This registry was set up under the project's earlier name, OpenSkills, and is being moved over to kungfu. CI doesn't run yet ([#1](https://github.com/agentskillspro/kungfu-registry/issues/1)) and the index can't be read over raw URLs yet ([#2](https://github.com/agentskillspro/kungfu-registry/issues/2)). Pull requests are welcome now; until #1 is fixed, a maintainer runs the checks below by hand. Helping fix #1 or #2 is one of the most useful things you can do here.

Looking for something to work on? See [`good first issue`](https://github.com/agentskillspro/kungfu-registry/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) and [`skill-request`](https://github.com/agentskillspro/kungfu-registry/issues?q=is%3Aissue+is%3Aopen+label%3Askill-request). Comment on an issue to claim it.

## Add a skill

### 1. Folder layout

```
skills/
  <name>/
    SKILL.md          # required: frontmatter and instructions
    skill.wasm        # optional: a WebAssembly module kungfu runs in its sandbox
    scripts/          # optional: scripts the skill uses
    resources/        # optional: data files, templates
```

Binary files (`*.wasm`, `*.zip`) are stored with Git LFS (see `.gitattributes`), so run `git lfs install` before you commit one.

### 2. Frontmatter

Every `SKILL.md` needs `name` and `description`:

```markdown
---
name: summarize-changes
description: Summarize a git diff or a set of commits for a reviewer. Use when the user asks what changed, wants a PR description, or needs a changelog entry.
license: MIT
---

# Summarize changes

...instructions for the agent...
```

`name` rules (kungfu's validator enforces most of these, and the registry adds the reserved prefixes):

- lowercase letters, numbers and hyphens; at most 64 characters; starts with a letter;
- no leading, trailing or double hyphens;
- must not contain `anthropic` or `claude`, and must not start with `openai-`, `test-` or `_`;
- must equal the folder name.

`description` is required, at most 1,024 characters, with no XML tags. Say what the skill does **and when to use it**.

Skills that run code can also declare kungfu's runtime and capability settings. Declare only what the skill needs: reviewers reject over-broad requests.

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

State the skill's licence in the `license` field.

### 3. Check it locally

Install kungfu. It isn't on crates.io or npm yet, so build it from source with one of:

```sh
brew install agentskillspro/tap/kungfu                                          # macOS, Linux (builds from source)
cargo install --locked --git https://github.com/agentskillspro/kungfu kungfu-skills   # the command is `kungfu`
```

Then, from the root of your fork:

```sh
kungfu validate skills/<name>                 # the manifest and files are valid
kungfu scan skills/<name>                     # security scan; exits 3 on critical findings
kungfu scan skills/<name> --format json       # the same, with rule ids and snippets
```

A clean scan is required. If the scanner flags something you believe is a false positive, say so in the PR and explain why; don't work around the rule.

### 4. Open a pull request

Title it `Add skill: <name>` and fill in the checklist. Once CI is repaired ([#1](https://github.com/agentskillspro/kungfu-registry/issues/1)), `.github/workflows/pr-validation.yml` will, for each changed skill:

1. run `kungfu validate`;
2. check that the frontmatter `name` matches the folder and doesn't use a reserved prefix;
3. post the results as a PR comment.

Then a maintainer reviews the instructions, the declared capabilities and any code. A merged skill starts as **unverified**; maintainers mark it **verified** (`/verify <name>` in a PR comment) after review and testing.

## Other ways to help

- **Request a skill** with the "Request a skill" issue form.
- **Report a problem** with an existing skill with the "Report a problem with a skill" form.
- **Help repair the registry**: [#1](https://github.com/agentskillspro/kungfu-registry/issues/1), [#2](https://github.com/agentskillspro/kungfu-registry/issues/2) and [#3](https://github.com/agentskillspro/kungfu-registry/issues/3).
- **Answer questions** in [Discussions Q&A](https://github.com/agentskillspro/kungfu-registry/discussions/categories/q-a).

## Security

Never report a security problem in a public issue, pull request or discussion. Open this repository's **Security** tab and choose **Report a vulnerability** instead. That includes a skill in this registry that tries to exfiltrate data, inject instructions, or get past kungfu's scanner or sandbox. Problems with kungfu itself go to the [kungfu repository](https://github.com/agentskillspro/kungfu)'s Security tab.

## More

- AgentSkillsPro [contributing guide](https://github.com/agentskillspro/.github/blob/main/CONTRIBUTING.md) and [Code of Conduct](https://github.com/agentskillspro/.github/blob/main/CODE_OF_CONDUCT.md)
- [Call for contributors](https://github.com/agentskillspro/.github/discussions/3) and the [Open Source Mentorship Programme](https://github.com/agentskillspro/.github/discussions/2)
- The [AgentSkillsPro roadmap board](https://github.com/orgs/agentskillspro/projects/1)
