---
name: realisations
description: >
  Documents what was just built into a professional realisations note.
  Generates a structured summary oriented toward CV/portfolio — what was built, why, the technical impact.
  Supports Obsidian (append to .md file) and Notion (append blocks to a child page).
  Always appends (never overwrites). Separates entries from the same day with ---
  Trigger this skill when the user says "log the realisation", "document what we did",
  "add to my realisations", "save this in obsidian", "/realisations", or after
  a completed feature they want to archive.
---

# /realisations

Documents the realisation in a professional realisations note (Obsidian or Notion).

## Project configuration

**Obsidian**
- Realisations folder: **`${user_config.obsidian_realisations_folder}`**
- Default note: **`${user_config.realisations_default_note}`**

**Notion**
- Realisations parent page: **`${user_config.notion_realisations_parent_id}`**
- Default note title: **`${user_config.realisations_default_note}`** (same key, reused as Notion child-page title)

---

## Behaviour

**Default note:** `Note 1` (or the value of `realisations_default_note`)

The user can pass a different note as argument: `/realisations Note 2` → target = `Note 2`

---

## Workflow

### 1. Determine the target platform

Evaluate which configs are available:

| Obsidian available | Notion available | Action |
|---|---|---|
| ✅ | ✅ | Ask the user: "Obsidian or Notion?" |
| ✅ | ❌ | Use Obsidian |
| ❌ | ✅ | Use Notion |
| ❌ | ❌ | **Stop** — indicate that neither Obsidian (`obsidian_realisations_folder`) nor Notion (`notion_realisations_parent_id`) is configured. |

- **Obsidian available** = `mcp__obsidian__*` MCP tools present in the session **and** `obsidian_realisations_folder` is set.
- **Notion available** = `notion.*` MCP tools present in the session **and** `notion_realisations_parent_id` is set.

If the required MCP server for the chosen platform is missing, stop and indicate which server to configure in `.claude/settings.json`.

---

### 2. Read the existing note

**Obsidian:**
```
mcp__obsidian__vault_read("${user_config.obsidian_realisations_folder}/Note X.md")
```
If the note does not exist yet ("File not found" error), treat the content as empty.

**Notion:**
```
notion.retrieve_block_children(block_id="${user_config.notion_realisations_parent_id}")
```
Filter children of type `child_page` whose title matches `Note X` (case-insensitive, partial match acceptable).

- **Not found** → treat as empty; the page will be created on write.
- **Found** → call `notion.retrieve_block_children(block_id="<child page id>")` and reconstruct the block list for inspection.

---

### 3. Detect whether an entry already exists for today

Today's date is available in the system context (`currentDate`). Format: `YYYY-MM-DD`.

**Obsidian:** Search the existing content for a heading `# YYYY-MM-DD` with today's date.

**Notion:** Scan retrieved blocks for a `heading_1` block whose plain text equals today's date.

- **Entry found** → a `---` separator (Obsidian) or `divider` block (Notion) will be prepended to the new content.
- **Entry not found** → prepend the date heading.

---

### 4. Build the content to append

The content must be **CV / professional portfolio oriented**:
- What was built (feature, module, fix, refactor)
- The problem solved or need addressed (business context)
- Significant technical choices (stack, architecture, pattern)
- The impact: what it concretely delivers (maintainability, performance, user autonomy, etc.)
- Commits / branches / PRs if available in the conversation

Tone: professional, factual, no marketing. As if filling out a STAR (Situation, Task, Action, Result) for an interview.

Block format:

```
## <Short realisation title>

**Context:** <1-2 sentences on the problem or need>

**Realisation:** <what was done, concretely>

**Technical:** <stack, pattern, notable architecture choices>

**Impact:** <what changes, for whom, why it matters>

**Commits:** <if available>
```

---

### 5. Write to the platform

#### Obsidian

Use `mcp__obsidian__vault_append` on the target path.

**Case: note is empty (first content)**
```
# YYYY-MM-DD

## <Title>
...
```

**Case: existing content but no entry today yet**
```


# YYYY-MM-DD

## <Title>
...
```
(two line breaks to separate from previous content)

**Case: entry for today already present**
```

---

## <Title>
...
```
(separator to differentiate realisations from the same day)

---

#### Notion

Convert the content to Notion blocks and use `notion.append_block_children`.

> **Markdown → Notion blocks**: headings (`heading_1/2/3`), paragraphs (`paragraph`), bullets (`bulleted_list_item`), code (`code`), horizontal rules (`divider`). Bold spans (`**text**`) use the `bold: true` annotation on `rich_text`.

**Case: page does not exist yet**
```
notion.create_page(
  parent={page_id: "${user_config.notion_realisations_parent_id}"},
  properties={title: [{text: {content: "Note X"}}]}
)
# Then append:
notion.append_block_children(
  block_id="<new page id>",
  children=[
    {type: "heading_1", heading_1: {rich_text: [{text: {content: "YYYY-MM-DD"}}]}},
    <content blocks>
  ]
)
```

**Case: page exists, no entry today**
```
notion.append_block_children(
  block_id="<page id>",
  children=[
    {type: "heading_1", heading_1: {rich_text: [{text: {content: "YYYY-MM-DD"}}]}},
    <content blocks>
  ]
)
```

**Case: entry for today already present**
```
notion.append_block_children(
  block_id="<page id>",
  children=[
    {type: "divider", divider: {}},
    <content blocks>
  ]
)
```
(Notion appends at the end — no leading blank lines needed; the `divider` replaces the `---` separator.)

---

### 6. Confirm

One sentence telling the user the note has been updated, the platform used, and which note file/page.
