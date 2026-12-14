# kungfu-registry

A public skill registry for [kungfu](https://github.com/agentskillspro/kungfu) (formerly OpenSkills).

> **Note:** the rest of this README predates the rename. The `openskills` CLI and the `openskills/*` GitHub URLs below no longer exist: the CLI is now `kungfu` (see the [kungfu README](https://github.com/agentskillspro/kungfu#readme)), and this repository is `agentskillspro/kungfu-registry`. CI is being repaired ([#1](https://github.com/agentskillspro/kungfu-registry/issues/1)) and the index can't be read over raw URLs yet ([#2](https://github.com/agentskillspro/kungfu-registry/issues/2)). To contribute a skill, follow [CONTRIBUTING.md](CONTRIBUTING.md).

## Overview

This repository serves as a public registry for OpenSkills-compatible skills. It provides:

- **Skill Index**: SQLite database (`index.db`) containing metadata for all published skills
- **Skill Packages**: Individual skill directories with SKILL.md manifests and WASM modules
- **Verification Status**: Skills are marked as verified or unverified based on review

## Using the Registry

### Configure the Runtime

The OpenSkills runtime uses this registry by default. To configure:

```bash
# Update skill index
openskills update

# Search for skills
openskills search "pdf processing"

# Search only verified skills
openskills search "pdf processing" --verified

# Install a skill
openskills install pdf-processor

# Install from this specific registry
openskills install pdf-processor --registry openskills-public
```

### URLs

| Resource | URL |
|----------|-----|
| Index Database | `https://raw.githubusercontent.com/openskills/openskills-registry/main/index.db` |
| Skill Package | `https://raw.githubusercontent.com/openskills/openskills-registry/main/skills/{name}/` |

## Submitting Skills

### Via Pull Request

1. Fork this repository
2. Create a new skill directory: `skills/{your-skill-name}/`
3. Add required files:
   - `SKILL.md` - Claude Skills compatible manifest with YAML frontmatter
   - `skill.wasm` - Compiled WebAssembly module (optional for script-based skills)
4. Submit a pull request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

### Via Whitelist (Trusted Contributors)

Trusted organizations can have their repositories whitelisted for automatic syncing. Contact the maintainers to request whitelist access.

## Verification Status

| Status | Badge | Description |
|--------|-------|-------------|
| Verified | `[VERIFIED]` | Reviewed and approved by maintainers |
| Unverified | `[UNVERIFIED]` | Auto-indexed, awaiting review |

Unverified skills are functional but haven't been reviewed for security or quality.

## Creating a Private Registry

This repository can be forked to create your own private skill registry:

1. **Fork this repository**
   ```bash
   gh repo fork openskills/openskills-registry --clone
   ```

2. **Install Git LFS**
   ```bash
   git lfs install
   ```

3. **Update configuration**
   Edit `config/registry.toml` with your registry details:
   ```toml
   [registry]
   name = "my-private-registry"
   url = "https://raw.githubusercontent.com/my-org/my-registry/main"
   ```

4. **Configure whitelist** (optional)
   Edit `config/whitelist.toml` to add your trusted skill sources.

5. **Build initial index**
   ```bash
   openskills registry build-index --output index.db
   ```

6. **Configure runtime to use your registry**
   Add to `~/.openskills/config.toml`:
   ```toml
   [[registry]]
   name = "my-private-registry"
   url = "https://raw.githubusercontent.com/my-org/my-registry/main"
   priority = 50
   auth = "github"  # For private repos
   ```

## Repository Structure

```
openskills-registry/
├── config/
│   ├── registry.toml      # Registry configuration
│   └── whitelist.toml     # Whitelisted source repos
├── skills/                # Skill packages
│   └── {skill-name}/
│       ├── SKILL.md       # Skill manifest
│       ├── skill.wasm     # WASM module (optional)
│       └── metadata.json  # Generated metadata
├── index.db               # SQLite skill index (Git LFS)
├── .gitattributes         # Git LFS configuration
└── .github/workflows/     # CI/CD automation
```

## CLI Reference

### Registry Management

```bash
# List configured registries
openskills registry list

# Show registry status (last sync, skill counts)
openskills registry status

# Add a new registry
openskills registry add my-registry https://example.com/registry

# Remove a registry
openskills registry remove my-registry
```

### Skill Operations

```bash
# Update local index from all registries
openskills update

# Update from specific registry
openskills update --registry openskills-public

# Search skills
openskills search calculator

# Search verified skills only
openskills search calculator --verified

# Install a skill
openskills install calculator

# Install from specific registry
openskills install calculator --registry openskills-public
```

### For Maintainers

```bash
# Build index.db from skills directory
openskills registry build-index --skills-dir ./skills --output ./index/index.db

# Mark skill as verified
openskills registry verify my-skill --skills-dir ./skills

# Mark skill as unverified
openskills registry verify my-skill --unverify --skills-dir ./skills

# Sync from whitelisted repos (requires GITHUB_TOKEN)
openskills registry sync --whitelist ./config/whitelist.toml --skills-dir ./skills
```

### Authentication

```bash
# Configure GitHub token (for private repos)
openskills auth github --token ghp_xxxx
# Or use environment variable: GITHUB_TOKEN

# Configure API key for a registry
openskills auth api-key --name my-registry --key xxxx

# Show authentication status
openskills auth status
```

## GitHub Actions Workflows

| Workflow | Trigger | Description |
|----------|---------|-------------|
| `pr-validation.yml` | PR to main | Validates SKILL.md format |
| `rebuild-index.yml` | Push to main | Rebuilds index.db |
| `sync-whitelist.yml` | Schedule/Manual | Syncs from whitelisted repos |
| `verify-skill.yml` | Label/Comment | Handles verification |

### Maintainer Commands

In PR comments:
- `/verify skill-name` - Mark skill as verified
- `/unverify skill-name` - Mark skill as unverified

## License

This registry infrastructure is licensed under Apache-2.0. Individual skills may have their own licenses specified in their SKILL.md manifests.
