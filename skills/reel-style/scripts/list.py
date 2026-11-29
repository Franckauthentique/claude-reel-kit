"""style list: every style pack with its one-line description (the `description:` line in style.md)."""
from pathlib import Path

STYLES = Path(__file__).resolve().parent.parent / "styles"

for d in sorted(p for p in STYLES.iterdir() if (p / "style.css").exists()):
    desc = next((l.split(":", 1)[1].strip() for l in (d / "style.md").read_text().splitlines()
                 if l.startswith("description:")), "") if (d / "style.md").exists() else ""
    prev = " (preview ready)" if (d / "preview.jpg").exists() else ""
    print(f"{d.name:<16} {desc}{prev}")
