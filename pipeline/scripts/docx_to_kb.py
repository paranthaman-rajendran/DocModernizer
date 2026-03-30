"""
docx_to_kb.py
=============
Converts a Word document (.docx) into structured Markdown files
organized within the knowledge-base folder.

WHAT IT DOES
------------
1. Reads every paragraph, table, list, and image from the .docx
2. Detects document sections by Heading 1 / Heading 2
3. Splits the document into one Markdown file per top-level section
4. Extracts embedded images (inline & floating) and saves them to images/
5. Inserts Markdown image references at the correct position in the text
6. Handles image captions (Word "Caption" style) as alt-text
7. Adds YAML frontmatter to every output file
8. Saves files into knowledge-base/apps/<app-name>/

IMAGE HANDLING STRATEGY
-----------------------
  Word Image Type     | How Detected               | Output
  --------------------|----------------------------|-----------------------------
  Inline drawing      | <w:drawing><wp:inline>     | ![caption](./images/xx.png)
  Anchored/floating   | <w:drawing><wp:anchor>     | ![caption](./images/xx.png)
  Legacy VML shape    | <v:shape><v:imagedata>     | ![caption](./images/xx.png)
  Image in table cell | Scanned per cell           | ![caption](./images/xx.png)
  Caption paragraph   | Style "Caption"            | Used as alt-text for image above

USAGE
-----
  # Single file
  python pipeline/scripts/docx_to_kb.py source-docs/my-app.docx \\
      --app my-app --domain billing --owner payments-team

  # All files in a folder
  python pipeline/scripts/docx_to_kb.py --batch source-docs/ --move

  # Preview without writing
  python pipeline/scripts/docx_to_kb.py source-docs/my-app.docx --dry-run

  # Split on Heading 2 as well
  python pipeline/scripts/docx_to_kb.py source-docs/my-app.docx --split-h2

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
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

# VML namespace not registered in python-docx — use full URI directly
_VML_NS    = "urn:schemas-microsoft-com:vml"
_VML_IMG   = f"{{{_VML_NS}}}imagedata"    # <v:imagedata>
_OVML_NS   = "urn:schemas-microsoft-com:office:office"
_R_NS      = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


# ---------------------------------------------------------------------------
# MIME type → file extension map
# ---------------------------------------------------------------------------

CONTENT_TYPE_EXT = {
    "image/png":  ".png",
    "image/jpeg": ".jpg",
    "image/jpg":  ".jpg",
    "image/gif":  ".gif",
    "image/bmp":  ".bmp",
    "image/webp": ".webp",
    "image/svg+xml": ".svg",
    "image/tiff": ".tiff",
    "image/x-wmf": ".wmf",
    "image/x-emf": ".emf",
}


# ---------------------------------------------------------------------------
# Slugify helper
# ---------------------------------------------------------------------------

def slugify(text: str) -> str:
    """Convert heading text to a kebab-case filename."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-") or "section"


# ---------------------------------------------------------------------------
# ImageExtractor — all image detection, extraction and saving logic
# ---------------------------------------------------------------------------

