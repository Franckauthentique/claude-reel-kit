"""story check <_reel folder>

The editorial scorecard of a rendered reel (reads render.json, edl.json, OPEN-LOOPS.json):
  pacing     first cut, average / longest shot, against the house numbers
  presence   how much the speaker is on screen, and the longest stretch without them
  loops      every open loop planted, advanced, and closed before the CTA; the opening has
             evidence by 3 s and a payoff inside the reel
These are diagnostics, not law: a long hold is fine when it is a deliberate, earned beat. Say why.
House numbers come from measured top reels (shots ~1.1-1.4 s, none over ~2.8 s, first cut
0.6-1.0 s, speaker on screen ~45%, never gone more than ~3.5 s). the creator's taste file wins.
"""
import argparse
import json
import statistics
from pathlib import Path

HOUSE = {"first_cut": (0.4, 1.2), "avg_shot": 1.6, "max_shot": 2.8, "presence": (0.35, 0.70), "absence": 3.5}
NO_SPEAKER = {"broll", "card"}  # card shows only a blurred speaker


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel")
    a = ap.parse_args()
    wd = Path(a.reel).resolve()
    if wd.suffix == ".json":
        wd = wd.parent
    taste = Path.home() / ".claude" / "skills" / "reel-editor" / "taste.json"
    if taste.exists():  # the creator's own pacing numbers override the house defaults
        for k, v in json.loads(taste.read_text()).get("story", {}).items():
            HOUSE[k] = tuple(v) if isinstance(v, list) else v
    r = json.loads((wd / "render.json").read_text())
    D, cuts, beats = r["duration"], r["cuts"], r["beats"]
    out, fails = [], []

    # shots: anything that changes what is on screen (cuts, beat starts/ends, punch-ins, timed reveals)
    marks = sorted({0.0, D, *[round(c, 3) for c in cuts], *[b["s"] for b in beats], *[b["e"] for b in beats],
                    *[t for b in beats for t in b.get("reveals", [])],
                    *[round(t, 3) for p in r.get("punches", []) for t in (p["s"], p["e"])]})
    shots = [b - a_ for a_, b in zip(marks, marks[1:]) if b - a_ > 0.05]
    first = next((m for m in marks if m > 0.05), D)
    avg, longest = statistics.mean(shots), max(shots)
    out.append(f"pacing: {len(shots)} shots, average {avg:.2f}s, longest {longest:.2f}s, first change at {first:.2f}s")
    if not HOUSE["first_cut"][0] <= first <= HOUSE["first_cut"][1]:
        fails.append(f"first visual change at {first:.2f}s (house: {HOUSE['first_cut'][0]}-{HOUSE['first_cut'][1]}s, on the first charged word)")
    if avg > HOUSE["avg_shot"]:
        fails.append(f"average shot {avg:.2f}s is slow for a reel (house ~1.1-1.4s)")
    long_ones = [(a_, b - a_) for a_, b in zip(marks, marks[1:]) if b - a_ > HOUSE["max_shot"]]
    for a_, d in long_ones:
        fails.append(f"{d:.2f}s with no change from {a_:.2f}s (house max ~{HOUSE['max_shot']}s): hold it on purpose or add a beat/punch-in")

    # presence
    absent = sorted((b["s"], b["e"]) for b in beats if b["layout"] in NO_SPEAKER)
    merged = []
    for s, e in absent:
        if merged and s <= merged[-1][1] + 0.05:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    gone = sum(e - s for s, e in merged)
    share = 1 - gone / D
    out.append(f"presence: speaker on screen {share:.0%}, longest absence {max([e - s for s, e in merged], default=0):.2f}s")
    if not HOUSE["presence"][0] <= share <= HOUSE["presence"][1]:
        fails.append(f"speaker on screen {share:.0%} (house ~45%, range {HOUSE['presence'][0]:.0%}-{HOUSE['presence'][1]:.0%})")
    for s, e in merged:
        if e - s > HOUSE["absence"]:
            fails.append(f"speaker gone {e - s:.2f}s from {s:.2f}s (house max ~{HOUSE['absence']}s)")

    # loops
    lp = wd / "OPEN-LOOPS.json"
    if not lp.exists():
        fails.append("no OPEN-LOOPS.json: run story plan and fill it (the reason to keep watching)")
    else:
        L = json.loads(lp.read_text())
        op, cta = L.get("opening", {}), L.get("cta")
        if not op.get("question"):
            fails.append("opening.question is empty: what does the viewer want answered?")
        if op.get("evidenceBy3") is None or op["evidenceBy3"] > 3.0:
            fails.append("opening.evidenceBy3 missing or after 3.0s")
        if op.get("payoffTime") is None or not 0 < op["payoffTime"] <= D:
            fails.append("opening.payoffTime missing or outside the reel")
        loops = [x for x in L.get("loops", []) if x.get("question")]
        if not loops:
            fails.append("no open loop with a question")
        for x in loops:
            s, c = x.get("setup"), x.get("closure")
            if s is None or c is None:
                fails.append(f"loop {x['id']}: setup/closure times missing")
                continue
            if not 0 <= s < c <= D:
                fails.append(f"loop {x['id']}: setup {s} must come before closure {c}, inside the reel")
            if cta is not None and c > cta:
                fails.append(f"loop {x['id']}: closes at {c}s, after the CTA at {cta}s (answer before asking)")
            for u in x.get("updates", []):
                if not s <= u.get("time", -1) <= c:
                    fails.append(f"loop {x['id']}: update at {u.get('time')} is outside its setup-closure window")
            if not x.get("supportingSpeech"):
                fails.append(f"loop {x['id']}: no supportingSpeech (the spoken line that earns the closure)")
        for t in sorted({x["setup"] for x in loops if x.get("setup") is not None}):
            open_now = sum(1 for x in loops if x.get("setup") is not None and x.get("closure") is not None
                           and x["setup"] <= t < x["closure"])
            if open_now > 2:
                fails.append(f"{open_now} loops open at {t}s (keep one main + at most one secondary)")
        out.append(f"loops: {len(loops)} defined")

    report = {"summary": out, "flags": fails}
    (wd / "story-check.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print("\n".join(out))
    print(f"{len(fails)} flag(s)" + (":" if fails else " - the structure holds"))
    for f in fails:
        print(" -", f)


if __name__ == "__main__":
    main()
