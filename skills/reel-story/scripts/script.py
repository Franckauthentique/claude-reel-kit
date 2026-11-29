"""story script <script.txt | script.md | _reel folder> [--lang fr|en] [--topic "words"] [--wps 4.0]

Scores a script (before filming) or a recording (a _reel folder's words.json) on the storytelling
techniques the creator studied from Kallaway (Oct 20 2026), in French or English:
  hook    the first line names the topic (no opaque teaser) and comes with a visual cue
  dance   beats joined by BUT / THEREFORE (conflict, consequence), not AND THEN (a pile of details)
  rhythm  sentence lengths vary (the "jagged edge"): no runs of same-length sentences
  tone    talking WITH one friend (tu / you), not AT a crowd (vous / you guys / everyone)
  ending  the last line is a strong closer that sets up the loop back to the first line
Writes nothing; prints a report. Stage directions in [brackets] are read as visual cues, not speech.
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

C = {
    "fr": {
        # complications and twists (the "but then" family, including head fakes)
        "but": r"mais|sauf que|sauf qu'|pourtant|le probl[eè]me(,)? c'est que|par contre|cependant|sauf si|alors que|en fait|"
               r"en r[ée]alit[ée]|la vraie question|le truc(,)? c'est que|et l[àa]|le pi[eè]ge|au lieu de|le pire(,)? c'est que",
        "therefore": r"donc|du coup|r[ée]sultat|c'est pour [çc]a que|ce qui veut dire|ce qui fait que|en cons[ée]quence|[çc]a veut dire",
        "therefore_start": r"alors|ainsi|et donc",
        "and": r"et puis|et apr[eè]s|apr[eè]s [çc]a|ensuite|et aussi|en plus|aussi|et",
        "opaque": r"attends? de voir|tu vas pas (le )?croire|vous allez pas croire|regarde [çc]a|personne (n'en|ne) parle|"
                  r"je dois vous dire|il faut que je vous dise|j'ai un truc [àa] (te|vous) dire|attendez",
        "crowd": r"\bvous\b|\bvotre\b|\bvos\b|les gars|tout le monde|les amis",
        # opening on the scene (when / where) instead of what + why
        "scene": r"(hier|avant-hier|ce matin|cette semaine|la semaine derni[eè]re|le mois dernier|l'ann[ée]e derni[eè]re|il y a (un|une|deux|trois|\d+)|"
                 r"quand j'[ée]tais|un jour,|c'[ée]tait (un|une)|en (janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[uû]t|septembre|octobre|novembre|d[ée]cembre|20\d\d))",
        # empty teasers anywhere (no prediction possible)
        "vague": r"il s'est pass[ée] (un truc|quelque chose) (de fou|d'incroyable|de dingue)|tout (allait|a) chang[ée]|"
                 r"tu (vas|vas pas) (pas )?(le )?croire|un truc de fou|c'est (ouf|dingue)",
        "risk": r"perdre|perds|perd|perdu|vaut moins|moins que|risque|dette|payer|pay[ée]|frais|amende|refus[ée]?|bloqu[ée]|d[ée]couvert|vol[ée]?|co[uû]te|plomb",
        "urgency": r"avant (le |la |vendredi|lundi|demain|la fin)|(en|dans) \d+ (heures|jours|semaines|mois)|cette semaine|ce mois|demain|"
                   r"tout de suite|maintenant|chaque (mois|jour|ann[ée]e)|d'ici",
        "rehook": r"sauf que|le probl[eè]me(,)? c'est|c'est l[àa] que|c'est exactement pour [çc]a|ce qui aurait [ée]t[ée]|mais m[eê]me|"
                  r"mais attends|et l[àa],|et c'est pas tout|le pire",
        "friend": r"\btu\b|\bt'|\btoi\b|\bton\b|\bta\b|\btes\b",
        "follow": r"abonne|suis-moi|suis moi|follow",
        "stop": {"le", "la", "les", "un", "une", "des", "de", "du", "et", "est", "à", "en", "que", "qui", "pour", "pas", "ne",
                 "je", "tu", "il", "on", "ce", "ça", "sur", "dans", "avec", "mais", "donc", "ton", "ta", "tes", "mon", "ma"},
    },
    "en": {
        "but": r"but|except|the problem is|however|turns out|until|actually|the real question|with a twist|it gets (even )?(better|worse)|"
               r"here's the thing|instead|the catch",
        "therefore": r"therefore|which means|that's why|because of that|as a result|that means|thus",
        "therefore_start": r"so|and so",
        "and": r"and then|and also|also|plus|then|and",
        "opaque": r"wait (un)?till you see|you('re| are) (never )?(not )?gonna believe|you won't believe|watch this|"
                  r"nobody('s| is) talking about|i have to tell you",
        "crowd": r"you guys|everyone|everybody|y'all|all of you|people out there",
        "scene": r"(yesterday|last (week|month|year|night)|this morning|a (few )?(years?|months?|weeks?) ago|it was a|"
                 r"back in|when i was|one day|in (january|february|march|april|may|june|july|august|september|october|november|december|20\d\d))",
        "vague": r"something crazy (happened|is happening)|things were about to change|you won't believe|you're not gonna believe|"
                 r"everything changed|this changes everything",
        "risk": r"lose|losing|lost|risk|debt|pay|fees?|fine|denied|broke|cost|owe",
        "urgency": r"before (friday|monday|tomorrow|the end)|(in|within) \d+ (hours|days|weeks|months)|this week|tomorrow|right now|"
                   r"every (month|day|year)|by (friday|monday|tomorrow)",
        "rehook": r"except|here's the problem|that's when|which is exactly why|which would have been|but even|but wait|it gets (even )?(better|worse)",
        "friend": r"\byou\b|\byour\b|\byou're\b",
        "follow": r"follow|subscribe",
        "stop": {"the", "a", "an", "and", "is", "to", "of", "in", "that", "it", "for", "on", "you", "i", "this", "with",
                 "but", "so", "your", "my", "are", "be", "was", "at", "if"},
    },
}


def detect_lang(text):
    t = text.lower()
    fr = len(re.findall(r"\b(le|la|les|est|tu|pas|que|des|une|pour|avec|ça|c'est)\b", t))
    en = len(re.findall(r"\b(the|is|you|not|that|for|with|this|it's|and)\b", t))
    return "fr" if fr >= en else "en"


def split_sentences(text):
    out = []
    for raw in text.splitlines():
        line = raw.strip().lstrip("-*#> ").strip()
        if not line:
            continue
        cues = re.findall(r"\[([^\]]+)\]", line)
        speech = re.sub(r"\[[^\]]*\]", "", line).strip()
        parts = [p.strip() for p in re.split(r"(?<=[.!?…])\s+", speech) if p.strip()] or ([""] if cues else [])
        for k, p in enumerate(parts):
            out.append({"text": p, "cues": cues if k == 0 else []})
    return [s for s in out if s["text"] or s["cues"]]


def from_reel(folder):
    info = json.loads((folder / "words.json").read_text())
    words = info["words"]
    # with an edl, read only what the reel keeps, on the reel's own clock (cut words and stray transcript lines drop out)
    edl = folder / "edl.json"
    keep = json.loads(edl.read_text()).get("keep") if edl.exists() else None
    if keep:
        kept, start = [], 0.0
        for a, b in keep:
            for w in words:
                if a <= (w["s"] + w["e"]) / 2 < b:
                    kept.append({**w, "s": start + w["s"] - a, "e": start + w["e"] - a})
            start += b - a
        words = kept
    punct = sum(1 for w in words if re.search(r"[.!?]$", w["w"])) / max(1, len(words))
    gap = 0.45 if punct > 0.02 else 0.22   # no punctuation in the transcript: fall back on short pauses
    sents, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        end = (re.search(r"[.!?]$", w["w"]) or (i + 1 < len(words) and words[i + 1]["s"] - w["e"] > gap)
               or (punct <= 0.02 and len(cur) >= 24))
        if end or i == len(words) - 1:
            sents.append({"text": " ".join(x["w"] for x in cur), "cues": [], "t": cur[0]["s"]})
            cur = []
    return sents, info.get("language")


def starts_with(pattern, text, first_n=4):
    head = " ".join(re.findall(r"[\w'’]+|,", text.lower())[:first_n]).replace("’", "'")
    return re.match(rf"^(?:{pattern})\b", head) is not None or re.search(rf"(^|\s)(?:{pattern})\b", head) is not None


def turns(text, L):
    """BUT / THEREFORE turns anywhere in the sentence; ambiguous words (so, alors) only at a clause start."""
    t = text.lower().replace("’", "'")
    out = [("BUT", m.start()) for m in re.finditer(rf"(?<![\w'])(?:{L['but']})(?![\w'])", t)]
    out += [("THEREFORE", m.start()) for m in re.finditer(rf"(?<![\w'])(?:{L['therefore']})(?![\w'])", t)]
    out += [("THEREFORE", m.start(1)) for m in re.finditer(rf"(?:^|[,;:]\s*)((?:{L['therefore_start']}))(?![\w'])", t)]
    return [k for k, _ in sorted(out, key=lambda x: x[1])]


def classify(text, L):
    k = turns(text, L)
    if k:
        return k[0]
    if starts_with(L["and"], text, 2):
        return "AND"
    return "-"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--lang", choices=["fr", "en"])
    ap.add_argument("--topic", help="the topic in a few words; the hook should name it")
    ap.add_argument("--wps", type=float, default=4.0, help="speaking pace used to estimate times for a written script")
    a = ap.parse_args()
    src = Path(a.src).expanduser().resolve()
    timed = False
    if src.is_dir() or src.suffix == ".json":
        folder = src if src.is_dir() else src.parent
        if not (folder / "words.json").exists():
            sys.exit("no words.json here: run reel transcribe first, or pass a script text file")
        sents, lang = from_reel(folder)
        timed = True
    else:
        sents, lang = split_sentences(src.read_text()), None
    if not sents:
        sys.exit("nothing to read")
    lang = a.lang or (lang if lang in ("fr", "en") else None) or detect_lang(" ".join(s["text"] for s in sents))
    L = C[lang]
    # estimated time for written scripts
    t = 0.0
    for s in sents:
        n = len(re.findall(r"[\w'’%$€]+", s["text"]))
        s["n"] = n
        if not timed:
            s["t"] = t
            t += n / a.wps
        s["kind"] = classify(s["text"], L)
        s["turns"] = turns(s["text"], L)
    total = (sents[-1]["t"] + sents[-1]["n"] / a.wps)
    rep = [f"# Script check ({'recording' if timed else 'written script'}, {lang.upper()}, {len(sents)} sentences, ~{total:.0f}s)", ""]

    # ---------- hook ----------
    first = sents[0]
    hook_issues = []
    if re.search(L["opaque"], first["text"].lower().replace("’", "'")):
        hook_issues.append("opens on an opaque teaser: say what the video is about in the first line")
    if re.match(rf"^(?:{L['scene']})", first["text"].lower().replace("’", "'")):
        hook_issues.append("opens on the scene (when / where): lead with WHAT happened and WHY it matters, then who / how, then when / where")
    if first["n"] > 16:
        hook_issues.append(f"first line is {first['n']} words: make it punchier (aim under ~14)")
    if a.topic:
        tw = [w for w in re.findall(r"[\w'’]+", a.topic.lower()) if w not in L["stop"]]
        if tw and not any(w[:5] in first["text"].lower() for w in tw):
            hook_issues.append(f"first line doesn't name the topic ({a.topic})")
    if not timed and not first["cues"] and not (len(sents) > 1 and sents[1]["cues"]):
        hook_issues.append("no visual cue on the opening: add [show ...] / [montrer ...] so the eyes get the topic before the ears")
    rep += ["## Hook (first line names the plot; show while you tell)", f"> {first['text']}" + (f"  [{'; '.join(first['cues'])}]" if first["cues"] else ""),
            *(f"- FIX: {x}" for x in hook_issues), *([] if hook_issues else ["- ok"]), ""]

    # ---------- dance ----------
    kinds = [s["kind"] for s in sents[1:]]
    allturns = [k for s in sents for k in s["turns"]]
    nb, nt, na = allturns.count("BUT"), allturns.count("THEREFORE"), kinds.count("AND")
    early = [k for s in sents if s["t"] < 30 for k in s["turns"]]
    runs, run = [], []
    for s in sents[1:]:
        if s["kind"] in ("BUT", "THEREFORE"):
            if len(run) >= 4:
                runs.append(run)
            run = []
        else:
            run.append(s)
    if len(run) >= 4:
        runs.append(run)
    word_but = "mais / sauf que" if lang == "fr" else "but"
    word_th = "donc / du coup / résultat" if lang == "fr" else "therefore / so"
    rep += ["## The dance (context <-> conflict: BUT / THEREFORE between beats, not AND THEN)",
            f"- BUT {nb} · THEREFORE {nt} · sentences opening on AND-THEN {na} · sentences with no turn {kinds.count('-') + na}",
            f"- BUT/THEREFORE turns in the first 30 s: {len(early)} (aim 3+; his best reel had 4)"]
    if len(early) < 2:
        rep.append(f"- FIX: under 2 turns in the first 30 s: add a complication ({word_but}) or a consequence ({word_th})")
    elif len(early) == 2:
        rep.append(f"- close: one more turn in the first 30 s ({word_but} / {word_th}) would tighten it")
    if na > nb + nt:
        rep.append("- FIX: more AND-THEN than BUT/THEREFORE: it will feel like piling on details")
    for r in runs:
        rep.append(f"- FIX: {len(r)} beats in a row with no turn (~{r[0]['t']:.0f}s to {r[-1]['t']:.0f}s), starting: \"{r[0]['text'][:60]}\"")
    rep.append("")

    # ---------- addiction loop: stakes, vague questions, re-hooks ----------
    third = [x for x in sents if x["t"] <= total / 3] or sents[:3]
    t3 = " ".join(x["text"] for x in third).lower().replace("’", "'")
    has_risk = bool(re.search(rf"(?<![\w'])(?:{L['risk']})", t3))
    has_urg = bool(re.search(rf"(?<![\w'])(?:{L['urgency']})", t3))
    vague = [x for x in sents if re.search(L["vague"], x["text"].lower().replace("’", "'"))]
    half = [x for x in sents if x["t"] >= total / 2]
    rh = [x for x in sents if re.search(rf"(?<![\w'])(?:{L['rehook']})", x["text"].lower().replace("’", "'"))]
    rh2 = [x for x in rh if x["t"] >= total / 2]
    rep += ["## Addiction loop (stakes -> big question -> head fake -> re-hook)",
            f"- stakes signals in the first third: risk {'yes' if has_risk else 'no'} · urgency {'yes' if has_urg else 'no'}"]
    if not has_risk:
        rep.append("- FIX: no clear risk early: say what goes wrong for the viewer (" + ("perdre, frais, dette, refusé..." if lang == "fr" else "lose, fees, debt, denied...") + ")")
    if not has_urg:
        rep.append("- tip: add a ticking clock (" + ("« chaque mois », « avant vendredi », « en 48 heures »" if lang == "fr" else "\"every month\", \"by Friday\", \"in 48 hours\"") + "): urgency multiplies the stakes")
    for x in vague:
        rep.append(f"- FIX: vague teaser at ~{x['t']:.0f}s (\"{x['text'][:50]}\"): give enough detail that the viewer can guess, then surprise them")
    rep.append(f"- re-hook phrases: {len(rh)} total, {len(rh2)} in the second half")
    if total > 25 and not rh2:
        rep.append("- FIX: no re-hook in the second half: where a loop closes, open the next in the same breath (" +
                   ("« sauf que », « mais le problème, c'est que », « et c'est là que »" if lang == "fr" else "\"except\", \"here's the problem\", \"that's when\"") + ")")
    rep.append("")

    # ---------- rhythm ----------
    ns = [s["n"] for s in sents if s["n"]]
    cv = statistics.pstdev(ns) / statistics.mean(ns) if len(ns) > 1 else 0
    flat = []
    for i in range(len(ns) - 2):
        w3 = ns[i:i + 3]
        if max(w3) - min(w3) <= 2 and min(w3) >= 4:
            flat.append(i)
    rep += ["## Rhythm (vary sentence length; the right edge should look jagged)",
            f"- words per sentence: mean {statistics.mean(ns):.1f}, spread (CV) {cv:.2f} (aim 0.5+; under 0.35 drones)"]
    if cv < 0.35:
        rep.append("- FIX: lengths are too even: mix short punches, medium lines and one long build")
    if flat:
        i = flat[0]
        rep.append(f"- FIX: {len(set(flat))} spot(s) with 3 same-length sentences in a row, first at sentence {i + 1}: \"{sents[i]['text'][:50]}\"")
    rep += ["```"] + [f"{s['n']:>3} {'#' * min(s['n'], 40)}" for s in sents[:40]] + ["```", ""]

    # ---------- tone ----------
    text = " ".join(s["text"] for s in sents).lower().replace("’", "'")
    friend = len(re.findall(L["friend"], text))
    crowd = len(re.findall(L["crowd"], text))
    rep += ["## Tone (talk WITH one friend, not AT a crowd)", f"- one-friend address: {friend} · crowd address: {crowd}"]
    if crowd:
        rep.append("- FIX: crowd words found (" + ("vous / les gars / tout le monde" if lang == "fr" else "you guys / everyone") +
                   "): write it like a voice note to one friend" + (" (tu)" if lang == "fr" else ""))
    if friend < max(2, len(sents) // 6):
        rep.append("- FIX: barely talks to the viewer directly: bring in " + ("tu / ton / toi" if lang == "fr" else "you / your"))
    rep.append("")

    # ---------- ending ----------
    # the follow ask comes after the last dab: judge the ending on the line before it
    is_ask = lambda s: re.search(rf"(?<![\w'])(?:{L['follow']})", s["text"].lower().replace("’", "'"))
    last = sents[-2] if len(sents) > 1 and is_ask(sents[-1]) else sents[-1]
    fw = {w for w in re.findall(r"[\w'’]+", first["text"].lower()) if w not in L["stop"] and len(w) > 3}
    lw = {w for w in re.findall(r"[\w'’]+", last["text"].lower()) if w not in L["stop"] and len(w) > 3}
    rep += ["## Ending (the last line: memorable alone, and it sets up the replay)",
            f"> last:  {last['text']}", f"> first: {first['text']}",
            f"- shared words with the first line: {', '.join(sorted(fw & lw)) or 'none'} (a loop is easier when the last line hands back to the first)",
            "- Read the last line then the first line out loud: does it flow into a replay? Would someone share just that last line?"]
    tail = " ".join(s["text"] for s in sents[-2:]).lower().replace("’", "'")
    if not re.search(rf"(?<![\w'])(?:{L['follow']})", tail):
        rep.append("- tip: no follow ask at the end: after the last line, add a short one tied to the next episode (" +
                   ("« Abonne-toi, demain je te montre... »" if lang == "fr" else "\"Follow, tomorrow I'll show you...\"") +
                   "), or put it in the caption if the reel loops")
    rep += ["",
            "## Only a human can answer (write the answers next to the script)",
            "- Buyer: pain (their problem now) · baseline (what they do today) · my fix (less obvious) · walkaway step (what they do alone)",
            "- Ring: core (francophones in the US) · inner (any immigrant) · outer (US personal finance) · never max (generic motivation)",
            "- Peer share: would one French speaker in the US send this to another?",
            "- Comprehension: any line that can be understood two ways?",
            "- Villain: who or what is the antagonist? (the bank, hidden fees, the card company, 'the system')",
            "- Root for: where does the viewer see themself as the hero? (common ground in the first lines)",
            "- Atomic line: the one sentence a viewer would text a friend after one watch",
            "- Head fake: what will they predict at the big question, and how does the reveal contrast with it AND make sense?",
            "- Ladder: 1 stimulation (the first-second visual) · 2 captivation (the question) · 3 anticipation (the clues) · "
            "4 validation (the payoff) · 5 affection (warmth, a real solve) · 6 revelation (why they'd come back)",
            "- Every point has a visual cue in brackets", ""]
    print("\n".join(rep))


if __name__ == "__main__":
    main()
