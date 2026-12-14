# AGENTS.md

Guidance for coding agents working in this repository.

## What this is

A public skill registry for [kungfu](https://github.com/agentskillspro/kungfu). Skills live in `skills/<name>/` (`SKILL.md`, optional `skill.wasm`, `scripts/`, `resources/`). `config/registry.toml` and `config/whitelist.toml` configure the registry; `index.db` is a SQLite index built by `kungfu registry build-index`. The repository was created under the earlier name OpenSkills and is being moved to kungfu: see issues #1 to #3 before relying on CI or the index.

## Commands

Install kungfu with `brew install agentskillspro/tap/kungfu` or `cargo install --locked --git https://github.com/agentskillspro/kungfu kungfu-skills` (the command is `kungfu`).

```sh
kungfu validate skills/<name>        # manifest and files
kungfu scan skills/<name>            # security scan; exit code 3 on critical findings
kungfu registry build-index --help   # maintainers: rebuild index.db
```

The workflows in `.github/workflows/` are broken until #1 is fixed; don't treat a missing CI run as a pass.

## Conventions

- Folder name = frontmatter `name`: lowercase letters, digits, hyphens, starting with a letter; no `anthropic`/`claude`; no `openai-`, `test-` or `_` prefix.
- `description` says what the skill does and when to use it.
- Declare the minimum `capabilities`; prefer `network: none`.
- `*.db`, `*.wasm` and `*.zip` are Git LFS files.

## Don't

- Don't weaken or bypass a scanner finding to get a skill merged; explain false positives in the PR instead.
- Don't edit `index.db` or `metadata.json` verification fields by hand.
- Don't add skills that fetch and run remote code.

## Picking work

Issues labelled `agent-ready` name the files and say when the work is done. All open work is on the [AgentSkillsPro roadmap board](https://github.com/orgs/agentskillspro/projects/1). See [CONTRIBUTING.md](CONTRIBUTING.md).
