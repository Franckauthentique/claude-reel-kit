"""reel app [--port 8765] [--no-open]

the creator's Reel app: one local page for the whole reel flow, on http://localhost:8765.
  1. Home: every project in Claude Records (<name>_reel/), newest first, and "New reel" (drop a video, pick one,
     paste a path, or take a recent iMessage video). The video is copied into Claude Records and transcribed.
  2. Pick a look from the Style Menu (read live from reel-style/menu.json), or ask for the storyboard.
  3. Free looks (menu entries with "claude": false, recipes like windows-minimal): he types the hook, taps the big
     words, Render. The edl is built from the recipe, rendered (draft, final), checked, and a clipped last word is
     fixed automatically. No Claude call at all.
     Claude looks (every other entry): one request to headless Claude (`claude -p`, the capcut skill, a short list
     of tools, in the reel folder), streamed into the page. Or "Copy request" to paste it to Claude himself.
  4. The Reel Studio for that project (/studio/<project>/, the same Studio as `reel studio`), then Validate:
     marks it final, adds it to its look in the menu (or saves a new recipe), rebuilds the menu page.
Everything is read live from the skill folders (looks, recipes, taste, the Studio page), so a new style or recipe
needs no change here. Code changes: bump VERSION, add a CHANGELOG.md line, `capcut/app restart`, run tests/app_e2e.py.

Settings come from the environment (the tests use them to stay out of his real folders):
  REEL_RECORDS (Claude Records), REEL_FINALS (Final Reels), REEL_MENU (menu.json), REEL_RECIPES (recipes folder),
  REEL_APP_STATE (the app's own cache), REEL_CLAUDE (the claude command), REEL_APP_PORT, REEL_MESSAGES.
"""
import argparse
import hashlib
import html as htmllib
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

from common import SKILL_DIR, TEMPLATES, load_json
from review import Handler, make_studio, validate as validate_edl

VERSION = "1.5.2"

HOME = Path.home().resolve()
SKILLS = Path.home() / ".claude" / "skills"
STYLE_DIR = SKILLS / "reel-style"
RECORDS = Path(os.environ.get("REEL_RECORDS") or HOME / "Documents" / "Claude Records")
FINALS = Path(os.environ.get("REEL_FINALS") or RECORDS / "Final Reels")
MENU = Path(os.environ.get("REEL_MENU") or STYLE_DIR / "menu.json")
RECIPES = Path(os.environ.get("REEL_RECIPES") or STYLE_DIR / "recipes")
STATE = Path(os.environ.get("REEL_APP_STATE") or HOME / "Library" / "Application Support" / "Reel App")
MESSAGES = Path(os.environ.get("REEL_MESSAGES") or HOME / "Library" / "Messages" / "Attachments")
CLAUDE = os.environ.get("REEL_CLAUDE") or shutil.which("claude") or str(HOME / ".local" / "bin" / "claude")
REEL = SKILL_DIR / "reel"
STYLE = STYLE_DIR / "style"
STORYBOARD = SKILLS / "capcut" / "storyboard"
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".3gp", ".mts", ".hevc"}
FONTS = SKILL_DIR / "fonts"

for d in (STATE, STATE / "incoming", STATE / "thumbs", STATE / "menu-thumbs", STATE / "logs"):
    d.mkdir(parents=True, exist_ok=True)

# the style menu's own thumbnail helpers (reel-style/scripts/menu.py), so the app and the menu page agree
_spec = importlib.util.spec_from_file_location("stylemenu", STYLE_DIR / "scripts" / "menu.py")
stylemenu = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stylemenu)

LOCK = threading.RLock()          # app.json / menu.json writes
RENDER = threading.Lock()         # one render (or Claude edit) at a time: 16 GB can't hold two
JOBS = {}                         # project id -> job dict (transcribe, render, claude, storyboard)
STUDIOS = {}                      # project id -> (key, studio)
EXTERNAL_P = STATE / "external.json"


# ---------- small helpers ----------
def now():
    return time.strftime("%Y-%m-%d %H:%M")


def read_json(p, default=None):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def write_json(p, data, indent=1):
    p = Path(p)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=indent, ensure_ascii=False))
    tmp.replace(p)


def sha(p):
    return hashlib.sha1(Path(p).read_bytes()).hexdigest()[:12] if Path(p).exists() else None


def no_dashes(text):
    """His rule: no em-dashes on screen. An en or em dash becomes a comma pause."""
    t = re.sub(r"\s*[—–]\s*", ", ", text or "")
    return re.sub(r"\s+", " ", t).strip(" ,")


def norm(w):
    return re.sub(r"[^\w']", "", w.lower())


def probe(path):
    """(info, None) for a video Claude can edit, (None, reason in plain words) otherwise."""
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                       capture_output=True, text=True)
    if r.returncode:
        return None, "that file isn't a video this Mac can read"
    d = json.loads(r.stdout or "{}")
    streams = d.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video" and s.get("disposition", {}).get("attached_pic") != 1), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = float(d.get("format", {}).get("duration") or 0)
    if not v:
        return None, "there's no picture in that file (is it a sound file or a photo?)"
    if not a:
        return None, "that video has no sound. Send the version with your voice (or the mic file next to it)"
    if dur < 1.0:
        return None, "that video is shorter than a second"
    return {"duration": dur, "w": v.get("width"), "h": v.get("height")}, None


# ---------- projects ----------
def external():
    return read_json(EXTERNAL_P, {}) or {}


def project_dirs():
    out = {}
    if RECORDS.exists():
        for d in RECORDS.iterdir():
            if d.is_dir() and d.name.endswith("_reel") and not d.name.startswith("."):
                out[d.name] = d
    for pid, path in external().items():
        if Path(path).is_dir():
            out[pid] = Path(path)
    return out


def pdir(pid):
    d = project_dirs().get(pid)
    if d is None:
        raise KeyError(pid)
    return d


def meta(d):
    return read_json(d / "app.json", {}) or {}


def set_meta(d, **kw):
    with LOCK:
        m = meta(d)
        m.update(kw)
        write_json(d / "app.json", m)
        return m


def menu():
    return read_json(MENU, {"entries": [], "library": []})


def entry(look):
    return next((e for e in menu().get("entries", []) if e["id"] == look), None)


def is_free(e):
    """A look needs Claude unless its menu entry says "claude": false (and it is a recipe the app can build)."""
    return bool(e) and e.get("claude", True) is False and (RECIPES / f"{e['id']}.json").exists()


def source_video(d, m=None):
    m = m if m is not None else meta(d)
    w = read_json(d / "words.json", {}) or {}
    for p in (w.get("video"), m.get("video")):
        if p and Path(p).exists():
            return Path(p)
    stem = d.name[:-5]
    return next((p for p in d.parent.glob(stem + ".*") if p.suffix.lower() in VIDEO_EXT), None)


def render_out(d):
    r = read_json(d / "render.json", {}) or {}
    out = r.get("output")
    return Path(out) if out and Path(out).exists() else None


def final_out(d):
    """The final reel of this project (not a draft), if it was rendered."""
    out = render_out(d)
    if out and not out.stem.endswith("_draft"):
        return out
    edl = read_json(d / "edl.json", {}) or {}
    w = read_json(d / "words.json", {}) or {}
    cand = Path(edl["output"]) if edl.get("output") else (Path(w["video"]).parent / (Path(w["video"]).stem + "_reel.mp4") if w.get("video") else None)
    return cand if cand and cand.exists() else None


def validated_names():
    return {f for e in menu().get("entries", []) for f in e.get("finals", [])}


