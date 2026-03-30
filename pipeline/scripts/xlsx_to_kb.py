"""
xlsx_to_kb.py
=============
Converts Excel workbooks (.xlsx / .xlsm) into structured Markdown files
organized within the knowledge-base folder.

WHAT IT DOES
------------
1. Reads every sheet in the workbook
2. Creates one Markdown file per sheet
3. Detects data blocks (separated by blank rows) within each sheet
4. Renders multi-column blocks as Markdown tables
5. Renders single-column blocks as text paragraphs or ## headings (if bold)
6. Handles merged cells by propagating the top-left cell value
7. Adds YAML frontmatter to every output file
8. Saves files into knowledge-base/apps/<app-name>/

BLOCK DETECTION STRATEGY
------------------------
  Row pattern              | Result
  -------------------------|------------------------------------------
  Blank row                | Block boundary (separator)
  Single non-empty cell    | Paragraph or ## heading (bold → ##)
  Two or more filled cells | Row inside a Markdown table
  Single cell + table rows | Single cell emitted as ### sub-heading

USAGE
-----
  # Single file
  python pipeline/scripts/xlsx_to_kb.py source-docs/legacy.xlsx \\
      --app my-app --domain billing --owner payments-team

  # All .xlsx files in a folder
  python pipeline/scripts/xlsx_to_kb.py --batch source-docs/ --move

  # Preview without writing
  python pipeline/scripts/xlsx_to_kb.py source-docs/legacy.xlsx --dry-run

INSTALL DEPENDENCIES
--------------------
  pip install -r requirements.txt
"""

import argparse
import re
import shutil
from datetime import date
from pathlib import Path

import yaml

# ---------------------------------------------------------------------------
# Slugify helper (identical to docx_to_kb.py)
# ---------------------------------------------------------------------------

