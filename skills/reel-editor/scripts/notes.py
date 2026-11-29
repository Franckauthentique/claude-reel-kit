"""reel notes <edl.json> [--clear]

Also lists scene requests (beats with a "todo" typed in the studio).

Prints the creator's review notes as a work list, most urgent first: reel time, the matching SOURCE time
(what edl.json uses), the beat on screen, what he was saying, where he clicked, and the frame grab
to look at. --clear archives the notes once they are applied.
"""
import argparse
import json
import shutil
import time
from pathlib import Path

from common import TimeMap, load_json

ORDER = {"must": 0, "major": 1, "polish": 2}


def to_source(t, keep):
    acc = 0.0
    for s, e in keep:
        if t < acc + (e - s):
            return s + (t - acc)
        acc += e - s
    return keep[-1][1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--clear", action="store_true", help="archive applied notes to notes_done_<time>.json")
    a = ap.parse_args()
    wd = Path(a.edl).resolve().parent
    p = wd / "notes.json"
    notes = json.loads(p.read_text()) if p.exists() else []
    if a.clear:
        if notes:
            shutil.move(p, wd / f"notes_done_{time.strftime('%Y%m%d_%H%M%S')}.json")
            p.write_text("[]")
        print(f"archived {len(notes)} note(s)")
        return
    # scene requests typed in the studio's "Ask Claude" box live on the beats themselves
    edl = load_json(Path(a.edl).resolve())
    todos = [(i, b) for i, b in enumerate(edl.get("beats", [])) if b.get("todo")]
    for i, b in todos:
        print(f"[SCENE REQUEST] beat {i} \"{b.get('note', '')}\" ({b.get('layout', 'full')}, source {b['start']:.2f}-{b['end']:.2f}s)")
        print(f"    \"{b['todo']}\"" + ("  (scene has no design yet)" if not b.get("html") else ""))
        print("    when done: build it from the style's recipes, then delete this beat's \"todo\"")
    if todos and notes:
        print()
    if not notes:
        if not todos:
            print("no review notes or scene requests (reel studio opens the page)")
        return
    r = load_json(wd / "render.json")
    keep = r["keep"]
    if r.get("segs"):   # speed changes / freeze frames: map through the real segments
        tmap = TimeMap(keep, r["segs"])
        to_source_ = lambda t, _k: tmap.to_src(t)
    else:
        to_source_ = to_source
    for n in sorted(notes, key=lambda n: (ORDER.get(n["priority"], 3), n["t"])):
        src = to_source_(n["t"], keep)
        beat = f"{n['beat']['id']} {n['beat']['layout']} ({n['beat']['note']})" if n.get("beat") else "no beat"
        print(f"[{n['priority'].upper()}{' + TASTE' if n.get('taste') else ''}] reel {n['t']:.2f}s = source {src:.2f}s | {beat}")
        print(f"    \"{n['text']}\"")
        print(f"    clicked x {n['x']:.0%} y {n['y']:.0%}" + (f" | saying: {n['caption']}" if n.get("caption") else ""))
        print(f"    frame: {wd / n['frame']}")
    tastes = sum(1 for n in notes if n.get("taste"))
    if tastes:
        print(f"\n{tastes} note(s) marked 'always do this': add them to taste.md (and taste.json if it is a number).")


if __name__ == "__main__":
    main()
