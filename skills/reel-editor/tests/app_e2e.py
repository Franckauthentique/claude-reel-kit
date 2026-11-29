"""app_e2e.py [--only a,b,...] [--real-claude] [--keep] [--port 8792]

End-to-end tests of the Reel app, driven in headless Chrome like the creator would use it. Everything runs in a
sandbox (~/reel-app-test-e2e: its own Claude Records, Final Reels, menu.json and recipes), so his real reels,
Final Reels and menu are never touched. Run it after every change to the app:
    ~/.claude/skills/capcut/app test              (all scenarios, ~15 min; --only free,bad for a few)
The sandbox never reads his live Style Menu (looks come and go there): it writes its own menu.json with two test
looks on one of his packs (TEST_PACK, live-ui when it exists): a Claude look and a free recipe (FREE_LOOK, the old
windows-minimal's shape: typed hook + sub line, captions, typing at -5 dB, no music). The "approved" reel the free
path is compared with is built once per sandbox from his 20 s clip (Sandbox.approved: its own transcription, an edl
written by hand, a draft render), so it no longer depends on msg_20261020_1553_reel/ still being in Claude Records.
Scenarios:
  free      the free recipe on his 20 s clip (msg_20261020_1553), compared with the approved fixture, Studio, Validate
  inflation the same flow on the 50 s inflation clip (talk_20261018_0416)
  claude    the Claude path up to the request (a stand-in claude records what it was sent); --real-claude runs it for real
  two       two new reels at once (both transcribe, the second render waits for the first)
  reload    a page reload in the middle of a transcription
  bad       a text file, a photo, a video with no sound
  exists    the same video twice (open the existing reel, or start a new one)
  recipe    Validate as a new recipe (menu.json + recipes + the menu page)
  studio    `reel studio` alone on its own port, and handing a reel to the running app
  launcher  the launcher from a cold start (capcut/app open/stop) and a restart from the page
  overlap   reel overlapcheck on a test page: a label on a label, a graphic on a label (and nothing designed)
  takes     several clips at once (two overlapping takes of different sizes): one reel, joined in name order,
            clips.json + clip marks in the transcript, cross-clip retakes in reel mistakes; a set with a silent
            clip is refused and leaves nothing behind
Screens and the results land in the sandbox's shots/ and results.json; --keep leaves the sandbox for a look.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

HOME = Path.home()
SKILLS = HOME / ".claude" / "skills"
EDITOR = SKILLS / "reel-editor"
PY = EDITOR / ".venv" / "bin" / "python"
RECORDS_REAL = HOME / "Documents" / "Claude Records"
CLIP = RECORDS_REAL / "msg_20261020_1553.mp4"
INFLATION = RECORDS_REAL / "talk_20261018_0416.mov"
STYLES = SKILLS / "reel-style" / "styles"
RESULTS = []


def pick_pack():
    """The pack the test looks sit on: live-ui (his default) when it exists, else any pack with a style.css. Packs can
    only come from his real styles folder (the renderer reads it directly), so the test looks are built on one."""
    for name in ("live-ui", "live-ui-v2"):
        if (STYLES / name / "style.css").exists():
            return name
    packs = sorted(p.name for p in STYLES.iterdir() if (p / "style.css").exists()) if STYLES.exists() else []
    if not packs:
        sys.exit(f"no style pack in {STYLES}: the tests need one to render")
    return packs[0]


TEST_PACK = pick_pack()
CLAUDE_LOOK = TEST_PACK                    # a Claude look: the pack itself
FREE_LOOK = "test-hook-captions"           # the free look: a test-only recipe on that pack
HOOK_HTML = "<div class='lu-hook'><div class='t'>{hook}</div><div class='sub y'>[ {sub} ]</div></div>"
FREE_RECIPE = {
    "_about": "Test-only free look written by app_e2e.py into the test sandbox (never his real recipes): the shape of the old "
              "windows-minimal (Oct 20 2026). The whole speech, a hook (and optional sub line) over the first 3.7 s, his "
              "captions, a typing sound at -5 dB, no music.",
    "style": TEST_PACK,
    "caption_y": 1400,
    "beats": [{"note": "the hook over the first seconds", "start": "<first word>", "end": "<first word + 3.7>", "layout": "full",
               "html": HOOK_HTML}],
    "sfx": [{"at": "<first word>", "file": "typing", "gain_db": -5}],
    "music": None,
}


def test_menu():
    today = time.strftime("%Y-%m-%d")
    return {"_about": "The test sandbox's own Style Menu, written by app_e2e.py. Never his real menu.json.",
            "web_url": "", "library": [],
            "entries": [
                {"id": CLAUDE_LOOK, "kind": "pack", "pack": TEST_PACK, "name": f"Test pack ({TEST_PACK})",
                 "use": "A Claude look for the tests: the app sends a request to Claude.", "added": today, "inspo": [], "finals": []},
                {"id": FREE_LOOK, "kind": "recipe", "pack": TEST_PACK, "name": "Test: hook + captions",
                 "use": "A free look for the tests: typed hook, captions, a typing sound.", "added": today, "inspo": [],
                 "finals": [], "claude": False}]}
# the Studio has loaded its edit, drawn the words on the timeline and swapped in a live preview frame
STUDIO_READY = ("typeof S !== 'undefined' && S.render && document.querySelectorAll('#wtrack .wb').length > 0 "
                "&& !!document.querySelector('#live iframe:not(.pending)') && document.getElementById('livebadge').textContent === 'LIVE'")


class Sandbox:
    def __init__(self, root, port):
        self.root, self.port = Path(root), port
        self.records = self.root / "Claude Records"
        self.finals = self.records / "Final Reels"
        self.menu = self.root / "menu.json"
        self.recipes = self.root / "recipes"
        self.state = self.root / "state"
        self.shots = self.root / "shots"
        self.media = self.root / "media"
        self.url = f"http://localhost:{port}/"
        self.proc = None

    def setup(self):
        if self.root.exists():
            shutil.rmtree(self.root)
        for d in (self.finals, self.recipes, self.state, self.shots, self.media, self.root / "messages"):
            d.mkdir(parents=True)
        # its own menu and recipe: nothing read from his live Style Menu
        self.menu.write_text(json.dumps(test_menu(), indent=1, ensure_ascii=False))
        (self.recipes / f"{FREE_LOOK}.json").write_text(json.dumps(FREE_RECIPE, indent=1, ensure_ascii=False))
        print(f"sandbox menu: {CLAUDE_LOOK} (Claude) and {FREE_LOOK} (free), both on the {TEST_PACK} pack", flush=True)
        # test media: a text file dressed as a video, a photo, a silent video, and a renamed copy of the clip
        (self.media / "notes.mp4").write_text("this is not a video")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "2", "-i", str(CLIP), "-frames:v", "1", str(self.media / "photo.png")], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(CLIP), "-t", "4", "-an", "-c:v", "copy", str(self.media / "silent.mp4")], check=True)
        shutil.copy2(CLIP, self.media / "clip_twin.mp4")
        shutil.copy2(CLIP, self.root / "messages" / "IMG_0001.MOV")

    def env(self, **extra):
        e = dict(os.environ, REEL_RECORDS=str(self.records), REEL_FINALS=str(self.finals), REEL_MENU=str(self.menu),
                 REEL_RECIPES=str(self.recipes), REEL_APP_STATE=str(self.state), REEL_MESSAGES=str(self.root / "messages"),
                 REEL_APP_PORT=str(self.port), REEL_APP_NO_BROWSER="1")
        e.update(extra)
        return e

    def approved(self, hook, sub, emph):
        """The approved reel the free path is compared with, built once per sandbox from his 20 s clip, outside the app:
        its own transcription, an edl written here by hand (his whole speech, the hook beat, the big words at their first
        time said, typing at -5 dB, no music), a draft render (same cut and captions as a final, faster). Its render.json is what free compares with."""
        fx = self.root / "fixture"
        d = fx / (CLIP.stem + "_reel")
        if (d / "render.json").exists():
            return d
        fx.mkdir(parents=True, exist_ok=True)
        video = fx / CLIP.name
        shutil.copy2(CLIP, video)
        t0 = time.time()
        print("  building the approved fixture (transcribe + draft render, once per sandbox)...", flush=True)
        log = open(self.root / "fixture.log", "a")
        subprocess.run([str(EDITOR / "reel"), "transcribe", str(video)], env=self.env(), stdout=log, stderr=subprocess.STDOUT, check=True)
        words = json.loads((d / "words.json").read_text())
        ws = [w for w in words["words"] if w["w"].strip()]
        first, end = ws[0]["s"], min(words["duration"], ws[-1]["e"])
        html = HOOK_HTML.replace("{hook}", hook).replace("{sub}", sub)
        big = {}   # each big word at its first time said (what tapping it in the transcript picks)
        for w in ws:
            t = w["w"].strip(".,!?;: ").lower()
            if t in emph and t not in big:
                big[t] = w["s"]
        check(set(big) == set(emph), f"the fixture's transcript is missing big words: {set(emph) - set(big)}")
        edl = {"style": TEST_PACK, "caption_y": 1400, "keep": [[round(first, 3), round(end, 3)]],
               "beats": [{"start": first, "end": round(first + 3.7, 3), "layout": "full", "html": html}],
               "sfx": [{"at": first, "file": "typing", "gain_db": -5}],
               "emph_at": sorted(round(t, 3) for t in big.values())}
        (d / "edl.json").write_text(json.dumps(edl, indent=1, ensure_ascii=False))
        r = subprocess.run([str(EDITOR / "reel"), "render", str(d / "edl.json"), "--draft"], env=self.env(), stdout=log, stderr=subprocess.STDOUT)
        check(r.returncode == 0 and (d / "render.json").exists(), f"the approved fixture didn't render (see {self.root / 'fixture.log'})")
        print(f"  approved fixture ready in {time.time() - t0:.0f}s: {d}", flush=True)
        return d

    def start(self, **extra):
        self.log = open(self.root / "server.log", "a")
        self.proc = subprocess.Popen([str(PY), str(EDITOR / "scripts" / "app.py"), "--no-open", "--port", str(self.port)],
                                     env=self.env(**extra), stdout=self.log, stderr=subprocess.STDOUT)
        wait(lambda: self.api("/api/ping").get("app") == "reel", 20, "the app server to start")

    def stop(self):
        if self.proc:
            self.proc.terminate()
            self.proc.wait(10)
            self.proc = None

    def api(self, path, body=None):
        try:
            req = urllib.request.Request(self.url.rstrip("/") + path, data=None if body is None else json.dumps(body).encode(),
                                         method="GET" if body is None else "POST")
            with urllib.request.urlopen(req, timeout=10) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            try:
                return {**json.loads(e.read() or b"{}"), "_status": e.code}
            except ValueError:
                return {"_status": e.code}
        except (OSError, ValueError):
            return {}


def wait(cond, timeout, what):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            v = cond()
            if v:
                return v
        except Exception:
            pass
        time.sleep(0.5)
    raise AssertionError(f"timed out after {timeout}s waiting for {what}")


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def scenario(fn):
    def run(sb, page, args):
        t0 = time.time()
        name = fn.__name__
        print(f"\n=== {name}", flush=True)
        try:
            notes = fn(sb, page, args) or ""
            RESULTS.append({"scenario": name, "ok": True, "seconds": round(time.time() - t0), "notes": notes})
            print(f"PASS {name} ({time.time() - t0:.0f}s) {notes}", flush=True)
        except Exception as e:
            page.screenshot(path=str(sb.shots / f"FAIL_{name}.png"), full_page=True)
            RESULTS.append({"scenario": name, "ok": False, "seconds": round(time.time() - t0), "error": f"{e}",
                            "trace": traceback.format_exc()[-1500:]})
            print(f"FAIL {name}: {e}", flush=True)
            traceback.print_exc()
    run.__name__ = fn.__name__
    return run


# ---------- building blocks (what the creator does) ----------
def home(sb, page):
    page.goto(sb.url + "#/")
    page.wait_for_selector("#drop")


def add_video(sb, page, path):
    home(sb, page)
    page.set_input_files("#filepick", str(path))


def wait_transcript(page, timeout=240):
    page.wait_for_selector("#lookcard", timeout=timeout * 1000)


def wait_hash(page, prefix, timeout=60):
    """The app routes by #hash; Playwright's wait_for_url only sees full page loads."""
    page.wait_for_function("p => decodeURIComponent(location.hash).startsWith(p)", arg=prefix, timeout=timeout * 1000)


