#!/usr/bin/env python3
"""PreToolUse hook: blocks dangerous git operations run through the Bash tool.

Blocks --no-verify, direct pushes to protected branches, secret files passed
to `git add` / `git commit`, and AI attribution in commits, pull requests and
issues (a message passed through a file is not inspected). Protected branches come from the "git" section of
the project's .claude/project.json (base_branch, prod_branch).

Exit 0 lets the command run; exit 2 blocks it and shows stderr to Claude.
This is a guard against mistakes, not a security boundary.
"""

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

DEFAULT_PROTECTED = {"main", "develop"}
SEPARATORS = set("();<>|&\n")
SECRET_FILE = re.compile(
    r"(^\.env(\..+)?$)|(\.(pem|key|p12|pfx|pkcs12)$)|(^(secrets?|credentials?)\.json$)"
    r"|(^service.?account.*\.json$)|(^id_(rsa|ed25519|ecdsa)$)|(kubeconfig$)"
)
ENV_EXAMPLE = re.compile(r"^\.env(\..+)?\.(example|sample|template|dist)$")
ATTRIBUTION = re.compile(
    r"co-authored-by:\s*claude|generated with \[?claude|noreply@anthropic\.com", re.IGNORECASE
)
GH_WRITE = re.compile(r"(^|[;&|(\n])\s*gh\s+(pr|issue|api|release)\b")
# git options placed before the subcommand that consume the next token
GLOBAL_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
# commit options whose value is free text, not a path
MESSAGE_OPTIONS = {"-m", "--message", "-F", "--file", "-am"}


def git(cwd, *args):
    try:
        result = subprocess.run(
            ["git", "-C", cwd, *args], capture_output=True, text=True, timeout=5
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def protected_branches(cwd):
    root = git(cwd, "rev-parse", "--show-toplevel") or cwd
    try:
        config = json.loads((Path(root) / ".claude" / "project.json").read_text())["git"]
        branches = {config.get("base_branch"), config.get("prod_branch")} - {None, ""}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return DEFAULT_PROTECTED
    return branches or DEFAULT_PROTECTED


def git_invocations(command):
    """Yield (directory_override, subcommand, args) for every git call."""
    # Heredoc bodies are data, not commands.
    command = re.sub(
        r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?\n\s*\2(?=\n|\)|$)", r"\3", command, flags=re.S
    )
    lexer = shlex.shlex(command, posix=True, punctuation_chars="".join(SEPARATORS))
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        tokens = list(lexer)
    except ValueError:
        return
    segment = []
    skip_target = False
    for token in [*tokens, "\n"]:
        if skip_target:
            skip_target = False
            continue
        # Redirections are not arguments: drop the operator, its fd and its target.
        if token and set(token) <= SEPARATORS and set(token) & set("<>"):
            if segment and segment[-1].isdigit():
                segment.pop()
            skip_target = True
            continue
        if token and set(token) <= SEPARATORS:
            if "git" in segment:
                rest = segment[segment.index("git") + 1 :]
                directory = None
                while rest and rest[0].startswith("-"):
                    option = rest.pop(0)
                    if option in GLOBAL_WITH_VALUE and rest:
                        value = rest.pop(0)
                        if option == "-C":
                            directory = value
                if rest:
                    yield directory, rest[0], rest[1:]
            segment = []
        else:
            segment.append(token)


def pushed_branches(args, cwd):
    positional = [a for a in args if not a.startswith("-")]
    refspecs = positional[1:]  # the first positional is the remote
    if not refspecs and "--tags" in args:
        return []
    if not refspecs:
        return [git(cwd, "branch", "--show-current")]
    branches = []
    for refspec in refspecs:
        target = refspec.lstrip("+").split(":")[-1].removeprefix("refs/heads/")
        branches.append(git(cwd, "branch", "--show-current") if target == "HEAD" else target)
    return branches


def secret_paths(args):
    skip_next = False
    for arg in args:
        if skip_next:
            skip_next = False
        elif arg in MESSAGE_OPTIONS:
            skip_next = True
        elif not arg.startswith("-"):
            name = Path(arg).name
            if SECRET_FILE.search(name) and not ENV_EXAMPLE.match(name):
                yield arg


def skips_hooks(subcommand, args):
    if "--no-verify" in args:
        return True
    # "-n" means --no-verify for commit only, possibly bundled as in "-anm".
    return subcommand == "commit" and any(re.match(r"-[aeqsv]*n", a) for a in args)


def has_attribution(command):
    # Search the whole command: heredoc message bodies are part of it.
    writes = GH_WRITE.search(command) or any(
        subcommand in {"commit", "merge", "tag"} for _, subcommand, _ in git_invocations(command)
    )
    return bool(writes and ATTRIBUTION.search(command))


def violation(command, cwd):
    if has_attribution(command):
        return "no AI attribution in commits, pull requests or issues. Remove that line."
    for directory, subcommand, args in git_invocations(command):
        repo = str(Path(cwd) / directory) if directory else cwd
        if subcommand in {"commit", "push", "merge"} and skips_hooks(subcommand, args):
            return "--no-verify is forbidden. Fix the failing git hook instead of skipping it."
        if subcommand == "push":
            if "--all" in args or "--mirror" in args:
                return "'git push --all/--mirror' would push protected branches."
            protected = protected_branches(repo)
            for branch in pushed_branches(args, repo):
                if branch in protected:
                    return (
                        f"direct push to protected branch '{branch}' is forbidden. "
                        "Create a feature/fix/chore branch and open a pull request."
                    )
        if subcommand in {"add", "commit"}:
            for path in secret_paths(args):
                return f"'{path}' looks like a secret file. Do not commit it."
    return None


def main():
    try:
        payload = json.load(sys.stdin)
        command = payload["tool_input"]["command"]
    except (ValueError, KeyError, TypeError):
        return 0
    if payload.get("tool_name") != "Bash" or not re.search(r"\b(git|gh)\b", command):
        return 0
    message = violation(command, payload.get("cwd") or ".")
    if message:
        print(f"Blocked by git-guard: {message}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
