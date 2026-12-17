---
name: pr-communication
description: Generates a deployment message (Teams HTML or markdown) for business users from a GitHub PR or GitLab MR release. Reads Patch note sections from linked PRs/MRs.
---

## Trigger

User provides a release PR/MR (URL or number) and wants a deployment message.

---

## 0. Determine the platform

Priority: `${user_config.git_platform}` → if `"auto"` or absent, auto-detect.

**Auto-detection:**

| Signal | Platform |
|---|---|
| URL contains `github.com` | GitHub → `gh` |
| URL contains `gitlab` or `/-/merge_requests/` | GitLab → `glab` |
| Number only | Read remote: `git remote get-url origin` |

```bash
git remote get-url origin
# github.com → GitHub
# gitlab.*   → GitLab
```

**CLI prerequisites:**
- GitHub: `gh` installed and authenticated (`gh auth status`)
- GitLab: `glab` installed and authenticated (`glab auth status`)

If required CLI is missing → stop and provide the install command.

---

## Process

### 1. Fetch the main PR/MR

**GitHub:**
```bash
gh pr view <URL_or_number> --json title,body
```
Body field: **`body`**

**GitLab:**
```bash
glab mr view <URL_or_number> --output json
```
Body field: **`description`** (not `body`)

---

### 2. Extract the `Patch note` from the main PR/MR

Section `## Patch note` or `### Patch note` in the body.
→ **Primary source**: the release PR/MR already compiles patch notes from linked PRs/MRs.

---

### 3. Extract linked PRs/MRs

From the `Links` / `Liens` section of the body (`## 🔗 Liens`, `### 🔗 Liens`, `## 🔗 Links`, `### Links`).

---

### 4. Fetch each linked PR/MR and extract their `Patch note`

**GitHub:**
```bash
gh pr view <NNN> --json title,body
```

**GitLab:**
```bash
glab mr view <NNN> --output json
```

→ **Verification source**: compare with the main patch note to catch missing items.

---

### 5. Merge and deduplicate

- Start from the main PR/MR patch note.
- Add any item present in linked PRs/MRs but **absent** from the main patch note.
- Ignore technical items not visible to users (migrations, refactoring, typing…).

---

### 6. Compile the changes

Categorize: New features, Fixes, Performance, Security, Infra.

---

### 7. Load the message template

Configured path: `${user_config.deployment_message_template_path}`

- Path set: read that file with the Read tool. If it does not exist, stop and say so.
- Path empty: use the bundled Teams template, `${CLAUDE_PLUGIN_ROOT}/templates/teams-deployment.html`.

Fill the template with the changes from step 6, keeping its structure, tone and placeholders.

---

### 8. Write and display the message

Write the message to a new temporary file (`mktemp`), `.html` or `.md` like the template, and show it in the conversation for review.

Teams does not render pasted markdown, but keeps the formatting of `text/html` content. For an HTML message, use only `<p>`, `<b>`, `<ul>`, `<li>`, `<br>`, and escape `&`, `<`, `>` in the content.

---

### 9. Clipboard

Do not touch the clipboard unless the user asks. Give them the command, and run it only on request:

```bash
# HTML (Teams)
wl-copy --type text/html < <file>                      # Wayland
xclip -selection clipboard -t text/html < <file>       # X11
# Markdown: same commands without the type option
```

---

## Writing rules

- **Audience**: non-technical business users. Zero dev jargon (endpoint, migration, refactor, PR, MR, commit, async…).
- **Date**: use the format defined in the template (or "Month DD, YYYY" if not specified).
- **Optional sections**: Performance / Security / Infra only if the content is visible or impactful to users.
- **Tone**: warm, clear, concise. Short sentences.
- **Emojis**: one per list item, chosen by context.
- **Intro**: adapt to the content — major release, targeted fixes, transparent infra update…
