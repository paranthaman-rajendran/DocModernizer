# DocumentSlicer — Enterprise Knowledge Base Pipeline

Converts legacy Word documents and Excel workbooks into structured, GenAI-ready Markdown files organized in a version-controlled knowledge repository.

---

## What This Does

**Word documents** — split by Heading 1 boundaries, one file per section:

```
source-docs/payment-service.docx
        |
        |  docx_to_kb.py
        v
knowledge-base/apps/payment-service/
    ├── overview.md
    ├── architecture.md
    ├── data-model.md
    └── api-reference.md
```

**Excel workbooks** — split by sheet, one file per sheet:

```
source-docs/legacy-specs.xlsx
        |
        |  xlsx_to_kb.py
        v
knowledge-base/apps/legacy-specs/
    ├── overview.md          ← Sheet: Overview
    ├── api-endpoints.md     ← Sheet: API Endpoints
    ├── data-dictionary.md   ← Sheet: Data Dictionary
    └── change-log.md        ← Sheet: Change Log
```

Every output file includes YAML frontmatter automatically:

```yaml
---
title: Architecture
app: payment-service
domain: billing
version: '1.0'
last_reviewed: '2026-03-30'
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
├── source-docs/                        ← Drop .docx / .xlsx files here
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
│       ├── docx_to_kb.py               ← Word (.docx) → Markdown
│       ├── xlsx_to_kb.py               ← Excel (.xlsx) → Markdown (one file per sheet)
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

### 2. Convert Word documents

Drop `.docx` files into `source-docs/` then run:

```bash
# Single file
python pipeline/scripts/docx_to_kb.py source-docs/payment-service.docx \
    --app payment-service \
    --domain billing \
    --owner payments-team

# All files in a folder
python pipeline/scripts/docx_to_kb.py --batch source-docs/ \
    --domain platform \
    --owner platform-team \
    --move
```

### 3. Convert Excel workbooks

Drop `.xlsx` files into `source-docs/` then run:

```bash
# Single file
python pipeline/scripts/xlsx_to_kb.py source-docs/legacy-specs.xlsx \
    --app legacy-specs \
    --domain platform \
    --owner platform-team

# All files in a folder
python pipeline/scripts/xlsx_to_kb.py --batch source-docs/ \
    --domain platform \
    --owner platform-team \
    --move
```

### 4. Preview without writing (dry run)

Works for both converters:

```bash
python pipeline/scripts/docx_to_kb.py source-docs/file.docx --dry-run
python pipeline/scripts/xlsx_to_kb.py source-docs/file.xlsx --dry-run
```

---

## Common Commands

| Task | Command |
|---|---|
| Convert one Word doc | `python pipeline/scripts/docx_to_kb.py source-docs/file.docx --app my-app` |
| Convert all Word docs | `python pipeline/scripts/docx_to_kb.py --batch source-docs/ --move` |
| Split on Heading 2 too | `python pipeline/scripts/docx_to_kb.py source-docs/file.docx --split-h2` |
| Convert one Excel file | `python pipeline/scripts/xlsx_to_kb.py source-docs/file.xlsx --app my-app` |
| Convert all Excel files | `python pipeline/scripts/xlsx_to_kb.py --batch source-docs/ --move` |
| Preview without writing | `--dry-run` flag on either converter |
| Validate frontmatter | `python pipeline/scripts/validate_frontmatter.py knowledge-base/apps/my-app/*.md` |
| Generate test .docx | `python pipeline/scripts/create_sample_docx.py` |
| Preview MkDocs portal | `pip install mkdocs-material && mkdocs serve -f docs/mkdocs.yml` |

---

## CLI Options

### docx_to_kb.py — Word to Markdown

```
positional arguments:
  input             Path to a .docx file, or a directory (use with --batch)

options:
  --batch           Process all .docx files in the input directory
  --app     NAME    App folder name under knowledge-base/apps/
  --domain  DOMAIN  Domain tag written into frontmatter  (default: general)
  --owner   TEAM    Owning team written into frontmatter (default: platform-team)
  --kb-root PATH    Knowledge base root folder           (default: knowledge-base)
  --split-h2        Also create a new file at each Heading 2 boundary
  --dry-run         Print what would be written without creating any files
  --move            Move processed .docx to source-docs/processed/ after conversion
```

### xlsx_to_kb.py — Excel to Markdown

```
positional arguments:
  input             Path to a .xlsx file, or a directory (use with --batch)

options:
  --batch           Process all .xlsx / .xlsm files in the input directory
  --app     NAME    App folder name under knowledge-base/apps/
  --domain  DOMAIN  Domain tag written into frontmatter  (default: general)
  --owner   TEAM    Owning team written into frontmatter (default: platform-team)
  --kb-root PATH    Knowledge base root folder           (default: knowledge-base)
  --dry-run         Print what would be written without creating any files
  --move            Move processed .xlsx to source-docs/processed/ after conversion
```

#### How Excel content is converted

| Sheet content | Markdown output |
|---|---|
| Rows with 2+ filled columns | Markdown table (first row = header) |
| Rows with 1 filled column | Paragraph text |
| Bold single-column cell | `##` heading |
| Single cell above a multi-column block | `###` sub-heading for that table |
| Merged cells | Value from top-left cell propagated |
| Blank rows | Block separator |

---

## Phases Overview

| Phase | Goal | Status |
|---|---|---|
| Phase 1 | Convert `.docx` to structured Markdown | Ready |
| Phase 1b | Convert `.xlsx` to structured Markdown (one file per sheet) | Ready |
| Phase 2 | Chunk Markdown for vector embedding | Ready |
| Phase 3 | Version-control and portal (MkDocs) | Ready |
| Phase 4 | Embed into vector store for RAG | Pending |

See [PLANNER.md](PLANNER.md) for full details on each phase.

---

## Tips for Best Results

### Word documents
- Use **Word's built-in Heading styles** (Heading 1, Heading 2) — not manually bolded large text
- Each major topic should start with a **Heading 1**; it becomes one Markdown file
- Use Word's built-in list styles for bullets and numbered lists
- Avoid merged table cells — they render as duplicated content

### Excel workbooks
- Name each sheet clearly — the sheet name becomes the Markdown filename and `title` in frontmatter
- Use **bold** for section headings within a sheet so they render as `##` headings
- Separate distinct tables or sections with a blank row
- Ensure the first row of each data block is the column header row
