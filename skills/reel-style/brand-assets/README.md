# Brand assets: official logos and card art (the creator's rule, Nov 19 2026)

**Look here first** whenever a reel needs an official logo, a card image or a seal. Only go online for something that is
not here, and when you do, add it here in the same turn (the file in `logos/` or `cards/`, plus its entry in `index.json`
with its source and date), then rebuild `preview.png`. This saves going online every time.

- `index.json`: every asset with its file, the background it is made for (`on`: dark / light / any), notes and source.
- `preview.png`: a contact sheet of everything, on dark and on light.
- **A credit card in general = the Amex Gold card** (`cards/amex-gold.png`), in every reel, unless he names another card.
- Copy what a reel uses into that reel's own `assets/` (the render reads from the reel folder), never link here directly.
- Logos come from the brand's own site (or the official file on Wikimedia Commons). Never redraw one.
- Pages (screenshots of a real web page with the exact line) are NOT kept here: they are read fresh the day of the edit.

Rebuild the sheet: `~/.claude/skills/reel-editor/.venv/bin/python -I ~/.claude/skills/reel-style/scripts/brand_sheet.py`
