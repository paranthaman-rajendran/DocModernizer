"""
validate_frontmatter.py
Pre-commit hook — validates that every Markdown file has required frontmatter fields.

Usage:
    python pipeline/scripts/validate_frontmatter.py knowledge-base/apps/app-name/overview.md
"""

import sys
import re
import yaml

REQUIRED_FIELDS = ["title", "version", "last_reviewed", "owners", "tags", "status"]
VALID_STATUSES = {"current", "deprecated", "draft"}


def extract_frontmatter(content: str) -> dict | None:
    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return None
    return yaml.safe_load(match.group(1))


def validate(filepath: str) -> list[str]:
    errors = []
    with open(filepath, encoding="utf-8") as f:
        content = f.read()

    fm = extract_frontmatter(content)
    if fm is None:
        return [f"{filepath}: missing frontmatter block"]

    for field in REQUIRED_FIELDS:
        if field not in fm:
            errors.append(f"{filepath}: missing required field '{field}'")

    if "status" in fm and fm["status"] not in VALID_STATUSES:
        errors.append(
            f"{filepath}: invalid status '{fm['status']}' — must be one of {VALID_STATUSES}"
        )

    return errors


if __name__ == "__main__":
    files = sys.argv[1:]
    all_errors = []
    for f in files:
        if f.endswith(".md"):
            all_errors.extend(validate(f))

    if all_errors:
        for err in all_errors:
            print(err, file=sys.stderr)
        sys.exit(1)

    print(f"Frontmatter valid across {len(files)} file(s).")