def status_of(d, m, job):
    if job and job.get("running"):
        return {"transcribe": "transcribing", "claude": "with Claude"}.get(job["kind"], "rendering")
    if m.get("status") == "final":
        return "final"
    fo = final_out(d)
    if not m.get("created") and fo and fo.name in validated_names():   # a reel made before the app, validated in a chat
        return "final"
    if not (d / "words.json").exists():
        return "stopped" if m.get("stage") in ("transcribing", "failed") else "new"
    return "draft"


def look_of(d, m):
    if m.get("look"):
        return m["look"]
    edl = read_json(d / "edl.json", {}) or {}
    fo = final_out(d)
    for e in menu().get("entries", []):
        if fo and fo.name in e.get("finals", []):
            return e["id"]
    return edl.get("style")


def summary(pid, d):
    m = meta(d)
    job = JOBS.get(pid)
    mt = max([p.stat().st_mtime for p in (d, d / "edl.json", d / "render.json", d / "words.json", d / "app.json") if p.exists()] or [0])
    return {"id": pid, "name": d.name[:-5] if d.name.endswith("_reel") else d.name, "dir": str(d),
            "status": status_of(d, m, job), "look": look_of(d, m), "mtime": mt,
            "date": time.strftime("%b %d, %H:%M", time.localtime(mt)), "external": pid.startswith("x-"),
            "has_render": (d / "render.json").exists() and (d / "edl.json").exists(),
            "thumb": f"/api/thumb/{quote(pid)}?v={int(mt)}"}


def thumb(pid):
    d = pdir(pid)
    src = final_out(d) or render_out(d) or source_video(d)
    if not src:
        return None
    out = STATE / "thumbs" / f"{hashlib.sha1(str(d).encode()).hexdigest()[:12]}.jpg"
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        at = "1.6" if src != source_video(d) else "1.0"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", at, "-i", str(src), "-frames:v", "1",
                        "-vf", "scale=360:-2", "-q:v", "4", str(out)], capture_output=True)
    return out if out.exists() else None


# ---------- jobs ----------
def new_job(pid, kind, **kw):
    job = {"kind": kind, "running": True, "ok": None, "lines": [], "step": "starting", "pct": 0, "started": time.time(),
           "finished": None, "error": None, "id": uuid.uuid4().hex[:8], **kw}
    JOBS[pid] = job
    return job


def log(job, line):
    line = line.rstrip()
    if line:
        job["lines"] = (job["lines"] + [line])[-80:]