def pid_from(page):
    from urllib.parse import unquote
    return unquote(page.url.split("#/p/")[1].split("/")[0])


def pick_look(page, look):
    page.click(f".look[data-look='{look}']")
    page.wait_for_selector("#makecard h2:has-text('Make it')")


def tap_words(page, words):
    done = set()
    for el in page.query_selector_all("#words .w"):
        t = el.inner_text().strip(".,!?;: ").lower()
        if t in words and t not in done:
            el.click()
            done.add(t)
    return done


def wait_job(sb, pid, timeout, kinds=("render",)):
    def done():
        p = sb.api(f"/api/project/{pid}")
        j = p.get("job") or {}
        return p if j.get("kind") in kinds and not j.get("running") else None
    return wait(done, timeout, f"the {'/'.join(kinds)} job of {pid}")


def free_render(sb, page, video, hook, sub, emph, shot):
    add_video(sb, page, video)
    wait_hash(page, "#/p/", 60)
    pid = pid_from(page)
    page.screenshot(path=str(sb.shots / f"{shot}_1_transcribing.png"))
    wait_transcript(page)
    page.screenshot(path=str(sb.shots / f"{shot}_2_transcript.png"), full_page=True)
    pick_look(page, FREE_LOOK)
    check(page.is_visible("text=Free.") and page.is_visible("#render"), "the free path panel didn't show")
    page.fill("#f-hook", hook)
    if sub:
        page.fill("#f-sub", sub)
    got = tap_words(page, emph)
    check(got == set(emph), f"couldn't tap every big word: {set(emph) - got}")
    page.screenshot(path=str(sb.shots / f"{shot}_3_ready.png"), full_page=True)
    page.click("#render")
    page.wait_for_selector(".stepper", timeout=20000)
    page.screenshot(path=str(sb.shots / f"{shot}_4_rendering.png"), full_page=True)
    p = wait_job(sb, pid, 900)
    check(p["job"]["ok"], f"the render failed: {p['job'].get('error')}")
    page.wait_for_selector("text=Self-check", timeout=20000)
    page.screenshot(path=str(sb.shots / f"{shot}_5_done.png"), full_page=True)
    return pid, p


