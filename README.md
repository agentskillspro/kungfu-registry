# kungfu-registry

[![Rebuild index](https://github.com/agentskillspro/kungfu-registry/actions/workflows/rebuild-index.yml/badge.svg)](https://github.com/agentskillspro/kungfu-registry/actions/workflows/rebuild-index.yml)
[![License](https://img.shields.io/github/license/agentskillspro/kungfu-registry)](LICENSE)

A public registry of Agent Skills (`SKILL.md`) for [kungfu](https://github.com/agentskillspro/kungfu), the tool that scans, sandboxes and serves skills on your own machines.

Every skill here has been through `kungfu validate` and `kungfu scan` in CI, and a maintainer has read it before merging. The registry is a plain Git repository: kungfu reads a SQLite index and zip packages straight from `raw.githubusercontent.com`, so there is no server to run.

## Skills

| Skill | What it does |
|---|---|
| [`commit-message`](skills/commit-message/SKILL.md) | Writes a git commit message that follows the repository's conventions. |
| [`changelog-entry`](skills/changelog-entry/SKILL.md) | Adds a CHANGELOG entry or release section in the file's existing format. |
| [`pr-description`](skills/pr-description/SKILL.md) | Writes a pull request title and description, filling in the PR template. |
| [`hello-world`](skills/hello-world/SKILL.md) | The smallest complete skill: checks that installs work, and is a template to copy. |
| [`medical-qa-research`](skills/medical-qa-research/SKILL.md) | Researches medical QA benchmarks (MedQA, MedMCQA, PubMedQA, MMLU clinical) and summarises datasets, baselines and evaluation caveats. |

The full, current list is in [`index.db`](index.db), or run `kungfu search` after adding the registry. Want a skill that isn't here? [Request it](https://github.com/agentskillspro/kungfu-registry/issues/new?template=1-request-skill.yml), or see the open [skill requests](https://github.com/agentskillspro/kungfu-registry/issues?q=is%3Aissue+is%3Aopen+label%3Askill-request).

## Install a skill

Install kungfu first. It isn't on crates.io yet, so build it from source:

```sh
cargo install --locked --git https://github.com/agentskillspro/kungfu kungfu-skills   # the command is `kungfu`
```

(or `brew install agentskillspro/tap/kungfu`). Then add this registry and install from it:

```sh
kungfu registry add --name kungfu-public \
  --url https://raw.githubusercontent.com/agentskillspro/kungfu-registry/main
kungfu update                                   # download index.db
kungfu search commit                            # find skills
kungfu install kungfu-public:commit-message     # download, check the checksum, scan, install
```

kungfu downloads the skill's zip from `packages/`, checks it against the SHA-256 in the index, and scans it again before installing. To read a skill before you install it, open its folder under [`skills/`](skills/).

### How the registry is laid out

```
skills/<name>/          # one folder per skill; the folder name is the skill's name
  SKILL.md              # frontmatter (name, description, license, ...) and instructions
  scripts/ references/ assets/   # optional
  skill.wasm            # optional: a WebAssembly module kungfu runs in its sandbox
  metadata.json         # written by the Verify skill workflow, not by contributors
index.db                # SQLite index read by `kungfu update` (generated)
packages/<name>-<version>.zip   # what `kungfu install` downloads (generated)
config/registry.toml    # the registry's name, URL and rules
scripts/                # the checks CI runs; you can run them locally
```

`index.db` and `packages/` are built from `skills/` by CI after each merge, in the format `kungfu registry build-index` writes (schema version 2; see kungfu's [registry docs](https://github.com/agentskillspro/kungfu/blob/main/docs/registry.md)). They are ordinary files in Git, not Git LFS, so the raw URLs serve their contents. Don't edit them by hand.

## Add a skill

Open a pull request that adds `skills/<name>/SKILL.md`. [CONTRIBUTING.md](CONTRIBUTING.md) has the rules for names and frontmatter, how to check a skill locally, and what reviewers look for. You don't need to know Rust: most skills are a single Markdown file.

## What CI checks

| Workflow | When | What it does | Token |
|---|---|---|---|
| [PR validation](.github/workflows/pr-validation.yml) | every pull request | Checks the layout and frontmatter of changed skills ([`scripts/check-skills.py`](scripts/check-skills.py)), then runs `kungfu validate` and `kungfu scan --fail-on critical` on each. Results are in the run's summary. | read-only |
| [Rebuild index](.github/workflows/rebuild-index.yml) | push to `main` that changes `skills/` | Re-checks and scans every skill on `main`, builds `index.db` and `packages/` with `kungfu registry build-index`, and commits them. kungfu runs in a read-only job; a second job only commits its output. | read-only, then `contents: write` |
| [Verify skill](.github/workflows/verify-skill.yml) | run by a maintainer | Marks a merged skill verified or unverified in its `metadata.json`, then rebuilds the index. | `contents: write`, on `main` only |

kungfu is built from source at a pinned commit until it has a release.

A merged skill starts **unverified**. A maintainer marks it **verified** after reviewing and trying it; `kungfu search --verified` shows only verified skills.

## Run your own registry

Fork this repository, replace the skills, and change the URL in `config/registry.toml` and in this README. Add the fork with `kungfu registry add --name <name> --url https://raw.githubusercontent.com/<owner>/<repo>/main`. For a private fork, add `--auth github` and set `GITHUB_TOKEN`.

## Security

Report a security problem with a skill or with this repository privately, through the **Security** tab (**Report a vulnerability**), not in a public issue. Problems with kungfu itself go to the [kungfu repository](https://github.com/agentskillspro/kungfu/security).

## License

The registry (workflows, scripts, configuration and the skills written by its maintainers) is licensed under the [Apache License 2.0](LICENSE). Each skill states its own licence in the `license` field of its `SKILL.md`; see [CONTRIBUTING.md](CONTRIBUTING.md#licence).
