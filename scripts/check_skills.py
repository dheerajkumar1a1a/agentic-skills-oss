"""Check the minimal shared skill format."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {"readme-generator", "notebook-documenter",
            "research-preprint-builder", "pitch-cascade"}


def main():
    skills = {path.name: path / "SKILL.md"
              for path in (ROOT / "skills").iterdir() if path.is_dir()}
    if set(skills) != EXPECTED:
        raise SystemExit(f"Unexpected skill set: {set(skills)}")
    for name, path in sorted(skills.items()):
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n", text)
        if not match or match.group(1) != name or not match.group(2).strip():
            raise SystemExit(f"Invalid frontmatter: {path}")
        if len(name) > 64 or len(match.group(2)) > 1024:
            raise SystemExit(f"Metadata exceeds limits: {path}")
        if not text[match.end():].strip():
            raise SystemExit(f"Empty skill: {path}")
        print(f"PASS: {name}")


if __name__ == "__main__":
    main()