def open_studio(sb, page, pid, shot):
    page.click("a[href^='/studio/'] >> nth=0")
    page.wait_for_url(f"**/studio/{pid}/", timeout=20000)
    page.wait_for_function("document.getElementById('title').textContent.includes('Reel Studio')", timeout=30000)
    page.wait_for_function(STUDIO_READY, timeout=90000)
    page.screenshot(path=str(sb.shots / f"{shot}_6_studio.png"))
    # a 409 on preview = "preparing the preview copy of your footage" while the proxy is made; the page retries
    bad = page.evaluate("performance.getEntriesByType('resource').filter(r => r.responseStatus >= 400 && !(r.responseStatus === 409 && r.name.includes('/preview?'))).map(r => r.name + ' ' + r.responseStatus)")
    check(not bad, f"the Studio asked for things that failed: {bad}")
    # a real save through the app's Studio: change the caption height and back
    page.click("button[data-tab='captions']")
    v0 = sb.api(f"/studio/{pid}/version")["version"]
    page.evaluate("S.edl.caption_y = 1390; refresh(); save()")
    wait(lambda: sb.api(f"/studio/{pid}/version")["version"] != v0, 10, "the Studio save")
    edl = json.loads((sb.records / pid / "edl.json").read_text())
    check(edl.get("caption_y") == 1390, "the Studio's save didn't reach edl.json")
    check(list((sb.records / pid / "backups").glob("edl_*.json")), "the Studio save made no backup")
    page.evaluate("S.edl.caption_y = 1400; refresh(); save()")
    time.sleep(1.5)
    page.click("text=Reel app")
    page.wait_for_selector(".phead", timeout=20000)


def validate_as_look(sb, page, pid, look, final_name):
    page.click("#validate")
    page.wait_for_selector("#vgo")
    page.click("#vgo")
    page.wait_for_selector("#vdone", timeout=60000)
    page.screenshot(path=str(sb.shots / f"validate_{pid}.png"))
    menu = json.loads(sb.menu.read_text())
    e = next(x for x in menu["entries"] if x["id"] == look)
    check(final_name in e["finals"], f"{final_name} isn't in {look}'s finals: {e['finals']}")
    check(menu.get("pending_web_publish") is True, "pending_web_publish wasn't set")
    check((sb.finals / final_name).exists(), "the reel isn't in (test) Final Reels")
    idx = sb.records / "Style Menu" / "index.html"
    check(idx.exists() and final_name.replace("_reel.mp4", "") in idx.read_text(), "the Style Menu page wasn't rebuilt with the reel")
    check((sb.records / "Style Menu" / "style-menu-web.html").exists(), "the web copy for claude.ai wasn't written")
    page.click("#vdone")
    page.wait_for_selector(".chip.final", timeout=10000)
    meta = json.loads((sb.records / pid / "app.json").read_text())
    check(meta.get("status") == "final", "app.json isn't final")


