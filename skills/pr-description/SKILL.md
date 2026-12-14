---
name: pr-description
description: Write a pull request title and description from a branch's changes, filling in the repository's PR template if it has one. Use when the user asks you to open a pull request, write or improve a PR description, or summarise a branch for reviewers.
version: 1.0.0
author: kungfu-registry maintainers
license: Apache-2.0
tags: [git, github, pull-requests, writing]
capabilities:
  network: none
---

# Pull request description

Give reviewers what they need to review the change quickly: what it does, why, how it was tested, and what to look at closely.

## Instructions

1. **Collect the change.** Find the base branch (usually `main`; check what the repository uses). Read `git log --oneline <base>..HEAD` and `git diff <base>...HEAD`. Read the diff, not only the commit subjects.
2. **Use the template.** Look for `.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `docs/pull_request_template.md` or a `.github/PULL_REQUEST_TEMPLATE/` folder. If there is one, fill in every section it has, in its order, and keep its checklists. Tick a checklist item only if you have checked it yourself; otherwise leave it unticked and say why.
3. **Title:** one line, at most about 70 characters, saying what the PR does ("Add retry with backoff to the webhook sender"). Follow the repository's convention if its recent PR titles have one (Conventional Commits, ticket prefix).
4. **Description**, if there is no template:
   - **What and why:** two to four sentences. Lead with the problem or the goal, then the approach.
   - **Changes:** a short list of the notable changes, grouped by area. Skip trivial ones.
   - **Testing:** what you ran and what you saw: test commands, manual steps, screenshots for UI changes. If something wasn't tested, say so.
   - **Notes for reviewers:** risky parts, decisions you'd like a second opinion on, follow-up work left out on purpose.
   - **Links:** the issue it closes ("Closes #123") and related PRs.
5. **Be accurate.** Don't claim tests pass unless you ran them in this session. Don't describe changes that aren't in the diff. Keep it short: a reviewer should be able to read it in under a minute.
6. **Breaking changes and migrations** go near the top, in bold, with what users or operators must do.
7. **Opening the PR:** if the user asked you to open it and the GitHub CLI is available, use `gh pr create --title "<title>" --body-file <file>`, writing the body to a file so Markdown and quotes survive. Otherwise give the user the title and body to paste.

## Examples

```markdown
Add retry with backoff to the webhook sender

Webhook deliveries failed permanently on the first timeout, so a short
outage on the receiving side lost events. Deliveries now retry up to five
times with exponential backoff (1 s to 16 s) before they are marked failed.

### Changes
- `webhooks/sender.py`: retry loop with jittered backoff; the attempt count is stored on the delivery.
- Migration `0042` adds `attempts` to `webhook_deliveries`.
- The admin page shows the attempt count.

### Testing
- `pytest tests/webhooks` passes, including new tests for the retry and give-up paths.
- Ran locally against a receiver that fails twice, then succeeds: delivered on the third attempt.

### Notes for reviewers
The backoff is capped at 16 s so a full retry cycle stays under a minute; happy to make it configurable.

Closes #318
```
