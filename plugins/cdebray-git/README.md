# cdebray-git

Git conventions, pull requests and production releases. Skills are written in French.

| Command | Role |
|---|---|
| `/cdebray-git:git-flow` | Branch naming, Conventional Commits, protected branches |
| `/cdebray-git:pr` | Runs the project's checks, pushes, opens a PR to the integration branch |
| `/cdebray-git:mep` | Opens the release PR from the integration branch to production |

Claude also picks these skills up from plain requests ("ouvre une PR").

## Git guard hook

Active as soon as the plugin is enabled. It blocks, in the commands Claude runs:

- `--no-verify` on commit, push and merge;
- a direct push to a protected branch (the project's `base_branch` and `prod_branch`, or `main` and `develop` without configuration);
- `git add` / `git commit` naming a secret file (`.env`, keys, credentials). `git add .` is not inspected, so keep your `.gitignore` up to date.

It prevents mistakes; it is not a security boundary. Your own terminal is not affected, so run the very first push of a new repository there.

## Configuration

See [per-project configuration](../../README.md#per-project-configuration). Requires `git`, `python3` and an authenticated `gh`.

```bash
claude plugin install cdebray-git@cdebray --scope project
```

If another plugin provides the same skills or guard, enable only one of the two in a given project.

## Tests

```bash
python3 -m unittest discover -s plugins/cdebray-git/tests
```