# ---------- scenarios ----------
@scenario
def free(sb, page, args):
    hook, sub, emph = "Ta carte de crédit te rend plus pauvre", "si tu ne la paies pas en entier", {"complètement", "pauvre", "charge", "marché"}
    approved = sb.approved(hook, sub, emph)
    pid, p = free_render(sb, page, CLIP, hook, sub, emph, "free")
    d = sb.records / pid
    r, a = json.loads((d / "render.json").read_text()), json.loads((approved / "render.json").read_text())
    same_caps = [c["text"] for c in r["caption_text"]] == [c["text"] for c in a["caption_text"]]
    check(same_caps, "captions differ from the approved reel")
    check(abs(r["duration"] - a["duration"]) < 0.4, f"length {r['duration']:.2f}s vs approved {a['duration']:.2f}s")
    edl = json.loads((d / "edl.json").read_text())
    check(edl["style"] == TEST_PACK and edl["beats"][0]["html"].count(hook) == 1 and f"[ {sub} ]" in edl["beats"][0]["html"],
          "the typed hook or the sub line isn't in the edl")
    check(edl["sfx"][0]["file"] == "typing" and edl["sfx"][0]["gain_db"] == -5 and "music" not in edl, "sound isn't typing at -5 dB with no music")
    rep = json.loads((d / "check" / "report.json").read_text())
    check(rep["word_match"] >= 0.95, f"word match {rep['word_match']}")
    check(not [x for x in rep["problems"] if x["type"] == "words" and x.get("near_cut")], "a clipped word survived the auto-fix")
    check((sb.finals / "msg_20261020_1553_reel.mp4").exists(), "no final in test Final Reels")
    check(not (RECORDS_REAL / "msg_20261020_1553_reel" / "app.json").exists(), "the app touched his real project")
    check((d / "safezone.json").exists(), "the render didn't measure the Instagram safe zone")
    cut = json.loads((d / "check" / "cutout.json").read_text()) if (d / "check" / "cutout.json").exists() else None
    check(cut is not None and cut["shots"] == 0, f"the app didn't run the cutout check after the self-check: {cut}")
    check(not page.is_visible("text=Cutout:"), "a cutout line showed on a reel with no cutout shots")
    ov = d / "check" / "overlaps.json"
    check(ov.exists(), "the app didn't run the overlap check after the self-check (1.5.0)")
    try:
        page.wait_for_selector("text=Layout:", timeout=20000)
    except Exception:
        pass
    check(page.is_visible("text=Layout:"), "the reel's page doesn't show the overlap check's line")
    unsafe = [x for x in rep["problems"] if x["type"] == "safe_zone"]
    for name in ("sheet", "opening"):
        shutil.copy2(d / "check" / f"{name}.jpg", sb.shots / f"free_check_{name}.jpg")
    open_studio(sb, page, pid, "free")
    validate_as_look(sb, page, pid, FREE_LOOK, "msg_20261020_1553_reel.mp4")
    return (f"length {r['duration']:.2f}s (approved {a['duration']:.2f}s), captions identical, word match {rep['word_match']}, "
            f"auto-fix {'used' if p['job'].get('fixed') else 'not needed'}, keep {r['keep']}, "
            f"safe zone: {len(unsafe)} flag(s) {sorted({(x['what'], x['zone']) for x in unsafe})}")


@scenario
def inflation(sb, page, args):
    pid, p = free_render(sb, page, INFLATION, "Ta banque te paye moins que l'inflation", "",
                         {"réellement", "monter", "perdre"}, "inflation")
    d = sb.records / pid
    rep = json.loads((d / "check" / "report.json").read_text())
    r = json.loads((d / "render.json").read_text())
    edl = json.loads((d / "edl.json").read_text())
    check("sub" not in edl["beats"][0]["html"], "the empty sub line was left in the intro")
    check("l&#x27;inflation" in edl["beats"][0]["html"], "the apostrophe in the hook isn't escaped for the HTML")
    check(rep["word_match"] >= 0.9, f"word match {rep['word_match']}")
    check(not [x for x in rep["problems"] if x["type"] == "words" and x.get("near_cut") and x["at"] > r["duration"] - 1.5],
          "the last word is still clipped")
    for name in ("sheet", "opening"):
        shutil.copy2(d / "check" / f"{name}.jpg", sb.shots / f"inflation_check_{name}.jpg")
    open_studio(sb, page, pid, "inflation")
    return f"length {r['duration']:.2f}s, word match {rep['word_match']}, auto-fix {'used' if p['job'].get('fixed') else 'not needed'}"


@scenario
def claude(sb, page, args):
    pid = "msg_20261020_1553_reel"
    if not (sb.records / pid / "words.json").exists():
        add_video(sb, page, CLIP)
        wait_hash(page, "#/p/", 60)
        wait_transcript(page)
    page.goto(sb.url + f"#/p/{pid}")
    wait_transcript(page)
    pick_look(page, CLAUDE_LOOK)
    check(page.is_visible("text=Uses Claude credits"), "the Claude path doesn't say it uses credits")
    page.fill("#f-hook", "Ta carte de crédit te rend plus pauvre")
    page.click("#copyreq")
    page.wait_for_selector("#reqtxt")
    copy = page.input_value("#reqtxt")
    check(f"in {CLAUDE_LOOK} with capcut" in copy and "capcut" in copy and "Ta carte de crédit" in copy and "—" not in copy, f"the copied request is off: {copy}")
    page.click("#c-ok")
    if not args.real_claude:
        page.click("#claude")
        page.click("#c-yes")
        p = wait_job(sb, pid, 60, ("claude",))
        sent = json.loads((sb.root / "claude-args.json").read_text())
        prompt = sent["argv"][sent["argv"].index("-p") + 1]
        tools = sent["argv"][sent["argv"].index("--tools") + 1]
        check("capcut skill" in prompt and "Ta carte de crédit te rend plus pauvre" in prompt and "TRANSCRIPT" in prompt
              and f"styles/{TEST_PACK}/style.md" in prompt and "Chaque mois" in prompt, "the request is missing the transcript, the hook or the style.md path")
        check(tools == "Bash,Read,Write,Edit,Glob,Grep,Skill", f"tools not limited: {tools}")
        check(sent["cwd"].endswith(pid), f"Claude didn't run in the reel folder: {sent['cwd']}")
        check(p["job"]["ok"] and p["job"].get("cost") == 0.01, f"the stand-in run wasn't read back: {p['job']}")
        page.wait_for_selector("text=Claude reports about $0.01", timeout=15000)
        page.screenshot(path=str(sb.shots / "claude_done.png"), full_page=True)
        return f"request {len(prompt)} chars, tools {tools}, ran in {sent['cwd']}"
    page.click("#claude")
    page.click("#c-yes")
    page.wait_for_selector("text=Claude is working on it", timeout=20000)
    page.screenshot(path=str(sb.shots / "claude_real_running.png"), full_page=True)
    p = wait_job(sb, pid, 3600, ("claude",))
    page.screenshot(path=str(sb.shots / "claude_real_done.png"), full_page=True)
    j = p["job"]
    check(j["ok"], f"the real Claude run failed: {j.get('error')}")
    return f"real Claude run: cost ${j.get('cost')}, {j.get('turns')} turns, {j['elapsed']:.0f}s. Summary: {j.get('summary', '')[:300]}"