def run_logged(job, cmd, cwd=None, on_line=None):
    """Run a command, stream its output into the job. Returns the exit code."""
    p = subprocess.Popen([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=cwd,
                         start_new_session=True)
    job["proc"] = p
    for line in p.stdout:
        log(job, line)
        if on_line:
            on_line(line)
    code = p.wait()
    job.pop("proc", None)
    return code


def finish(job, ok, error=None):
    job.update(running=False, ok=ok, finished=time.time(), error=error, step="done" if ok else "failed")


def studio_busy():
    for _, s in STUDIOS.values():
        if s.job["running"] or s.gen["running"]:
            return True
    return False


def take_render(job):
    """Wait for the Mac to be free (one render at a time), then hold it."""
    waited = False
    while True:
        if studio_busy():
            time.sleep(1)
        elif RENDER.acquire(timeout=1):
            if waited:
                log(job, "the other render finished, starting")
            return
        if job.get("cancel"):
            raise InterruptedError
        if not waited:
            job["step"] = "waiting"
            log(job, "waiting for the other render to finish (this Mac renders one reel at a time)")
            waited = True


def transcribe(pid, d, video, clips=None):
    """One video, or several clips (takes) that reel transcribe joins into `video` first."""
    job = new_job(pid, "transcribe", step="transcribing")
    if clips:
        dur = sum((probe(c)[0] or {}).get("duration", 30) for c in clips)
        cmd = [REEL, "transcribe", *map(str, clips), "--into", str(video)]
        job["est"] = 8 + 0.45 * dur   # joining (re-encode) + transcription
    else:
        info, _ = probe(video)
        # measured on his M4 (Oct 21 2026): about 0.25 s of work per second of video, plus model loading
        job["est"] = 8 + 0.3 * (info or {}).get("duration", 30)
        cmd = [REEL, "transcribe", video]
    set_meta(d, stage="transcribing", error=None)
    code = run_logged(job, cmd)
    if code == 0 and (d / "words.json").exists():
        set_meta(d, stage="pick")
        finish(job, True)
    else:
        err = next((l for l in reversed(job["lines"]) if l.startswith("error")), None) or "the transcription stopped"
        set_meta(d, stage="failed", error=err.replace("error: ", ""))
        finish(job, False, err.replace("error: ", ""))


# ---------- new reels ----------
def safe_stem(name):
    stem = re.sub(r"[^\w\- ]+", "_", Path(name).stem).strip(" _") or "video"
    return stem[:60]


def same_file(a, b):
    a, b = Path(a), Path(b)
    if a.stat().st_size != b.stat().st_size:
        return False
    with open(a, "rb") as fa, open(b, "rb") as fb:
        return fa.read(1 << 20) == fb.read(1 << 20)


def start_project(src, name, mode=None, move=False):
    """src: the file to bring in. mode: None (ask on a clash), "open" (use the existing project), "new" (a fresh name)."""
    src = Path(src)
    info, err = probe(src)
    if err:
        if move:
            src.unlink(missing_ok=True)
        return {"error": err}, 400
    stem, ext = safe_stem(name), (Path(name).suffix.lower() or src.suffix.lower() or ".mp4")
    RECORDS.mkdir(parents=True, exist_ok=True)
    video, d = RECORDS / f"{stem}{ext}", RECORDS / f"{stem}_reel"
    clash = d.exists() or (video.exists() and not same_file(video, src))
    if clash and mode is None:
        n = 2
        while (RECORDS / f"{stem}_{n}_reel").exists() or (RECORDS / f"{stem}_{n}{ext}").exists():
            n += 1
        return {"exists": True, "project": d.name if d.exists() else None, "name": stem, "suggestion": f"{stem}_{n}",
                "incoming": src.name if move else None}, 409
    if clash and mode == "open" and d.exists():
        if move:
            src.unlink(missing_ok=True)
        return {"project": d.name, "opened": True}, 200
    if clash:
        n = 2
        while (RECORDS / f"{stem}_{n}_reel").exists() or (RECORDS / f"{stem}_{n}{ext}").exists():
            n += 1
        stem = f"{stem}_{n}"
        video, d = RECORDS / f"{stem}{ext}", RECORDS / f"{stem}_reel"
    if not video.exists():
        if move:
            shutil.move(str(src), video)
        else:
            shutil.copy2(src, video)
    elif move:
        src.unlink(missing_ok=True)
    d.mkdir(exist_ok=True)
    set_meta(d, created=now(), video=str(video), source_name=Path(name).name, status="draft", stage="transcribing",
             duration=round(info["duration"], 2))
    threading.Thread(target=transcribe, args=(d.name, d, video), daemon=True).start()
    return {"project": d.name}, 200


def start_takes(srcs, names):
    """Several clips (takes of one reel) -> one project. The clips are kept in <stem>_clips/ in Claude Records and
    reel transcribe joins them, in this order, into <stem>.mp4; the reel is <stem>_reel as usual."""
    infos = []
    for src, name in zip(srcs, names):
        info, err = probe(src)
        if err:
            for s_ in srcs:
                Path(s_).unlink(missing_ok=True)
            return {"error": f"{Path(name).name}: {err}"}, 400
        infos.append(info)
    RECORDS.mkdir(parents=True, exist_ok=True)
    base = safe_stem(names[0]) + "_takes"
    stem, n = base, 2
    while any((RECORDS / x).exists() for x in (f"{stem}_reel", f"{stem}.mp4", f"{stem}_clips")):
        stem, n = f"{base}_{n}", n + 1
    cdir, video, d = RECORDS / f"{stem}_clips", RECORDS / f"{stem}.mp4", RECORDS / f"{stem}_reel"
    cdir.mkdir()
    clips = []
    for k, (src, name) in enumerate(zip(srcs, names), 1):
        dst = cdir / f"{k:02d}_{safe_stem(name)}{Path(name).suffix.lower() or Path(src).suffix.lower()}"
        shutil.move(str(src), dst)
        clips.append(dst)
    d.mkdir()
    set_meta(d, created=now(), video=str(video), clips=[str(c) for c in clips], source_name=f"{len(clips)} clips",
             status="draft", stage="transcribing", duration=round(sum(i["duration"] for i in infos), 2))
    threading.Thread(target=transcribe, args=(d.name, d, video, clips), daemon=True).start()
    return {"project": d.name, "clips": len(clips)}, 200


def imessage_videos(limit=16, days=45):
    """His newest video attachments in Messages (he sends clips to himself)."""
    if not MESSAGES.exists():
        return []
    cut = time.time() - days * 86400
    found = []
    try:
        for root, dirs, files in os.walk(MESSAGES):
            for f in files:
                if Path(f).suffix.lower() in VIDEO_EXT:
                    p = Path(root) / f
                    try:
                        st = p.stat()
                    except OSError:
                        continue
                    if st.st_mtime >= cut and st.st_size > 200_000:
                        found.append((st.st_mtime, p, st.st_size))
    except PermissionError:
        return []
    found.sort(reverse=True)
    return [{"path": str(p), "name": p.name, "date": time.strftime("%b %d, %H:%M", time.localtime(t)),
             "mb": round(sz / 1e6, 1), "thumb": "/api/vthumb?p=" + quote(str(p))} for t, p, sz in found[:limit]]


# ---------- the free path: build the edl from a recipe ----------
FIELD_LABELS = {"hook": ("Hook", "5 to 9 words, the strongest true promise. It types itself at the start."),
                "sub": ("Sub line", "Optional. A short line under the hook, shown in brackets.")}


def recipe_fields(recipe):
    keys = []
    for k in re.findall(r"\{(\w+)\}", json.dumps(recipe.get("beats", []), ensure_ascii=False)):
        if k not in keys:
            keys.append(k)
    optional = set(recipe.get("optional", [])) | {"sub"}
    return [{"key": k, "label": FIELD_LABELS.get(k, (k.capitalize(), ""))[0], "hint": FIELD_LABELS.get(k, ("", ""))[1],
             "optional": k in optional} for k in keys]


def resolve_time(v, first, last):
    if isinstance(v, (int, float)):
        return float(v)
    m = re.fullmatch(r"\s*<\s*(first|last) word\s*(?:([+-])\s*([\d.]+))?\s*>\s*", str(v))
    if not m:
        raise ValueError(f"the recipe has a time the app can't read: {v}")
    t = first if m.group(1) == "first" else last
    if m.group(2):
        t += float(m.group(3)) * (1 if m.group(2) == "+" else -1)
    return round(t, 3)


def fill_html(h, fields):
    """A recipe beat's html with his words in: {hook} etc. escaped for HTML; an empty optional field drops the
    element that holds it."""
    for k, val in fields.items():
        if not val:
            h = re.sub(r"<(\w+)\b[^>]*>[^<]*\{" + k + r"\}[^<]*</\1>", "", h)
        h = h.replace("{" + k + "}", htmllib.escape(val, quote=True))
    return h


def build_edl(recipe, words, fields, emph_at):
    """The whole speech kept (pauses over max_pause trimmed by the renderer), the recipe's beats and sound."""
    ws = [w for w in words["words"] if w["w"].strip()]
    first, last = ws[0]["s"], ws[-1]["e"]
    end = min(words["duration"], last)
    edl = {"keep": [[round(first, 3), round(end, 3)]]}
    for k, v in recipe.items():
        if k not in ("_about", "beats", "sfx", "music", "claude", "optional", "keep"):
            edl[k] = v
    fields = {**{f["key"]: "" for f in recipe_fields(recipe)}, **fields}   # a field he never typed counts as empty
    beats = []
    for b in recipe.get("beats", []):
        nb = dict(b)
        nb["start"] = max(first, resolve_time(b.get("start", "<first word>"), first, last))
        nb["end"] = min(end, resolve_time(b.get("end", "<last word>"), first, last))
        nb["html"] = fill_html(b.get("html", ""), fields)
        if nb["end"] - nb["start"] >= 0.2:
            beats.append(nb)
    edl["beats"] = beats
    sfx = []
    for c in recipe.get("sfx", []):
        nc = dict(c)
        if "at" in nc:
            nc["at"] = resolve_time(nc["at"], first, last)
        sfx.append(nc)
    if sfx:
        edl["sfx"] = sfx
    if recipe.get("music") and recipe["music"].get("file"):
        edl["music"] = recipe["music"]
    if emph_at:
        edl["emph_at"] = sorted(round(float(t), 3) for t in emph_at)
    return edl


def last_word_clipped(d, report):
    """check reported a near-cut word mismatch on the reel's final word."""
    r = read_json(d / "render.json", {})
    words = read_json(d / "words.json", {})["words"]
    keep = r["keep"]
    kept = [w for w in words if w["w"].strip() and any(s <= w["s"] and w["e"] <= e + 0.02 for s, e in keep)]
    if not kept:
        return False
    lastw = norm(kept[-1]["w"])
    for p in report.get("problems", []):
        if p.get("type") != "words" or not p.get("near_cut"):
            continue
        if lastw and lastw in [norm(x) for x in (p.get("expected") or "").split()]:
            return True
        if p.get("at", 0) >= r["duration"] - 1.2 and p.get("expected"):
            return True
    return False


def widen_last_keep(d):
    """The fix from Oct 20 2026 ("pensez-y"): start the last kept part a little earlier, end it after the word,
    and stop the snap from moving it back. Uses the ranges the renderer actually played."""
    r = read_json(d / "render.json", {})
    w = read_json(d / "words.json", {})
    keep = [list(x) for x in r["keep"]]
    s, e = keep[-1]
    inside = [x for x in w["words"] if x["w"].strip() and s - 0.3 <= x["s"] < e]
    lastw = inside[-1] if inside else None
    prev_end = keep[-2][1] if len(keep) > 1 else 0.0
    ns = max(prev_end + 0.02, min(s, lastw["s"] if lastw else s) - 0.13)
    ne = min(w["duration"], max(e, (lastw["e"] if lastw else e) + 0.06))
    keep[-1] = [round(ns, 3), round(ne, 3)]
    edl = load_json(d / "edl.json")
    edl["keep"], edl["snap"] = keep, False
    write_json(d / "edl.json", edl, indent=2)
    return keep[-1]


def cutout_result(d, files=None):
    """check/cutout.json from `reel cutcheck` (None when it hasn't run): cutout shots, flagged frames, the sheet"""
    c = read_json(d / "check" / "cutout.json", None) if (d / "check" / "cutout.json").exists() else None
    if not c:
        return None
    sheet = Path(c["sheet"]) if c.get("sheet") else None
    return {"shots": c.get("shots", 0), "flagged": c.get("flagged", []),
            "sheet": (files(sheet) if files else str(sheet)) if sheet and sheet.exists() else None}


def overlap_result(d):
    """check/overlaps.json from `reel overlapcheck` (None when it hasn't run): every pair of things overlapping on screen"""
    p = d / "check" / "overlaps.json"
    if not p.exists():
        return None
    rows = read_json(p, [])
    return {"count": len(rows), "first": rows[0] if rows else None}


def render_steps(pid, d, steps, job):
    """steps: "draft", "final" (each runs reel render), "check" (reel check + the clipped-last-word fix + the cutout check)."""
    try:
        take_render(job)
    except InterruptedError:
        finish(job, False, "cancelled")
        return
    try:
        for step in steps:
            if job.get("cancel"):
                raise InterruptedError
            if step in ("draft", "final"):
                job.update(step=step, pct=0)

                def prog(line, job=job):
                    m = re.search(r"(\d+)s / (\d+)s", line)
                    if m:
                        job["pct"] = round(100 * int(m.group(1)) / max(1, int(m.group(2))))
                    elif "pass 2" in line:
                        job["pct"] = max(job["pct"], 4)
                code = run_logged(job, [REEL, "render", d / "edl.json"] + (["--draft"] if step == "draft" else []), on_line=prog)
                if code:
                    raise RuntimeError(f"the {step} render failed")
                job[step] = str(render_out(d) or "")
            elif step == "check":
                job.update(step="check", pct=0)
                if run_logged(job, [REEL, "check", d / "edl.json"]):
                    raise RuntimeError("the self-check failed")
                rep = read_json(d / "check" / "report.json", {})
                if last_word_clipped(d, rep) and not job.get("fixed"):
                    job.update(step="fix", fixed=True)
                    rng = widen_last_keep(d)
                    log(job, f"the last word sounded clipped: widened the last part to {rng[0]:.2f}-{rng[1]:.2f}s, rendering again")
                    if run_logged(job, [REEL, "render", d / "edl.json"]):
                        raise RuntimeError("the fixed render failed")
                    job["final"] = str(render_out(d) or "")
                    run_logged(job, [REEL, "check", d / "edl.json"])
                    rep = read_json(d / "check" / "report.json", {})
                    job["still_clipped"] = last_word_clipped(d, rep)
                # his rule (Nov 8 2026): a reel that draws his cutout over graphics gets every cutout frame checked for
                # glitches (pieces of the room flashing in, bites, blinking hands); the result shows on the reel's page
                job.update(step="cutout", pct=0)
                run_logged(job, [REEL, "cutcheck", d])
                # his rule (Nov 19 2026): nothing that isn't meant to overlap may overlap (labels, bars, dials, pills, cards, captions)
                job.update(step="overlap", pct=0)
                run_logged(job, [REEL, "overlapcheck", d])
                job["check"] = {"word_match": rep.get("word_match"), "problems": rep.get("problems", []),
                                "duration": rep.get("duration"), "cutout": cutout_result(d), "overlaps": overlap_result(d)}
        set_meta(d, stage="edit", built_hash=sha(d / "edl.json") if job.get("free") else meta(d).get("built_hash"))
        finish(job, True)
    except InterruptedError:
        finish(job, False, "cancelled")
    except RuntimeError as e:
        last = next((l for l in reversed(job["lines"]) if l.startswith("error")), "")
        finish(job, False, f"{e}. {last.replace('error: ', '')}".strip())
    finally:
        RENDER.release()


# ---------- the Claude path: one ready-made request ----------
def taste_rules():
    return ("Montserrat everywhere (Didot italic only for the big caption word in windows and night); no edges on letters "
            "(no outline, stroke or shadow); no em-dashes anywhere, on screen or in what you write; plain words; captions in "
            "French as he says them, US money terms kept as he says them.")


def claude_request(d, look, fields, emph_words):
    e = entry(look) or {"id": look, "pack": look, "name": look, "kind": "pack"}
    pack = e.get("pack", look)
    words = read_json(d / "words.json", {})
    transcript = (d / "transcript.txt").read_text() if (d / "transcript.txt").exists() else ""
    hook = fields.get("hook", "")
    recipe = RECIPES / f"{e['id']}.json"
    paths = [SKILLS / "capcut" / "SKILL.md", SKILL_DIR / "taste.md", STYLE_DIR / "styles" / pack / "style.md"]
    if e.get("kind") == "recipe" and recipe.exists():
        paths.append(recipe)
    big = ", ".join(emph_words) if emph_words else "your call"
    copy = (f"Edit my reel in {e['id']} with capcut. Footage: {words.get('video', source_video(d))}, already transcribed in {d}. "
            f"Hook: \"{hook or 'write one'}\"" + (f" / sub: \"{fields['sub']}\"" if fields.get("sub") else "") +
            f". Big words: {big}. I picked the look in the Reel app, so skip the storyboard; I'll open it in the Studio after.")
    prompt = f"""This request comes from the creator's Reel app on his Mac. Use the capcut skill to edit this reel from start to finish, without asking him anything.

Look: "{e.get('name', look)}" ({e['id']}, {e.get('kind', 'pack')} on the {pack} pack). He already picked it in the app, so skip the storyboard.
Reel folder (you are in it): {d}
Footage: {words.get('video', source_video(d))}. It is already transcribed: words.json and transcript.txt are here, don't transcribe again.
Hook draft: "{hook or 'none: write the hook yourself'}\"""" + (f"\nSub line: \"{fields['sub']}\"" if fields.get("sub") else "") + f"""
Big caption words he picked: {big}.

Read these first, in full: {', '.join(str(p) for p in paths)}.
His rules: {taste_rules()}

Do the capcut flow for one finished reel: story plan, cuts (reel mistakes), the beats in this look, sound cues, the music bed the
director's way (generated locally with music gen when the pack has a Sound section; never render while it runs), edl.json,
then `reel render --draft`, `reel render` (final), `reel check`, `reel overlapcheck .` (nothing that isn't meant to overlap may
overlap: move every flagged element, render again, until it says clean) and `reel cutcheck .` (his cutout over graphics: read
check/cutout.jpg and look at his head, hands and shoulders at full size; fix real glitches inside this reel, e.g. that beat's layout
or the cut, and render again; if only the edge cleaner could fix one, say so in your last lines). Fix real problems and render again. Don't open the Studio and
don't send anything: the app opens the Studio when you finish. Only write inside this reel folder: no changes to the skills,
taste.md or menu.json (the app adds the reel to the menu when he validates it).
End with three short lines: the style and why, what you cut, the bed.

TRANSCRIPT
{transcript}"""
    return prompt, copy


def claude_cmd(prompt):
    allowed = [f"Bash({p}/*)" for p in ("~/.claude/skills", str(SKILLS))] + [
        "Bash(ffprobe *)", "Bash(ffmpeg *)", "Bash(ls *)", "Bash(cat *)", "Bash(head *)", "Bash(mkdir *)", "Bash(cp *)",
        "Read", "Write", "Edit", "Glob", "Grep", "Skill"]
    return [CLAUDE, "-p", prompt, "--output-format", "stream-json", "--verbose", "--no-session-persistence",
            "--tools", "Bash,Read,Write,Edit,Glob,Grep,Skill", "--allowedTools", *allowed,
            "--permission-mode", "acceptEdits", "--add-dir", str(SKILLS), "--add-dir", str(FINALS.parent)]


def claude_env():
    """His own login for `claude -p`: drop what a parent Claude session leaves in the environment (its session ids and
    host auth), or the child looks for that session's login and says it isn't logged in."""
    return {k: v for k, v in os.environ.items()
            if not (k.startswith("CLAUDE_CODE_") or k.startswith("CLAUDE_AGENT_SDK") or k in
                    ("CLAUDECODE", "CLAUDE_PID", "CLAUDE_EFFORT", "CLAUDE_PREVIEW_CLASSIFIER_FLOOR", "ANTHROPIC_BASE_URL"))}


def run_claude(pid, d, prompt):
    job = new_job(pid, "claude", step="waiting")
    try:
        take_render(job)
    except InterruptedError:
        finish(job, False, "cancelled")
        return
    logf = STATE / "logs" / f"{d.name}-{time.strftime('%Y%m%d_%H%M%S')}.jsonl"
    job.update(step="claude", log=str(logf))
    try:
        with open(logf, "w") as lf:
            try:
                p = subprocess.Popen(claude_cmd(prompt), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                     cwd=d, start_new_session=True, stdin=subprocess.DEVNULL, env=claude_env())
            except FileNotFoundError:
                finish(job, False, "the claude command isn't installed on this Mac: use Copy request instead")
                return
            job["proc"] = p
            result = None
            for line in p.stdout:
                lf.write(line)
                lf.flush()
                try:
                    ev = json.loads(line)
                except ValueError:
                    log(job, line)
                    continue
                if ev.get("type") == "assistant":
                    for c in ev.get("message", {}).get("content", []):
                        if c.get("type") == "text" and c["text"].strip():
                            log(job, "Claude: " + c["text"].strip().replace("\n", " ")[:300])
                        elif c.get("type") == "tool_use":
                            i = c.get("input", {})
                            what = i.get("command") or i.get("file_path") or i.get("pattern") or i.get("skill") or ""
                            log(job, f"{c['name']}: {str(what)[:200]}")
                            if "reel render" in str(what) or "/reel render" in str(what):
                                job["step"] = "rendering"
                elif ev.get("type") == "result":
                    result = ev
            code = p.wait()
            job.pop("proc", None)
        if result:
            job["cost"] = result.get("total_cost_usd")
            job["summary"] = (result.get("result") or "").strip()
            job["turns"] = result.get("num_turns")
        if job.get("cancel"):
            finish(job, False, "cancelled")
        elif code or not result or result.get("is_error"):
            finish(job, False, (result or {}).get("result") or "Claude stopped before the end (see the log)")
        elif not (d / "render.json").exists() or not (d / "edl.json").exists():
            finish(job, False, "Claude finished without rendering the reel. " + job.get("summary", "")[:300])
        else:
            set_meta(d, stage="edit")
            finish(job, True)
    finally:
        RENDER.release()


# ---------- validate: final, Final Reels, the menu ----------
def recipe_from(d, edl, fields, look_e):
    """A new recipe from this reel: its style and settings, the beats as templates (times relative to the first
    word, the hook and sub as {fields}), sound rules. Free only when the beats are the free recipe's own."""
    words = read_json(d / "words.json", {})["words"]
    first = next(w["s"] for w in words if w["w"].strip())
    rel = lambda t: f"<first word + {round(float(t) - first, 2)}>"
    free = False
    if look_e and is_free(look_e):   # still the free recipe's own beats with his words in (nothing designed on top)
        base = [fill_html(b.get("html", ""), fields) for b in load_json(RECIPES / f"{look_e['id']}.json").get("beats", [])]
        free = all(b.get("html", "") in base for b in edl.get("beats", []))
    beats = []
    for b in edl.get("beats", []):
        nb = {k: v for k, v in b.items() if k not in ("todo",)}
        h = b.get("html", "")
        for k, v in fields.items():
            if v:
                h = h.replace(htmllib.escape(v, quote=True), "{" + k + "}").replace(v, "{" + k + "}")
        nb.update(html=h, start=rel(b["start"]), end=rel(b["end"]))
        beats.append(nb)
    rec = {k: v for k, v in edl.items() if k not in ("keep", "beats", "sfx", "music", "fix", "emph_at", "plain_at",
                                                      "emphasis", "output", "snap")}
    rec["beats"] = beats
    rec["sfx"] = [{**c, "at": rel(c["at"])} for c in edl.get("sfx", []) if "at" in c]
    rec["music"] = ({"level": edl["music"].get("level", -11), "duck": edl["music"].get("duck", True),
                     "_note": "a bed is generated per reel from the pack's Sound section"} if edl.get("music") else None)
    rec["claude"] = False if free else True
    return rec


def validate_reel(pid, d, q):
    out = final_out(d)
    if not out:
        return {"error": "render the final reel first (Render final in the Studio, or Render here)"}, 409
    FINALS.mkdir(parents=True, exist_ok=True)
    dst = FINALS / out.name
    if not dst.exists() or dst.stat().st_mtime < out.stat().st_mtime or dst.stat().st_size != out.stat().st_size:
        shutil.copy2(out, dst)
    m = meta(d)
    look = q.get("look") or look_of(d, m)
    edl = read_json(d / "edl.json", {})
    with LOCK:
        mn = menu()
        e = next((x for x in mn["entries"] if x["id"] == look), None)
        added = None
        if q.get("as") == "recipe":
            name = (q.get("name") or "").strip()
            if not name:
                return {"error": "give the new look a name"}, 400
            rid = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "recipe"
            base = rid
            n = 2
            while any(x["id"] == rid for x in mn["entries"]) or (RECIPES / f"{rid}.json").exists():
                rid = f"{base}-{n}"
                n += 1
            rec = recipe_from(d, edl, m.get("fields", {}), e)
            rec["_about"] = (f"Recipe from his validated reel {out.stem} ({time.strftime('%b %d %Y')}), saved in the Reel app. "
                             f"Use: {(q.get('use') or '').strip() or name}")
            RECIPES.mkdir(parents=True, exist_ok=True)
            write_json(RECIPES / f"{rid}.json", rec)
            pack = (e or {}).get("pack") or edl.get("style") or "franck"
            new = {"id": rid, "kind": "recipe", "pack": pack, "name": name,
                   "use": (q.get("use") or "").strip() or f"Variation of {(e or {}).get('name', pack)} from {out.stem}.",
                   "added": time.strftime("%Y-%m-%d"), "inspo": list((e or {}).get("inspo", [])), "finals": [out.name]}
            if rec["claude"] is False:
                new["claude"] = False
            idx = mn["entries"].index(e) + 1 if e in mn["entries"] else len(mn["entries"])
            mn["entries"].insert(idx, new)
            added = {"id": rid, "name": name, "kind": "recipe"}
            look = rid
        else:
            if not e:
                return {"error": f"the look '{look}' isn't in the style menu; save it as a new look instead"}, 400
            if out.name not in e.setdefault("finals", []):
                e["finals"].append(out.name)
            added = {"id": e["id"], "name": e["name"], "kind": e["kind"]}
        mn["pending_web_publish"] = True
        write_json(MENU, mn)
    set_meta(d, status="final", validated=now(), look=look, final=str(dst))
    web = (FINALS.parent / "Style Menu" / "style-menu-web.html")
    r = subprocess.run([STYLE, "menu", "--web", web], capture_output=True, text=True)
    return {"ok": True, "final": str(dst), "look": added, "menu": r.returncode == 0,
            "menu_page": str(FINALS.parent / "Style Menu" / "index.html"), "web_file": str(web),
            "menu_error": None if r.returncode == 0 else (r.stderr or r.stdout)[-300:]}, 200


# ---------- the Studio, inside the app ----------
STUDIO_LOCK = threading.Lock()


def studio_for(pid):
    """One Studio per reel: the page fires several requests at once, and each Studio makes its own preview copy."""
    d = pdir(pid)
    key = (sha(d / "words.json"),)
    with STUDIO_LOCK:
        cur = STUDIOS.get(pid)
        if cur and cur[0] == key:
            return cur[1]
        return _new_studio(pid, d, key)


def _new_studio(pid, d, key):
    busy = lambda: ("The Reel app is rendering another reel right now. Render here when it's done."
                    if RENDER.locked() else None)
    s = make_studio(d / "edl.json", base=f"/studio/{quote(pid)}/", guard=busy)
    STUDIOS[pid] = (key, s)
    return s


STUDIO_BAR = """<style>.appbar{display:flex;gap:8px;align-items:center;margin-right:6px}.appbar a{color:var(--text);text-decoration:none;
border:1px solid var(--line);border-radius:8px;padding:6px 11px;background:var(--panel2);font-weight:600;white-space:nowrap}
.appbar a.v{background:var(--ok);color:#0c1a12;border-color:var(--ok)}</style>
<span class="appbar"><a href="/#/p/__PID__" title="Back to the Reel app">&#8249; Reel app</a>
<a class="v" href="/#/p/__PID__/validate" title="Happy with it? Mark it final and add it to the style menu">Validate</a></span>"""


# ---------- HTTP ----------
def body_json(raw):
    try:
        return json.loads(raw or b"{}")
    except ValueError:
        return {}


class App(Handler):
    server_version = "ReelApp/" + VERSION

    def do_GET(self):
        try:
            self.route_get(urlparse(self.path))
        except KeyError:
            self.json({"error": "no such project"}, 404)
        except BrokenPipeError:
            pass

    do_HEAD = do_GET

    def do_POST(self):
        try:
            self.route_post(urlparse(self.path))
        except KeyError:
            self.json({"error": "no such project"}, 404)
        except BrokenPipeError:
            pass

    def body(self):
        n = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(n) if n else b""

    # ----- GET -----
    def route_get(self, u):
        path, q = u.path, parse_qs(u.query)
        if path in ("/", "/index.html"):
            return self.send(200, (TEMPLATES / "app.html").read_text().replace("__VERSION__", VERSION), "text/html; charset=utf-8")
        if path == "/favicon.ico":
            return self.send(204)
        if path.startswith("/fonts/"):
            f = (FONTS / Path(unquote(path[7:])).name)
            return self.serve_file(f) if f.exists() else self.send(404)
        if path == "/api/ping":
            return self.json({"app": "reel", "version": VERSION})
        if path == "/api/version":
            installed = re.search(r'^VERSION = "([^"]+)"', Path(__file__).read_text(), re.M)
            return self.json({"running": VERSION, "installed": installed.group(1) if installed else VERSION,
                              "busy": any(j.get("running") for j in JOBS.values()) or RENDER.locked()})
        if path == "/api/projects":
            ds = project_dirs()
            items = sorted((summary(pid, d) for pid, d in ds.items()), key=lambda x: -x["mtime"])
            return self.json({"projects": items, "records": str(RECORDS)})
        if path == "/api/imessage":
            return self.json({"videos": imessage_videos()})
        if path == "/api/menu":
            return self.json(menu_payload())
        m = re.match(r"/api/thumb/(.+)$", path)
        if m:
            t = thumb(unquote(m.group(1)))
            return self.serve_file(t) if t else self.send(404)
        if path == "/api/vthumb":
            p = Path(q.get("p", [""])[0]).expanduser().resolve()
            if not p.is_file() or HOME not in p.parents:
                return self.send(404)
            out = STATE / "thumbs" / ("v_" + hashlib.sha1(str(p).encode()).hexdigest()[:12] + ".jpg")
            if not out.exists():
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", str(p), "-frames:v", "1",
                                "-vf", "scale=240:-2", "-q:v", "5", str(out)], capture_output=True)
            return self.serve_file(out) if out.exists() else self.send(404)
        m = re.match(r"/api/mthumb/([\w.\-]+)$", path)
        if m:
            f = STATE / "menu-thumbs" / m.group(1)
            return self.serve_file(f) if f.exists() else self.send(404)
        m = re.match(r"/api/sheet/([\w\-]+)$", path)
        if m:
            f = STYLE_DIR / "styles" / m.group(1) / "preview.jpg"
            return self.serve_file(f) if f.exists() else self.send(404)
        m = re.match(r"/api/refvideo/([\w\-]+)$", path)
        if m:
            v = stylemenu.ref_video(STYLE_DIR / "refs" / m.group(1))
            return self.serve_file(v) if v else self.send(404)
        m = re.match(r"/api/final/(.+)$", path)
        if m:
            f = FINALS / Path(unquote(m.group(1))).name
            return self.serve_file(f) if f.exists() else self.send(404)
        if path == "/api/file":
            f = Path(q.get("p", [""])[0]).expanduser().resolve()
            if not f.is_file() or HOME not in f.parents:
                return self.send(404, "not found")
            return self.serve_file(f)
        m = re.match(r"/api/project/([^/]+)$", path)
        if m:
            pid = unquote(m.group(1))
            return self.json(project_payload(pid, pdir(pid)))
        m = re.match(r"/api/project/([^/]+)/request$", path)
        if m:
            pid = unquote(m.group(1))
            d = pdir(pid)
            look = q.get("look", [""])[0]
            fields = json.loads(q.get("fields", ["{}"])[0])
            prompt, copy = claude_request(d, look, {k: no_dashes(v) for k, v in fields.items()}, json.loads(q.get("emph", ["[]"])[0]))
            return self.json({"prompt": prompt, "copy": copy})
        m = re.match(r"/studio/([^/]+)(/.*)?$", path)
        if m:
            pid, rest = unquote(m.group(1)), m.group(2)
            d = pdir(pid)
            if rest is None:
                return self.send(302, "", extra={"Location": f"/studio/{quote(pid)}/"})
            if not ((d / "render.json").exists() and (d / "edl.json").exists()):
                return self.send(302, "", extra={"Location": f"/#/p/{quote(pid)}"})
            if rest in ("/", "/index.html"):
                page = (TEMPLATES / "review.html").read_text()
                page = page.replace('<h1 id="title">', STUDIO_BAR.replace("__PID__", quote(pid)) + '<h1 id="title">', 1)
                return self.send(200, page, "text/html; charset=utf-8")
            return studio_for(pid).get(self, rest)
        self.send(404, "not found")

    # ----- POST -----
    def route_post(self, u):
        path, q = u.path, parse_qs(u.query)
        if path == "/api/upload":
            name = Path(unquote(q.get("name", ["video.mp4"])[0])).name
            if Path(name).suffix.lower() not in VIDEO_EXT:
                self.drain()
                return self.json({"error": f"{name} isn't a video file (mp4, mov, m4v...)"}, 400)
            tmp = STATE / "incoming" / f"{uuid.uuid4().hex[:8]}_{safe_stem(name)}{Path(name).suffix.lower()}"
            n = int(self.headers.get("Content-Length", 0))
            with open(tmp, "wb") as f:
                while n > 0:
                    chunk = self.rfile.read(min(n, 1 << 20))
                    if not chunk:
                        break
                    f.write(chunk)
                    n -= len(chunk)
            res, code = start_project(tmp, name, q.get("mode", [None])[0], move=True)
            return self.json(res, code)
        if path == "/api/stage-clip":   # one of several clips, held until /api/new-takes gathers them
            name = Path(unquote(q.get("name", ["video.mp4"])[0])).name
            if Path(name).suffix.lower() not in VIDEO_EXT:
                self.drain()
                return self.json({"error": f"{name} isn't a video file (mp4, mov, m4v...)"}, 400)
            tmp = STATE / "incoming" / f"{uuid.uuid4().hex[:8]}_{safe_stem(name)}{Path(name).suffix.lower()}"
            n = int(self.headers.get("Content-Length", 0))
            with open(tmp, "wb") as f:
                while n > 0:
                    chunk = self.rfile.read(min(n, 1 << 20))
                    if not chunk:
                        break
                    f.write(chunk)
                    n -= len(chunk)
            return self.json({"incoming": tmp.name, "name": name})
        if path == "/api/new-takes":    # several clips -> one reel, joined in the order given
            b = body_json(self.body())
            items = b.get("clips") or []
            srcs = [STATE / "incoming" / Path(c.get("incoming", "")).name for c in items]
            if len(srcs) < 2:
                return self.json({"error": "send at least two clips"}, 400)
            if not all(s_.is_file() for s_ in srcs):
                return self.json({"error": "a clip went missing, add them again"}, 400)
            res, code = start_takes(srcs, [c.get("name") or s_.name for c, s_ in zip(items, srcs)])
            return self.json(res, code)
        if path == "/api/resolve":   # the answer to "this project already exists": open it, or a fresh copy
            b = body_json(self.body())
            tmp = STATE / "incoming" / Path(b.get("incoming", "")).name
            src = tmp if b.get("incoming") and tmp.exists() else Path(b.get("path", "")).expanduser()
            if not src.is_file():
                return self.json({"error": "that file is gone, add it again"}, 400)
            res, code = start_project(src, b.get("name") or src.name, b.get("mode") or "new", move=src.parent == STATE / "incoming")
            return self.json(res, code)
        if path == "/api/new-from-path":
            b = body_json(self.body())
            raw = (b.get("path") or "").strip().strip("'\"")
            p = Path(raw.replace("\\ ", " ")).expanduser()
            if not raw or not p.is_file():
                return self.json({"error": "no video at that path"}, 400)
            if p.suffix.lower() not in VIDEO_EXT:
                return self.json({"error": f"{p.name} isn't a video file (mp4, mov, m4v...)"}, 400)
            try:
                res, code = start_project(p, p.name, b.get("mode"))
            except PermissionError:
                return self.json({"error": "macOS won't let the app read that folder. Drag the video onto the page instead."}, 403)
            return self.json(res, code)
        if path == "/api/open-external":
            b = body_json(self.body())
            d = Path(b.get("edl", "")).expanduser().resolve().parent
            if not (d / "edl.json").exists():
                return self.json({"error": "no edl.json there"}, 400)
            pid = d.name if d.parent == RECORDS.resolve() else "x-" + hashlib.sha1(str(d).encode()).hexdigest()[:8]
            if pid.startswith("x-"):
                with LOCK:
                    ext = external()
                    ext[pid] = str(d)
                    write_json(EXTERNAL_P, ext)
            port = self.server.server_address[1]
            return self.json({"url": f"http://localhost:{port}/studio/{quote(pid)}/", "project": pid})
        if path == "/api/restart":
            if any(j.get("running") for j in JOBS.values()) or RENDER.locked():
                return self.json({"error": "something is still running; restart when it's done"}, 409)
            self.json({"ok": True})
            threading.Timer(0.4, restart).start()
            return
        if path == "/api/reveal":
            b = body_json(self.body())
            p = Path(b.get("path", "")).expanduser().resolve()
            if p.exists() and HOME in p.parents:
                subprocess.run(["open", "-R", str(p)])
            return self.json({"ok": True})
        m = re.match(r"/api/project/([^/]+)/(\w+)$", path)
        if m:
            pid, act = unquote(m.group(1)), m.group(2)
            return self.project_action(pid, pdir(pid), act, self.body())
        m = re.match(r"/studio/([^/]+)(/.*)$", path)
        if m:
            pid, rest = unquote(m.group(1)), m.group(2)
            pdir(pid)
            return studio_for(pid).post(self, rest, self.body())
        self.send(404, "not found")

    def drain(self):
        n = int(self.headers.get("Content-Length", 0))
        while n > 0:
            c = self.rfile.read(min(n, 1 << 20))
            if not c:
                break
            n -= len(c)

    def project_action(self, pid, d, act, raw):
        b = body_json(raw)
        job = JOBS.get(pid)
        running = job and job.get("running")
        if act == "retry":
            if running:
                return self.json({"error": "already working on it"}, 409)
            v = source_video(d)
            if not v:
                return self.json({"error": "the video for this project is gone"}, 400)
            threading.Thread(target=transcribe, args=(pid, d, v), daemon=True).start()
            return self.json({"ok": True})
        if act == "cancel":
            if job and job.get("running"):
                job["cancel"] = True
                p = job.get("proc")
                if p:
                    try:
                        os.killpg(p.pid, signal.SIGTERM)
                    except (ProcessLookupError, PermissionError):
                        pass
            return self.json({"ok": True})
        if act == "look":
            set_meta(d, look=b.get("look"))
            return self.json({"ok": True})
        if act == "storyboard":
            if running:
                return self.json({"error": "wait for the current job to finish"}, 409)
            sj = new_job(pid, "storyboard", step="drawing")

            def go():
                cmd = [STORYBOARD, d]
                if b.get("hook"):
                    cmd += ["--hook", no_dashes(b["hook"])]
                code = run_logged(sj, cmd)
                finish(sj, code == 0 and (d / "storyboard.jpg").exists(), None if code == 0 else (sj["lines"][-1:] or ["failed"])[0])
            threading.Thread(target=go, daemon=True).start()
            return self.json({"ok": True})
        if act in ("build", "claude", "render"):
            if running:
                return self.json({"error": "this reel is already being worked on"}, 409)
            if not (d / "words.json").exists():
                return self.json({"error": "the transcript isn't ready yet"}, 409)
        if act == "build":   # the free path
            look = b.get("look")
            e = entry(look)
            if not is_free(e):
                return self.json({"error": "that look needs Claude: use Design it with Claude"}, 400)
            recipe = load_json(RECIPES / f"{look}.json")
            fields = {f["key"]: no_dashes((b.get("fields") or {}).get(f["key"]) or "") for f in recipe_fields(recipe)}
            for f in recipe_fields(recipe):
                if not f["optional"] and not fields.get(f["key"]):
                    return self.json({"error": f"type the {f['label'].lower()} first"}, 400)
            m = meta(d)
            if (d / "edl.json").exists() and sha(d / "edl.json") != m.get("built_hash") and not b.get("force"):
                return self.json({"confirm": "This reel has an edit already (from the Studio or Claude). Rendering from the recipe "
                                             "replaces it. The current one is kept in backups/."}, 409)
            edl = build_edl(recipe, read_json(d / "words.json"), fields, b.get("emph_at") or [])
            err = validate_edl(edl)
            if err:
                return self.json({"error": err}, 400)
            if (d / "edl.json").exists():
                (d / "backups").mkdir(exist_ok=True)
                shutil.copy2(d / "edl.json", d / "backups" / f"edl_{time.strftime('%Y%m%d_%H%M%S')}_before_app.json")
            write_json(d / "edl.json", edl, indent=2)
            set_meta(d, look=look, fields=fields, emph_at=edl.get("emph_at", []), built_hash=sha(d / "edl.json"), stage="rendering")
            rj = new_job(pid, "render", free=True, step="waiting")
            threading.Thread(target=render_steps, args=(pid, d, ["draft", "final", "check"], rj), daemon=True).start()
            return self.json({"ok": True})
        if act == "render":   # render the current edl again (final + check)
            if not (d / "edl.json").exists():
                return self.json({"error": "there's no edit to render yet"}, 409)
            rj = new_job(pid, "render", step="waiting")
            threading.Thread(target=render_steps, args=(pid, d, b.get("steps") or ["final", "check"], rj), daemon=True).start()
            return self.json({"ok": True})
        if act == "claude":
            look = b.get("look")
            if not entry(look):
                return self.json({"error": "pick a look first"}, 400)
            fields = {k: no_dashes(v) for k, v in (b.get("fields") or {}).items()}
            prompt, _ = claude_request(d, look, fields, b.get("emph") or [])
            set_meta(d, look=look, fields=fields, stage="claude")
            threading.Thread(target=run_claude, args=(pid, d, prompt), daemon=True).start()
            return self.json({"ok": True})
        if act == "validate":
            res, code = validate_reel(pid, d, b)
            return self.json(res, code)
        if act == "reopen":   # back to draft (he wants to change a validated reel)
            set_meta(d, status="draft")
            return self.json({"ok": True})
        self.json({"error": "unknown action"}, 404)


