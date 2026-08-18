---
name: business-documentation
description: Documents a business rule in Outline or Notion using the project's standardised template. Fetches the configured template, fills its sections with content from the conversation, then creates a new page or updates an existing one under the business-rules folder. Use this skill when the user wants to "document a business rule", "create business docs", "add a rule to Outline/Notion", "update business docs", or after implementing a feature with business logic worth documenting for QA/testers.
---

# Business rule documentation (Outline or Notion)

Project configuration:

**Outline**
- Business rules folder: **`${user_config.outline_rules_parent_id}`**
- Template page: **`${user_config.outline_template_doc_id}`**

**Notion**
- Business rules page/database: **`${user_config.notion_rules_parent_id}`**
- Template page: **`${user_config.notion_template_page_id}`**

---

## Prerequisites

- **Outline**: MCP server `outline` configured (URL + `OUTLINE_API_KEY`) + both Outline keys above set.
- **Notion**: MCP server `notion` configured (`NOTION_API_KEY`) + both Notion keys above set.
- Keys are set via `/plugin` → relevant project.

---

## Workflow

### 1. Determine the target platform

Evaluate which configs are set:

| Outline available | Notion available | Action |
|---|---|---|
| ✅ | ✅ | Ask the user: "Outline or Notion?" |
| ✅ | ❌ | Use Outline |
| ❌ | ✅ | Use Notion |
| ❌ | ❌ | **Stop** — indicate that neither `outline_rules_parent_id/outline_template_doc_id` nor `notion_rules_parent_id/notion_template_page_id` are configured. |

Also verify that the MCP tools for the chosen platform (`outline.*` or `notion.*`) are available in the session. If missing:

→ **Stop** and indicate the missing MCP server + how to configure it in `.claude/settings.json`.

---

### 2. Fetch the template and context

In parallel, depending on the platform:

**Outline:**
```
outline.fetch(resource="document", id="${user_config.outline_template_doc_id}")
outline.fetch(resource="document", id="${user_config.outline_rules_parent_id}")
```
- Keep the template's **markdown body** as the scaffold.
- Extract the `collectionId` from the parent (required to create a child page).

**Notion:**
```
notion.retrieve_block_children(block_id="${user_config.notion_template_page_id}")
notion.retrieve_page(page_id="${user_config.notion_rules_parent_id}")
```
- Reconstruct the scaffold from the template page blocks (convert to markdown for editing).
- Keep the parent `id` for creation.

---

### 3. Build the rule content

The scaffold is the one fetched in step 2 — do not invent a structure, use it as-is.

From the conversation (ticket, implemented feature, ongoing discussion), fill each section present in the template. Follow the instructions and examples the template contains in each section: these are the project's writing guidelines.

**Golden rules:**
- Do not start the markdown with an H1 — the title is a separate field (Outline and Notion).
- Preserve sections marked "optional": include them if content exists, omit them otherwise.

**Propose the title and generated content to the user for validation before writing anything.**

---

### 4. Identify the target page (create or update)

**Outline:**
```
outline.list_documents(parentDocumentId="${user_config.outline_rules_parent_id}")
```

**Notion:**
```
notion.retrieve_block_children(block_id="${user_config.notion_rules_parent_id}")
```
Filter results on children of type `child_page`. If the parent is a database, use:
```
notion.query_database(database_id="${user_config.notion_rules_parent_id}")
```

In both cases:
- Compare the proposed title with existing pages (partial match acceptable).
- **Match found** → offer to **update** the existing page (show its current title + URL).
- **No match** → offer to **create** a new page.
- **Always ask for user confirmation** before acting.

---

### 5. Write to the platform

#### Outline

**Create:**
```
outline.create_document(
  title="<rule title>",
  text="<markdown content>",
  collectionId="<parent collectionId>",
  parentDocumentId="${user_config.outline_rules_parent_id}",
  publish=true
)
```

**Update:**
```
outline.update_document(
  id="<existing page id>",
  text="<markdown content>",
  editMode="replace"
)
```

> **Note on patch vs replace**: `editMode: "patch"` is preferred (preserves rich formatting) but sensitive to typographic quotes and multi-paragraph matches. If the patch fails, fall back to `replace`.

---

#### Notion

**Create:**
```
notion.create_page(
  parent={page_id: "${user_config.notion_rules_parent_id}"},
  properties={title: [{text: {content: "<rule title>"}}]},
  children=[<blocks converted from markdown>]
)
```
If the parent is a database, change `parent` to `{database_id: "..."}` and fill in the database properties.

**Update:**

Notion does not allow replacing page content in a single call. Proceed in two steps:

1. Fetch existing blocks and delete them one by one:
```
notion.retrieve_block_children(block_id="<existing page id>")
# for each block:
notion.delete_block(block_id="<block_id>")
```

2. Inject the new content:
```
notion.append_block_children(
  block_id="<existing page id>",
  children=[<blocks converted from markdown>]
)
```

> **Markdown → Notion blocks conversion**: each heading, paragraph, list, code block must be converted to the corresponding Notion block type (`heading_1/2/3`, `paragraph`, `bulleted_list_item`, `code`, etc.).

---

### 6. Confirm

Display the URL of the created or updated page.

---

## Strict rules

- **Never** write without having proposed the content to the user and received their validation.
- **Never** overwrite an existing page without explicit confirmation.
- The content language follows the project template — use whatever language the template is written in.
