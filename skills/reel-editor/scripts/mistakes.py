"""reel mistakes <_reel folder or edl.json>

Proposes cuts a human editor would make on a second pass, from words.json (source times):
  stutter      the same word twice in a row ("le le", "the the", "I- I")
  retake       a line said again soon after (keep the later, cleaner take); with several clips joined by
               reel transcribe (clips.json), also the same line said in an earlier clip and again in a later one
  false_start  a short phrase abandoned and restarted
  filler       um / uh / euh / genre / tu vois / like / you know, alone between pauses
It only PROPOSES. Emphasis ("jamais, jamais") and rhetoric look identical to a stutter, so every
candidate is reviewed in context before it goes into the edl. Also flags joins in the current
edl that fall inside a phrase (no real pause), which are heard as clipped words.
Writes mistakes.md and mistakes.json next to words.json.
"""
import argparse
import re
from pathlib import Path

from common import load_json, save_json

STOP = set("""a an and are as at be but by for from i if in is it of on or so that this to was we with you your they
their there what when where why how like um uh le la les un une des de du et est en au aux ce ces cet cette il elle ils
elles je tu on nous vous que qui quoi dans pour par pas plus ne se sa son ses mon ma mes ton ta tes leur leurs y d l
c j n qu s t m ça ca mais ou donc car""".split())
FILLERS = {"um", "uh", "uhm", "erm", "euh", "heu", "hmm", "bah", "ben", "genre"}
FILLER_PHRASES = [("tu", "vois"), ("you", "know"), ("en", "fait"), ("du", "coup"), ("i", "mean")]


def tok(w):
    return re.sub(r"^[^\w$%]+|[^\w$%]+$", "", w.lower().replace("’", "'"))


def segments(words, gap=0.6):
    segs, start = [], 0
    for i in range(1, len(words) + 1):
        end_here = i == len(words) or words[i]["s"] - words[i - 1]["e"] > gap or \
            (re.search(r"[.!?]$", words[i - 1]["w"]) and words[i - 1]["e"] - words[start]["s"] > 2.5)
        if end_here:
            segs.append((start, i - 1))
            start = i
    return segs


def sig(words, a, b):
    return [t for t in (tok(w["w"]) for w in words[a:b + 1]) if len(t) > 2 and t not in STOP]


