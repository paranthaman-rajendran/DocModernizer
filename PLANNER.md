# Enterprise Documentation Consolidation — Planner

> **Objective:** Consolidate legacy enterprise application documentation into structured Markdown files,
> making the content GenAI coding agent–friendly and establishing a centralized product knowledge repository.

---

## Strategic Goals

| # | Goal | Outcome |
|---|---|---|
| 1 | Single source of truth | All application knowledge lives in one versioned location |
| 2 | Contextual feature development | Engineering teams build with full application awareness |
| 3 | Eliminate tribal knowledge | Reduce dependency on individual expertise |
| 4 | Data-driven decisions | Well-informed choices backed by documented context |
| 5 | Minimize design inconsistencies | Systematic reduction of gaps and human-induced errors |

---

## Folder Structure

```
DocumentSlicer/
├── PLANNER.md                          ← This file
│
├── knowledge-base/                     ← Source of truth (versioned in Git)
│   ├── apps/
│   │   └── app-name/
│   │       ├── overview.md             ← Purpose, stakeholders, tech stack
│   │       ├── architecture.md         ← System design, integrations
│   │       ├── data-model.md           ← Entities, schemas
│   │       ├── api-reference.md        ← Endpoints, contracts
│   │       ├── decisions/              ← Architecture Decision Records (ADRs)
│   │       │   └── 001-template.md
│   │       └── runbooks/               ← Operational procedures
│   │           └── template.md
│   └── shared/
│       ├── glossary.md                 ← Shared terminology across all apps
│       └── conventions.md              ← Doc authoring standards
│
├── pipeline/                           ← Chunking & embedding automation
│   ├── scripts/
│   │   ├── docx_to_kb.py               ← Word doc converter (Phase 1 entrypoint)
│   │   ├── create_sample_docx.py       ← Sample .docx generator for testing
│   │   ├── chunk_and_embed.py          ← LangChain chunking script
│   │   └── validate_frontmatter.py     ← Pre-commit hook validator
│   └── config/
│       └── splitter.yaml               ← Chunking + embedding config
│
├── source-docs/                        ← Drop .docx files here for processing
│   └── processed/                      ← Converted files moved here automatically
│
├── requirements.txt                    ← Python dependencies
└── docs/
    └── mkdocs.yml                      ← MkDocs portal config
```

---

## Phase 1 — Word Document Conversion

**Goal:** Convert `.docx` files into structured, frontmatter-tagged Markdown files split by heading sections.

### How It Works

```
source-docs/payment-service.docx
        |
        | python pipeline/scripts/docx_to_kb.py
        v
knowledge-base/apps/payment-service/
    ├── payment-service.md    (from Heading 1: "Payment Service")
    ├── architecture.md       (from Heading 1: "Architecture")
    ├── data-model.md         (from Heading 1: "Data Model")
    └── api-reference.md      (from Heading 1: "API Reference")
```

Each output file gets automatic YAML frontmatter:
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

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Convert a Single Document

```bash
python pipeline/scripts/docx_to_kb.py source-docs/my-app.docx \
    --app my-app \
    --domain <domain-area> \
    --owner <team-name>
```

### Convert All Documents in Batch

```bash
python pipeline/scripts/docx_to_kb.py --batch source-docs/ \
    --domain platform \
    --owner platform-team
```

### Preview Without Writing (Dry Run)

```bash
python pipeline/scripts/docx_to_kb.py source-docs/my-app.docx --dry-run
```

### Split on Heading 2 (More Granular Files)

```bash
python pipeline/scripts/docx_to_kb.py source-docs/my-app.docx \
    --app my-app --split-h2
```

### Move Processed Files Automatically

```bash
python pipeline/scripts/docx_to_kb.py source-docs/my-app.docx \
    --app my-app --move
# Processed .docx moves to source-docs/processed/my-app.docx
```

### What Gets Converted

| Word Element | Markdown Output |
|---|---|
| Heading 1 | New file boundary + `# Title` in frontmatter |
| Heading 2 | `## Section` |
| Heading 3/4 | `### / ####` |
| Bold text | `**bold**` |
| Italic text | `*italic*` |
| Bullet list | `- item` |
| Numbered list | `1. item` |
| Table | Markdown table with header separator |
| Blank paragraph | Preserved as blank line |

### Document Authoring Tips for Best Results

For the converter to split cleanly, source Word docs should follow these conventions:

- Use **Word's built-in Heading styles** (Heading 1, Heading 2) — not manually bolded text
- Each major topic (Architecture, Data Model, API, etc.) should start with a **Heading 1**
- Tables should have a header row
- Avoid merged cells in tables (they render as duplicated content)

---

## Phase 2 — Intelligent Chunking

**Goal:** Split converted Markdown into logically coherent, right-sized chunks for vector embedding.

### Recommended Tools

| Tool | Strategy | Notes |
|---|---|---|
| **LangChain `MarkdownHeaderTextSplitter`** | Splits by `#`, `##`, `###` headers | Preserves document hierarchy |
| **LangChain `RecursiveCharacterTextSplitter`** | Semantic + size-aware | Fallback for unstructured content |
| **llama-index `MarkdownNodeParser`** | Node-based hierarchy | Tracks parent-child relationships; better for RAG |
| **chonkie** | Semantic + token-aware | Model-agnostic, lightweight |

### Installation

```bash
pip install langchain langchain-text-splitters
pip install llama-index
pip install chonkie
```

### Example: Header-Based Chunking (LangChain)

```python
from langchain_text_splitters import MarkdownHeaderTextSplitter

headers_to_split_on = [
    ("#", "H1"),
    ("##", "H2"),
    ("###", "H3"),
]

splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)

with open("knowledge-base/apps/app-name/architecture.md") as f:
    content = f.read()

chunks = splitter.split_text(content)
for chunk in chunks:
    print(chunk.metadata, "->", chunk.page_content[:100])
```

