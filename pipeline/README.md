# Pipeline

Scripts and configuration for converting, chunking, validating, and embedding knowledge-base content.

---

## Scripts

| Script | Phase | Purpose |
|---|---|---|
| `scripts/docx_to_kb.py` | 1 | Convert `.docx` files to structured Markdown |
| `scripts/chunk_and_embed.py` | 4 | Chunk Markdown and push to vector store |
| `scripts/validate_frontmatter.py` | 3 | Validate YAML frontmatter on all Markdown files |
| `scripts/create_sample_docx.py` | Dev | Generate a sample `.docx` for testing |

---

## Phase 1 — docx_to_kb.py

Converts a Word document into one Markdown file per Heading 1 section.

### Install

```bash
pip install -r requirements.txt
```

### Run

```bash
# Single file
python pipeline/scripts/docx_to_kb.py source-docs/my-app.docx \
    --app my-app \
    --domain <domain> \
    --owner <team>

# All files in source-docs/
python pipeline/scripts/docx_to_kb.py --batch source-docs/ --move
```

### Options

| Flag | Description | Default |
|---|---|---|
| `--app` | App folder name under `knowledge-base/apps/` | Slugified filename |
| `--domain` | Domain tag in frontmatter | `general` |
| `--owner` | Owning team in frontmatter | `platform-team` |
| `--kb-root` | Root of knowledge base | `knowledge-base` |
| `--split-h2` | Also split on Heading 2 boundaries | Off |
| `--dry-run` | Preview output without writing files | Off |
| `--move` | Move `.docx` to `source-docs/processed/` after conversion | Off |

### What gets converted

| Word element | Markdown output |
|---|---|
| Heading 1 | New file + title in frontmatter |
| Heading 2 | `## Section` |
| Heading 3 / 4 | `### / ####` |
| Bold | `**bold**` |
| Italic | `*italic*` |
| Bullet list | `- item` |
| Numbered list | `1. item` |
| Table | Markdown table with header row |

---

## Phase 3 — validate_frontmatter.py

Checks that every Markdown file has required YAML frontmatter fields.

### Run manually

```bash
python pipeline/scripts/validate_frontmatter.py knowledge-base/apps/my-app/overview.md

# Check all files at once
python pipeline/scripts/validate_frontmatter.py knowledge-base/**/*.md
```

### Required frontmatter fields

`title`, `version`, `last_reviewed`, `owners`, `tags`, `status`

Valid `status` values: `current`, `draft`, `deprecated`

### Use as a pre-commit hook

Add to `.pre-commit-config.yaml` at the repo root:

```yaml
repos:
  - repo: local
    hooks:
      - id: validate-frontmatter
        name: Validate Markdown frontmatter
        entry: python pipeline/scripts/validate_frontmatter.py
        language: python
        files: \.md$
```

Then install the hook:

```bash
pip install pre-commit
pre-commit install
```

The hook runs automatically on every `git commit`.

---

## Phase 4 — chunk_and_embed.py

Reads all Markdown files, splits them into chunks, and prepares them for embedding.

### Install additional dependencies

Uncomment the relevant lines in `requirements.txt`, then:

```bash
pip install -r requirements.txt
```

### Configure

Edit `config/splitter.yaml`:

```yaml
splitter:
  strategy: markdown_header
embedder:
  provider: openai               # openai | cohere | huggingface
  model: text-embedding-3-small
vector_store:
  provider: qdrant               # qdrant | chroma | pinecone
  host: localhost
  port: 6333
```

### Run

```bash
python pipeline/scripts/chunk_and_embed.py --input knowledge-base/
```

---

## Dev — create_sample_docx.py

Generates `source-docs/payment-service-sample.docx` with headings, tables, and lists to test the pipeline end-to-end.

```bash
python pipeline/scripts/create_sample_docx.py
# then convert it:
python pipeline/scripts/docx_to_kb.py source-docs/payment-service-sample.docx \
    --app payment-service-sample --domain billing --owner payments-team
```
