"""reel precut <reel folder | edl.json>: cut him out of the WHOLE clip once (Apple Vision, ~2.6 s per second of clip),
so every later render slices that cutout per cut in seconds instead of re-running Vision each time a cut edge moves.
Run it in the background right after `reel transcribe` (Nov 2 2026)."""
import json
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import render

arg = Path(sys.argv[1]).expanduser().resolve()
wd = arg if arg.is_dir() else arg.parent
words = json.loads((wd / "words.json").read_text())
src = words["video"]
t0 = time.time()
out = render.build_source_mask(src, wd)
print(f"cutout of the whole clip ready in {time.time() - t0:.0f}s: {out}")
