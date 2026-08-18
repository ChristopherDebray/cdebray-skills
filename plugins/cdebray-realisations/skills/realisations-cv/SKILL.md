---
name: realisations-cv
description: >
  Generates a CV update proposal from an existing realisation note,
  cross-referencing it against the current CV content. NEVER modifies the CV directly:
  produces a proposal as an append in a separate note, for human validation.
  Supports Obsidian and Notion.
  Trigger this skill when the user says "/realisations-cv", "suggest a CV update",
  "update my CV proposal based on Note X", or any variant mentioning
  a source note to transform into a CV proposal.
---

# /realisations-cv

Generates a CV update proposal, based on a realisation note, to be validated
manually before integration into the real CV. Supports Obsidian and Notion.

## Project configuration

**Obsidian**
- Realisations folder: **`${user_config.obsidian_realisations_folder}`**
- CV content file (read-only): **`${user_config.obsidian_cv_content_file}`**
- CV proposals file: **`${user_config.obsidian_cv_prop_file}`**

**Notion**
- Realisations parent page: **`${user_config.notion_realisations_parent_id}`**
- CV content page (read-only): **`${user_config.notion_cv_content_id}`**
- CV proposals page: **`${user_config.notion_cv_prop_id}`**

---

## Behaviour

**Source note (required, passed as argument):** `Note X`
Example: `/realisations-cv Note 3` → source = `Note 3`

---

## Workflow

### 1. Determine the target platform

Evaluate which configs are available:

| Obsidian available | Notion available | Action |
|---|---|---|
| ✅ | ✅ | Ask the user: "Obsidian or Notion?" |
| ✅ | ❌ | Use Obsidian |
| ❌ | ✅ | Use Notion |
| ❌ | ❌ | **Stop** — indicate that neither Obsidian (`obsidian_realisations_folder` + `obsidian_cv_content_file` + `obsidian_cv_prop_file`) nor Notion (`notion_realisations_parent_id` + `notion_cv_content_id` + `notion_cv_prop_id`) is fully configured. |

- **Obsidian available** = `mcp__obsidian__*` MCP tools present **and** `obsidian_realisations_folder`, `obsidian_cv_content_file`, `obsidian_cv_prop_file` all set.
- **Notion available** = `notion.*` MCP tools present **and** `notion_realisations_parent_id`, `notion_cv_content_id`, `notion_cv_prop_id` all set.

If the required MCP server for the chosen platform is missing, stop and indicate which server to configure in `.claude/settings.json`.

---

### 2. Read the source note

**Obsidian:**
```
mcp__obsidian__vault_read("${user_config.obsidian_realisations_folder}/Note X.md")
```
If the file does not exist → stop and tell the user the source note was not found.
Do not continue with empty content — there is nothing useful to propose without a source.

**Notion:**
```
notion.retrieve_block_children(block_id="${user_config.notion_realisations_parent_id}")
```
Filter `child_page` children by title matching `Note X`. If not found → stop and tell the user the source note was not found.
Found → `notion.retrieve_block_children(block_id="<child page id>")` and reconstruct markdown from the blocks.

---

### 3. Read the current CV

**Obsidian:**
```
mcp__obsidian__vault_read("${user_config.obsidian_cv_content_file}")
```

**Notion:**
```
notion.retrieve_block_children(block_id="${user_config.notion_cv_content_id}")
```
Reconstruct markdown from the blocks for analysis. This page is **read-only** — never write to it.

This content serves as reference to:
- Avoid duplicates (information already in the CV must not be re-proposed)
- Detect bullets to **enrich** (existing but incomplete) vs to **create** (absent)
- Respect the tone, format, and level of detail already in the CV

---

### 4. Filter and challenge the source note content

**Do not transpose the note as-is.** A realisation note is written in a technical/internal
register (STAR, implementation details). A CV has a different register: impact-oriented,
readable in 20 seconds, without minor implementation detail.

Apply this filter before proposing anything:
- **Keep**: what proves a sellable skill, business impact, seniority level
  (trade-off decisions, architecture, high-stakes problem solving)
- **Discard**: overly fine implementation details (minor library name, internal pattern,
  configuration detail) that bring nothing to an external reader
- **Condense**: if the source note has 5 sub-points on the same topic, aim for 1 bullet
  summarising the impact, not an exhaustive list

If the note content contains **nothing** substantial enough for the CV (e.g. pure
debug note, minor task), say so explicitly in the proposal rather than forcing an
artificial addition.