class ImageExtractor:
    """
    Scans an XML element (paragraph or table cell) for embedded images,
    extracts binary content from the document relationships, and saves
    images to the target images/ folder.

    Usage:
        extractor = ImageExtractor(doc, images_dir)
        md_line = extractor.process_element(para._element)
        # md_line is a Markdown image reference, or None if no image found
    """

    def __init__(self, doc: Document, images_dir: Path):
        self.doc = doc
        self.images_dir = images_dir
        self._counter = 0           # unique image index across the document
        self._seen_rids: set = set()  # prevent duplicate extraction

    # ── Public API ────────────────────────────────────────────────────────

    def has_image(self, element) -> bool:
        """Return True if this XML element contains any image."""
        return (
            element.find(".//" + qn("w:drawing")) is not None
            or element.find(f".//{_VML_IMG}") is not None
        )

    def extract_from_element(self, element, alt_hint: str = "") -> list[str]:
        """
        Find all images in an XML element and return a list of
        Markdown image reference strings.

        Parameters
        ----------
        element  : lxml element (paragraph or table cell)
        alt_hint : fallback alt-text if no description is found in XML
        """
        results: list[str] = []

        # ── 1. Modern drawings (<w:drawing> / <wp:inline> or <wp:anchor>) ──
        for drawing in element.findall(".//" + qn("w:drawing")):
            md = self._process_drawing(drawing, alt_hint)
            if md:
                results.append(md)

        # ── 2. Legacy VML shapes (<v:shape><v:imagedata>) ──────────────────
        for imagedata in element.findall(f".//{_VML_IMG}"):
            md = self._process_vml(imagedata, alt_hint)
            if md:
                results.append(md)

        return results

    # ── Private helpers ───────────────────────────────────────────────────

    def _next_name(self, ext: str) -> str:
        self._counter += 1
        return f"img-{self._counter:03d}{ext}"

    def _save_image(self, image_part) -> Path | None:
        """Save image_part bytes to images_dir and return the saved Path."""
        rid = id(image_part)          # use object identity as dedup key
        if rid in self._seen_rids:
            return None
        self._seen_rids.add(rid)

        content_type = image_part.content_type
        ext = CONTENT_TYPE_EXT.get(content_type, ".bin")

        if not self.images_dir.exists():
            self.images_dir.mkdir(parents=True, exist_ok=True)

        filename = self._next_name(ext)
        dest = self.images_dir / filename
        dest.write_bytes(image_part.blob)
        return dest

    def _get_image_part(self, rId: str):
        """Look up the image part from the document's relationship map."""
        try:
            rel = self.doc.part.rels.get(rId)
            if rel and hasattr(rel, "target_part"):
                return rel.target_part
        except Exception:
            pass
        return None

    def _extract_alt_text(self, drawing_element) -> str:
        """Pull description / name from <wp:docPr> if present."""
        docPr = drawing_element.find(".//" + qn("wp:docPr"))
        if docPr is not None:
            descr = docPr.get("descr", "").strip()
            name  = docPr.get("name", "").strip()
            # Prefer descr over name; skip auto-generated names like "Image 1"
            if descr and not re.match(r"^(image|picture|diagram)\s*\d*$", descr, re.I):
                return descr
            if name and not re.match(r"^(image|picture|shape)\s*\d*$", name, re.I):
                return name
        return ""

    def _process_drawing(self, drawing, alt_hint: str) -> str | None:
        """Handle a <w:drawing> element (inline or anchored)."""
        alt_text = self._extract_alt_text(drawing) or alt_hint or "diagram"

        # Find the blip that references the image relationship
        blip = drawing.find(".//" + qn("a:blip"))
        if blip is None:
            return None

        rId = blip.get(f"{{{_R_NS}}}embed")
        if not rId:
            return None

        image_part = self._get_image_part(rId)
        if image_part is None:
            return None

        saved = self._save_image(image_part)
        if saved is None:
            return None  # duplicate — already extracted

        # Relative path from the .md file (which lives in apps/<app>/)
        rel_path = f"./images/{saved.name}"
        return f"![{alt_text}]({rel_path})"

    def _process_vml(self, imagedata, alt_hint: str) -> str | None:
        """Handle a legacy <v:imagedata> element."""
        # VML uses r:id attribute (full namespace URI) for the relationship
        rId = imagedata.get(f"{{{_R_NS}}}id")
        if not rId:
            return None

        image_part = self._get_image_part(rId)
        if image_part is None:
            return None

        saved = self._save_image(image_part)
        if saved is None:
            return None

        alt_text = imagedata.get(f"{{{_OVML_NS}}}title", "").strip() or alt_hint or "diagram"
        rel_path = f"./images/{saved.name}"
        return f"![{alt_text}]({rel_path})"


# ---------------------------------------------------------------------------
# Paragraph / table helpers
# ---------------------------------------------------------------------------

def heading_level(para: Paragraph) -> int | None:
    style = para.style.name if para.style else ""
    if style.startswith("Heading 1"):
        return 1
    if style.startswith("Heading 2"):
        return 2
    return None


def is_list_paragraph(para: Paragraph) -> bool:
    return para.style.name.startswith("List") if para.style else False


def is_caption(para: Paragraph) -> bool:
    style = para.style.name if para.style else ""
    return "Caption" in style or "caption" in style


