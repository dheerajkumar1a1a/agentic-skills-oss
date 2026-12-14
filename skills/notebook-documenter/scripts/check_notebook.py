"""Validate code-cell preservation and documentation coverage without execution."""
import argparse
import json
from pathlib import Path

MARKER = "<!-- notebook-documenter -->"
HEADINGS = ("objective", "methods", "sources", "results")


def source_text(cell):
    source = cell.get("source", "")
    return "".join(source) if isinstance(source, list) else source


def validate(original, documented):
    before = original["cells"]
    after = documented["cells"]
    # Removing generated explanations must recover the entire original cell list.
    def generated(cell):
        return (cell.get("cell_type") == "markdown"
                and source_text(cell).lstrip().startswith(MARKER))

    if any(generated(cell) for cell in before):
        raise ValueError("Original already contains generated markers; review manually.")
    if [cell for cell in after if not generated(cell)] != before:
        raise ValueError("Original cells were altered, reordered or removed.")
    if {k: v for k, v in original.items() if k != "cells"} != {
            k: v for k, v in documented.items() if k != "cells"}:
        raise ValueError("Notebook metadata or other top-level fields changed.")
    count = 0
    for i, cell in enumerate(after):
        if generated(cell):
            if i + 1 == len(after) or after[i + 1].get("cell_type") != "code":
                raise ValueError("Unexpected generated documentation cell.")
        if cell.get("cell_type") != "code":
            continue
        count += 1
        if i == 0 or not generated(after[i - 1]):
            raise ValueError("Code cell missing its generated explanation.")
        text = source_text(after[i - 1]).lower()
        if not all(heading in text for heading in HEADINGS):
            raise ValueError("Explanation missing a required section.")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("documented", type=Path)
    args = parser.parse_args()
    try:
        if args.original.resolve() == args.documented.resolve():
            raise ValueError("Use distinct input and output paths.")
        count = validate(json.loads(args.original.read_text(encoding="utf-8")),
                         json.loads(args.documented.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")
    print(f"PASS: preserved original cells; documented {count} code cells.")


if __name__ == "__main__":
    main()