def menu_payload():
    mn = menu()
    thumbs = STATE / "menu-thumbs"
    out = []
    for e in mn.get("entries", []):
        pack = e.get("pack", e["id"])
        sheet = stylemenu.sheet_thumb(pack, thumbs)
        strip = None
        if e.get("kind") == "recipe" and e.get("finals") and (FINALS / e["finals"][0]).exists():
            src, so = FINALS / e["finals"][0], thumbs / f"strip_{e['id']}.jpg"
            if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
                stylemenu.ff(["-i", str(src), "-vf", "select='eq(n\\,18)+eq(n\\,60)+eq(n\\,180)+eq(n\\,360)',scale=220:-2,tile=4x1:padding=6:color=0x151518",
                              "-fps_mode", "vfr", "-frames:v", "1", "-q:v", "4", str(so)])
            strip = so if so.exists() else None
        inspo = []
        for r in e.get("inspo", []):
            rd = STYLE_DIR / "refs" / r
            if not rd.exists():
                continue
            info, t = stylemenu.ref_info(rd), stylemenu.thumb_ref(r, thumbs)
            inspo.append({"name": r, "by": info.get("by") or r, "title": (info.get("title") or "")[:70], "url": info.get("url", ""),
                          "thumb": f"/api/mthumb/{t.name}" if t else None,
                          "video": f"/api/refvideo/{r}" if stylemenu.ref_video(rd) else None,
                          "land": (info.get("w") or 0) > (info.get("h") or 1)})
        finals = []
        for f in e.get("finals", []):
            p = FINALS / f
            if p.exists():
                t = stylemenu.thumb_file(p, thumbs / f"final_{p.stem}.jpg")
                finals.append({"name": p.stem.replace("_reel", ""), "video": f"/api/final/{quote(f)}",
                               "thumb": f"/api/mthumb/{t.name}" if t else None})
        rec = read_json(RECIPES / f"{e['id']}.json") if e.get("kind") == "recipe" else None
        out.append({"id": e["id"], "kind": e.get("kind"), "pack": pack, "name": e.get("name", e["id"]),
                    "use": e.get("use") or stylemenu.desc_of(pack), "added": e.get("added"), "status": e.get("status"),
                    "free": is_free(e), "fields": recipe_fields(rec) if rec and is_free(e) else [],
                    "about": (rec or {}).get("_about", ""),
                    "sheet": f"/api/sheet/{pack}" if (STYLE_DIR / "styles" / pack / "preview.jpg").exists() else None,
                    "sheet_thumb": f"/api/mthumb/{sheet.name}" if sheet else None,
                    "strip": f"/api/mthumb/{strip.name}" if strip else None, "inspo": inspo, "finals": finals})
    lib = [{"id": p, "name": p, "use": stylemenu.desc_of(p), "free": False,
            "sheet": f"/api/sheet/{p}", "sheet_thumb": (lambda s: f"/api/mthumb/{s.name}" if s else None)(stylemenu.sheet_thumb(p, thumbs))}
           for p in mn.get("library", [])]
    return {"entries": out, "library": lib, "web_url": mn.get("web_url"), "pending_web_publish": bool(mn.get("pending_web_publish"))}


