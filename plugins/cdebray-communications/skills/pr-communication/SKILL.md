---
name: pr-communication
description: Generates a markdown deployment message for business users from a GitHub PR or GitLab MR release. Reads Patch note sections from linked PRs/MRs and copies the message to the clipboard.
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

From the `### Links` or `## 🔗 Links` section in the body.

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

Read the template from `${user_config.deployment_message_template_path}`:

```bash
cat "${user_config.deployment_message_template_path}"
```

- If the path is set and the file exists → use it as the template.
- If the path is empty or the file does not exist → stop and ask the user to configure `deployment_message_template_path` in the plugin settings with a valid path to their template file.

Write the deployment message by filling in the template with the compiled changes from step 6. Respect the structure, tone, and placeholders defined in the template file.

---

### 8. Copy to clipboard

```bash
# X11
printf '%s' "<message>" | xclip -selection clipboard
# Wayland
printf '%s' "<message>" | wl-copy
```

---

### 9. Display the message in the conversation for review.

---

## Writing rules

- **Audience**: non-technical business users. Zero dev jargon (endpoint, migration, refactor, PR, MR, commit, async…).
- **Date**: use the format defined in the template (or "Month DD, YYYY" if not specified).
- **Optional sections**: Performance / Security / Infra only if the content is visible or impactful to users.
- **Tone**: warm, clear, concise. Short sentences.
- **Emojis**: one per list item, chosen by context.
- **Intro**: adapt to the content — major release, targeted fixes, transparent infra update…