@scenario
def two(sb, page, args):
    shutil.copy2(CLIP, sb.media / "two_a.mp4")
    shutil.copy2(CLIP, sb.media / "two_b.mp4")
    add_video(sb, page, sb.media / "two_a.mp4")
    wait_hash(page, f"#/p/two_a_reel", 60)
    add_video(sb, page, sb.media / "two_b.mp4")
    wait_hash(page, f"#/p/two_b_reel", 60)
    both = wait(lambda: [sb.api(f"/api/project/{x}_reel")["status"] for x in ("two_a", "two_b")], 10, "both projects")
    print("  statuses right after adding:", both)
    for x in ("two_a", "two_b"):
        wait(lambda x=x: sb.api(f"/api/project/{x}_reel")["status"] == "draft", 180, f"{x} to transcribe")
    home(sb, page)
    page.wait_for_selector(".proj[data-id='two_a_reel']")
    page.screenshot(path=str(sb.shots / "two_home.png"), full_page=True)
    for x in ("two_a", "two_b"):
        r = sb.api(f"/api/project/{x}_reel/build", {"look": FREE_LOOK, "fields": {"hook": f"Test {x}"}, "emph_at": []})
        check(r.get("ok"), f"couldn't start {x}: {r}")
    second = wait(lambda: (sb.api("/api/project/two_b_reel").get("job") or {}).get("step") == "waiting"
                  or (sb.api("/api/project/two_a_reel").get("job") or {}).get("step") == "waiting", 30, "one render to wait for the other")
    page.goto(sb.url + "#/p/two_b_reel")
    page.wait_for_selector("#jobcard .card", timeout=10000)
    page.screenshot(path=str(sb.shots / "two_waiting.png"), full_page=True)
    for x in ("two_a", "two_b"):
        p = wait_job(sb, f"{x}_reel", 900)
        check(p["job"]["ok"], f"{x} failed: {p['job'].get('error')}")
    return "both transcribed together; the second render waited for the first, then both finished"


@scenario
def reload(sb, page, args):
    shutil.copy2(INFLATION, sb.media / "reload_test.mov")
    add_video(sb, page, sb.media / "reload_test.mov")
    wait_hash(page, f"#/p/reload_test_reel", 60)
    page.wait_for_selector("#tcard", timeout=10000)
    time.sleep(2)
    page.reload()
    page.wait_for_selector("#tcard h2:has-text('Transcribing')", timeout=10000)
    page.screenshot(path=str(sb.shots / "reload_mid.png"))
    page.goto(sb.url + "#/")
    page.wait_for_selector(".proj[data-id='reload_test_reel'] .chip.busy", timeout=10000)
    page.goto(sb.url + "#/p/reload_test_reel")
    wait_transcript(page)
    check(page.inner_text(".transcript").strip(), "no transcript after the reload")
    return "progress survived the reload and the transcript arrived"


@scenario
def bad(sb, page, args):
    msgs = {}
    for f, want in (("notes.mp4", "isn't a video"), ("photo.png", "isn't a video file"), ("silent.mp4", "no sound")):
        add_video(sb, page, sb.media / f)
        page.wait_for_selector(".toast.err", timeout=30000)
        msgs[f] = page.inner_text(".toast")
        check(want in msgs[f], f"{f}: unexpected message: {msgs[f]}")
        page.wait_for_selector(".toast.err", state="hidden", timeout=10000)
    check(not list(sb.records.glob("notes*")) and not list(sb.records.glob("silent*")), "a bad file was left in Claude Records")
    check(not list((sb.state / "incoming").glob("*")), "a bad upload was left in the app's incoming folder")
    r = sb.api("/api/new-from-path", {"path": "~/nowhere/missing.mov"})
    check(r.get("_status") == 400, "a missing path wasn't refused")
    return "; ".join(f"{k}: {v}" for k, v in msgs.items())


@scenario
def exists(sb, page, args):
    first = "msg_20261020_1553_reel"
    if not (sb.records / first).exists():
        add_video(sb, page, CLIP)
        wait_hash(page, f"#/p/{first}", 60)
        wait_transcript(page)
    add_video(sb, page, CLIP)
    page.wait_for_selector("#c-open", timeout=30000)
    page.screenshot(path=str(sb.shots / "exists_modal.png"))
    page.click("#c-open")
    wait_hash(page, f"#/p/{first}", 20)
    # let the reel's page finish drawing before going home: app.html openProject draws when its fetch returns even if
    # the page has moved on (a late draw covers the home page; seen Nov 9 once this reel had a render and a Claude run)
    wait_transcript(page)
    add_video(sb, page, CLIP)
    page.wait_for_selector("#c-new", timeout=30000)
    label = page.inner_text("#c-new")
    page.click("#c-new")
    wait_hash(page, f"#/p/msg_20261020_1553_2_reel", 30)
    wait_transcript(page)
    # the path route asks too
    r = sb.api("/api/new-from-path", {"path": str(CLIP)})
    check(r.get("_status") == 409 and r.get("exists"), f"the path route didn't ask about the existing reel: {r}")
    # a different video with the same name
    r = sb.api("/api/new-from-path", {"path": str(sb.media / "clip_twin.mp4")})
    check(r.get("project") == "clip_twin_reel", f"a fresh name didn't just start: {r}")
    return f"asked, opened the existing reel, then '{label}' made msg_20261020_1553_2_reel"


