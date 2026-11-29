"""sound cues <_reel folder> [--write]

Proposes sound effects from the visible actions in the edl's beats (source times), following the
palette rules: a sound follows something you can SEE happen, not every cut.
  layout change (card / split / broll / popout) .... air whoosh, alternating files, every other one
  ticket / receipt / paper surface entering ........ paper
  kinetic punch word (k-punch with data-at) ........ soft tap on that word
  k-cycle / k-flash / k-blur word (data-at) ........ its paired sound (pairings.md): clicks / shutter / whoosh
  glass pill / chip blobbing in ..................... gentle pop, varied
  a loss / stop / red X element ..................... dry stop
  the payoff beat (marked "payoff" in its note) ..... soft impact, once
Prints the proposal as an "sfx" list for edl.json. --write puts it in edl.json (keeps a backup).
Review it: delete cues that crowd the voice, leave quiet beats quiet.
"""
import argparse
import json
import re
import shutil
import time
from pathlib import Path

DELAY = re.compile(r"\bd([1-8])\b")
CUSTOM = Path(__file__).resolve().parent.parent / "sfx" / "custom"
# kinetic class, seconds from data-at to the cue start (landing - the sound's measured peak), sound, gain, why
PAIRED = [("k-cycle", 0.0, "font-cycle-clicks.wav", -14, "font cycle: a click per font swap"),
          ("k-flash", 0.14, "camera-flash.wav", -12, "text flash: shutter peak (0.21 s) on the flash (0.35 s)"),
          ("k-blur", -0.07, "fast-whoosh.wav", -14, "blur slide: whoosh peak (0.24 s) as the word lands (~0.17 s)")]


def entrance_delay(html, cls):
    """Seconds after the beat start that the first element with `cls` animates in."""
    m = re.search(r"<[^>]*class=['\"][^'\"]*\b" + re.escape(cls) + r"\b[^'\"]*['\"][^>]*>", html)
    if not m:
        return None
    tag = m.group(0)
    d = re.search(r"animation-delay:\s*([\d.]+)s", tag)
    if d:
        return float(d.group(1))
    d = DELAY.search(tag)
    return int(d.group(1)) * 0.1 if d else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("reel")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    wd = Path(a.reel).resolve()
    if wd.suffix == ".json":
        wd = wd.parent
    edl_p = wd / "edl.json"
    edl = json.loads(edl_p.read_text())
    cues, moves, pops = [], 0, 0
    last_layout = "full"
    for b in sorted(edl.get("beats", []), key=lambda b: b["start"]):
        html, t0, layout = b.get("html", ""), float(b["start"]), b.get("layout", "full")
        note = (b.get("note") or "").lower()
        if layout != last_layout and layout in {"card", "split", "broll", "popout"}:
            if moves % 2 == 0:  # let some layout changes pass in silence
                cues.append({"at": round(t0 - 0.06, 3), "file": "whoosh" if moves % 4 == 0 else "whoosh2",
                             "gain_db": -16, "why": f"{layout} enters ({b.get('note', '')})"})
            moves += 1
        last_layout = layout
        if re.search(r"ticket|receipt|ep-receipt|fr-ticket", html):
            d = entrance_delay(html, "ticket") or entrance_delay(html, "ep-receipt") or 0.0
            cues.append({"at": round(t0 + d + 0.05, 3), "file": "paper", "gain_db": -14, "why": "paper surface slides in"})
        for m in re.finditer(r"class=['\"][^'\"]*\bk-punch\b[^'\"]*['\"][^>]*data-at=['\"]([\d.]+)", html):
            cues.append({"at": float(m.group(1)), "file": "tap", "gain_db": -13, "why": "kinetic punch word lands"})
        # text + sound pairings (pairings.md): at = word time + when the animation lands - when the sound hits
        for cls, off, f, gain, why in PAIRED:
            for m in re.finditer(r"class=['\"][^'\"]*\b" + cls + r"\b[^'\"]*['\"][^>]*data-at=['\"]([\d.]+)", html):
                cues.append({"at": round(float(m.group(1)) + off, 3), "file": str(CUSTOM / f), "gain_db": gain, "why": why})
        if "glass-pill" in html and "a-blob" in html and pops < 6:
            d = entrance_delay(html, "a-blob") or 0.0
            cues.append({"at": round(t0 + d + 0.12, 3), "file": "pop" if pops % 2 == 0 else "ceramic",
                         "gain_db": -18, "why": "glass pill appears"})
            pops += 1
        if re.search(r"\bred\b|ep-stamp|N[ÉE]GATIF|PERDU|\bstop\b|data-icon=['\"]cross", html) and "loss" not in [c.get("tag") for c in cues[-1:]]:
            cues.append({"at": round(t0 + 0.9, 3), "file": "stop", "gain_db": -15, "why": "a loss / negative lands", "tag": "loss"})
        if "payoff" in note:
            cues.append({"at": round(t0 + 0.1, 3), "file": "impact", "gain_db": -12, "why": "payoff lands"})
    for c in cues:
        c.pop("tag", None)
    cues.sort(key=lambda c: c["at"])
    # never two cues within 0.25 s of each other: keep the first
    thinned = []
    for c in cues:
        if not thinned or c["at"] - thinned[-1]["at"] >= 0.25:
            thinned.append(c)
    print(json.dumps(thinned, indent=1, ensure_ascii=False))
    print(f"\n{len(thinned)} cue(s) proposed for {len(edl.get('beats', []))} beats")
    if a.write:
        bk = wd / "backups"
        bk.mkdir(exist_ok=True)
        shutil.copy(edl_p, bk / f"edl_{time.strftime('%Y%m%d_%H%M%S')}.json")
        edl["sfx"] = [{k: v for k, v in c.items() if k != "why"} for c in thinned]
        edl_p.write_text(json.dumps(edl, indent=2, ensure_ascii=False))
        print(f"written to {edl_p} (previous version in backups/)")


if __name__ == "__main__":
    main()
