# FAQ and troubleshooting

This guide answers common questions about the kungfu registry, the public skill registry for the security scanned Agent Skills server. It complements the README, CONTRIBUTING.md and SECURITY.md.

## FAQ

### What belongs in this repository?

Registry data and supporting files for published skills belong here. Follow the contribution guidance for the expected folder layout and metadata before opening a pull request.

### Are skills checked before they are listed?

Skills are security scanned as part of the registry process. A clean scan is a useful signal, but users should still review a skill before trusting it with sensitive data or tools.

### How do I propose a new or updated skill?

Read CONTRIBUTING.md first, make the smallest change that adds or updates the skill, and explain the source and purpose of the skill in the pull request description.

### Where should security concerns go?

Use the process in SECURITY.md for vulnerabilities or unsafe skill content. Do not post secrets, tokens or private data in a public issue.

## Troubleshooting

### A skill does not appear in the registry

Check that the skill is in the expected location, its metadata is complete, and the registry index has been regenerated if the contribution process requires it. Search for the exact skill name to rule out a naming mismatch.

### Validation or scanning fails

Read the first error in the check output, fix that item, and run the same check again. Common causes are missing metadata, malformed files and content that needs a security review.

### A skill loads but behaves unexpectedly

Confirm the client is using the registry version you expect, clear any cached copy of the skill, and test with a fresh session. Include the skill name and version in any report.

### The index looks out of date

Compare the skill files with the generated index and follow the repository scripts or contribution notes for rebuilding it. Avoid editing generated data by hand unless the project guidance says to do so.

## Reporting a problem

Open an issue with the skill name, registry commit, client used, steps to reproduce, expected behaviour and the full text of any validation or scan error. Remove secrets and private data before posting.