def slugify(text: str) -> str:
    """Convert text to a kebab-case filename."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-") or "section"


# ---------------------------------------------------------------------------
# Frontmatter (matches docx_to_kb.py structure, adds source field)
# ---------------------------------------------------------------------------

def build_frontmatter(title: str, app: str, domain: str, owner: str, source_file: str) -> str:
    fm = {
        "title": title,
        "app": app,
        "domain": domain,
        "source": source_file,
        "version": "1.0",
        "last_reviewed": date.today().isoformat(),
        "owners": [owner],
        "tags": [slugify(domain), slugify(app)],
        "status": "draft",
    }
    return "---\n" + yaml.dump(fm, default_flow_style=False, allow_unicode=True) + "---\n"


# ---------------------------------------------------------------------------
# Cell value helpers
# ---------------------------------------------------------------------------

def cell_str(value) -> str:
    """Convert a cell value to a clean string."""
    if value is None:
        return ""
    if isinstance(value, float):
        return str(int(value)) if value == int(value) else str(value)
    return str(value).strip()


def build_merge_map(ws) -> tuple:
    """
    Return (value_map, secondary_set) for all merged cell ranges.

    value_map   : (row, col) -> value  for the top-left origin of every merge
    secondary_set: set of (row, col) that are non-origin cells in a merge

    Secondary cells are treated as empty when counting occupied columns so that
    a description row merged across N columns still reads as a single-cell row.
    """
    value_map: dict = {}
    secondary: set = set()
    for merged_range in ws.merged_cells.ranges:
        min_r, min_c = merged_range.min_row, merged_range.min_col
        origin_value = ws.cell(min_r, min_c).value
        value_map[(min_r, min_c)] = origin_value
        for r in range(merged_range.min_row, merged_range.max_row + 1):
            for c in range(merged_range.min_col, merged_range.max_col + 1):
                if r == min_r and c == min_c:
                    continue
                secondary.add((r, c))
    return value_map, secondary


def is_bold(ws, row: int, col: int) -> bool:
    """Return True if the cell at (row, col) has bold font."""
    try:
        cell = ws.cell(row, col)
        return bool(cell.font and cell.font.bold)
    except Exception:
        return False


def _effective_value(r: int, c: int, value_map: dict, secondary: set, ws) -> str:
    """Return the display string for a cell, treating secondary merge cells as empty."""
    if (r, c) in secondary:
        return ""
    val = value_map.get((r, c), ws.cell(r, c).value)
    return cell_str(val)


# ---------------------------------------------------------------------------
# Block rendering
# ---------------------------------------------------------------------------

def render_block(block_rows: list, block_start_ws_row: int, ws) -> list:
    """
    Convert a list of row-value lists into Markdown lines.

    block_start_ws_row is the 1-based worksheet row of block_rows[0],
    used to look up cell formatting (bold) for heading detection.
    """
    if not block_rows:
        return []

    col_counts = [sum(1 for v in row if v) for row in block_rows]
    max_cols = max(col_counts, default=0)

    lines: list = []

    # ── Pure text block ───────────────────────────────────────────────────
    if max_cols <= 1:
        for i, (row, count) in enumerate(zip(block_rows, col_counts)):
            if count == 0:
                continue
            text = next((v for v in row if v), "")
            ws_row = block_start_ws_row + i
            if is_bold(ws, ws_row, 1):
                lines.append(f"\n## {text}")
            else:
                lines.append(text)
        lines.append("")
        return lines

    # ── Multi-column block ────────────────────────────────────────────────
    table_start = 0

    # If the first row is a standalone single-cell entry, treat it as a
    # sub-heading for the table that follows.
    if col_counts[0] == 1 and len(block_rows) > 1 and col_counts[1] >= 2:
        heading_text = next((v for v in block_rows[0] if v), "")
        ws_row = block_start_ws_row
        prefix = "##" if is_bold(ws, ws_row, 1) else "###"
        lines.append(f"\n{prefix} {heading_text}\n")
        table_start = 1

    table_rows = block_rows[table_start:]
    if not table_rows:
        return lines

    width = max(len(row) for row in table_rows)
    padded = [row + [""] * (width - len(row)) for row in table_rows]

    lines.append("")
    lines.append("| " + " | ".join(padded[0]) + " |")
    lines.append("| " + " | ".join(["---"] * width) + " |")
    for row in padded[1:]:
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    return lines


# ---------------------------------------------------------------------------
# Sheet model
# ---------------------------------------------------------------------------

class SheetSection:
    """Represents one output Markdown file (one worksheet)."""

    def __init__(self, title: str):
        self.title = title
        self.lines: list = []

    def add(self, line: str):
        self.lines.append(line)

    def to_markdown(self, app: str, domain: str, owner: str, source_file: str) -> str:
        frontmatter = build_frontmatter(self.title, app, domain, owner, source_file)
        body = "\n".join(self.lines).strip()
        return frontmatter + "\n" + body + "\n"

    @property
    def filename(self) -> str:
        return slugify(self.title) + ".md"


# ---------------------------------------------------------------------------
# Core extraction
# ---------------------------------------------------------------------------

def extract_sheets(xlsx_path: Path) -> list:
    """
    Open the workbook and convert every visible sheet into a SheetSection.

    Returns a list of SheetSection objects.
    """
    import openpyxl
    wb = openpyxl.load_workbook(str(xlsx_path), data_only=True)
    sections: list = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]

        # Skip completely empty sheets
        if ws.max_row is None or ws.max_column is None or ws.max_row == 0:
            continue

        value_map, secondary = build_merge_map(ws)

        # Read all rows as string lists (secondary merge cells treated as empty)
        rows_data: list = []
        for r in range(1, ws.max_row + 1):
            row_vals = [
                _effective_value(r, c, value_map, secondary, ws)
                for c in range(1, ws.max_column + 1)
            ]
            rows_data.append(row_vals)

        # Trim trailing empty columns
        max_used_col = 0
        for row in rows_data:
            for i in range(len(row) - 1, -1, -1):
                if row[i]:
                    max_used_col = max(max_used_col, i + 1)
                    break
        if max_used_col == 0:
            continue
        rows_data = [row[:max_used_col] for row in rows_data]

        # Group into blocks separated by blank rows
        blocks: list = []          # list of (ws_start_row_1based, [row_vals, ...])
        current_block: list = []
        current_ws_start: int = 0

        for r_idx, row in enumerate(rows_data):
            is_blank = all(not v for v in row)
            if is_blank:
                if current_block:
                    blocks.append((current_ws_start, current_block))
                    current_block = []
            else:
                if not current_block:
                    current_ws_start = r_idx + 1   # 1-based worksheet row
                current_block.append(row)

        if current_block:
            blocks.append((current_ws_start, current_block))

        if not blocks:
            continue

        section = SheetSection(title=sheet_name)
        section.add(f"# {sheet_name}")
        section.add("")

        for ws_start_row, block_rows in blocks:
            # Skip a block that is just the sheet title repeated as a heading
            if (
                len(block_rows) == 1
                and sum(1 for v in block_rows[0] if v) == 1
                and next((v for v in block_rows[0] if v), "") == sheet_name
            ):
                continue
            for line in render_block(block_rows, ws_start_row, ws):
                section.add(line)

        sections.append(section)

    return sections


# ---------------------------------------------------------------------------
# Save sections
# ---------------------------------------------------------------------------

def save_sections(
    sections: list,
    output_dir: Path,
    app: str,
    domain: str,
    owner: str,
    source_file: str,
    dry_run: bool = False,
) -> list:
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list = []

    for section in sections:
        body_check = "\n".join(section.lines).strip()
        if not body_check:
            continue

        filepath = output_dir / section.filename
        md = section.to_markdown(app, domain, owner, source_file)

        if dry_run:
            print(f"  [DRY RUN] Would write -> {filepath}")
        else:
            filepath.write_text(md, encoding="utf-8")
            print(f"  Written  -> {filepath}")

        written.append(filepath)

    return written


# ---------------------------------------------------------------------------
# Process one file
# ---------------------------------------------------------------------------

def process_file(
    xlsx_path: Path,
    kb_root: Path,
    app: str,
    domain: str,
    owner: str,
    dry_run: bool,
    move_after: bool,
):
    print(f"\nProcessing: {xlsx_path.name}")

    output_dir = kb_root / "apps" / app
    sections = extract_sheets(xlsx_path)

    sheet_names = [s.title for s in sections]
    print(f"  Found {len(sections)} sheet(s): {sheet_names}")

    written = save_sections(
        sections,
        output_dir,
        app,
        domain,
        owner,
        source_file=xlsx_path.name,
        dry_run=dry_run,
    )

    if move_after and not dry_run and written:
        processed_dir = xlsx_path.parent / "processed"
        processed_dir.mkdir(exist_ok=True)
        dest = processed_dir / xlsx_path.name
        shutil.move(str(xlsx_path), dest)
        print(f"  Moved    -> {dest}")

    return written


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Convert Excel .xlsx workbooks into knowledge-base Markdown files."
    )
    parser.add_argument("input", nargs="?", help=".xlsx file or directory (use with --batch)")
    parser.add_argument("--batch",   action="store_true", help="Process all .xlsx files in input directory")
    parser.add_argument("--app",     default=None,            help="App folder name (default: slugified filename)")
    parser.add_argument("--domain",  default="general",       help="Domain tag (default: general)")
    parser.add_argument("--owner",   default="platform-team", help="Owning team (default: platform-team)")
    parser.add_argument("--kb-root", default="knowledge-base", help="Knowledge base root folder")
    parser.add_argument("--dry-run", action="store_true",     help="Preview output without writing files")
    parser.add_argument("--move",    action="store_true",     help="Move .xlsx to source-docs/processed/ after conversion")
    args = parser.parse_args()

    if not args.input:
        parser.print_help()
        return

    kb_root    = Path(args.kb_root)
    input_path = Path(args.input)

    if args.batch or input_path.is_dir():
        xlsx_files = sorted(input_path.glob("*.xlsx")) + sorted(input_path.glob("*.xlsm"))
        if not xlsx_files:
            print(f"No .xlsx / .xlsm files found in {input_path}")
            return
        print(f"Batch mode: found {len(xlsx_files)} file(s)")
        for xlsx_path in xlsx_files:
            app = args.app or slugify(xlsx_path.stem)
            process_file(xlsx_path, kb_root, app, args.domain, args.owner,
                         args.dry_run, args.move)
    else:
        if not input_path.exists():
            print(f"File not found: {input_path}")
            return
        if input_path.suffix.lower() not in {".xlsx", ".xlsm"}:
            print(f"Unsupported format: {input_path.suffix}  (only .xlsx and .xlsm are supported)")
            return
        app = args.app or slugify(input_path.stem)
        process_file(input_path, kb_root, app, args.domain, args.owner,
                     args.dry_run, args.move)

    print("\nDone.")


if __name__ == "__main__":
    main()
