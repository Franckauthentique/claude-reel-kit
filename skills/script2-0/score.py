"""script2 score <script.txt | _reel folder> [--lang fr|en] [--topic "..."] [--judge judge.json]

The Script 2.0 game (Kallaway's "unskippable scripts", RULES.md): every rule is worth points.
  SCRIPT score /100: the words (a written script, or what he actually said in a _reel folder).
  EDIT score   /100: the reel on screen (only for a _reel folder that has been rendered: render.json).
Points marked AUTO are measured here (reel-story's script checker is the engine). Points marked JUDGE are Claude's call:
they are read from the judge file (default: <script>.script2.json, or <_reel>/script2.json), each as
{"id": [points, "one-line evidence"]}. A judge item with no entry scores 0 and is listed as "to judge".
Writes <_reel>/script2-score.json (or <script>.score.json) and prints the scoreboard + the best next moves.
"""
import argparse
import importlib.util
import json
import re
import statistics
import sys
from pathlib import Path

ENGINE = Path.home() / ".claude/skills/reel-story/scripts/script.py"
spec = importlib.util.spec_from_file_location("story_script", ENGINE)
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

# extra re-hook phrases on top of reel-story's list (the head-fake / trap family from RULES.md step 7)
REHOOK_PLUS = {"fr": r"le pi[eè]ge|en r[ée]alit[ée]|mais le vrai|ce que (personne|on) ne te dit|et c'est pour [çc]a que|sauf si",
               "en": r"the catch|the trap|in reality|what nobody tells you|and that's why|unless"}
# extra urgency phrases (a ticking clock that fits money topics: payday, seasons, deadlines)
URG_PLUS = {"fr": r"chaque (paie|semaine|hiver|ann[ée]e)|[àa] chaque paie|avant (l'hiver|le froid|la cl[ôo]ture|de |d'|que |le \d|le 15)|aujourd'hui|ce mois|cette ann[ée]e|cette saison|d[èe]s (maintenant|aujourd'hui)|en d[ée]cembre|en janvier|ce black friday|le 15 d[ée]cembre",
            "en": r"every (paycheck|payday|week|winter)|before (the cold|winter|it closes|you|the statement|dec)|today|this (season|month|year|black friday)|by dec|in december|in january"}
LEVELS = [(95, "KALLAWAY TIER"), (85, "UNSKIPPABLE"), (75, "WATCHABLE"), (60, "SCROLLABLE"), (0, "SKIPPABLE")]