@scenario
def recipe(sb, page, args):
    pid = "msg_20261020_1553_2_reel"
    if not (sb.records / pid / "words.json").exists():
        pid = "clip_twin_reel"
        wait(lambda: sb.api(f"/api/project/{pid}")["status"] == "draft", 120, "the twin to transcribe")
    r = sb.api(f"/api/project/{pid}/build", {"look": FREE_LOOK, "fields": {"hook": "Un test de recette", "sub": ""}, "emph_at": []})
    check(r.get("ok"), f"build: {r}")
    p = wait_job(sb, pid, 900)
    check(p["job"]["ok"], f"render: {p['job'].get('error')}")
    page.goto(sb.url + f"#/p/{pid}/validate")
    page.wait_for_selector("#vgo")
    page.check("input[name=vas][value=recipe]")
    page.fill("#vname", "Hook only test")
    page.fill("#vuse", "A test variation from the app's test suite")
    page.click("#vgo")
    page.wait_for_selector("text=Saved as a new look", timeout=60000)
    page.screenshot(path=str(sb.shots / "recipe_saved.png"))
    menu = json.loads(sb.menu.read_text())
    e = next((x for x in menu["entries"] if x["id"] == "hook-only-test"), None)
    check(e and e["kind"] == "recipe" and e.get("claude") is False and e["finals"], f"the new recipe entry is wrong: {e}")
    rec = json.loads((sb.recipes / "hook-only-test.json").read_text())
    check("{hook}" in rec["beats"][0]["html"] and rec["beats"][0]["start"].startswith("<first word"), "the saved recipe isn't a template")
    check(not (SKILLS / "reel-style" / "recipes" / "hook-only-test.json").exists(), "the test wrote into his real recipes")
    # the new look shows up in the app with no code change, as a free look
    m = sb.api("/api/menu")
    tile = next((x for x in m["entries"] if x["id"] == "hook-only-test"), None)
    check(tile and tile["free"] and tile["fields"], "the new recipe didn't appear as a free look")
    # and it builds a reel
    page.goto(sb.url + "#/p/msg_20261020_1553_reel")
    wait_transcript(page)
    pick_look(page, "hook-only-test")
    check(page.is_visible("#render"), "the new look has no Render button")
    return "new recipe saved as a free look and usable right away"


