# Skill review evidence checklist

Use this checklist when reviewing a skill before it is published in the registry. It records what was checked, not only whether the skill passed.

## Evidence to record

- Skill name, version, and source commit.
- Files reviewed, including scripts and configuration.
- Network access, file access, and command execution required by the skill.
- Link to the PR validation run, date, and results of `check-skills.py`, `kungfu validate`, and `kungfu scan`.
- For a suspected false positive, link the explanation in the PR. A clean scan is required.

## Reviewer checks

- Confirm the description matches what the skill actually does.
- Check that examples do not contain real credentials or private data.
- Verify that destructive actions require clear user approval.
- Note limits or unsupported environments in the listing.
