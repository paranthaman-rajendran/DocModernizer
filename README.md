# DocumentSlicer — Enterprise Knowledge Base Pipeline

Converts legacy Word documents into structured, GenAI-ready Markdown files organized in a version-controlled knowledge repository.

---

## What This Does

```
source-docs/payment-service.docx
        |
        |  docx_to_kb.py
        v
knowledge-base/apps/payment-service/
    ├── payment-service.md
    ├── architecture.md
    ├── data-model.md
    └── api-reference.md
```

Each output file is split by Word Heading 1 boundaries and includes YAML frontmatter automatically:

```yaml
---
title: Architecture
app: payment-service
domain: billing
version: '1.0'
last_reviewed: '2026-03-29'
owners: [payments-team]
tags: [billing, payment-service]
status: draft
---
```

---

## Project Structure

```
DocumentSlicer/
├── README.md                           ← You are here
├── PLANNER.md                          ← Full strategy and phase plan
├── requirements.txt                    ← Python dependencies
│
├── source-docs/                        ← Drop .docx files here
│   ├── README.md
│   └── processed/                      ← Converted files moved here
│
├── knowledge-base/                     ← Generated Markdown output (commit to Git)
│   ├── README.md
│   ├── apps/
│   │   └── <app-name>/
│   │       ├── overview.md
│   │       ├── architecture.md
│   │       ├── data-model.md
│   │       ├── api-reference.md
│   │       ├── decisions/
│   │       └── runbooks/
│   └── shared/
│       ├── conventions.md
│       └── glossary.md
│
├── pipeline/                           ← Conversion and chunking scripts
│   ├── README.md
│   ├── config/
│   │   └── splitter.yaml
│   └── scripts/
│       ├── docx_to_kb.py               ← Phase 1: Word → Markdown
│       ├── chunk_and_embed.py          ← Phase 4: Chunk → vector store
│       ├── validate_frontmatter.py     ← Pre-commit hook
│       └── create_sample_docx.py       ← Test data generator
│
└── docs/
    └── mkdocs.yml                      ← MkDocs portal config
```

---

## Prerequisites

| Requirement | Version | Install |
|---|---|---|
| Python | 3.10+ | [python.org](https://www.python.org/downloads/) |
| pip | latest | bundled with Python |
| Git | any | [git-scm.com](https://git-scm.com/) |

---

## Quick Start

### 1. Clone and set up the environment

```bash
git clone <your-repo-url>
cd DocumentSlicer

# Create a virtual environment (recommended)
python -m venv .venv

# Activate it
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Drop your Word documents into source-docs/

```
source-docs/
    payment-service.docx
    user-auth.docx
    inventory-api.docx
```

### 3. Convert a single document

```bash
python pipeline/scripts/docx_to_kb.py source-docs/payment-service.docx \
    --app payment-service \
    --domain billing \
    --owner payments-team
```

### 4. Convert all documents at once

```bash
python pipeline/scripts/docx_to_kb.py --batch source-docs/ \
    --domain platform \
    --owner platform-team \
    --move
```

The `--move` flag moves each processed `.docx` to `source-docs/processed/` automatically.

### 5. Verify output

```bash
# List generated files
find knowledge-base/ -name "*.md" | sort

# Preview a file
cat knowledge-base/apps/payment-service/architecture.md
```

---

## Common Commands

| Task | Command |
|---|---|
| Convert one file | `python pipeline/scripts/docx_to_kb.py source-docs/file.docx --app my-app` |
| Convert all files | `python pipeline/scripts/docx_to_kb.py --batch source-docs/ --move` |
| Preview without writing | `python pipeline/scripts/docx_to_kb.py source-docs/file.docx --dry-run` |
| Split on Heading 2 too | `python pipeline/scripts/docx_to_kb.py source-docs/file.docx --split-h2` |
| Validate frontmatter | `python pipeline/scripts/validate_frontmatter.py knowledge-base/apps/my-app/*.md` |
| Generate test .docx | `python pipeline/scripts/create_sample_docx.py` |
| Preview MkDocs portal | `pip install mkdocs-material && mkdocs serve -f docs/mkdocs.yml` |

---

## All CLI Options — docx_to_kb.py

```
positional arguments:
  input                 Path to a .docx file, or a directory (use with --batch)

options:
  --batch               Process all .docx files in the input directory
  --app     NAME        App folder name under knowledge-base/apps/
                        Defaults to slugified filename if omitted
  --domain  DOMAIN      Domain tag written into frontmatter  (default: general)
  --owner   TEAM        Owning team written into frontmatter (default: platform-team)
  --kb-root PATH        Knowledge base root folder           (default: knowledge-base)
  --split-h2            Also create a new file at each Heading 2 boundary
  --dry-run             Print what would be written without creating any files
  --move                Move processed .docx to source-docs/processed/ after conversion
```

---

## Phases Overview

| Phase | Goal | Status |
|---|---|---|
| Phase 1 | Convert `.docx` to structured Markdown | Ready |
| Phase 2 | Chunk Markdown for vector embedding | Ready |
| Phase 3 | Version-control and portal (MkDocs) | Ready |
| Phase 4 | Embed into vector store for RAG | Pending |

See [PLANNER.md](PLANNER.md) for full details on each phase.

---

## Tips for Best Conversion Results

- Use **Word's built-in Heading styles** (Heading 1, Heading 2) — not manually bolded large text
- Each major topic (Architecture, Data Model, API Reference) should start with a **Heading 1**
- Use Word's built-in list styles for bullet and numbered lists
- Avoid merged table cells — they render as duplicated content
- Keep one topic per document for cleaner splits
