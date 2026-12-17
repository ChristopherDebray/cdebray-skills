# cdebray-realisations — Claude Code plugin

Plugin to document professional realisations and generate CV update proposals.
Both skills support **Obsidian** and **Notion** — the platform is selected automatically
based on which config keys and MCP servers are present. If both are configured, the skill asks.

## Skills

| Skill | Role | Trigger |
|---|---|:---:|
| `/realisations` | Appends a structured entry (STAR format, CV/portfolio oriented) to a realisation note | Manual |
| `/realisations-cv` | Generates a CV update proposal from a realisation note, cross-referenced against the current CV. Never modifies the CV directly. Enforces a bullet budget (6-8 per experience block) and flags merges/removals when the block is over budget | Manual |

---

## Configuration (`userConfig`)

### General

| Key | Default | Role |
|---|---|---|
| `realisations_default_note` | `Note 1` | Default note name when no argument is passed (without `.md`). Used as the Obsidian file name and the Notion child-page title |

### Obsidian

| Key | Default | Role |
|---|---|---|
| `obsidian_realisations_folder` | `Realisations` | Obsidian folder containing realisation notes. Empty = Obsidian disabled |
| `obsidian_cv_content_file` | `cvcontent` | Current CV file in Obsidian — read-only, never modified. Empty = Obsidian CV skill disabled |
| `obsidian_cv_prop_file` | `cvcprop` | File where CV update proposals are appended. Empty = Obsidian CV skill disabled |

### Notion

| Key | Default | Role |
|---|---|---|
| `notion_realisations_parent_id` | _(empty)_ | ID of the parent Notion page holding realisation notes as child pages (`Note 1`, `Note 2`…). Empty = Notion realisations disabled |
| `notion_cv_content_id` | _(empty)_ | ID of the Notion page holding the current CV — read-only, never modified. Empty = Notion CV skill disabled |
| `notion_cv_prop_id` | _(empty)_ | ID of the Notion page where CV update proposals are appended. Empty = Notion CV skill disabled |

---

## Prerequisites

### Obsidian
- **Obsidian MCP server** configured with vault access (`mcp__obsidian__vault_read`, `mcp__obsidian__vault_append`).
- Keep `obsidian_cv_content_file` in sync with the actual published CV — if the two drift apart, `/realisations-cv` reasons on a stale baseline and its proposals become unreliable.

### Notion
- **Notion MCP server** configured (`notion.*` block-level tools: `retrieve_block_children`, `append_block_children`, `create_page`).
- Set all three `notion_*` keys via `/plugin` → `cdebray-realisations`.
- Notion model: the parent page holds one **child page per note** (`Note 1`, `Note 2`…). Date entries inside each page are separated by `heading_1` blocks and `divider` blocks (mirroring the Obsidian `# YYYY-MM-DD` + `---` pattern).
- Keep `notion_cv_content_id` in sync with the actual published CV for the same reason as above.

---

## Installation

This plugin lives in the [`cdebray-skills`](../../README.md) monorepo. See
the root README for marketplace registration. Once registered:

```bash
claude plugin install cdebray-realisations@cdebray --scope project
```

Global (all projects):

```bash
claude plugin install cdebray-realisations@cdebray
```

### After installation

On first launch, Claude Code shows a wizard for each `userConfig` field. Values are saved in your user settings (`~/.claude/settings.json`), so they are the same in every project.

Upgrading from 1.x, where the plugin was named `cdebray-skills`: reinstall it and enter the values again.

To change them later: type `/plugin` in Claude Code → select `cdebray-realisations`.

### Updates

```bash
claude plugin update cdebray-realisations@cdebray --scope project
```

---

## Versioning

See the [monorepo root README](../../README.md#versioning) for the general rule.
This plugin's version lives in its own `.claude-plugin/plugin.json`, independent
of other plugins in the repo.