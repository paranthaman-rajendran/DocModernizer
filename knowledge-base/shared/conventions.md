---
title: Documentation Authoring Conventions
domain: shared
version: 1.0
last_reviewed: 2026-03-29
owners: [platform-team]
tags: [conventions, standards, authoring]
status: current
---

# Documentation Authoring Conventions

This document defines the standards all contributors must follow when authoring content in this knowledge base.

## File Naming

- Use `kebab-case` for all filenames: `api-reference.md`, `data-model.md`
- ADRs use a sequential numeric prefix: `001-auth-strategy.md`
- One concept per file — do not mix topics

## Frontmatter (Required)

Every Markdown file must begin with a YAML frontmatter block:

```yaml
---
title: <Document Title>
app: <app-name>           # omit for shared docs
domain: <domain-area>
version: <semver>
last_reviewed: <YYYY-MM-DD>
owners: [<team-name>]
tags: [<tag1>, <tag2>]
status: current           # current | deprecated | draft
---
```

## Heading Hierarchy

- `H1` — Document title (one per file, matches frontmatter `title`)
- `H2` — Major sections
- `H3` — Subsections
- Never skip heading levels

## Content Standards

- First paragraph answers: *what this is, why it exists, who uses it*
- Use **tables** for structured facts (config keys, field descriptions, enums)
- Use **definition lists** for terminology
- Cross-link explicitly using relative paths: `See [Architecture](../architecture.md)`
- Avoid pronouns — write for an audience with no prior context

## Status Lifecycle

| Status | Meaning |
|---|---|
| `draft` | Work in progress; not yet reviewed |
| `current` | Accurate and approved |
| `deprecated` | Superseded; kept for historical reference |
