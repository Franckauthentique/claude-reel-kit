# prints, per beat, an output time near its end (everything on screen), for preview.py
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude/skills/reel-editor/scripts"))
import render
wd = Path(sys.argv[1]).resolve()
P = render.plan(wd / "edl.json", log=lambda *a: None)
e = json.loads((wd / "edl.json").read_text())


def out(s):
    o = 0
    for a, b in P.keep:
        if a <= s <= b:
            return o + s - a
        if s < a:
            return o
        o += b - a
    return o


ts = []
for b in e["beats"]:
    s, en = out(b["start"]), out(b["end"])
    if b["layout"] == "full" and "fmtC" in b["html"]:
        continue
    ts.append(round(max(s + 0.5, en - 0.45), 2))
print(" ".join(map(str, ts)))
