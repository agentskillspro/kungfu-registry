# Skill review checklist

Use this checklist when reviewing a skill before it is merged into the registry. It summarises the submission rules in the README.

## Submission shape

- [ ] The skill lives in `skills/<skill-name>/` with a `SKILL.md` file.
- [ ] The frontmatter includes a name, description, version, author, tags, and licence.
- [ ] The skill name is unique and matches its folder name.
- [ ] `index.db` is untouched, because CI rebuilds it from `skills/`.

## Safety review

- [ ] The skill does not ask for secrets, tokens, or private data it does not need.
- [ ] Any script the skill runs is readable and matches what the description promises.
- [ ] Network calls, file writes, and shell commands are easy to spot and justified.
- [ ] The licence allows redistribution through the registry.

## Before merging

- [ ] Validation and security scanning pass in CI.
- [ ] The `verified` flag is only set when a maintainer has reviewed the skill.
- [ ] The description helps a user decide whether the skill fits their task.