def project_payload(pid, d):
    s = summary(pid, d)
    m = meta(d)
    w = read_json(d / "words.json")
    job = JOBS.get(pid)
    jv = None
    if job:
        jv = {k: v for k, v in job.items() if k != "proc"}
        jv["elapsed"] = round((job.get("finished") or time.time()) - job["started"], 1)
    r = read_json(d / "render.json") if (d / "render.json").exists() else None
    rep = read_json(d / "check" / "report.json") if (d / "check" / "report.json").exists() else None
    out, fo = render_out(d), final_out(d)
    edl = read_json(d / "edl.json") if (d / "edl.json").exists() else None
    draft = (Path(w["video"]).parent / (Path(w["video"]).stem + "_draft.mp4")) if w and w.get("video") else None
    files = lambda p: f"/api/file?p={quote(str(p))}&v={int(p.stat().st_mtime)}" if p and p.exists() else None
    return {**s, "meta": m, "job": jv, "video": str(source_video(d) or ""), "source_url": files(source_video(d)),
            "words": [{"w": x["w"], "s": x["s"], "e": x["e"]} for x in (w or {}).get("words", [])],
            "language": (w or {}).get("language"), "duration": (w or {}).get("duration"),
            "transcript": (d / "transcript.txt").read_text() if (d / "transcript.txt").exists() else "",
            "render": {"output": str(out) if out else None, "duration": r.get("duration"), "audio": r.get("audio")} if r else None,
            "final_url": files(fo), "draft_url": files(draft) if draft and draft.exists() else None,
            "final_name": fo.name if fo else None,
            "check": {"word_match": rep.get("word_match"), "problems": rep.get("problems", []),
                      "sheet": files(Path(rep["sheet"])) if rep.get("sheet") else None,
                      "cutout": cutout_result(d, files), "overlaps": overlap_result(d)} if rep else None,
            "storyboard": files(d / "storyboard.jpg"), "edl_changed": bool(edl) and sha(d / "edl.json") != m.get("built_hash"),
            "studio": f"/studio/{quote(pid)}/" if s["has_render"] else None, "in_finals": bool(fo and fo.name in validated_names())}


def restart():
    os.execv(sys.executable, [sys.executable] + sys.argv)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=int(os.environ.get("REEL_APP_PORT", 8765)))
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    for f in (STATE / "incoming").glob("*"):   # half-finished uploads from a previous run
        if f.stat().st_mtime < time.time() - 3600:
            f.unlink(missing_ok=True)
    ThreadingHTTPServer.allow_reuse_address = True
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), App)
    srv.daemon_threads = True
    url = f"http://localhost:{a.port}/"
    print(f"Reel app {VERSION}: {url}  (projects in {RECORDS})", flush=True)
    if not a.no_open:
        subprocess.run(["open", url])
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