@scenario
def studio(sb, page, args):
    pid = "msg_20261020_1553_reel"
    edl = sb.records / pid / "edl.json"
    if not edl.exists():   # run alone (or free didn't get that far): make the reel through the app's free look first
        if not (sb.records / pid / "words.json").exists():
            add_video(sb, page, CLIP)
            wait_hash(page, f"#/p/{pid}", 60)
            wait_transcript(page)
        r = sb.api(f"/api/project/{pid}/build", {"look": FREE_LOOK, "fields": {"hook": "Un test du Studio"}, "emph_at": []})
        check(r.get("ok"), f"couldn't render the reel for the Studio: {r}")
        check(wait_job(sb, pid, 900)["job"]["ok"], "the reel for the Studio didn't render")
    # 1. reel studio alone on its own port: the same Studio, relative URLs at /
    p = subprocess.Popen([str(PY), str(EDITOR / "scripts" / "review.py"), str(edl), "--port", str(sb.port + 10), "--no-open"],
                         env=sb.env(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        wait(lambda: urllib.request.urlopen(f"http://127.0.0.1:{sb.port + 10}/version", timeout=2).status == 200, 30, "the standalone Studio")
        page.goto(f"http://localhost:{sb.port + 10}/")
        page.wait_for_function(STUDIO_READY, timeout=90000)
        bad = page.evaluate("performance.getEntriesByType('resource').filter(r => r.responseStatus >= 400).map(r => r.name)")
        check(not bad, f"standalone Studio requests failed: {bad}")
        page.screenshot(path=str(sb.shots / "studio_alone.png"))
    finally:
        p.terminate()
    # 2. reel studio while the app holds the port: it hands the reel to the app
    out = subprocess.run([str(PY), str(EDITOR / "scripts" / "review.py"), str(edl), "--port", str(sb.port), "--no-open"],
                         env=sb.env(), capture_output=True, text=True, timeout=30)
    check("opened this reel in it" in out.stdout, f"reel studio didn't hand over to the app: {out.stdout} {out.stderr}")
    url = out.stdout.strip().split()[-1]
    page.goto(url)
    page.wait_for_function(STUDIO_READY, timeout=90000)
    return "standalone Studio works, and reel studio opens the reel in the running app"


@scenario
def launcher(sb, page, args):
    port = sb.port + 20
    env = sb.env(REEL_APP_PORT=str(port))
    app = SKILLS / "capcut" / "app"
    subprocess.run([str(app), "stop"], env=env, capture_output=True)
    t0 = time.time()
    r = subprocess.run([str(app), "open"], env=env, capture_output=True, text=True, timeout=60)
    cold = time.time() - t0
    check(r.returncode == 0 and f"localhost:{port}" in r.stdout, f"cold start failed: {r.stdout} {r.stderr}")
    page.goto(f"http://localhost:{port}/")
    page.wait_for_selector("#drop")
    r2 = subprocess.run([str(app), "open"], env=env, capture_output=True, text=True, timeout=30)
    check(r2.returncode == 0, "a second open (already running) failed")
    st = subprocess.run([str(app), "status"], env=env, capture_output=True, text=True).stdout
    check('"running"' in st, f"status: {st}")
    # the clickable app bundle, as the icon runs it
    bundle = HOME / "Applications" / "Reel App.app" / "Contents" / "MacOS" / "ReelApp"
    if bundle.exists():
        subprocess.run([str(app), "stop"], env=env, capture_output=True)
        r3 = subprocess.run([str(bundle)], env=env, capture_output=True, text=True, timeout=60)
        check(r3.returncode == 0 and urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ping", timeout=5).status == 200,
              "the Reel App icon didn't start the server")
    # restart from the page
    v = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version").read())
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/restart", data=b"{}", method="POST")
    urllib.request.urlopen(req, timeout=5)
    time.sleep(1)
    wait(lambda: json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ping", timeout=2).read())["app"] == "reel", 20, "the restart")
    subprocess.run([str(app), "stop"], env=env, capture_output=True)
    check(subprocess.run(["lsof", "-ti", f"tcp:{port}", "-sTCP:LISTEN"], capture_output=True, text=True).stdout.strip() == "", "stop left the server running")
    return f"cold start {cold:.1f}s, icon bundle {'tested' if bundle.exists() else 'not installed yet'}, restart ok (v{v['running']})"


@scenario
def takes(sb, page, args):
    # two takes of the same lines, filmed as separate clips of different sizes (the second one smaller)
    a, b = sb.media / "takes_1.mp4", sb.media / "takes_2.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(CLIP), "-t", "13", "-c:v", "libx264", "-crf", "20",
                    "-c:a", "aac", str(a)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "4", "-i", str(CLIP), "-t", "12", "-vf", "scale=720:-2",
                    "-c:v", "libx264", "-crf", "20", "-c:a", "aac", str(b)], check=True)
    home(sb, page)
    page.set_input_files("#filepick", [str(b), str(a)])   # out of order on purpose: the page sorts by name
    wait_hash(page, "#/p/takes_1_takes_reel", 120)
    pid = pid_from(page)
    page.screenshot(path=str(sb.shots / "takes_1_transcribing.png"))
    wait(lambda: sb.api(f"/api/project/{pid}")["status"] == "draft", 300, "the joined takes to transcribe")
    d = sb.records / pid
    clips = json.loads((d / "clips.json").read_text())["clips"]
    check([c["name"] for c in clips] == ["01_takes_1.mp4", "02_takes_2.mp4"], f"clips not in name order: {[c['name'] for c in clips]}")
    check(abs(clips[1]["start"] - 13.0) < 0.1, f"clip 2 starts at {clips[1]['start']}s, expected 13 s")
    joined = sb.records / "takes_1_takes.mp4"
    check(joined.exists(), "no joined video in Claude Records")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(joined)],
                               capture_output=True, text=True).stdout)
    check(abs(dur - 25.0) < 0.2, f"joined video is {dur:.2f}s, expected 25 s")
    check(len(list((sb.records / "takes_1_takes_clips").glob("*"))) == 2, "the clips weren't kept in takes_1_takes_clips/")
    check("== clip 2: 02_takes_2.mp4" in (d / "transcript.txt").read_text(), "the transcript doesn't mark where clip 2 starts")
    page.goto(sb.url + f"#/p/{pid}")
    wait_transcript(page)
    page.screenshot(path=str(sb.shots / "takes_2_transcript.png"), full_page=True)
    subprocess.run([str(EDITOR / "reel"), "mistakes", str(d)], check=True, capture_output=True)
    cands = json.loads((d / "mistakes.json").read_text())["candidates"]
    cross = [c for c in cands if c.get("clips") and c["clips"][0] != c["clips"][1]]
    check(cross, "reel mistakes found no take repeated across the two clips")
    # a set with a silent clip: refused in plain words, nothing left behind
    n_before = len(list(sb.records.iterdir()))
    home(sb, page)
    page.set_input_files("#filepick", [str(a), str(sb.media / "silent.mp4")])
    page.wait_for_selector(".toast.err", timeout=60000)
    msg = page.inner_text(".toast")
    check("no sound" in msg, f"unexpected message for a silent clip: {msg}")
    check(len(list(sb.records.iterdir())) == n_before, "the refused set left something in Claude Records")
    check(not list((sb.state / "incoming").glob("*")), "the refused set left clips in the app's incoming folder")
    return (f"2 clips joined into {dur:.2f}s, clip 2 at {clips[1]['start']}s, {len(cross)} cross-clip take(s) found; "
            f"silent clip refused: {msg}")


@scenario
def cutout(sb, page, args):
    """reel cutcheck (1.4.0, his rule Nov 8 2026): a box shot whose mask grabs a piece of the room for one frame gets that
    frame flagged, and only that one; check/cutout.json is what the app reads"""
    import numpy as np
    from PIL import Image
    d = sb.root / "cutout_reel"
    shutil.rmtree(d, ignore_errors=True)
    (d / "frames" / "pop").mkdir(parents=True)
    (d / "edl.json").write_text(json.dumps({"pop": {"box_top": 1398}, "beats": [{"layout": "pop", "start": 0, "end": 2}]}))
    (d / "render.json").write_text(json.dumps({"output": str(d / "out.mp4"), "cuts": [],
                                               "beats": [{"s": 0.0, "e": 2.0, "layout": "pop"}]}))
    yy, xx = np.mgrid[0:1920, 0:1080]
    for n in range(1, 61):
        cx = 540 + 3 * n   # his head drifts slowly to the right
        a = (((xx - cx) ** 2 + (yy - 700) ** 2) < 180 ** 2) | ((yy > 860) & (abs(xx - cx) < 320))
        if n == 30:   # the mask grabs a jacket on the door for one frame
            a |= (xx > 150) & (xx < 260) & (yy > 300) & (yy < 760)
        im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); im.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
        im.save(d / "frames" / "pop" / f"{n:05d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1080x1920:rate=30:duration=2",
                    "-pix_fmt", "yuv420p", str(d / "out.mp4")], check=True)
    r = subprocess.run([str(EDITOR / "reel"), "cutcheck", str(d)], capture_output=True, text=True)
    check(r.returncode == 0, f"cutcheck failed: {r.stderr[-400:]}")
    res = json.loads((d / "check" / "cutout.json").read_text())
    ats = [f["at"] for f in res["flagged"]]
    check(res["shots"] == 1 and ats and abs(ats[0] - 29 / 30) < 0.04, f"the one-frame jacket wasn't flagged first: {ats}")
    check(all(abs(t - 29 / 30) < 0.04 for t in ats), f"frames without a glitch were flagged too: {ats}")
    check(res["sheet"] and Path(res["sheet"]).exists(), "no cutout sheet")
    return f"flagged {ats}, sheet written"


