## What this adds or changes

<!-- One or two sentences. Link the issue if there is one: "Closes #12". -->

## Checklist

- [ ] The skill is `skills/<name>/SKILL.md`, and the folder name equals the frontmatter `name`.
- [ ] The name follows the rules in CONTRIBUTING.md (no `anthropic`/`claude`, no reserved prefix).
- [ ] `description` says what the skill does **and when to use it** (max 1,024 characters).
- [ ] `kungfu validate skills/<name>` passes.
- [ ] `kungfu scan skills/<name>` reports no critical findings (explain any warnings below).
- [ ] Declared `capabilities` are the minimum the skill needs.
- [ ] Binary files (`*.wasm`, `*.zip`) are committed through Git LFS.
- [ ] No secrets, and no instructions to fetch and run remote code.
- [ ] The `license` field is set, and I have the right to contribute this skill.

## How I tested it

<!-- kungfu version, scan output summary, and the agent and prompts you tried. -->