def jacc(x, y):
    x, y = set(x), set(y)
    return len(x & y) / max(1, len(x | y))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    a = ap.parse_args()
    p = Path(a.target).resolve()
    wd = p if p.is_dir() else p.parent
    info = load_json(wd / "words.json")
    words, sil = info["words"], info["silences"]
    text = lambda i, j: " ".join(w["w"] for w in words[max(0, i):j + 1])
    cands = []

    for i in range(1, len(words)):
        a_, b_ = words[i - 1], words[i]
        if tok(a_["w"]) and tok(a_["w"]) == tok(b_["w"]) and b_["s"] - a_["e"] < 0.5:
            cands.append({"type": "stutter", "cut": [a_["s"], b_["s"]], "removes": a_["w"],
                          "context": text(i - 5, i + 5), "note": "same word twice; keep the second unless it is emphasis"})

    def in_pause(t0, t1, margin=0.12):
        before = any(s <= t0 + margin and e >= t0 - 0.02 for s, e in sil)
        after = any(s <= t1 + 0.02 and e >= t1 - margin for s, e in sil)
        return before and after

    for i, w in enumerate(words):
        t = tok(w["w"])
        if t in FILLERS and in_pause(w["s"], w["e"]):
            cands.append({"type": "filler", "cut": [w["s"], w["e"]], "removes": w["w"], "context": text(i - 5, i + 5),
                          "note": "filler with a pause on both sides: safe to cut"})
        if i + 1 < len(words) and (t, tok(words[i + 1]["w"])) in FILLER_PHRASES and in_pause(w["s"], words[i + 1]["e"]):
            cands.append({"type": "filler", "cut": [w["s"], words[i + 1]["e"]], "removes": text(i, i + 1),
                          "context": text(i - 5, i + 6), "note": "filler phrase between pauses"})

    segs = segments(words)
    sigs = [sig(words, x, y) for x, y in segs]
    clips = info.get("clips")
    clip_of = (lambda t: next((c["clip"] for c in clips if c["start"] - 0.01 <= t < c["end"] + 0.01), clips[-1]["clip"])) \
        if clips else (lambda t: None)
    for i, (x, y) in enumerate(segs):
        best = None   # one proposal per line: the closest wording, not every look-alike
        for j in range(i + 1, min(len(segs), i + 6)):
            xj, yj = segs[j]
            if words[xj]["s"] - words[y]["e"] > 40:
                break
            if clips and clip_of(words[xj]["s"]) != clip_of(words[x]["s"]):
                continue   # across clips: the pass below pairs each take with the last take of the same line
            score = jacc(sigs[i], sigs[j])
            first = [tok(w["w"]) for w in words[x:x + 3]]
            same_open = sum(1 for k, t in enumerate(first) if k < len(words) - xj and t and t == tok(words[xj + k]["w"])) >= 2
            if score >= 0.4 or (score >= 0.25 and same_open):
                short = words[y]["e"] - words[x]["s"] < 3.0
                # adjacent takes: cut up to the restart; other lines in between: cut only the earlier take
                cut = [words[x]["s"], words[xj]["s"]] if j == i + 1 else [words[x]["s"], words[y]["e"] + 0.06]
                c = {"type": "false_start" if (short and same_open) else "retake",
                     "cut": cut, "score": round(score, 2),
                     "removes": text(x, y), "keeps": text(xj, yj),
                     "keeps_span": [words[xj]["s"], words[yj]["e"]],
                     "note": "the later take is usually the clean one; widen or narrow by ear"}
                if best is None or score > best["score"]:
                    best = c
        if best:
            cands.append(best)

    # several clips joined into one video: the same line filmed in an earlier clip and again in a later one.
    # Each earlier take points at the LAST take of that line (the rule: keep the last clean take).
    if clips and len(clips) > 1:
        taken = {c["cut"][0]: c for c in cands if c["type"] in ("retake", "false_start")}
        for i, (x, y) in enumerate(segs):
            if len(sigs[i]) < 2:
                continue
            ci = clip_of(words[x]["s"])
            score = {j: jacc(sigs[i], sigs[j]) for j in range(len(segs)) if j != i}
            same = [j for j, v in score.items() if v >= 0.5]
            later = [j for j in same if j > i and clip_of(words[segs[j][0]]["s"]) != ci]
            if not later:
                continue
            # the closest wording wins (look-alike lines share most words); among near-equals, the latest take
            top = max(score[j] for j in later)
            near = taken.get(words[x]["s"])
            if near and near["score"] >= top:
                continue   # the take right after it in the same clip is at least as close
            if near:
                cands.remove(near)
            j = [k for k in later if score[k] >= top - 0.15][-1]
            same = [k for k in same if score[k] >= top - 0.15]
            xj, yj = segs[j]
            takes = sorted([i] + same)
            cands.append({"type": "retake", "cut": [words[x]["s"], words[y]["e"] + 0.06], "score": round(jacc(sigs[i], sigs[j]), 2),
                          "removes": text(x, y), "keeps": text(xj, yj), "keeps_span": [words[xj]["s"], words[yj]["e"]],
                          "clips": [ci, clip_of(words[xj]["s"])],
                          "note": f"take {takes.index(i) + 1} of {len(takes)} (clip {ci}) -> keep take {takes.index(j) + 1} "
                                  f"(clip {clip_of(words[xj]['s'])}), the last one, unless this take is better"})
    for c in cands:
        if clips:
            c["clip"] = clip_of(c["cut"][0])

    cands.sort(key=lambda c: c["cut"][0])
    for n, c in enumerate(cands, 1):
        c["id"] = f"m{n:02d}"
        c["cut"] = [round(c["cut"][0], 3), round(c["cut"][1], 3)]

    # what the current edl already does with each candidate
    edl_p = wd / "edl.json"
    keep = load_json(edl_p).get("keep", []) if edl_p.exists() else []

    def kept(t0, t1):
        if t1 <= t0:
            return 1.0
        return sum(max(0.0, min(t1, e0) - max(t0, s0)) for s0, e0 in keep) / (t1 - t0)

    if keep:
        for c in cands:
            if kept(*c["cut"]) < 0.2:
                c["status"] = "already cut in the edl"
            elif c.get("keeps_span") and kept(*c["keeps_span"]) < 0.5:
                c["status"] = "the edl keeps this earlier take and cuts the later one: fine if it is the better take"
    todo = [c for c in cands if not c.get("status")]

    # joins in the current edl that fall inside a phrase (no pause near the boundary)
    risky = []
    if keep:
        for s0, e0 in keep:
            for t, side in ((s0, "start"), (e0, "end")):
                near = any(a0 - 0.15 <= t <= b0 + 0.15 for a0, b0 in sil)
                prev = max((w for w in words if w["e"] <= t + 0.02), key=lambda w: w["e"], default=None)
                nxt = min((w for w in words if w["s"] >= t - 0.02), key=lambda w: w["s"], default=None)
                tight = prev and nxt and nxt["s"] - prev["e"] < 0.08
                if not near and tight and 0.3 < t < info["duration"] - 0.3:
                    risky.append({"t": round(t, 2), "side": side, "between": f"{prev['w']} | {nxt['w']}"})

    save_json(wd / "mistakes.json", {"candidates": cands, "inside_phrase_joins": risky})
    lines = [f"# Mistake candidates ({len(todo)} open, {len(cands) - len(todo)} already handled by the edl)", "",
             "Proposals only. Read each in context; emphasis and rhetoric look like stutters.", ""]
    for c in todo + [c for c in cands if c.get("status")]:
        where = f" (clip {c['clip']})" if c.get("clip") else ""
        lines.append(f"## {c['id']} {c['type']}{' (handled)' if c.get('status') else ''}  cut {c['cut'][0]:.2f}-{c['cut'][1]:.2f}s{where}")
        lines.append(f"- removes: {c['removes']}")
        if c.get("keeps"):
            lines.append(f"- keeps: {c['keeps']}")
        if c.get("context"):
            lines.append(f"- context: ...{c['context']}...")
        lines.append(f"- {c.get('status') or c['note']}")
        lines.append("")
    if risky:
        lines += ["## Joins inside a phrase (likely to sound clipped)", ""]
        lines += [f"- {r['side']} of a kept range at {r['t']}s, between \"{r['between']}\": move it to a pause" for r in risky]
    (wd / "mistakes.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
