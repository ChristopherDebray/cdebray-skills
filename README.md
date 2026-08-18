# cdebray-claude-plugins

Personal Claude Code plugin monorepo by Christopher Debray. One repo,
multiple plugins installable independently via the same marketplace.

## Available plugins

| Plugin | Role | Folder |
|---|---|---|
| `cdebray-realisations` | Documents professional realisations in Obsidian or Notion and generates CV update proposals | [`plugins/cdebray-realisations`](./plugins/cdebray-realisations) |
| `cdebray-communications` | Generates business communications from PRs/MRs and documents business rules in Outline or Notion | [`plugins/cdebray-communications`](./plugins/cdebray-communications) |

Each plugin has its own README in its folder, with its specific configuration and prerequisites.

## Installation

### 1. Register the marketplace source (once per machine)

```bash
claude plugin marketplace add ChristopherDebray/cdebray-claude-plugins
```

### 2. Install a specific plugin

```bash
claude plugin install cdebray-realisations@cdebray
```

Replace `cdebray-realisations` with the desired plugin name — see the table above.
Each plugin installs and configures independently from the others, even though they share the same repo.

### Update

```bash
claude plugin marketplace update cdebray
claude plugin update <plugin-name>@cdebray
```

## Adding a new plugin to this monorepo

1. Create `plugins/<plugin-name>/` with its structure (`.claude-plugin/plugin.json`,
   `skills/`, `README.md`)
2. Add an entry in `marketplace.json` (`name`, `source`, `description`)
3. Bump the version in the plugin's own `plugin.json` — not in the other plugins' files

## Versioning

Each plugin has its own version number, independent of the other plugins in the repo.
A change in `cdebray-realisations` must not bump the version of another plugin in the monorepo.

| Change type | Bump |
|---|---|
| Fix / minor improvement | `patch` (1.1.0 → 1.1.1) |
| New skill or config option | `minor` (1.1.0 → 1.2.0) |
| Breaking change | `major` (1.1.0 → 2.0.0) |