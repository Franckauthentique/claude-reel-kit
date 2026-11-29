"""reel check <edl.json>

The self-review loop. Re-transcribes the rendered reel and compares it against what was meant
to be kept, hunts dead air, and builds a contact sheet of every beat and cut for a visual look.
Writes check/report.json and check/sheet.jpg next to the edl.
"""
import argparse
import difflib
import json
import re
import shutil
from pathlib import Path

from common import TimeMap, extract_wav, load_json, place_words, run, save_json, silences, whisper_words

norm = lambda w: re.sub(r"[^\w']", "", w.lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    a = ap.parse_args()
    wd = Path(a.edl).resolve().parent
    r = load_json(wd / "render.json")
    info = load_json(wd / "words.json")
    out = Path(r["output"])
    ck = wd / "check"
    shutil.rmtree(ck, ignore_errors=True)
    ck.mkdir()
    problems = []

    # 1. words: did everything we kept survive, and nothing we cut sneak in?
    wav = ck / "out.wav"
    extract_wav(out, wav)
    got, _ = whisper_words(wav, info.get("language", "auto"))
    osil = silences(wav, info.get("silence_db", -35), 0.12)
    got = place_words(got, osil, r["duration"])
    want = [w for w in info["words"] if any(s <= w["s"] and w["e"] <= e + 0.02 for s, e in r["keep"])]
    A, B = [norm(w["w"]) for w in want], [norm(w["w"]) for w in got]
    sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False)
    # Whisper needs a few seconds of context: on a ~1 s clip it hallucinates ("Thank you.") even on
    # the untouched source, so a word diff there is noise, not evidence (verified Oct 18 2026)
    short = r["duration"] < 3.0
    if short:
        print(f"word check skipped: {r['duration']:.1f}s is too short for reliable re-transcription. Listen to it.")
    for op, i1, i2, j1, j2 in [] if short else sm.get_opcodes():
        if op == "equal":
            continue
        at = got[j1]["s"] if j1 < len(got) else r["duration"]
        lost, extra = " ".join(w["w"] for w in want[i1:i2]), " ".join(w["w"] for w in got[j1:j2])
        near_cut = any(abs(at - c) < 0.6 for c in r["cuts"])
        problems.append({"type": "words", "at": round(at, 2), "expected": lost, "heard": extra,
                         "near_cut": near_cut,
                         "hint": "probably a clipped word at a cut: widen that keep range" if near_cut
                         else "likely just whisper hearing it differently, listen to confirm"})
    match = sm.ratio()

    # 2. lengths: video and audio must both match the planned edit
    for st in json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration",
                              "-of", "json", str(out)]).stdout)["streams"]:
        d = float(st.get("duration", 0))
        if abs(d - r["duration"]) > 0.1:
            problems.append({"type": "length", "stream": st["codec_type"], "got": round(d, 2),
                             "expected": round(r["duration"], 2), "hint": "the render dropped part of the reel"})

    # 3. dead air: pauses that survived inside the reel (a freeze frame is silent on purpose)
    holds = [(o, o + g["hold"]) for g, o in zip(r.get("segs") or [], r.get("offsets") or []) if g.get("hold")]
    for s, e in osil:
        if any(a - 0.2 <= s and e <= b + 0.2 for a, b in holds):
            continue
        if e - s > 0.45 and s > 0.1 and e < r["duration"] - 0.1:
            problems.append({"type": "dead_air", "at": round(s, 2), "length": round(e - s, 2),
                             "hint": "split the keep range around this pause"})

    edl = load_json(r["edl"]) if Path(r.get("edl", "")).exists() else {}
    keep, cuts, D = r["keep"], r["cuts"], r["duration"]
    # speed changes and freeze frames (Studio clip tools) make the timeline segments, not just kept ranges
    tmap = TimeMap(keep, r.get("segs"))

    def to_out(t):
        return tmap.to_out(t)

    # 4. contrast: measured during the render on the real frames (glass mode)
    cpath = wd / "contrast.json"
    contrast = load_json(cpath) if cpath.exists() else {"rows": []}
    seen = set()
    for row in contrast.get("rows", []):
        if row["ok"] or row.get("gradient"):
            continue
        key = (row["text"], round(row["t"]))
        if key in seen:
            continue
        seen.add(key)
        problems.append({"type": "contrast", "at": row["t"], "text": row["text"], "ratio": row["ratio"],
                         "need": row["need"], "hint": "text has no edges by rule: darken/tint the surface behind it "
                         "(glass .dark/.tint-forest) or dim the footage with bg_filter"})

    # 4b. Instagram safe zone: measured during the render (safezone.py); one line per element and area
    spath = wd / "safezone.json"
    if spath.exists():
        from safezone import HINT
        first, caps = {}, {}
        for row in load_json(spath).get("rows", []):
            for z in row["zones"]:
                if row["what"] == "caption":   # captions: one line per area (a low caption_y hits every line)
                    c = caps.setdefault(z, {**row, "zone": z, "words": set()})
                    c["words"].add(row["label"])
                    if row["t"] < c["t"]:
                        c.update(t=row["t"], label=row["label"], box=row["box"])
                    continue
                key = (row["what"], row["label"], z)
                if key not in first or row["t"] < first[key]["t"]:
                    first[key] = {**row, "zone": z}
        for z, c in caps.items():
            first[("caption", f"{len(c['words'])} caption word(s), first \"{c['label']}\"", z)] = c
        for (what, label, z), row in sorted(first.items(), key=lambda kv: kv[1]["t"]):
            problems.append({"type": "safe_zone", "at": row["t"], "what": what, "text": label, "zone": z,
                             "box": row["box"], "hint": HINT[z] + (" (raise caption_y)" if what == "caption" else "")})

    # 5. beats on their words: a beat with "anchor" must land within -0.10..+1.00 s of that phrase
    words = info["words"]
    for i, b in enumerate(edl.get("beats", [])):
        if not b.get("anchor"):
            continue
        needle = [norm(x) for x in b["anchor"].split()]
        hit = None
        for k in range(len(words) - len(needle) + 1):
            if [norm(words[k + m]["w"]) for m in range(len(needle))] == needle and abs(words[k]["s"] - b["start"]) < 8:
                hit = words[k]["s"]
                break
        if hit is None:
            problems.append({"type": "anchor", "beat": b.get("note", i), "hint": f"anchor \"{b['anchor']}\" not found near the beat"})
            continue
        lead = to_out(hit) - to_out(b["start"])
        if lead < -0.10 or lead > 1.0:
            problems.append({"type": "anchor", "beat": b.get("note", i), "lead": round(lead, 2),
                             "hint": "beat arrives after its word" if lead < 0 else "beat arrives too long before its word"})

    # 6. dead zones: stretches where nothing new appears (no beat change, no cut)
    events = sorted({0.0, D, *cuts, *[b["s"] for b in r["beats"]], *[b["e"] for b in r["beats"]],
                     *[t for b in r["beats"] for t in b.get("reveals", [])],
                     *[t for p in r.get("punches", []) for t in (p["s"], p["e"])]})
    for a0, b0 in zip(events, events[1:]):
        if b0 - a0 > 3.0:
            problems.append({"type": "dead_zone", "at": round(a0, 2), "length": round(b0 - a0, 2),
                             "hint": "nothing new on screen for this long: add a beat, a punch-in or a cut"})

    # 7. joins inside a phrase: a cut with no real pause on either side sounds clipped
    sil = info["silences"]
    for s0, e0 in keep:
        for t in (s0, e0):
            if t <= 0.3 or t >= info["duration"] - 0.3:
                continue
            if any(a0 - 0.15 <= t <= b0 + 0.15 for a0, b0 in sil):
                continue
            prev = max((w for w in words if w["e"] <= t + 0.02), key=lambda w: w["e"], default=None)
            nxt = min((w for w in words if w["s"] >= t - 0.02), key=lambda w: w["s"], default=None)
            if prev and nxt and nxt["s"] - prev["e"] < 0.08:
                problems.append({"type": "inside_phrase", "at": round(to_out(t), 2), "between": f"{prev['w']} | {nxt['w']}",
                                 "hint": "listen: move this join to a pause, or keep the phrase whole"})

    # 8. strips: 8 contiguous frames across every cut, and the first 3 seconds
    def strip(times, name, cols):
        files = []
        for k, t in enumerate(times):
            f = ck / f"{name}_{k:02d}.jpg"
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(0, t):.3f}", "-i", str(out), "-frames:v", "1",
                 "-vf", "scale=180:320", str(f)])
            files.append(f)
        rows = -(-len(files) // cols)
        run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "1", "-i", str(ck / f"{name}_%02d.jpg"),
             "-vf", f"tile={cols}x{rows}:padding=4:color=white", "-frames:v", "1", str(ck / f"{name}.jpg")])
        for f in files:
            f.unlink()
        return str(ck / f"{name}.jpg")
    cut_times = [c + d / 30 for c in cuts[:12] for d in range(-4, 4)]
    strips = strip(cut_times, "cuts", 8) if cut_times else None
    opening = strip([x * 0.25 for x in range(int(min(3.0, D) / 0.25) + 1)], "opening", 7)

    # 9. contact sheet: each beat early + mid, and just after every cut
    shots = []
    for b in r["beats"]:
        shots += [(b["s"] + 0.5, f"{b['id']} {b['layout']} {b['note']} (in)"),
                  ((b["s"] + b["e"]) / 2, f"{b['id']} {b['layout']} {b['note']} (mid)")]
    shots += [(c + 0.15, f"after cut @ {c:.2f}s") for c in r["cuts"]]
    shots = sorted((min(t, r["duration"] - 0.05), label) for t, label in shots)[:24]
    for i, (t, _) in enumerate(shots):
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(out), "-frames:v", "1",
             "-vf", "scale=270:480", str(ck / f"f{i:02d}.jpg")])
    if shots:
        cols = min(6, len(shots))
        rows = -(-len(shots) // cols)
        run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "1", "-i", str(ck / "f%02d.jpg"),
             "-vf", f"tile={cols}x{rows}:padding=6:color=white", "-frames:v", "1", str(ck / "sheet.jpg")])

    report = {"output": str(out), "duration": r["duration"], "word_match": None if short else round(match, 3),
              "problems": problems, "sheet": str(ck / "sheet.jpg"), "cut_strips": strips, "opening": opening,
              "audio": r.get("audio"),
              "sheet_order": [f"{i + 1}. {t:.2f}s {label}" for i, (t, label) in enumerate(shots)]}
    save_json(ck / "report.json", report)
    wm = "skipped (too short)" if short else f"{match:.0%}"
    print(f"{out.name}: {r['duration']:.2f}s, word match {wm}, {len(problems)} issue(s)")
    for p in problems:
        print(" -", p)
    print("contact sheet (left to right, top to bottom):")
    print("\n".join("  " + s for s in report["sheet_order"]))
    print(f"view: {ck / 'sheet.jpg'}")
    if strips:
        print(f"cut strips (one row per cut, 4 frames before / 4 after): {strips}")
    print(f"opening, first 3 s every 0.25 s: {opening}")
    if r.get("audio"):
        print("audio: " + ", ".join(f"{k} {v}" for k, v in r["audio"].items()))


if __name__ == "__main__":
    main()