def para_to_markdown(para: Paragraph) -> str:
    """Convert a single text paragraph to a Markdown string."""
    level = heading_level(para)
    text = para.text.strip()

    if not text:
        return ""

    if level == 1:
        return f"# {text}"
    if level == 2:
        return f"## {text}"

    style = para.style.name if para.style else ""

    if style.startswith("Heading 3"):
        return f"### {text}"
    if style.startswith("Heading 4"):
        return f"#### {text}"

    if is_list_paragraph(para):
        num_pr = para._element.find(qn("w:pPr"))
        if num_pr is not None:
            num_id_el = num_pr.find(qn("w:numPr"))
            if num_id_el is not None:
                ilvl = num_id_el.find(qn("w:ilvl"))
                indent = int(ilvl.get(qn("w:val"), 0)) if ilvl is not None else 0
                prefix = "  " * indent
                is_numbered = "List Number" in style
                bullet = f"{prefix}1." if is_numbered else f"{prefix}-"
                return f"{bullet} {text}"
        return f"- {text}"

    # Inline bold / italic formatting
    md_parts = []
    for run in para.runs:
        run_text = run.text
        if not run_text:
            continue
        if run.bold and run.italic:
            run_text = f"***{run_text}***"
        elif run.bold:
            run_text = f"**{run_text}**"
        elif run.italic:
            run_text = f"*{run_text}*"
        md_parts.append(run_text)

    return "".join(md_parts) if md_parts else text


def table_to_markdown(table: Table) -> str:
    """Convert a docx Table to a Markdown table string, skipping embedded images."""
    rows = []
    for i, row in enumerate(table.rows):
        cells = [cell.text.replace("\n", " ").strip() for cell in row.cells]
        rows.append("| " + " | ".join(cells) + " |")
        if i == 0:
            separator = "| " + " | ".join(["---"] * len(cells)) + " |"
            rows.append(separator)
    return "\n".join(rows)


def build_frontmatter(title: str, app: str, domain: str, owner: str) -> str:
    fm = {
        "title": title,
        "app": app,
        "domain": domain,
        "version": "1.0",
        "last_reviewed": date.today().isoformat(),
        "owners": [owner],
        "tags": [slugify(domain), slugify(app)],
        "status": "draft",
    }
    return "---\n" + yaml.dump(fm, default_flow_style=False, allow_unicode=True) + "---\n"


# ---------------------------------------------------------------------------
# Section model
# ---------------------------------------------------------------------------

class Section:
    """Represents one output Markdown file."""

    def __init__(self, title: str):
        self.title = title
        self.lines: list[str] = []

    def add(self, line: str):
        self.lines.append(line)

    def to_markdown(self, app: str, domain: str, owner: str) -> str:
        frontmatter = build_frontmatter(self.title, app, domain, owner)
        body = "\n".join(self.lines).strip()
        return frontmatter + "\n" + body + "\n"

    @property
    def filename(self) -> str:
        return slugify(self.title) + ".md"


# ---------------------------------------------------------------------------
# Core extraction
# ---------------------------------------------------------------------------

def extract_sections(
    doc_path: Path,
    images_dir: Path,
    split_on_h2: bool = False,
    dry_run: bool = False,
) -> tuple[list[Section], int]:
    """
    Parse the .docx and return (sections, image_count).

    Images are saved to images_dir (skipped during dry_run).
    Returns a list of Section objects and the total number of images found.
    """
    doc = Document(str(doc_path))
    extractor = ImageExtractor(doc, images_dir)

    sections: list[Section] = []
    current: Section | None = None
    pending_caption: str = ""       # caption text to attach to the next image
    image_count = 0

    body = doc.element.body

    for child in body:
        tag = child.tag.split("}")[-1] if "}" in child.tag else child.tag

        # ── Paragraph ──────────────────────────────────────────────────────
        if tag == "p":
            para = Paragraph(child, doc)
            level = heading_level(para)
            text  = para.text.strip()

            # Ensure we always have a current section
            if current is None:
                current = Section(title="Overview")
                sections.append(current)

            # Section boundary
            split_trigger = (level == 1) or (split_on_h2 and level == 2)
            if split_trigger and text:
                current = Section(title=text)
                sections.append(current)
                if level == 2:
                    current.add(f"## {text}\n")
                pending_caption = ""
                continue

            # ── Caption paragraph ──────────────────────────────────────────
            # Store it; it will be used as alt-text for the preceding image
            if is_caption(para) and text:
                pending_caption = text
                # Also append as an italicised caption line after the image
                current.add(f"*{text}*")
                current.add("")
                continue

            # ── Image detection ────────────────────────────────────────────
            if extractor.has_image(child):
                alt_hint = pending_caption or text or ""
                pending_caption = ""

                if not dry_run:
                    image_refs = extractor.extract_from_element(child, alt_hint=alt_hint)
                else:
                    image_refs = ["![diagram](./images/placeholder.png)"]

                for ref in image_refs:
                    current.add("")
                    current.add(ref)
                    current.add("")
                    image_count += 1
                continue

            # ── Normal text paragraph ──────────────────────────────────────
            pending_caption = ""
            md_line = para_to_markdown(para)
            if md_line:
                current.add(md_line)
            else:
                current.add("")

        # ── Table ──────────────────────────────────────────────────────────
        elif tag == "tbl":
            tbl = Table(child, doc)
            if current is None:
                current = Section(title="Overview")
                sections.append(current)

            # Check if any table cell contains an image
            has_img_in_table = any(
                extractor.has_image(cell._tc)
                for row in tbl.rows
                for cell in row.cells
            )

            current.add("")
            if has_img_in_table and not dry_run:
                # Extract images from each cell that contains them
                for row in tbl.rows:
                    for cell in row.cells:
                        if extractor.has_image(cell._tc):
                            cell_text = cell.text.strip()
                            refs = extractor.extract_from_element(
                                cell._tc, alt_hint=cell_text or "diagram"
                            )
                            for ref in refs:
                                current.add(ref)
                                image_count += 1
            else:
                current.add(table_to_markdown(tbl))
            current.add("")

    return sections, image_count


