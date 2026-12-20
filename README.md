# cdebray-skills

Personal Claude Code plugin monorepo by Christopher Debray. One repo,
multiple plugins installable independently via the same marketplace.

## Available plugins

| Plugin | Role | Skills |
|---|---|---|
| [`cdebray-git`](./plugins/cdebray-git) | Git flow, PRs, releases, git guard hook | `git-flow`, `pr`, `mep` |
| [`cdebray-project`](./plugins/cdebray-project) | Project management | `github-issue` |
| [`cdebray-qualif`](./plugins/cdebray-qualif) | Ticket qualification before development | `qualifier`, `retour-metier`, `impact` |
| [`cdebray-communications`](./plugins/cdebray-communications) | Deployment messages and business rules | `pr-communication`, `business-documentation` |
| [`cdebray-realisations`](./plugins/cdebray-realisations) | Work log and CV proposals | `realisations`, `realisations-cv` |

One repository holds them all: `.claude-plugin/marketplace.json` lists each plugin and its folder. Each one installs, enables and versions on its own.

## Installation

### 1. Register the marketplace (once per machine)

```bash
claude plugin marketplace add ChristopherDebray/cdebray-skills
```

### 2. Install only what a project needs

From the project folder:

```bash
claude plugin install cdebray-git@cdebray --scope project
claude plugin install cdebray-project@cdebray --scope project
```

| `--scope` | Effect |
|---|---|
| `project` | Enabled for this repository, recorded in `.claude/settings.json` (committed, shared) |
| `local` | Enabled for this repository, for you only (`.claude/settings.local.json`) |
| `user` (default) | Enabled in all your projects |

Suggestion: `cdebray-realisations` in `user` scope, the others per project. Every enabled skill adds its description to the context, so enable only what you use.

Restart Claude Code after installing.

### 3. Use

Call a skill with its plugin prefix (`/cdebray-git:pr`) or just ask ("crée un ticket pour ça"). `/plugin` shows what is installed and lets you configure or disable it.

## Example setups

Nothing is active until you install it, and `--scope project` limits it to one repository. A plugin is enabled as a whole: you pick plugins, not single skills.

### Personal project: git and tickets only

```bash
cd my-project
claude plugin install cdebray-git@cdebray --scope project
claude plugin install cdebray-project@cdebray --scope project
```

This writes `.claude/settings.json` (commit it):

```json
{
  "enabledPlugins": {
    "cdebray-git@cdebray": true,
    "cdebray-project@cdebray": true
  }
}
```

Then add `.claude/project.json`. Here with a single `main` branch:

```json
{
  "git": { "base_branch": "main", "prod_branch": "main" },
  "github": {
    "repo": "your-login/my-project",
    "project_owner": "your-login",
    "project_number": 3,
    "default_column": "Backlog"
  }
}
```

Communications and realisations stay off in this project.

### Project that already has its own git skills

Install only `cdebray-project`, so skills and guard hooks are not duplicated:

```bash
claude plugin install cdebray-project@cdebray --scope project
```

The `git` section of `.claude/project.json` is then not needed.

## Per-project configuration

`cdebray-git`, `cdebray-project` and `cdebray-qualif` read `.claude/project.json` in the repository. Commit it.

```json
{
  "git": {
    "base_branch": "develop",
    "prod_branch": "main"
  },
  "github": {
    "repo": "owner/repo",
    "project_owner": "owner",
    "project_number": 3,
    "default_column": "Backlog"
  }
}
```

| Key | Meaning |
|---|---|
| `git.base_branch` | Target of feature PRs. Set it to `main` if there is no staging branch |
| `git.prod_branch` | Production branch |
| `github.repo` | Repository receiving issues |
| `github.project_owner` / `project_number` | From the URL `github.com/users/<owner>/projects/<number>` (or `/orgs/`). `null` number = no project |
| `github.default_column` | Value of the `Status` field for new issues |

The file is optional: the skills deduce what they can and offer to write it.

`cdebray-communications` and `cdebray-realisations` use the plugins' `userConfig` instead (`/plugin` or `/config`). Those values are per user, identical across projects.

## Update

```bash
claude plugin marketplace update cdebray
claude plugin update <plugin-name>@cdebray --scope <scope used at install>
```

## Test a change before pushing

```bash
claude plugin validate .                          # marketplace and manifests
claude --plugin-dir ./plugins/cdebray-git         # loads the local plugin for one session
python3 -m unittest discover -s plugins/cdebray-git/tests
```

## Adding a new plugin to this monorepo

1. Create `plugins/<plugin-name>/` with its structure (`.claude-plugin/plugin.json`,
   `skills/`, `README.md`)
2. Add an entry in `.claude-plugin/marketplace.json` (`name`, `source`, `description`)
3. Bump the version in the plugin's own `plugin.json` — not in the other plugins' files

## Versioning

Each plugin has its own version number, independent of the other plugins in the repo.
A change in `cdebray-realisations` must not bump the version of another plugin in the monorepo.

| Change type | Bump |
|---|---|
| Fix / minor improvement | `patch` (1.1.0 → 1.1.1) |
| New skill or config option | `minor` (1.1.0 → 1.2.0) |
| Breaking change | `major` (1.1.0 → 2.0.0) |