# id, section, max points, kind, rule (RULES.md step)
SCRIPT_RULES = [
    ("lens", "A. Lens & idea", 4, "judge", "Rarest lens he can credibly own (step 1)"),
    ("atomic", "A. Lens & idea", 3, "judge", "One-sentence atomic idea a viewer could repeat (step 3)"),
    ("solve", "A. Lens & idea", 3, "judge", "Solves a real, non-obvious problem for his viewer (step 13)"),
    ("plot_first", "B. Hook", 5, "auto", "First line names the plot, no empty teaser (step 5)"),
    ("what_why", "B. Hook", 4, "auto", "What + why first, never when / where first (step 5)"),
    ("punchy", "B. Hook", 3, "auto", "First line is punchy: 14 words or fewer (step 5)"),
    ("big_q", "B. Hook", 4, "judge", "A big, relevant question pops in the first 3 s (step 5)"),
    ("visual_hook", "B. Hook", 4, "auto", "A visual hook in the first second (step 5)"),
    ("who", "C. Stakes", 3, "judge", "Who it happens to: someone to root for (step 4)"),
    ("risk", "C. Stakes", 4, "auto", "What's at risk, said in the first third (step 4)"),
    ("urgency", "C. Stakes", 3, "auto", "Why now: a ticking clock (step 4)"),
    ("turns30", "D. The dance", 6, "auto", "3+ but / therefore turns in the first 30 s (step 6)"),
    ("but_over_and", "D. The dance", 4, "auto", "More but / therefore than and-then (step 6)"),
    ("no_flat_run", "D. The dance", 5, "auto", "No run of 4+ beats without a turn (step 6)"),
    ("predict_fake", "E. Addiction loop", 5, "judge", "Each reveal: viewer can predict, head fake contradicts and clicks (step 7)"),
    ("rehook", "E. Addiction loop", 5, "auto", "A re-hook in the second half: a closed loop opens the next (step 7)"),
    ("big_q_early", "E. Addiction loop", 5, "judge", "Biggest question loaded as early as possible (step 7)"),
    ("arc", "F. Arc & characters", 4, "judge", "Starts at 70, spikes early, several peaks (step 8)"),
    ("villain", "F. Arc & characters", 3, "judge", "A named villain: they do this, we do that (step 9)"),
    ("root_for", "F. Arc & characters", 3, "judge", "The viewer sees themself as the hero (step 9)"),
    ("jagged", "G. Rhythm & tone", 4, "auto", "Jagged sentence lengths (spread 0.5+) (step 10)"),
    ("no_drone", "G. Rhythm & tone", 2, "auto", "No three same-length sentences in a row (step 10)"),
    ("one_friend", "G. Rhythm & tone", 2, "auto", "A voice note to one friend: tu / you, no crowd words (step 11)"),
    ("said_twice", "G. Rhythm & tone", 2, "judge", "Complex point said twice: colleague, then a kid's metaphor (step 10)"),
    ("last_dab", "H. Ending", 5, "judge", "Last line share-worthy alone, and it hands back to the first line (step 2)"),
    ("paint", "P. Paint the picture", 5, "auto", "A visual planned for every line (step 12)"),
]
EDIT_RULES = [
    ("e_first_sec", "1. Stimulation", 15, "auto", "Something visual changes in the first second, and the opener carries a graphic"),
    ("e_promise", "2. Promise by 3 s", 10, "judge", "Muted, the topic and the payoff are clear by 3 s"),
    ("e_cadence", "3. Cadence", 10, "auto", "Average shot 1.5 s or less (a reel needs a change every 1-3 s)"),
    ("e_no_dead", "3. Cadence", 10, "auto", "No stretch over 3 s with nothing new"),
    ("e_paint", "4. Paint the picture", 15, "auto", "Graphics cover the spoken points (50%+ of the reel has a visual)"),
    ("e_rehook_reset", "5. Re-hooks", 10, "auto", "Every re-hook line ('mais', 'sauf que', 'le piège'...) gets a visual reset within 0.6 s"),
    ("e_peaks", "6. Intensity", 10, "auto", "A peak (hit sound, accent word) at least every 15 s"),
    ("e_no_echo", "7. Show, don't repeat", 10, "judge", "No on-screen text that just repeats the caption; visuals show the example or consequence"),
    ("e_proof", "8. Theory, example, tactic", 5, "auto", "A real example on screen (a page, a statement, a screenshot)"),
    ("e_people", "9. People stay for people", 5, "auto", "He is on screen 40-85% of the reel"),
]


def level(p):
    return next(name for floor, name in LEVELS if p >= floor)


def bar(got, mx, w=12):
    k = round(w * got / mx) if mx else 0
    return "█" * k + "·" * (w - k)


