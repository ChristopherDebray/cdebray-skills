# cdebray-communications — Claude Code plugin

Plugin for generating business deployment communications from PRs/MRs and documenting business rules in Outline or Notion.
MCP-powered for the business-documentation skill — requires at least one of the two platform MCP servers.

## Skills

| Skill | Role | Trigger |
|---|---|:---:|
| `/pr-communication` | Generates a markdown deployment message for business users from a GitHub PR or GitLab MR release. Reads Patch note sections from linked PRs/MRs and copies the message to the clipboard. | Manual |
| `/business-documentation` | Documents a business rule in Outline or Notion using the project template. Fetches the template, fills its sections from the conversation, then creates or updates a page under the configured business-rules folder. | Manual |

---

## Configuration (`userConfig`)

### PR communication

| Key | Role |
|---|---|
| `git_platform` | Platform used for PRs/MRs: `auto` (detect from URL or remote), `github` (force gh CLI), `gitlab` (force glab CLI) |
| `deployment_message_template_path` | Absolute path to the markdown file used as the deployment message template. The skill reads this file and fills it with the compiled changes. **Required** for the `pr-communication` skill. |

### Business documentation (Outline)

At least one platform must be configured. If both are set, the skill asks which one to use.

| Key | Role |
|---|---|
| `outline_rules_parent_id` | ID of the Outline document that acts as the parent folder for business-rule pages |
| `outline_template_doc_id` | ID of the Outline document used as the page template |

### Business documentation (Notion)

| Key | Role |
|---|---|
| `notion_rules_parent_id` | ID of the Notion page or database that acts as the parent for business-rule pages |
| `notion_template_page_id` | ID of the Notion page used as the template |

---

## Prerequisites

- **`pr-communication`**: `gh` (GitHub) or `glab` (GitLab) CLI installed and authenticated. A markdown template file at the path configured in `deployment_message_template_path`.
- **`business-documentation` — Outline**: MCP server `outline` configured (base URL + `OUTLINE_API_KEY`) and both Outline keys above set.
- **`business-documentation` — Notion**: MCP server `notion` configured (`NOTION_API_KEY`) and both Notion keys above set.

Keys are set via `/plugin` → project concerned.

---

## Installation

This plugin lives in the [`cdebray-claude-plugins`](../../README.md) monorepo. See
the root README for marketplace registration. Once registered:

```bash
claude plugin install cdebray-communications@cdebray --scope project
```

Global (all projects):

```bash
claude plugin install cdebray-communications@cdebray
```

### After installation

On first launch, Claude Code shows a wizard for each `userConfig` field. Values are saved in `.claude/settings.json`.

To change them later: type `/plugin` in Claude Code → select `cdebray-communications`.

### Updates

```bash
claude plugin update cdebray-communications@cdebray --scope project
```

---

## Versioning

See the [monorepo root README](../../README.md#versioning) for the general rule.
This plugin's version lives in its own `.claude-plugin/plugin.json`, independent
of other plugins in the repo.