### Example: Recursive Fallback Splitter

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
    separators=["\n## ", "\n### ", "\n\n", "\n", " "],
)
chunks = splitter.split_text(content)
```

---

## Phase 3 — Version-Controlled Knowledge Repository

**Goal:** Establish Git as the single source of truth with enforced governance.

### Repository Conventions

#### Frontmatter Schema (required on every file)

```yaml
---
title: Payment Service – Data Model
app: payment-service
domain: billing
version: 2.1
last_reviewed: 2026-03-01
owners: [payments-team]
tags: [data-model, postgres, pii]
status: current   # current | deprecated | draft
---
```

#### File Naming Rules
- Use `kebab-case` for all filenames: `api-reference.md`, `data-model.md`
- ADRs prefixed with sequential number: `001-auth-strategy.md`
- One concept per file — avoid mixing topics

#### Authoring Conventions
- `H1` = document title (one per file)
- `H2` = major sections
- `H3` = subsections
- Never skip heading levels
- First paragraph answers: *what this is, why it exists, who uses it*
- Use tables and definition lists over prose for structured facts
- Cross-link explicitly: `See [Architecture](../architecture.md)`

### Recommended Tooling

| Tool | Role |
|---|---|
| **Git + GitHub/GitLab** | Version control, PR-based review for doc updates |
| **MkDocs + Material theme** | Renders Markdown repo as searchable internal portal |
| **Obsidian + Git plugin** | Authoring interface with backlinks |
| **pre-commit hooks** | Enforce frontmatter schema, link validity, naming conventions |

### MkDocs Setup

```bash
pip install mkdocs-material
mkdocs new docs/
mkdocs serve   # preview at http://localhost:8000
mkdocs build   # generate static site
```

### pre-commit Hook: Validate Frontmatter

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: validate-frontmatter
        name: Validate Markdown frontmatter
        entry: python pipeline/scripts/validate_frontmatter.py
        language: python
        files: \.md$
```

---

## Phase 4 — GenAI Agent Optimization

**Goal:** Ensure chunked content is maximally useful for RAG pipelines and coding agents.

### Embedding & Retrieval Pipeline

```
Markdown files (Git)
       ↓
  Docling / Pandoc          ← format normalization
       ↓
  MarkdownHeaderSplitter    ← chunk by logical sections
       ↓
  Embed (OpenAI / BGE / Cohere)
       ↓
  Vector store (Qdrant / Chroma / Pinecone)
       ↓
  RAG API for coding agents (Claude, Copilot, Cursor)
```

### Vector Store Comparison

| Store | Deployment | Best For |
|---|---|---|
| **Qdrant** | Self-hosted / Cloud | Enterprise on-prem; rich metadata filtering |
| **Chroma** | Local / Self-hosted | Fast setup; ideal for prototyping |
| **Pinecone** | SaaS | Managed; minimal ops overhead |
| **pgvector** | Postgres extension | Best if Postgres is already in your stack |

### Example: Embed and Store with Qdrant

```python
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_openai import OpenAIEmbeddings

client = QdrantClient(":memory:")  # or host="localhost", port=6333
embedder = OpenAIEmbeddings()

client.create_collection(
    collection_name="knowledge_base",
    vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
)

points = [
    PointStruct(
        id=i,
        vector=embedder.embed_query(chunk.page_content),
        payload={"text": chunk.page_content, **chunk.metadata},
    )
    for i, chunk in enumerate(chunks)
]

client.upsert(collection_name="knowledge_base", points=points)
```

### Authoring Checklist for GenAI Readiness

- [ ] Frontmatter present with `title`, `app`, `tags`, `status`
- [ ] First paragraph provides full context (what, why, who)
- [ ] Heading hierarchy is consistent and non-skipping
- [ ] Tables used for structured facts (config, fields, enums)
- [ ] Cross-links are explicit and relative
- [ ] No mixed-topic files — one concept per document
- [ ] `status` field reflects current accuracy (`current` / `deprecated` / `draft`)

---

## Recommended Starting Stack

For an enterprise, Git-first workflow with minimal ops overhead:

```
Pandoc / Docling        → convert legacy docs to Markdown
LangChain splitters     → chunk by headers + recursive fallback
Qdrant                  → store + retrieve vector embeddings
MkDocs Material         → human-readable internal portal
GitHub + pre-commit     → governance, versioning, and validation
```

This stack gives you:
- **Human-readable** docs in Git (editable, reviewable, diffable)
- **Machine-retrievable** chunks in a vector store (RAG-ready)
- **Rendered portal** via MkDocs for discoverability
- All from the **same Markdown source of truth**

---

## Progress Tracker

| Phase | Task | Status |
|---|---|---|
| Setup | Create folder structure | Done |
| Setup | Author `PLANNER.md` | Done |
| Setup | Create `requirements.txt` | Done |
| Phase 1 | Install `python-docx`, `pyyaml` | Done |
| Phase 1 | Write `docx_to_kb.py` converter | Done |
| Phase 1 | Test conversion on sample .docx | Done |
| Phase 1 | Convert all real legacy `.docx` files | Pending |
| Phase 2 | Install LangChain splitters | Pending |
| Phase 2 | Test `chunk_and_embed.py` on converted docs | Pending |
| Phase 3 | Initialize Git repository | Pending |
| Phase 3 | Configure MkDocs portal | Pending |
| Phase 3 | Add pre-commit frontmatter validator | Pending |
| Phase 4 | Set up vector store (Qdrant/Chroma) | Pending |
| Phase 4 | Build and test RAG query endpoint | Pending |