# ---------------------------------------------------------------------------
# Save sections
# ---------------------------------------------------------------------------

def save_sections(
    sections: list[Section],
    output_dir: Path,
    app: str,
    domain: str,
    owner: str,
    dry_run: bool = False,
) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    for section in sections:
        content = "\n".join(section.lines).strip()
        if not content:
            continue

        filepath = output_dir / section.filename
        md = section.to_markdown(app, domain, owner)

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
    docx_path: Path,
    kb_root: Path,
    app: str,
    domain: str,
    owner: str,
    split_on_h2: bool,
    dry_run: bool,
    move_after: bool,
):
    print(f"\nProcessing: {docx_path.name}")

    output_dir = kb_root / "apps" / app
    images_dir = output_dir / "images"

    sections, image_count = extract_sections(
        docx_path,
        images_dir=images_dir,
        split_on_h2=split_on_h2,
        dry_run=dry_run,
    )

    print(f"  Found {len(sections)} section(s): {[s.title for s in sections]}")
    print(f"  Found {image_count} image(s)")

    written = save_sections(sections, output_dir, app, domain, owner, dry_run)

    # Report saved images
    if not dry_run and image_count > 0 and images_dir.exists():
        saved_images = sorted(images_dir.iterdir())
        print(f"  Saved {len(saved_images)} image file(s) -> {images_dir}")
        for img in saved_images:
            print(f"    {img.name}  ({img.stat().st_size:,} bytes)")

    if move_after and not dry_run and written:
        processed_dir = docx_path.parent / "processed"
        processed_dir.mkdir(exist_ok=True)
        dest = processed_dir / docx_path.name
        shutil.move(str(docx_path), dest)
        print(f"  Moved    -> {dest}")

    return written


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Convert Word .docx files into knowledge-base Markdown files."
    )
    parser.add_argument("input", nargs="?", help=".docx file or directory (use with --batch)")
    parser.add_argument("--batch",    action="store_true", help="Process all .docx in input directory")
    parser.add_argument("--app",      default=None,             help="App folder name (default: slugified filename)")
    parser.add_argument("--domain",   default="general",        help="Domain tag (default: general)")
    parser.add_argument("--owner",    default="platform-team",  help="Owning team (default: platform-team)")
    parser.add_argument("--kb-root",  default="knowledge-base", help="Knowledge base root folder")
    parser.add_argument("--split-h2", action="store_true",      help="Also split on Heading 2 boundaries")
    parser.add_argument("--dry-run",  action="store_true",      help="Preview output without writing files")
    parser.add_argument("--move",     action="store_true",      help="Move .docx to source-docs/processed/ after conversion")
    args = parser.parse_args()

    if not args.input:
        parser.print_help()
        return

    kb_root    = Path(args.kb_root)
    input_path = Path(args.input)

    if args.batch or input_path.is_dir():
        docx_files = list(input_path.glob("*.docx"))
        if not docx_files:
            print(f"No .docx files found in {input_path}")
            return
        print(f"Batch mode: found {len(docx_files)} file(s)")
        for docx_path in docx_files:
            app = args.app or slugify(docx_path.stem)
            process_file(docx_path, kb_root, app, args.domain, args.owner,
                         args.split_h2, args.dry_run, args.move)
    else:
        if not input_path.exists():
            print(f"File not found: {input_path}")
            return
        app = args.app or slugify(input_path.stem)
        process_file(input_path, kb_root, app, args.domain, args.owner,
                     args.split_h2, args.dry_run, args.move)

    print("\nDone.")


if __name__ == "__main__":
    main()
