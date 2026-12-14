---
name: hello-world
description: The smallest complete skill in this registry, used to check that kungfu can install and load skills from it. Use when the user asks to test the kungfu registry setup or says "hello world" to check that skills load, or copy it as a template for a new skill.
version: 1.1.0
author: kungfu-registry maintainers
license: Apache-2.0
tags: [example, template]
capabilities:
  network: none
---

# Hello world

A minimal, instructions-only skill. It exists so you can check that a kungfu installation can fetch, scan and load skills from this registry, and so contributors have the smallest valid skill to copy.

## Instructions

1. Reply with one line: `Hello from kungfu-registry. Skills from this registry are loading.`
2. If the user asked how to install skills from the registry, point them to the registry README.
3. Do nothing else: don't run commands, read files or use the network.

## Examples

```
User: hello world
Agent: Hello from kungfu-registry. Skills from this registry are loading.
```

Using it as a template: copy `skills/hello-world/` to `skills/<your-skill>/`, change `name` to the folder name, and rewrite the description and instructions.
