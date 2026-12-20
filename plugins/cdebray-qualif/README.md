# cdebray-qualif

Functional qualification of tickets before development. Skills are written in French.

| Command | Role |
|---|---|
| `/cdebray-qualif:qualifier 123` | Sorts a GitHub issue into established / to clarify / to decide, with a named owner for each open point, and drafts a message for the PO |

The skill never edits or comments on the issue. Each analysis is kept in `~/.claude/qualif/<owner>/<repo>/<number>.md`, outside the repository, so a second run shows what changed.

## Configuration

Reads `github.repo` from `.claude/project.json`, see [per-project configuration](../../README.md#per-project-configuration). Without a file, the repository is read from the git remote.

Requires an authenticated `gh`. Pasted text works without it.

```bash
claude plugin install cdebray-qualif@cdebray --scope project
```
