# source-docs

Drop your Word documents (`.docx`) here to convert them into knowledge-base Markdown files.

---

## How to Use

### 1. Place your .docx files here

```
source-docs/
    payment-service.docx
    user-auth-service.docx
    inventory-api.docx
```

### 2. Convert a single file

Run from the project root:

```bash
python pipeline/scripts/docx_to_kb.py source-docs/payment-service.docx \
    --app payment-service \
    --domain billing \
    --owner payments-team
```

Output is written to `knowledge-base/apps/payment-service/`.

### 3. Convert all files at once

```bash
python pipeline/scripts/docx_to_kb.py --batch source-docs/ \
    --domain platform \
    --owner platform-team \
    --move
```

The `--move` flag automatically moves each processed `.docx` to `source-docs/processed/` so you always know what has been converted.

### 4. Preview without writing (dry run)

```bash
python pipeline/scripts/docx_to_kb.py source-docs/payment-service.docx --dry-run
```

---

## Processed Files

Files that have already been converted are moved to:

```
source-docs/processed/
    payment-service.docx
```

Do not delete files from `processed/` — they serve as the original source archive.

---

## For Best Conversion Results

Your Word document structure directly determines the quality of the Markdown output.

| Do | Avoid |
|---|---|
| Use **Heading 1** style for major topics | Manually bolding large text as fake headings |
| Use **Heading 2** for subsections | Skipping heading levels (H1 → H3) |
| Use Word's built-in list styles | Manually typed `•` or `-` bullet characters |
| Keep one application/topic per document | Mixing multiple applications in one doc |
| Use a header row in every table | Merged or nested table cells |

### Ideal Word document layout

```
[Heading 1] Overview
    <paragraphs about the application>

[Heading 1] Architecture
    [Heading 2] Components
    [Heading 2] Integrations

[Heading 1] Data Model
    [Heading 2] Core Entities
    <tables with field descriptions>

[Heading 1] API Reference
    [Heading 2] POST /endpoint
    [Heading 2] GET /endpoint
```

Each Heading 1 becomes one Markdown file in `knowledge-base/apps/<app-name>/`.

---

## All Conversion Options

```
python pipeline/scripts/docx_to_kb.py <input> [options]

Arguments:
  input             Path to a .docx file or folder (use with --batch)

Options:
  --batch           Process every .docx in the input folder
  --app NAME        App folder name (default: slugified filename)
  --domain DOMAIN   Domain tag in frontmatter (default: general)
  --owner TEAM      Owning team in frontmatter (default: platform-team)
  --kb-root PATH    Knowledge base root (default: knowledge-base)
  --split-h2        Also split files at Heading 2 boundaries
  --dry-run         Preview without writing any files
  --move            Move .docx to processed/ after successful conversion
```