---

### 4b. Check the bullet budget (mandatory, every run)

A CV is not a journal that accumulates: each experience has a **fixed budget of 6 to 8 bullets
maximum**, regardless of the volume of work done. This check is not optional:
do it systematically, even if you think there is "room".

1. **Identify the right block.** The CV contains several experiences (several employers/missions).
   Find the block concerned by the source note — normally the current freelance experience (the most
   recent, with no end date). Only count bullets in that specific block, not the entire CV.

2. **Count the existing bullets** in that block.

3. **Detect possible merges** between existing bullets, independently of the proposed addition:
   two bullets covering the same underlying topic (e.g. one bullet describes an integration, another
   how it is tested) are candidates for merging into one denser line. This is not only a response
   to overflow — flag them even if the budget is not yet exceeded.

4. **Calculate the total after proposed addition(s).** If this total exceeds 8:
   - Propose a merge of two close bullets (point 3), and/or
   - Identify the weakest bullet to remove (implementation detail with no explicit business benefit,
     or information already covered elsewhere)
   - The final proposed total must stay within the 6-8 range, no exception.

5. **Check the form** of existing bullets in passing (multiple spaces, invisible characters
   like `​`, typos) and flag these cosmetic issues if any, even unrelated to the source note.

---

### 5. Build the proposal

Block format to produce:

```
## Proposal — Note X

**Bullets to add:**
- <reformulated bullet, ready to paste>
- <reformulated bullet, ready to paste>

**Bullets to enrich (existing → proposed):**
- Existing: "<current CV bullet>"
  Proposed: "<enriched version>"

**Discarded (and why):**
- <element from the note deemed irrelevant for the CV, with reason in one line>

**Budget (block: X bullets currently → Y bullets after addition):**
- <if Y > 8: bullet(s) to merge or remove, with reason, and final target total>
- <if close bullets could merge even without overflow: flag it here anyway>
- (if Y ≤ 8 and no obvious merge: explicitly state "budget respected, nothing to remove")

**Technical skills to add (if relevant):**
- <skill>

**Cosmetic notes (if any):**
- <multiple spaces, invisible characters, typos spotted in the existing block>
```

If a section is empty (nothing to add, nothing to discard), omit it rather than leaving it
empty in the file.

---

### 6. Append the proposal

**Obsidian:**
Use `mcp__obsidian__vault_append` on `${user_config.obsidian_cv_prop_file}`.

**Case: obsidian_cv_prop_file is empty or does not exist**
```
# Note X

## Proposal — Note X
...
```

**Case: obsidian_cv_prop_file already has content**
```


# Note X

## Proposal — Note X
...
```
(two line breaks to separate from the previous proposal)

---

**Notion:**
Convert the proposal to Notion blocks and use `notion.append_block_children` on `${user_config.notion_cv_prop_id}`.

> **Markdown → Notion blocks**: headings (`heading_1/2/3`), paragraphs (`paragraph`), bullets (`bulleted_list_item`), code (`code`), horizontal rules (`divider`). Bold spans (`**text**`) use the `bold: true` annotation on `rich_text`.

**Case: proposals page is empty (no children)**
```
notion.append_block_children(
  block_id="${user_config.notion_cv_prop_id}",
  children=[
    {type: "heading_1", heading_1: {rich_text: [{text: {content: "Note X"}}]}},
    <proposal blocks>
  ]
)
```

**Case: proposals page already has content**
```
notion.append_block_children(
  block_id="${user_config.notion_cv_prop_id}",
  children=[
    {type: "divider", divider: {}},
    {type: "heading_1", heading_1: {rich_text: [{text: {content: "Note X"}}]}},
    <proposal blocks>
  ]
)
```
(divider replaces the two blank lines used in Obsidian)

**Never** write to `${user_config.obsidian_cv_content_file}` (Obsidian) or `${user_config.notion_cv_content_id}` (Notion) — those are read-only.

---

### 7. Confirm

Tell the user the proposal has been added, name the platform and target file/page, and summarise in one sentence what was proposed (e.g. "2 bullets added, 1 enriched, 1 discarded").

---

## Strict rules

- **Never** write to the CV content file/page. It is read-only in all cases.
- **Never** write without having proposed the content to the user — the proposal is always appended to the proposals file/page, not injected into the CV.
- The content language follows the existing CV — match the language and register of `obsidian_cv_content_file` / `notion_cv_content_id`.
