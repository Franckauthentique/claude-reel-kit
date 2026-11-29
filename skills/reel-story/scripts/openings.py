"""story openings <_reel folder> [--seconds 3.5]

Renders the first seconds of each candidate opening so they can be compared side by side before
anything is polished. Variants live in <_reel>/openings.json:

  {"variants": {
     "A": {"note": "problem first", "patch": {"beats": [...]} },
     "B": {"note": "result glimpse", "patch": {"keep": [[...], ...], "beats": [...]} }
  }}

`patch` replaces those keys of edl.json for that variant only (edl.json is never touched).
Output: <_reel>/openings/<id>.mp4 (draft quality) and openings/compare.jpg, one row per variant,
a frame every 0.5 s across the opening.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

EDITOR = Path(__file__).resolve().parents[2] / "reel-editor"
sys.path.insert(0, str(EDITOR / "scripts"))
from common import sh  # noqa: E402


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"failed: {' '.join(cmd[:3])}...\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel")
    ap.add_argument("--seconds", type=float, default=3.5)
    a = ap.parse_args()
    wd = Path(a.reel).resolve()
    if wd.suffix == ".json":
        wd = wd.parent
    spec_p = wd / "openings.json"
    if not spec_p.exists():
        sys.exit(f"write {spec_p} first: {{\"variants\": {{\"A\": {{\"note\": ..., \"patch\": {{...}}}}}}}}")
    base = json.loads((wd / "edl.json").read_text())
    variants = json.loads(spec_p.read_text())["variants"]
    od = wd / "openings"
    od.mkdir(exist_ok=True)
    rows = []
    for vid, v in variants.items():
        edl = {**base, **v.get("patch", {})}
        edl.pop("output", None)
        tmp = wd / f".edl.opening-{vid}.json"   # must sit beside words.json
        tmp.write_text(json.dumps(edl, ensure_ascii=False))
        out = od / f"{vid}.mp4"
        print(f"rendering opening {vid} ({v.get('note', '')})...")
        run([*sh(EDITOR / "reel"), "render", str(tmp), "--draft", "--until", str(a.seconds),
             "--out", str(out), "--work", str(od / f".work-{vid}")])
        tmp.unlink()
        frames = []
        t = 0.0
        while t <= a.seconds - 0.05:
            f = od / f".{vid}_{len(frames):02d}.jpg"
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(out), "-frames:v", "1",
                 "-vf", "scale=180:320", str(f)])
            frames.append(f)
            t += 0.5
        row = od / f".row_{vid}.jpg"
        run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "1", "-i", str(od / f".{vid}_%02d.jpg"),
             "-vf", f"tile={len(frames)}x1:padding=4:color=white", "-frames:v", "1", str(row)])
        for f in frames:
            f.unlink()
        rows.append((vid, v.get("note", ""), row))
    lst = od / ".rows.txt"
    lst.write_text("".join(f"file '{r}'\n" for _, _, r in rows))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf",
         f"tile=1x{len(rows)}:padding=8:color=white", "-frames:v", "1", str(od / "compare.jpg")])
    lst.unlink()
    for _, _, r in rows:
        r.unlink()
    print("\nrows, top to bottom (frames every 0.5 s):")
    for vid, note, _ in rows:
        print(f"  {vid}: {note}  ->  {od / (vid + '.mp4')}")
    print(f"compare: {od / 'compare.jpg'}")


if __name__ == "__main__":
    main()
