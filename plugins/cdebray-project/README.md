# cdebray-project

Project management. Skills are written in French.

| Command | Role |
|---|---|
| `/cdebray-project:github-issue` | Drafts a structured issue, checks duplicates, asks for validation, creates it and adds it to the GitHub Project |

## Configuration

See [per-project configuration](../../README.md#per-project-configuration). Without a file, the repository is read from the git remote and the skill asks for the rest once.

Requires an authenticated `gh`. Adding to a GitHub Project needs the `project` scope: `gh auth refresh -s project`.

```bash
claude plugin install cdebray-project@cdebray --scope project
```