def score_script(sents, L, lang, timed, topic, wps, judge, auto, hook_form=None, src_text=None):
    t = 0.0
    for s in sents:
        s["n"] = len(re.findall(r"[\w'’%$€]+", s["text"]))
        if not timed:
            s["t"] = t
            t += s["n"] / wps
        s["kind"] = S.classify(s["text"], L)
        s["turns"] = S.turns(s["text"], L)
    total = sents[-1]["t"] + sents[-1]["n"] / wps
    low = lambda x: x.lower().replace("’", "'")
    first = sents[0]
    if hook_form == "identity" and len(sents) > 1:
        # identity hook: line 1 is the identity line, line 2 states the plot; judge them together
        first = {**sents[0], "text": sents[0]["text"] + " " + sents[1]["text"], "n": sents[0]["n"] + sents[1]["n"],
                 "cues": sents[0]["cues"] or sents[1]["cues"]}
    A = {}
    bad_open = re.search(L["opaque"], low(first["text"])) or re.search(L["vague"], low(first["text"]))
    named = True
    if topic:
        tw = [w for w in re.findall(r"[\w'’]+", topic.lower()) if w not in L["stop"]]
        named = not tw or any(w[:5] in low(first["text"]) for w in tw)
    A["plot_first"] = (0 if bad_open else 5) if named else (2 if not bad_open else 0), \
        ("opaque teaser in line 1" if bad_open else "line 1 states the subject") + ("" if named else f"; topic '{topic}' not named")
    scene = re.match(rf"^(?:{L['scene']})", low(first["text"]))
    A["what_why"] = (0, "opens on when / where") if scene else (4, "no scene-setting open")
    n1 = first["n"]
    lim = 22 if hook_form == "identity" else 14
    A["punchy"] = (3 if n1 <= lim else 1 if n1 <= lim + 6 else 0), f"{n1} words" + (" (identity hook: lines 1+2, aim 22)" if hook_form == "identity" else "")
    if timed:
        A["visual_hook"] = auto.get("visual_hook", (0, "not rendered yet: scored from the edit"))
    else:
        cued = bool(first["cues"] or (len(sents) > 1 and sents[1]["cues"]))
        A["visual_hook"] = (4 if cued else 0), ("[show ...] cue on the opening" if cued else "no visual cue on the opening")
    third = " ".join(x["text"] for x in sents if x["t"] <= total / 3) or first["text"]
    A["risk"] = (4, "risk word early") if re.search(rf"(?<![\w'])(?:{L['risk']})", low(third)) else (0, "no risk in the first third")
    A["urgency"] = (3, "ticking clock") if re.search(rf"(?<![\w'])(?:{L['urgency']}|{URG_PLUS[lang]})", low(third)) else (0, "no urgency in the first third")
    early = [k for s in sents if s["t"] < 30 for k in s["turns"]]
    A["turns30"] = min(6, 2 * len(early)), f"{len(early)} turn(s) in the first 30 s"
    allt = [k for s in sents for k in s["turns"]]
    nand = [s["kind"] for s in sents[1:]].count("AND")
    A["but_over_and"] = (4 if len(allt) > nand else 1 if len(allt) == nand else 0), f"{len(allt)} turns vs {nand} and-then"
    runs, run = 0, 0
    for s in sents[1:]:
        if s["kind"] in ("BUT", "THEREFORE") or s["turns"]:
            runs += run >= 4
            run = 0
        else:
            run += 1
    runs += run >= 4
    A["no_flat_run"] = max(0, 5 - 2 * runs), f"{runs} run(s) of 4+ beats without a turn"
    rhp = L["rehook"] + "|" + REHOOK_PLUS[lang]
    rh2 = [x for x in sents if x["t"] >= total / 2 and re.search(rf"(?<![\w'])(?:{rhp})", low(x["text"]))]
    A["rehook"] = (5 if rh2 else 0), (f"{len(rh2)} re-hook line(s) in the 2nd half" if rh2 else "no re-hook phrase in the 2nd half")
    ns = [s["n"] for s in sents if s["n"]]
    cv = statistics.pstdev(ns) / statistics.mean(ns) if len(ns) > 1 else 0
    A["jagged"] = (4 if cv >= 0.5 else 2 if cv >= 0.35 else 0), f"spread {cv:.2f}"
    flat = sum(1 for i in range(len(ns) - 2) if max(ns[i:i + 3]) - min(ns[i:i + 3]) <= 2 and min(ns[i:i + 3]) >= 4)
    A["no_drone"] = (2 if not flat else 1 if flat == 1 else 0), f"{flat} flat triple(s)"
    text = low(" ".join(s["text"] for s in sents))
    friend, crowd = len(re.findall(L["friend"], text)), len(re.findall(L["crowd"], text))
    A["one_friend"] = (2 if friend >= max(2, len(sents) // 6) and not crowd else 1 if not crowd else 0), f"{friend} one-friend · {crowd} crowd"
    if timed:
        A["paint"] = auto.get("paint", (0, "not rendered yet: scored from the edit"))
    else:
        raw = [x for x in (src_text or "").splitlines() if x.strip()]
        c = (sum(1 for x in raw if "[" in x) / len(raw)) if raw else sum(1 for s in sents if s["cues"]) / len(sents)
        A["paint"] = round(5 * min(1, c / 0.8)), f"{c:.0%} of lines carry a [visual] cue (aim 80%+)"
    return grade(SCRIPT_RULES, A, judge), {"total_s": round(total, 1), "first": first["text"], "last": sents[-1]["text"]}


def to_out(t, keep):
    """source second -> reel second (None if cut)."""
    o = 0.0
    for a, b in keep:
        if a <= t < b:
            return o + t - a
        o += b - a
    return None


def score_edit(wd, sents, L, judge):
    r = json.loads((wd / "render.json").read_text())
    edl = json.loads((wd / "edl.json").read_text())
    D, keep = r["duration"], r["keep"]
    beats = r["beats"]
    html = [b.get("html", "") for b in edl.get("beats", [])]
    graphic = [bool(re.sub(r"<i id='lu-[^>]*></i>", "", html[i]).strip()) if i < len(html) else False for i in range(len(beats))]
    marks = sorted({0.0, D, *[round(c, 3) for c in r.get("cuts", [])], *[b["s"] for b in beats], *[b["e"] for b in beats],
                    *[t for b in beats for t in b.get("reveals", [])],
                    *[round(t, 3) for p in r.get("punches", []) for t in (p["s"], p["e"])]})
    shots = [b - a for a, b in zip(marks, marks[1:]) if b - a > 0.05]
    first = next((m for m in marks if m > 0.05), D)
    A = {}
    open_gfx = graphic[0] if graphic else False
    A["e_first_sec"] = (8 if first <= 1.0 else 4 if first <= 1.5 else 0) + (7 if open_gfx else 0), \
        f"first change at {first:.2f}s; opener {'has' if open_gfx else 'has no'} graphic"
    avg = statistics.mean(shots)
    A["e_cadence"] = (10 if avg <= 1.5 else 6 if avg <= 2.0 else 3 if avg <= 2.8 else 0), f"average shot {avg:.2f}s"
    long3 = [(a, b - a) for a, b in zip(marks, marks[1:]) if b - a > 3.0]
    A["e_no_dead"] = max(0, 10 - 3 * len(long3)), (f"{len(long3)} gap(s) over 3 s: " + ", ".join(f"{d:.1f}s at {a:.1f}" for a, d in long3[:4])) if long3 else "no gap over 3 s"
    cov = sum(b["e"] - b["s"] for b, g in zip(beats, graphic) if g) / D
    A["e_paint"] = round(15 * min(1, cov / 0.5)), f"graphics on screen {cov:.0%} of the reel"
    rh = [x for x in sents if re.search(rf"(?<![\w'])(?:{L['rehook']}|{L['but']})", x["text"].lower().replace("’", "'")) and x["t"] > 1]
    hit = [x for x in rh if any(abs(m - x["t"]) <= 0.6 for m in marks)]
    A["e_rehook_reset"] = (round(10 * len(hit) / len(rh)) if rh else 10), f"{len(hit)}/{len(rh)} turn lines get a visual reset"
    peaks = sorted(filter(None, [to_out(t, keep) for t in edl.get("emph_at", [])] +
                          [to_out(s["at"], keep) for s in edl.get("sfx", []) if any(k in str(s["file"]) for k in ("stop", "PING", "ping", "register", "tone", "pop", "fill"))]))
    gaps = [b - a for a, b in zip([0.0] + peaks, peaks + [D])]
    worst = max(gaps) if gaps else D
    A["e_peaks"] = (10 if worst <= 15 else 6 if worst <= 20 else 2 if worst <= 30 else 0), f"{len(peaks)} peaks, longest gap {worst:.1f}s"
    proof = any(re.search(r"<img|<video|st2|sg-page|lg-page", h) for h in html)
    A["e_proof"] = (5 if proof else 0), ("a real page / statement / clip on screen" if proof else "no real example on screen")
    gone = sum(b["e"] - b["s"] for b in beats if b["layout"] in ("broll", "card"))
    share = 1 - gone / D
    A["e_people"] = (5 if 0.4 <= share <= 0.85 or share > 0.85 else 2), f"on screen {share:.0%}"
    auto_for_script = {"visual_hook": ((4 if first <= 1.0 and open_gfx else 2 if first <= 1.5 else 0), f"edit: first change {first:.2f}s"),
                       "paint": (round(5 * min(1, cov / 0.5)), f"edit: graphics {cov:.0%} of the reel")}
    return grade(EDIT_RULES, A, judge), auto_for_script, {"duration": round(D, 2)}


def grade(rules, A, judge):
    rows = []
    for rid, sec, mx, kind, rule in rules:
        if kind == "auto":
            pts, why = A[rid]
        else:
            j = judge.get(rid)
            pts, why = (j[0], j[1]) if j else (0, "TO JUDGE")
        rows.append({"id": rid, "section": sec, "max": mx, "kind": kind, "points": max(0, min(mx, pts)), "why": why, "rule": rule})
    return rows


def show(title, rows, note=""):
    got = sum(r["points"] for r in rows)
    out = [f"\n=== {title}: {got}/100  [{level(got)}]{note}"]
    sec = None
    for r in rows:
        if r["section"] != sec:
            sec = r["section"]
            sg = sum(x["points"] for x in rows if x["section"] == sec)
            sm = sum(x["max"] for x in rows if x["section"] == sec)
            out.append(f"{sec:<28} {bar(sg, sm)} {sg}/{sm}")
        flag = "  " if r["points"] == r["max"] else ("? " if r["why"] == "TO JUDGE" else "- ")
        out.append(f"   {flag}{r['rule'][:68]:<68} {r['points']}/{r['max']}  {'' if r['points'] == r['max'] else r['why']}")
    return got, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--lang", choices=["fr", "en"])
    ap.add_argument("--topic")
    ap.add_argument("--judge")
    ap.add_argument("--wps", type=float, default=4.0)
    ap.add_argument("--hook", choices=["plot", "identity"], help="the hook form (identity: line 1 identity, line 2 the plot)")
    a = ap.parse_args()
    src = Path(a.src).expanduser().resolve()
    folder = src if src.is_dir() else (src.parent if src.suffix == ".json" else None)
    if folder:
        if not (folder / "words.json").exists():
            sys.exit("no words.json here: run reel transcribe first, or pass a script text file")
        sents, lang = S.from_reel(folder)
        jpath = Path(a.judge) if a.judge else folder / "script2.json"
        outp = folder / "script2-score.json"
    else:
        sents, lang = S.split_sentences(src.read_text()), None
        jpath = Path(a.judge) if a.judge else src.with_suffix(".script2.json")
        outp = src.with_suffix(".score.json")
    if not sents:
        sys.exit("nothing to read")
    lang = a.lang or (lang if lang in ("fr", "en") else None) or S.detect_lang(" ".join(s["text"] for s in sents))
    L = S.C[lang]
    judge = json.loads(jpath.read_text()) if jpath.exists() else {}
    hook_form = a.hook or (judge.get("hook_form") if isinstance(judge, dict) else None)
    judge = judge.get("judge", judge)
    judge = {k: v for k, v in judge.items() if isinstance(v, list)}
    timed = folder is not None
    edit_rows, auto, emeta = None, {}, {}
    if timed:
        for s in sents:   # the edit pass needs reel times on the sentences
            s.setdefault("t", 0)
        if (folder / "render.json").exists():
            edit_rows, auto, emeta = score_edit(folder, sents, L, judge)
    rows, meta = score_script(sents, L, lang, timed, a.topic, a.wps, judge, auto, hook_form, None if timed else src.read_text())
    report = []
    sg, o = show("SCRIPT", rows, f"   ({'recording' if timed else 'written'}, {lang.upper()}, ~{meta['total_s']:.0f}s)")
    report += o
    eg = None
    if edit_rows:
        eg, o = show("EDIT", edit_rows, f"   ({emeta['duration']:.1f}s rendered)")
        report += o
    elif timed:
        report.append("\n=== EDIT: not rendered yet (render once, then score again)")
    allrows = rows + (edit_rows or [])
    moves = sorted([r for r in allrows if r["points"] < r["max"] and r["why"] != "TO JUDGE"], key=lambda r: r["max"] - r["points"], reverse=True)[:5]
    report.append("\nBEST NEXT MOVES (most points first):")
    for r in moves:
        report.append(f" +{r['max'] - r['points']:>2}  {r['rule']}  ({r['why']})")
    todo = [r["id"] for r in allrows if r["why"] == "TO JUDGE"]
    if todo:
        report.append(f"\nTO JUDGE ({len(todo)}): write {jpath.name} as {{\"id\": [points, \"evidence\"]}} for: " + ", ".join(todo))
    print("\n".join(report))
    outp.write_text(json.dumps({"script": sg, "edit": eg, "level_script": level(sg), "level_edit": level(eg) if eg is not None else None,
                                "rows": allrows, "first_line": meta["first"], "last_line": meta["last"]}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
