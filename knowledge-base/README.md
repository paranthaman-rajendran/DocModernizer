# Knowledge Base

The single source of truth for all enterprise application documentation.
All content here is Markdown, version-controlled in Git, and optimized for GenAI agent consumption.

---

## Structure

```
knowledge-base/
├── apps/
│   └── <app-name>/
│       ├── overview.md         ← Purpose, stakeholders, tech stack
│       ├── architecture.md     ← System design, integrations, components
│       ├── data-model.md       ← Entities, schemas, relationships
│       ├── api-reference.md    ← Endpoints, request/response contracts
│       ├── decisions/
│       │   └── 001-<title>.md  ← Architecture Decision Records (ADRs)
│       └── runbooks/
│           └── <title>.md      ← Operational procedures
└── shared/
    ├── conventions.md          ← Authoring standards (read before contributing)
    └── glossary.md             ← Shared terminology across all apps
```

---

## Adding a New Application

### Option A — Convert from a Word document (recommended)

```bash
# From the project root
python pipeline/scripts/docx_to_kb.py source-docs/my-app.docx \
    --app my-app \
    --domain <domain> \
    --owner <team>
```

This creates `knowledge-base/apps/my-app/` and populates it with one Markdown file per Heading 1 section.

### Option B — Author manually

1. Create the app folder:
   ```
   knowledge-base/apps/my-app/
   ```

2. Copy the template files from `knowledge-base/apps/app-name/` as a starting point.

3. Fill in each file following the authoring conventions in [shared/conventions.md](shared/conventions.md).

---

## Every File Must Have Frontmatter

```yaml
---
title: <Document Title>
app: <app-name>
domain: <domain-area>
version: 1.0
last_reviewed: <YYYY-MM-DD>
owners: [<team-name>]
tags: [<tag1>, <tag2>]
status: current    # current | draft | deprecated
---
```

Validate frontmatter before committing:

```bash
python pipeline/scripts/validate_frontmatter.py knowledge-base/apps/my-app/*.md
```

---

## Authoring Rules (summary)

- `H1` = document title (one per file)
- `H2` = major sections, `H3` = subsections — never skip levels
- First paragraph answers: *what this is, why it exists, who uses it*
- Use tables for structured facts (config keys, fields, enums)
- Cross-link with relative paths: `[Data Model](./data-model.md)`
- One concept per file — do not mix topics

Full standards: [shared/conventions.md](shared/conventions.md)

---

## Updating Existing Documents

1. Edit the relevant `.md` file directly
2. Update `last_reviewed` in frontmatter to today's date
3. Update `version` if the content has materially changed
4. If content is superseded but kept for reference, change `status` to `deprecated`

---

## Architecture Decision Records (ADRs)

ADRs live in `apps/<app-name>/decisions/` and are numbered sequentially.

```bash
# Copy the template
cp knowledge-base/apps/app-name/decisions/001-template.md \
   knowledge-base/apps/my-app/decisions/001-my-decision.md
```

Fill in: status, context, decision, consequences, and alternatives considered.