@scenario
def overlap(sb, page, args):
    """reel overlapcheck (1.5.0, his rule Nov 19 2026): a label over another label and a graphic over a label are flagged at the
    right time; a fill on its own track, a page highlight and anything marked data-ok are not"""
    d = sb.root / "overlap_reel"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    (d / "stage.html").write_text("""<!doctype html><html><body style='margin:0;width:1080px;height:1920px;position:relative;font:40px sans-serif'>
<div id='stage'><div class='frame' style='position:absolute;inset:0'>
 <div id='a' style='position:absolute;left:100px;top:300px;display:none'>UTILISATION</div>
 <div id='b' style='position:absolute;left:120px;top:310px;display:none'>30 %</div>
 <div style='position:absolute;left:100px;top:600px;width:600px;height:60px;background:#333'><i style='position:absolute;left:0;top:0;bottom:0;width:200px;background:#cc0'></i></div>
 <div style='position:absolute;left:100px;top:800px;width:600px;height:200px;background:#fff'><i class='hlr' style='position:absolute;left:10px;top:10px;width:300px;height:40px;background:#ff0'></i></div>
 <div id='c' style='position:absolute;left:600px;top:1100px'>TA LIMITE</div>
 <svg id='d' width='300' height='200' style='position:absolute;left:560px;top:1120px;display:none'><rect width='300' height='200' fill='#888'/></svg>
 <div data-ok style='position:absolute;left:100px;top:1400px;width:100px;height:100px;background:#f00'></div>
 <div style='position:absolute;left:150px;top:1420px;width:100px;height:100px;background:#0f0'></div>
</div></div>
<script>const DATA = {layouts: [{s: 0, e: 3}], beats: []}; window.ready = Promise.resolve();
window.seek = t => { document.getElementById('a').style.display = document.getElementById('b').style.display = t >= 1 ? 'block' : 'none';
  document.getElementById('d').style.display = t >= 2 ? 'block' : 'none'; return 'S'; };</script></body></html>""")
    r = subprocess.run([str(EDITOR / "reel"), "overlapcheck", str(d)], capture_output=True, text=True)
    check(r.returncode == 0, f"overlapcheck failed: {r.stderr[-400:]}")
    rows = json.loads((d / "check" / "overlaps.json").read_text())
    kinds = {(o["kind"], o["a"], o["b"]): o["from"] for o in rows}
    tt = [v for (k, a, b), v in kinds.items() if k == "text on text" and {a, b} == {"UTILISATION", "30 %"}]
    tb = [v for (k, a, b), v in kinds.items() if k == "text on a box" and "TA LIMITE" in (a, b)]
    check(tt and abs(tt[0] - 1.0) < 0.21, f"the label on a label wasn't flagged at 1 s: {rows}")
    check(tb and abs(tb[0] - 2.0) < 0.21, f"the graphic on 'TA LIMITE' wasn't flagged at 2 s: {rows}")
    check(len(rows) == 2, f"designed overlaps (fill on its track, a page highlight, data-ok) were flagged too: {rows}")
    return f"{len(rows)} overlaps flagged at {sorted(kinds.values())}"


SCENARIOS = [free, inflation, claude, two, reload, bad, exists, recipe, studio, launcher, takes, cutout, overlap]


def fake_claude(sb):
    """A stand-in for `claude -p`: records what it was sent and answers like the real stream-json output."""
    f = sb.root / "fake-claude"
    f.write_text(f"""#!{sys.executable}
import json, os, sys
json.dump({{"argv": sys.argv[1:], "cwd": os.getcwd()}}, open({str(sb.root / 'claude-args.json')!r}, "w"), ensure_ascii=False)
print(json.dumps({{"type": "system", "subtype": "init"}}))
print(json.dumps({{"type": "assistant", "message": {{"content": [{{"type": "text", "text": "Reading the capcut skill."}},
    {{"type": "tool_use", "name": "Bash", "input": {{"command": "~/.claude/skills/reel-editor/reel render edl.json --draft"}}}}]}}}}))
print(json.dumps({{"type": "result", "subtype": "success", "is_error": False, "result": "Style: test look. Cut nothing. No bed (test).",
    "total_cost_usd": 0.01, "num_turns": 2}}))
""")
    f.chmod(0o755)
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated scenario names")
    ap.add_argument("--real-claude", action="store_true", help="run the Claude path for real (uses credits)")
    ap.add_argument("--keep", action="store_true", help="leave the sandbox for a look")
    ap.add_argument("--port", type=int, default=8792)
    ap.add_argument("--root", default=str(HOME / "reel-app-test-e2e"))
    ap.add_argument("--reuse", action="store_true", help="keep the sandbox from the last run (skip the setup)")
    args = ap.parse_args()
    sb = Sandbox(args.root, args.port)
    if not (args.reuse and sb.root.exists()):
        sb.setup()
    extra = {} if args.real_claude else {"REEL_CLAUDE": str(fake_claude(sb))}
    sb.start(**extra)
    names = args.only.split(",") if args.only else [s.__name__ for s in SCENARIOS]
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome")
            page = browser.new_page(viewport={"width": 1360, "height": 900})
            page.on("pageerror", lambda e: RESULTS.append({"scenario": "page error", "ok": False, "error": str(e)}) or print("PAGE ERROR:", e))
            for s in SCENARIOS:
                if s.__name__ in names:
                    s(sb, page, args)
            browser.close()
    finally:
        sb.stop()
        (sb.root / "results.json").write_text(json.dumps(RESULTS, indent=1, ensure_ascii=False))
    ok = all(r["ok"] for r in RESULTS)
    print("\n" + "\n".join(f"{'PASS' if r['ok'] else 'FAIL'}  {r['scenario']}: {r.get('notes') or r.get('error', '')}" for r in RESULTS))
    print(f"\n{sum(r['ok'] for r in RESULTS)}/{len(RESULTS)} passed. Screens: {sb.shots}")
    if not args.keep and ok:
        shutil.rmtree(sb.root, ignore_errors=True)
        print("sandbox removed")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
