"""reel review <edl.json> [--port 8765] [--no-open]      (alias: reel studio)

The Reel Studio for one reel, on localhost. the creator can:
  - watch the latest render and pin notes on the exact spot of a frame (priority, "always do this", frame grab)
  - adjust scenes himself: drag their edges on the timeline, split at the playhead, merge, change layout,
    captions, B&W, and the speaker framing of split scenes; add a scene from a script selection
  - edit by text: click words in the script to cut them or bring them back
  - save (every save backs up the previous edl.json to backups/) and render a preview or the final reel
  - watch every change live, before saving: the Live view redraws the reel from the edit in the browser
    (cuts, layouts, framing, beats, captions, music, cues) from a light H.264 proxy of the footage
  - change the music bed: audition beds, set the level and ducking, drop it, upload a track, or generate a new one
Notes save to <_reel>/notes.json; scene requests for Claude live on the beats as "todo". `reel notes` lists both.

The Studio is built by make_studio() so the same code runs alone (this command) or inside the Reel app (app.py),
which serves one Studio per project at /studio/<project>/. The page uses relative URLs, so it works at both places.
When the Reel app already holds the port, this command opens the reel in the app instead.
"""
import argparse
import base64
import hashlib
import io
import json
import mimetypes
import re
import subprocess
import threading
import time
import uuid
from types import SimpleNamespace
from contextlib import redirect_stderr
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

import render
from audio import TARGET_LUFS, measure
from common import CLAUDE_BIN, SKILL_DIR, TEMPLATES, die, load_json, open_target, sh

CHUNK = 2 * 1024 * 1024  # bytes per video answer; the browser asks again for the rest
LAYOUTS = {"full", "card", "split", "broll", "popout", "pop"}
HOME = Path.home().resolve()
MUSIC_GEN = Path.home() / ".claude" / "skills" / "capcut" / "music"
LIBRARY = Path.home() / "Music" / "ACE-Step"
SFX_DIR = Path.home() / ".claude" / "skills" / "reel-sound" / "sfx"
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".aif", ".aiff", ".ogg"}
FILE_URI = re.compile(r"file://(/[^\s\"')]+)")


def as_url(path, base="/"):
    """A local file as a Studio URL (the page is served over http, so file:// links would be blocked).
    base: where this Studio is served ("/" alone, "/studio/<project>/" inside the Reel app)."""
    return base + "file?p=" + quote(str(Path(path)))


class Handler(BaseHTTPRequestHandler):
    """Shared answers for the Studio and the Reel app: bytes, JSON, files with range requests."""
    def log_message(self, *args):
        pass

    def send(self, code, body=b"", ctype="text/plain", extra=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            for i in range(0, len(body), 64 * 1024):  # one big sendall fails with ENOBUFS on macOS
                self.wfile.write(body[i:i + 64 * 1024])

    def json(self, data, code=200):
        self.send(code, json.dumps(data, ensure_ascii=False), "application/json")

    def serve_file(self, video):
        size = video.stat().st_size
        rng = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        start, end = 0, size - 1
        if rng:
            start = int(rng.group(1) or 0)
            end = min(int(rng.group(2) or size - 1), start + CHUNK - 1, size - 1)
        ctype = mimetypes.guess_type(video.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or video.suffix in (".css", ".js"):
            ctype += "; charset=utf-8"
        with open(video, "rb") as f:
            f.seek(start)
            body = f.read(end - start + 1)
        if rng:
            return self.send(206, body, ctype, {"Accept-Ranges": "bytes",
                                                "Content-Range": f"bytes {start}-{end}/{size}"})
        return self.send(200, body, ctype, {"Accept-Ranges": "bytes"})


class PreviewError(Exception):
    pass


def validate(edl):
    """Refuse an edl the renderer would choke on, with a message the creator can read."""
    keep = edl.get("keep")
    if not isinstance(keep, list) or not keep:
        return "there has to be at least one kept part of the video"
    for r in keep:
        if not (isinstance(r, list) and len(r) == 2 and float(r[0]) < float(r[1])):
            return f"bad kept range {r}"
    for d in (edl.get("music") or {}).get("drops", []):
        if d.get("mode", "pause") not in ("pause", "mute") or float(d["start"]) >= float(d["end"]):
            return "a music pause or cut ends before it starts"
    for h in edl.get("keep_pauses", []):
        if not (isinstance(h, list) and len(h) in (2, 3) and float(h[0]) < float(h[1])):
            return f"bad given-back pause {h}"
    for b in edl.get("beats", []):
        if b.get("layout", "full") not in LAYOUTS:
            return f"unknown layout {b.get('layout')}"
        if float(b["start"]) >= float(b["end"]):
            return f"scene '{b.get('note', '')}' ends before it starts"
    # CapCut-style tools (Oct 28 2026)
    try:
        for x in edl.get("speed", []):
            if float(x["start"]) >= float(x["end"]) or not 0.25 <= float(x.get("rate", 1)) <= 4:
                return "a speed change needs a start before its end and a speed from 0.25x to 4x"
        for f in edl.get("freeze", []):
            float(f["at"])
            if not 0.1 <= float(f.get("dur", 1)) <= 10:
                return "a freeze frame lasts 0.1 to 10 seconds"
        for m in edl.get("moves", []):
            if float(m["start"]) >= float(m["end"]):
                return "a zoom / pan move ends before it starts"
        for o in edl.get("overlays", []):
            if o.get("kind") not in OV_KINDS:
                return f"unknown overlay kind {o.get('kind')}"
            if float(o["start"]) >= float(o["end"]):
                return f"overlay '{o.get('text') or o.get('kind')}' ends before it starts"
        for mk in edl.get("markers", []):
            float(mk["at"])
        for k in edl.get("fkf", []):
            float(k["at"])
        for c in edl.get("clip_looks", []):
            if float(c["start"]) >= float(c["end"]):
                return "a clip colour grade ends before it starts"
        for a in edl.get("audio_tracks", []):
            if float(a["start"]) >= float(a["end"]) or not a.get("file"):
                return "an audio track needs a file and a start before its end"
        if edl.get("format") not in (None, "9:16", "4:5", "1:1", "16:9"):
            return f"unknown format {edl.get('format')}"
    except (KeyError, TypeError, ValueError) as e:
        return f"a clip tool, overlay or marker is missing a value ({e})"
    if edl.get("caption_anim") not in (None, *CAPTION_ANIMS):
        return f"unknown caption animation {edl.get('caption_anim')}"
    return None


OV_KINDS = {"text", "sticker", "shape", "image", "effect", "video"}
CAPTION_ANIMS = ("pop", "rise", "type", "bounce", "highlight", "none")
# Opening tags of a scene's html, numbered in order (data-k) so the Studio can find the element he dragged in the
# live view. The page (review.html) counts with the same pattern, so both sides agree on the numbers.
TAG = re.compile(r"""<([a-zA-Z][\w:-]*)((?:\s+[^\s=>/]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?)*)\s*(/?)>""")


def number_tags(html):
    k = iter(range(10 ** 6))
    return TAG.sub(lambda m: f'<{m.group(1)}{m.group(2)} data-k="{next(k)}"{" /" if m.group(3) else ""}>', html or "")


def make_studio(edl_p, base="/", guard=None):
    """One reel's Studio. Returns get(h, path) / post(h, path, body), each True when it answered.
    guard(): an optional check from the Reel app before a render or a beat generation starts; it returns
    a sentence to show (something else is using the Mac) or None."""
    edl_p = Path(edl_p).resolve()
    wd = edl_p.parent
    notes_p, frames, backups = wd / "notes.json", wd / "notes", wd / "backups"
    url_of = lambda p: as_url(p, base)

    def version():
        return hashlib.sha1(edl_p.read_bytes()).hexdigest()[:12]
    frames.mkdir(exist_ok=True)
    backups.mkdir(exist_ok=True)
    if not notes_p.exists():
        notes_p.write_text("[]")
    job = {"running": False, "kind": None, "lines": [], "ok": None, "started": None, "finished": None}
    gen = {"running": False, "lines": [], "ok": None, "out": None, "prompt": None, "started": None}

    # ---------- live preview ----------
    pv_dir = wd / "preview"
    pv_dir.mkdir(exist_ok=True)
    info = load_json(wd / "words.json")
    proxy = pv_dir / "proxy.mp4"
    proxy_state = {"ready": False, "error": None}

    def make_proxy():
        """H.264 copy of the footage (with the separate mic and its offset when there is one): every browser
        decodes it, and a keyframe every half second makes scrubbing instant. Rebuilt when the source changes."""
        src, aud, off = info["video"], info.get("audio", info["video"]), float(info.get("audio_offset", 0.0))
        newest = max(Path(src).stat().st_mtime, Path(aud).stat().st_mtime)
        if proxy.exists() and proxy.stat().st_mtime > newest:
            chk = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(proxy)],
                                 capture_output=True, text=True)
            if "video" in chk.stdout and "audio" in chk.stdout:   # a copy cut short by a crash gets rebuilt
                proxy_state["ready"] = True
                return
        ins, amap = ["-i", src], "0:a"
        if aud != src:
            ins += ["-i", aud]
            amap = "1:a"
        af = f"adelay={int(off * 1000)}:all=1" if off > 0 else f"atrim=start={-off},asetpts=PTS-STARTPTS" if off < 0 else "anull"
        tmp = pv_dir / f"proxy.tmp{uuid.uuid4().hex[:6]}.mp4"   # its own name: two Studios on one reel never share it
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-map", "0:v", "-map", amap, "-af", af,
                            "-vf", "scale=-2:'min(1280,ih)'", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                            "-g", "15", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                            str(tmp)], capture_output=True, text=True)
        if r.returncode:
            tmp.unlink(missing_ok=True)
            proxy_state["error"] = "couldn't make the preview copy of the footage: " + r.stderr[-300:]
            return
        tmp.replace(proxy)
        proxy_state["ready"] = True
    threading.Thread(target=make_proxy, daemon=True).start()

    lufs_p = pv_dir / "lufs.json"
    lufs_lock = threading.Lock()

    def lufs(path):
        """Integrated loudness of a file, cached by path and modification time."""
        path = Path(path)
        key = f"{path}|{path.stat().st_mtime:.0f}"
        with lufs_lock:
            cache = load_json(lufs_p) if lufs_p.exists() else {}
            if key in cache:
                return cache[key]
        val = round(measure(path)[0], 1)
        with lufs_lock:
            cache = load_json(lufs_p) if lufs_p.exists() else {}
            cache[key] = val
            lufs_p.write_text(json.dumps(cache, indent=1))
        return val

    def voice_lufs():
        return lufs(proxy)

    def music_mix(music):
        if not music or not music.get("file"):
            return None
        f = Path(music["file"]).expanduser()
        if not f.exists():
            raise PreviewError(f"music file not found: {f}")
        gain = voice_lufs() + float(music.get("level", -11)) - lufs(f)
        return {"url": url_of(f), "gain_db": round(gain, 2), "duck": music.get("duck", True)}

    previews = {}

    def clip_tag(m, beat):
        """<video> b-roll stays a real <video> in the preview and follows the beat clock (preview.js)."""
        attrs = m.group(1)
        src = re.search(r"""\ssrc=["']([^"']+)["']""", attrs)
        if not src:
            return m.group(0)
        clip = src.group(1)
        clip = Path(unquote(urlparse(clip).path)) if clip.startswith("file:") else Path(clip).expanduser()
        clip = clip if clip.is_absolute() else wd / clip
        frm = re.search(r"""data-from=["']([\d.]+)["']""", attrs)
        attrs = re.sub(r"""\ssrc=["'][^"']*["']""", "", attrs)
        attrs = re.sub(r"""\sclass=["']([^"']*)["']""", lambda c: f' class="{c.group(1)} pv-clip"', attrs) if " class=" in attrs else attrs + ' class="pv-clip"'
        return (f'<video{attrs} src="{url_of(clip)}" data-beat="{beat["id"]}" data-from="{frm.group(1) if frm else 0}" '
                f'muted playsinline preload="auto"></video>')

    def build_preview(edl, start_src=None, autoplay=False):
        if not proxy_state["ready"]:
            raise PreviewError(proxy_state["error"] or "preparing the preview copy of your footage, one moment")
        err = io.StringIO()
        try:
            with redirect_stderr(err):
                P = render.plan(edl_p, edl=edl, log=lambda *a: None)
                data = render.stage_data(P)
                for b in data["beats"]:
                    b["html"] = number_tags(render.VIDEO_TAG.sub(lambda m: clip_tag(m, b), b["html"]))
                html = render.stage_html(data, P.edl, log=lambda *a: None)
        except SystemExit:
            raise PreviewError(err.getvalue().replace("error: ", "").strip() or "this edit can't be previewed")
        cues = []
        for c in P.cues:
            f = Path(c["file"]).expanduser()
            if not f.exists():
                f = SFX_DIR / (c["file"] if c["file"].endswith(".wav") else c["file"] + ".wav")
            if f.exists():
                cues.append({"t": round(c["t"], 3), "url": url_of(f), "gain_db": c["gain_db"]})
        v_lufs = voice_lufs()
        edl_full = P.edl
        pid = uuid.uuid4().hex[:10]
        pv = {"id": pid, "keep": P.keep, "segs": P.segs, "offsets": P.tm.offsets, "dur": P.dur,
              "start": min(P.tm.to_out(start_src), P.dur - 0.05) if start_src is not None else 0, "autoplay": autoplay,
              "moves": P.moves, "look": P.look, "seg_looks": P.seg_looks, "reframe_pts": P.reframe_pts,
              "tracks": [{**tr, "url": url_of(Path(tr["file"]).expanduser())} for tr in P.tracks if Path(tr["file"]).expanduser().exists()],
              "video": {"url": f"{base}proxy?v={int(proxy.stat().st_mtime)}", "origW": info.get("width"), "origH": info.get("height")},
              "crop": edl_full.get("crop"), "focus": edl_full.get("focus", [0.5, 0.5]),
              "punches": P.punches, "popouts": P.popouts,
              "bgOn": [[b["s"], b["e"]] for b in P.beats if b["layout"] in ("card", "split", "broll")],
              "split": [{"id": b["id"], "s": b["s"], "e": b["e"], "focus": b.get("focus")} for b in P.beats if b["layout"] == "split"],
              "split_focus": float(edl_full.get("split_focus", 0.3)), "box": list(render.SPLIT_BOX),
              "speech": [[w["s"], w["e"]] for c in P.captions for w in c["words"]],
              "music": music_mix(edl_full.get("music")), "music_pieces": P.music_pieces, "sfx": cues, "voice_lufs": v_lufs,
              "master_db": round(max(-6.0, min(12.0, TARGET_LUFS - v_lufs - 1.5)), 2)}
        html = html.replace('<img id="bg">', '<canvas id="bg" width="540" height="960"></canvas>', 1)
        html = html.replace("</body>", "<script>window.PREVIEW = " + json.dumps(pv, ensure_ascii=False) + ";</script>\n<script>"
                            + (TEMPLATES / "preview.js").read_text() + "</script>\n</body>")
        html = FILE_URI.sub(lambda m: url_of(unquote(m.group(1))), html)
        previews[pid] = html
        for old in list(previews)[:-6]:
            previews.pop(old, None)
        return {"id": pid, "keep": P.keep, "segs": P.segs, "offsets": P.tm.offsets, "dur": P.dur, "voice_lufs": v_lufs,
                "music_pieces": P.music_pieces,
                "captions": [{"s": c["s"], "e": c["e"], "words": [{"w": w["w"], "src": w["src"], "s": w["s"], "emph": w["emph"]} for w in c["words"]]}
                             for c in P.captions],
                "beats": [{k: b[k] for k in ("id", "s", "e", "layout", "note")} for b in P.beats]}

    # ---------- Ask Claude: redesign one scene from what the creator touched and asked for ----------
    STYLES_DIR = Path.home() / ".claude" / "skills" / "reel-style" / "styles"

    def ai_edit(edl, i, element, text, request):
        b = edl["beats"][i]
        style = edl.get("style") or "franck"
        rules = (STYLES_DIR / style / "style.md").read_text() if (STYLES_DIR / style / "style.md").exists() else ""
        ws = [w for w in info_words() if b["start"] - 0.05 <= w["s"] < b["end"]]
        said = " ".join(f'{w["w"]}@{w["s"]:.2f}' for w in ws)
        system = ("You are the motion designer of the creator's vertical reels (1080x1920 HTML scenes drawn over his footage). "
                  "You change ONE scene exactly as he asks and keep everything else in it as it is. Rules: follow the style pack below; "
                  "Montserrat for all text unless the pack says otherwise; no emoji (use <i data-icon=\"name\"> icons or inline SVG); "
                  "no outline, stroke or shadow on letters; no em-dashes in text; text 36px and up; never put graphics over his face "
                  "(keep the pack's zones); keep data-at times (they sync elements to his words, source seconds). "
                  "You have no tools and cannot fetch images: draw illustrations as inline SVG or with the icon set. "
                  "Answer with the complete new scene HTML between <scene-html> and </scene-html>, and, only if you need new classes, "
                  "CSS between <extra-css> and </extra-css>. Nothing else.")
        prompt = (f"STYLE PACK ({style}):\n{rules}\n\nICONS: {ICONS}\n\nCUSTOM CSS ALREADY IN THIS REEL:\n{edl.get('css', '')[:4000]}\n\n"
                  f"SCENE: \"{b.get('note', '')}\", layout {b.get('layout', 'full')}, from {b['start']:.2f}s to {b['end']:.2f}s (source).\n"
                  f"WHAT HE SAYS DURING IT (word@start): {said}\n\nCURRENT SCENE HTML:\n{b.get('html', '')}\n\n"
                  f"WHAT HE TOUCHED: {element}\n" + (f"(its text: \"{text}\")\n" if text else "") +
                  f"\nHIS REQUEST: {request}")
        r = subprocess.run([CLAUDE_BIN, "-p", "--tools", "", "--no-session-persistence", "--output-format", "text",
                            "--system-prompt", system], input=prompt, capture_output=True, text=True, timeout=240, cwd=str(wd))
        out = r.stdout
        m = re.search(r"<scene-html>(.*?)</scene-html>", out, re.S)
        if r.returncode or not m or "<" not in m.group(1):
            raise PreviewError("Claude couldn't redo that scene: " + (r.stderr.strip() or out.strip())[-300:])
        css = re.search(r"<extra-css>(.*?)</extra-css>", out, re.S)
        return {"html": m.group(1).strip(), "css": css.group(1).strip() if css else ""}

    def ai_edit_multi(edl, scenes, shared):
        """Several scenes in one Claude call, so they stay consistent with each other.
        scenes: [{"beat": i, "request": "only for this scene"}]; shared: what applies to all of them."""
        style = edl.get("style") or "franck"
        rules = (STYLES_DIR / style / "style.md").read_text() if (STYLES_DIR / style / "style.md").exists() else ""
        words = info_words()
        system = ("You are the motion designer of the creator's vertical reels (1080x1920 HTML scenes drawn over his footage). "
                  "You change SEVERAL scenes in one go, exactly as he asks: the request for all of them plus each scene's own "
                  "request, and keep everything else in each scene as it is. Keep the scenes consistent with each other. Rules: "
                  "follow the style pack below; Montserrat for all text unless the pack says otherwise; no emoji (use "
                  "<i data-icon=\"name\"> icons or inline SVG); no outline, stroke or shadow on letters; no em-dashes in text; "
                  "text 36px and up; never put graphics over his face (keep the pack's zones); keep data-at times (they sync "
                  "elements to his words, source seconds); a graphic must show what he says during that scene. You have no tools "
                  "and cannot fetch images: draw illustrations as inline SVG or with the icon set. Answer with each changed "
                  "scene's complete new HTML between <scene n=\"N\"> and </scene> (N = the scene number given), every scene "
                  "listed, and, only if you need new classes, CSS between <extra-css> and </extra-css>. Nothing else.")
        blocks = []
        for k, sc in enumerate(scenes, 1):
            b = edl["beats"][int(sc["beat"])]
            said = " ".join(f'{w["w"]}@{w["s"]:.2f}' for w in words if b["start"] - 0.05 <= w["s"] < b["end"])
            blocks.append(f"=== SCENE {k}: \"{b.get('note', '')}\", layout {b.get('layout', 'full')}, "
                          f"{b['start']:.2f}s to {b['end']:.2f}s (source)\nWHAT HE SAYS (word@start): {said}\n"
                          f"CURRENT HTML:\n{b.get('html', '')}\n"
                          f"REQUEST FOR THIS SCENE ONLY: {(sc.get('request') or '').strip() or '(none, apply the request for all)'}")
        prompt = (f"STYLE PACK ({style}):\n{rules}\n\nICONS: {ICONS}\n\nCUSTOM CSS ALREADY IN THIS REEL:\n{edl.get('css', '')[:4000]}\n\n"
                  f"HIS REQUEST FOR ALL {len(scenes)} SCENES: {shared.strip() or '(none, each scene has its own)'}\n\n" + "\n\n".join(blocks))
        r = subprocess.run([CLAUDE_BIN, "-p", "--tools", "", "--no-session-persistence", "--output-format", "text",
                            "--system-prompt", system], input=prompt, capture_output=True, text=True, timeout=480, cwd=str(wd))
        out = r.stdout
        got = {int(m.group(1)): m.group(2).strip() for m in re.finditer(r"<scene n=[\"']?(\d+)[\"']?>(.*?)</scene>", out, re.S)}
        res = [{"beat": int(sc["beat"]), "html": got[k]} for k, sc in enumerate(scenes, 1) if "<" in got.get(k, "")]
        if r.returncode or not res:
            raise PreviewError("Claude couldn't redo those scenes: " + (r.stderr.strip() or out.strip())[-300:])
        css = re.search(r"<extra-css>(.*?)</extra-css>", out, re.S)
        return {"scenes": res, "missing": [int(sc["beat"]) for k, sc in enumerate(scenes, 1) if "<" not in got.get(k, "")],
                "css": css.group(1).strip() if css else ""}

    def info_words():
        return load_json(wd / "words.json")["words"]

    ICONS = ", ".join(re.findall(r"^\s+['\"]?([a-z0-9-]+)['\"]?\s*:", (TEMPLATES / "icons.js").read_text(), re.M))

    # ---------- sound effects: the kit, his own made-from-a-description sounds ----------
    import sys
    sys.path.insert(0, str(SFX_DIR.parent / "scripts"))
    import synth

    def list_sfx():
        out = []
        for f in sorted(SFX_DIR.glob("*.wav")) + sorted((SFX_DIR / "custom").glob("*.wav")):
            if f.name.startswith("."):
                continue
            rj = f.with_suffix(".json") if f.parent.name == "custom" else SFX_DIR.parent / "recipes" / (f.stem + ".json")
            desc = ""
            if rj.exists():
                try:
                    desc = load_json(rj).get("description", "")
                except ValueError:
                    pass
            out.append({"name": f.stem, "path": str(f), "custom": f.parent.name == "custom", "description": desc})
        return out

    SYNTH_SYSTEM = ("You design short sound effects for vertical reels by writing a recipe for a small synthesizer. "
                    "Output ONLY one JSON object, nothing else. Schema: " + (synth.__doc__ or "").split("Recipe:", 1)[-1] +
                    "\nTaste: sounds you could touch (taps, clicks, paper, coins, keys, soft hits, a warm chime); never lasers, "
                    "sci-fi chirps or harsh noise. Keep it 0.1 to 3 s, at most 6 layers. Include \"name\" (2-3 words) and "
                    "\"description\" (one line).")

    def make_sfx(description):
        want = synth.slug(description)
        for s in list_sfx():   # an existing sound with that name: use it
            if s["name"] == want:
                return s
        r = subprocess.run([CLAUDE_BIN, "-p", "--tools", "", "--no-session-persistence", "--output-format", "text",
                            "--system-prompt", SYNTH_SYSTEM], input=f"Sound to design: {description}",
                           capture_output=True, text=True, timeout=180)
        m = re.search(r"\{.*\}", r.stdout, re.S)
        if r.returncode or not m:
            raise PreviewError("Claude couldn't design that sound: " + (r.stderr or r.stdout).strip()[-200:])
        recipe = json.loads(m.group(0))
        recipe.setdefault("description", description)
        name = synth.slug(recipe.get("name") or description)
        dst = SFX_DIR / "custom" / f"{name}.wav"
        k = 2
        while dst.exists():
            dst = SFX_DIR / "custom" / f"{name}-{k}.wav"
            k += 1
        synth.write(synth.render(recipe), dst)
        dst.with_suffix(".json").write_text(json.dumps(recipe, indent=1, ensure_ascii=False))
        return {"name": dst.stem, "path": str(dst), "custom": True, "description": recipe.get("description", description)}

    # ---------- CapCut-style tools (Oct 28 2026): beat markers, the voice polish sample, images, Ask Claude ----------
    beats_p = pv_dir / "beats.json"

    def music_beats(path):
        """Beat times (seconds into the track) for snapping and the beat marks on the music lane: spectral-flux onsets,
        tempo by autocorrelation (70-140 BPM), then the beat grid placed where the onsets line up. Cached per file."""
        import numpy as np
        path = Path(path)
        key = f"{path}|{path.stat().st_mtime:.0f}"
        cache = load_json(beats_p) if beats_p.exists() else {}
        if key in cache:
            return cache[key]
        sr, hop, nfft = 22050, 512, 2048
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-t", "240", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                             capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.float32)
        if len(x) < sr * 2:
            return {"bpm": None, "beats": []}
        frames = np.lib.stride_tricks.sliding_window_view(x, nfft)[::hop] * np.hanning(nfft)
        mag = np.log1p(np.abs(np.fft.rfft(frames, axis=1)) * 10)
        flux = np.maximum(0, np.diff(mag, axis=0)).sum(axis=1)
        flux = (flux - flux.mean()) / (flux.std() + 1e-9)
        fps = sr / hop
        ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
        lags = np.arange(int(fps * 60 / 140), int(fps * 60 / 70) + 1)   # 70-140 BPM: a fast track reads as half time, beats you can cut on
        lag = lags[np.argmax(ac[lags])]
        bpm = 60 * fps / lag
        phase = max(range(int(lag)), key=lambda p: flux[p::lag].sum())
        beats = [round((p + 1) / fps, 3) for p in np.arange(phase, len(flux), lag / 1.0).astype(int)]
        out = {"bpm": round(float(bpm), 1), "beats": beats}
        cache[key] = out
        beats_p.write_text(json.dumps(cache))
        return out

    def voice_sample(voice, at):
        """8 s of his voice around `at` (source seconds) with the voice polish applied, and the same 8 s untouched,
        so he can compare before he renders (the render uses the same filters: audio.voice_chain)."""
        from audio import voice_chain
        start = max(0.0, float(at) - 1.0)
        outs = {}
        for name, chain in (("before", ""), ("after", voice_chain(voice))):
            f = pv_dir / f"voice_{name}.wav"
            r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.2f}", "-t", "8", "-i", str(proxy), "-vn",
                                "-af", "aresample=48000" + ("," + chain if chain else "") + ",loudnorm=I=-16:TP=-1.5",
                                str(f)], capture_output=True, text=True)
            if r.returncode:
                raise PreviewError("couldn't make the voice sample: " + r.stderr[-200:])
            outs[name] = url_of(f) + f"&v={int(time.time() * 1000)}"
        return outs

    AI_KEYS = ("keep", "speed", "freeze", "moves", "overlays", "look", "voice", "markers", "caption_anim", "caption_look",
               "caption_y", "captions", "emph_at", "plain_at", "fix", "sfx", "music", "keep_pauses", "max_pause",
               "fkf", "clip_looks", "transitions", "audio_tracks", "format", "format_mode", "format_y", "reframe", "locks")

    def ai_command(edl, request, playhead, selection):
        """Ask Claude to make any edit in the Studio: it answers with new values for the edit's fields (never the
        scene designs, which have their own Ask Claude), applied in the page as one undo step."""
        words = info_words()
        said = " ".join(f'{w["w"]}@{w["s"]:.2f}-{w["e"]:.2f}' for w in words)
        cur = {k: edl[k] for k in AI_KEYS if k in edl}
        scenes = [{"i": i, "note": b.get("note", ""), "start": b["start"], "end": b["end"], "layout": b.get("layout", "full")}
                  for i, b in enumerate(edl.get("beats", []))]
        system = (
            "You are the editor inside the creator's Reel Studio, a CapCut-like editor for his vertical (1080x1920) talking-head reels. "
            "You change the edit exactly as he asks by returning new values for some fields of the edit (edl). All times are SOURCE "
            "seconds of his recording (the word list gives each word's start-end). Fields you may set (anything else is ignored):\n"
            "keep: [[start, end], ...] the parts of the recording that stay (cut between phrases, on word edges, never mid-word).\n"
            "speed: [{start, end, rate}] play that part at rate 0.25-4 (pitch kept).\n"
            "freeze: [{at, dur}] hold the frame at `at` for dur seconds (0.1-10), silent.\n"
            "moves: [{start, end, from: {z, x, y}, to: {z, x, y}, ease: smooth|linear|none}] zoom/pan of the footage: z >= 1 is zoom "
            "(1.15 a punch-in, 1.35 a close-up), x / y shift the view by that fraction of the zoomed frame (-0.3..0.3, only visible "
            "when zoomed); ease none = hold `from` (a hard punch-in).\n"
            "overlays: [{id, kind: text|sticker|shape|image|effect, start, end, x, y (centre in px, 1080x1920; keep text inside "
            "x 80-1000, y 240-1440: Instagram covers the rest), scale, rot (deg), opacity, anim: pop|fade|up|slide|type|none, "
            "out: fade|none, to: {x, y, scale, rot, opacity} (optional: it moves there over its life)}]. text: {text, preset: "
            "title|sub|pill|tag|number|quote, color, size}; sticker: {icon (from the icon list), size, color}; shape: {shape: "
            "arrow|ring|box|underline|dot|bar, color, stroke}; image: {src (absolute path), w}; effect: {effect: vignette|grain|"
            "light-leak|flash|letterbox|scanlines|sparkles|dim, amount 0-100}. Keep existing ids; new ids like \"o\" + 6 letters.\n"
            "look: {filter: warm|golden|cool|film|moody|vivid|clean|mono, strength 0-100, brightness, contrast, saturation, "
            "temperature (each -50..50), vignette 0-100}.\n"
            "voice: {denoise 0-100, enhance true|false}.\n"
            "fkf: footage keyframes [{at, z (zoom >= 1), x, y (pan -0.3..0.3), ease: linear|in|out|inout|back|hold}]: zoom and pan "
            "of his footage animated between keyframes (they hold inside the clip they sit in). Prefer fkf over moves for new zooms.\n"
            "overlays may also carry kf: [{t (seconds from the overlay's start), x, y, scale, rot, opacity, ease}] for keyframed motion.\n"
            "look may carry wheels: {lift|gamma|gain: {x, y (a point in the unit colour disk, -1..1), l (-1..1)}}. "
            "clip_looks: [{start, end, look}] a grade for one clip, added to the reel's look.\n"
            "transitions: [{at (source start of the clip after a cut), type: flash|dip|zoom|blur|shake, dur 0.1-1.5}].\n"
            "audio_tracks: [{id, file (absolute path), start, end, offset (seconds into the file), gain_db, fade_in, fade_out}].\n"
            "format: 9:16|4:5|1:1|16:9, format_mode: fill|fit. reframe: auto (follow his face when the footage is wider than 9:16).\n"
            "locks: clip edges he placed by hand (source seconds): never snapped; add the new edge when you move one on purpose.\n"
            "markers: [{at, label, color}].\n"
            "caption_anim: pop|rise|type|bounce|highlight|none. caption_y: caption centre height 260-1400. captions: false to hide.\n"
            "emph_at / plain_at: source start times of single caption words made big / kept small. fix: [{at, w}] caption text "
            "corrections (at = the word's start).\n"
            "sfx: [{at, file (kit name), gain_db}]. music: {file, level (dB under the voice, -24..-4), duck, start, end, offset, "
            "drops: [{start, end, mode: pause|mute}]}. keep_pauses, max_pause: pacing.\n"
            "Taste: Montserrat only, no outline or shadow on letters, no emoji, no em-dashes in on-screen text, phone-legible "
            "sizes, never cover his face with text. Return a field only if you change it, and return the WHOLE new value of that "
            "field (the full list, with the items you didn't change). Answer with one JSON object and nothing else: "
            "{\"set\": {field: value, ...}, \"say\": \"one short sentence: what you changed\"}.")
        prompt = (f"ICONS: {ICONS}\nSOUND EFFECTS: {', '.join(s['name'] for s in list_sfx())}\n"
                  f"SCENES (designed graphics, you can't change them here): {json.dumps(scenes, ensure_ascii=False)}\n"
                  f"RECORDING LENGTH: {load_json(wd / 'words.json')['duration']:.2f}s\nWORDS (word@start-end): {said}\n\n"
                  f"CURRENT VALUES: {json.dumps(cur, ensure_ascii=False)}\n\n"
                  f"PLAYHEAD: {float(playhead):.2f}s (source)\nSELECTED: {json.dumps(selection or None, ensure_ascii=False)}\n\n"
                  f"HIS REQUEST: {request}")
        r = subprocess.run([CLAUDE_BIN, "-p", "--tools", "", "--no-session-persistence", "--output-format", "text",
                            "--system-prompt", system], input=prompt, capture_output=True, text=True, timeout=300, cwd=str(wd))
        m = re.search(r"\{.*\}", r.stdout, re.S)
        if r.returncode or not m:
            raise PreviewError("Claude couldn't do that edit: " + (r.stderr.strip() or r.stdout.strip())[-300:])
        try:
            ans = json.loads(m.group(0))
        except ValueError:
            raise PreviewError("Claude's answer wasn't readable; try saying it differently")
        sets = {k: v for k, v in (ans.get("set") or {}).items() if k in AI_KEYS}
        err = validate({**edl, **sets})
        if err:
            raise PreviewError("Claude's edit didn't hold up: " + err)
        return {"set": sets, "say": ans.get("say", "")}

    # ---------- colour: auto adjust and color match (Look tab) ----------
    def frame_stats(a, b, n=6):
        """Per-channel statistics of a few frames of the footage between source seconds a and b."""
        import numpy as np
        px = []
        for k in range(n):
            t = a + (b - a) * (k + 0.5) / n
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(proxy), "-frames:v", "1", "-vf", "scale=160:-2",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            if raw:
                px.append(np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3) / 255.0)
        if not px:
            raise PreviewError("couldn't read frames of that clip")
        x = np.concatenate(px)
        return {"lo": np.percentile(x, 1, axis=0), "hi": np.percentile(x, 99, axis=0), "mean": x.mean(axis=0), "std": x.std(axis=0)}

    def color_auto(a, b):
        """Levels and white balance for one clip, as a grade (rgb_gain / rgb_lift): the darkest 1 % goes near black, the
        brightest near white, and the channels are pulled 45 % of the way to neutral grey (a gentle grey-world)."""
        st = frame_stats(a, b)
        lo, hi = float(st["lo"].mean()), float(st["hi"].mean())
        g = max(0.75, min(1.35, (0.96 - 0.03) / max(0.05, hi - lo)))   # gentle: his footage is often moody on purpose
        l = max(-0.15, min(0.15, (0.03 - lo * g) / max(0.05, 1 - lo)))
        m = st["mean"] * g + l * (1 - st["mean"])
        wb = [max(0.88, min(1.15, 1 + 0.45 * (float(m.mean()) / max(1e-3, float(c)) - 1))) for c in m]
        return {"rgb_gain": [round(g * w, 4) for w in wb], "rgb_lift": [round(l, 4)] * 3}

    def color_match(ref, clips):
        """Each clip graded to look like the reference clip: per channel, its spread and its average brought to the reference's."""
        r = frame_stats(*ref)
        out = []
        for a, b in clips:
            c = frame_stats(a, b)
            gains = [max(0.7, min(1.5, float(r["std"][i]) / max(1e-3, float(c["std"][i])))) for i in range(3)]
            lifts = [max(-0.15, min(0.15, (float(r["mean"][i]) - float(c["mean"][i]) * gains[i]) / max(0.05, 1 - float(c["mean"][i])))) for i in range(3)]
            out.append({"start": a, "end": b, "look": {"rgb_gain": [round(x, 4) for x in gains], "rgb_lift": [round(x, 4) for x in lifts]}})
        return out

    # ---------- history: every save (backups/) and every final render (versions/) ----------
    def history():
        out = []
        for d in sorted((wd / "versions").iterdir() if (wd / "versions").exists() else [], reverse=True):
            if (d / "edl.json").exists():
                out.append({"kind": "render", "id": "v:" + d.name, "when": d.name, "video": url_of(d / "reel.mp4") if (d / "reel.mp4").exists() else None,
                            "thumb": url_of(d / "thumb.jpg") if (d / "thumb.jpg").exists() else None})
        for f in sorted(backups.glob("edl_2*.json"), reverse=True):
            out.append({"kind": "unsaved" if f.stem.endswith("_unsaved") else "save", "id": "b:" + f.name,
                        "when": f.stem.replace("edl_", "").replace("_unsaved", "")})
        return out

    def history_edl(hid):
        kind, name = hid.split(":", 1)
        f = (wd / "versions" / Path(name).name / "edl.json") if kind == "v" else backups / Path(name).name
        if not f.exists():
            raise PreviewError("that version is gone")
        return load_json(f)

    # ---------- media: his own clips, photos and sounds for the extra tracks ----------
    media_dir = wd / "media"
    MEDIA_EXT = {".mp4": "video", ".mov": "video", ".m4v": "video", ".webm": "video", ".png": "image", ".jpg": "image",
                 ".jpeg": "image", ".webp": "image", ".gif": "image", **{x: "audio" for x in AUDIO_EXT}}

    def list_media():
        out = []
        for f in sorted(media_dir.iterdir() if media_dir.exists() else [], key=lambda x: -x.stat().st_mtime):
            kind = MEDIA_EXT.get(f.suffix.lower())
            if not kind or f.name.startswith("."):
                continue
            item = {"name": f.name, "path": str(f), "url": url_of(f), "kind": kind}
            if kind in ("video", "audio"):
                r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True)
                try:
                    item["dur"] = round(float(r.stdout.strip()), 2)
                except ValueError:
                    item["dur"] = None
            out.append(item)
        return out

    # ---------- music beds ----------
    music_dir = wd / "music"

    def describe(f, label):
        meta = {}
        pj = f.parent / "prompt.json"
        if pj.exists():
            try:
                pjd = load_json(pj)
                take = next((t for t in pjd.get("takes", []) if t.get("file") == f.name), {})
                meta = {"prompt": pjd.get("prompt"), "bpm": take.get("bpm", pjd.get("bpm")), "seed": take.get("seed"),
                        "length": take.get("length")}
            except (ValueError, KeyError):
                pass
        return {"path": str(f), "url": url_of(f), "name": f.stem, "where": label, "mtime": f.stat().st_mtime, **meta}

    def list_music():
        out, seen = [], set()
        for f in sorted(music_dir.rglob("*"), key=lambda x: -x.stat().st_mtime) if music_dir.exists() else []:
            if f.suffix.lower() in AUDIO_EXT and ".raw" not in f.parts:
                out.append(describe(f, "uploaded" if "uploads" in f.parts else "this reel"))
                seen.add(f.resolve())
        lib = [f for f in LIBRARY.rglob("*") if f.suffix.lower() in AUDIO_EXT and ".raw" not in f.parts] if LIBRARY.exists() else []
        for f in sorted(lib, key=lambda x: -x.stat().st_mtime)[:30]:
            if f.resolve() not in seen:
                out.append(describe(f, "library"))
        return out

    def run_gen(prompt, bpm, duration, seed):
        out = music_dir / time.strftime("gen_%Y%m%d_%H%M%S")
        gen.update(running=True, lines=[], ok=None, out=None, prompt=prompt, started=time.time())
        cmd = [*sh(MUSIC_GEN), "gen", prompt, "--duration", str(int(duration)), "--out", str(out)]
        if bpm:
            cmd += ["--bpm", str(int(bpm))]
        if seed:
            cmd += ["--seed", str(int(seed))]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=wd)
        for line in p.stdout:
            line = line.strip()
            if line:
                gen["lines"] = (gen["lines"] + [line])[-30:]
            m = re.match(r"OUT: (.+?\.wav)", line)
            if m:
                f = Path(m.group(1))
                gen["out"] = str(f if f.is_absolute() else (wd / f).resolve())
        ok = p.wait() == 0
        if ok and not gen["out"]:
            found = sorted(out.glob("*.wav"))
            gen["out"] = str(found[0]) if found else None
        gen.update(running=False, ok=ok and bool(gen["out"]))

    def run_render(draft):
        job.update(running=True, kind="preview" if draft else "final", lines=[], ok=None, started=time.time(), finished=None)
        cmd = [*sh(SKILL_DIR / "reel"), "render", str(edl_p)] + (["--draft"] if draft else [])
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in p.stdout:
            job["lines"] = (job["lines"] + [line.rstrip()])[-60:]
        ok = p.wait() == 0
        if ok and not draft:
            job["lines"].append("self-check...")
            c = subprocess.run([*sh(SKILL_DIR / "reel"), "check", str(edl_p)], capture_output=True, text=True)
            job["lines"] += c.stdout.splitlines()[:8]
        job.update(running=False, ok=ok, finished=time.time())

    def get(h, path):
        """Answer a GET for this Studio (path relative to its base, starting with /); unknown paths get a 404."""
        if path in ("/", "/index.html"):
            return h.send(200, (TEMPLATES / "review.html").read_text(), "text/html; charset=utf-8")
        if path == "/icons.js":
            return h.send(200, (TEMPLATES / "icons.js").read_text(), "text/javascript; charset=utf-8")
        if path == "/version":
            return h.json({"version": version()})
        if path == "/state":
            words = load_json(wd / "words.json")
            return h.json({"edl": load_json(edl_p), "version": version(), "render": load_json(wd / "render.json"),
                           "words": [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in words["words"]],
                           "source_duration": words["duration"], "reel": edl_p.parent.name, "icons": ICONS.split(", ")})
        if path == "/favicon.ico":
            return h.send(204)
        if path == "/notes":
            return h.send(200, notes_p.read_bytes(), "application/json")
        if path == "/render":
            return h.json(job)
        if path == "/video":
            return h.serve_file(Path(load_json(wd / "render.json")["output"]))
        if path == "/proxy":
            if not proxy_state["ready"]:
                return h.send(503, proxy_state["error"] or "preparing")
            return h.serve_file(proxy)
        if path == "/proxy-status":
            return h.json(proxy_state)
        if path == "/file":
            f = Path(parse_qs(urlparse(h.path).query).get("p", [""])[0]).expanduser().resolve()
            if not f.is_file() or HOME not in f.parents:
                return h.send(404, "not found")
            return h.serve_file(f)
        m = re.match(r"/preview/([0-9a-f]+)$", path)
        if m:
            html = previews.get(m.group(1))
            return h.send(200, html, "text/html; charset=utf-8") if html else h.send(404, "expired preview")
        if path == "/music":
            return h.json({"beds": list_music(), "gen": {k: gen[k] for k in ("running", "ok", "out", "prompt", "started")}})
        if path == "/music/gen":
            return h.json(gen)
        if path == "/sfx":
            return h.json(list_sfx())
        if path == "/filmstrip":   # one small frame per second of the footage, side by side: the clip thumbnails
            fs = pv_dir / "filmstrip.jpg"
            if not proxy_state["ready"]:
                return h.send(503, "preparing")
            if not fs.exists() or fs.stat().st_mtime < proxy.stat().st_mtime:
                n = int(info["duration"]) + 1
                tmp = pv_dir / f"filmstrip.tmp{uuid.uuid4().hex[:6]}.jpg"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(proxy), "-vf", f"fps=1,scale=54:96,tile={n}x1",
                                "-frames:v", "1", "-q:v", "5", str(tmp)], capture_output=True)
                if tmp.exists():
                    tmp.replace(fs)
            return h.serve_file(fs) if fs.exists() else h.send(404, "no filmstrip")
        if path == "/history":
            return h.json(history())
        if path == "/media":
            return h.json(list_media())
        if path == "/music/beats":
            f = Path(parse_qs(urlparse(h.path).query).get("p", [""])[0]).expanduser().resolve()
            if not f.is_file() or HOME not in f.parents:
                return h.json({"error": "not found"}, 404)
            try:
                return h.json(music_beats(f))
            except Exception as e:   # beat marks are a convenience: never break the Studio over them
                return h.json({"bpm": None, "beats": [], "error": str(e)[:120]})
        if path == "/music/lufs":
            f = Path(parse_qs(urlparse(h.path).query).get("p", [""])[0]).expanduser().resolve()
            if not f.is_file() or HOME not in f.parents:
                return h.json({"error": "not found"}, 404)
            return h.json({"lufs": lufs(f), "voice_lufs": voice_lufs() if proxy_state["ready"] else None})
        h.send(404, "not found")

    def post(h, path, body):
        """Answer a POST for this Studio; unknown paths get a 404."""
        if path == "/notes":
            json.loads(body)  # refuse anything that is not valid JSON
            notes_p.write_bytes(body)
            return h.send(200, "ok")
        m = re.match(r"/frame/(n\d+)$", path)
        if m:
            (frames / f"{m.group(1)}.jpg").write_bytes(base64.b64decode(body.split(b",", 1)[-1]))
            return h.send(200, "ok")
        if path == "/edl":
            if job["running"]:
                return h.json({"error": "a render is running; save again when it finishes"}, 409)
            try:
                edl = json.loads(body)
            except ValueError:
                return h.json({"error": "that was not valid JSON"}, 400)
            err = validate(edl)
            if err:
                return h.json({"error": err}, 400)
            stamp = time.strftime("%Y%m%d_%H%M%S")
            # never overwrite a newer edl.json (Claude or another tab changed it after this page loaded):
            # keep the Studio's version aside and let the creator reload the latest
            sent = h.headers.get("X-Edl-Version")
            if sent and sent != version():
                (backups / f"edl_{stamp}_unsaved.json").write_bytes(body)
                return h.json({"error": "edl.json changed since you opened the Studio", "conflict": True,
                               "kept": f"backups/edl_{stamp}_unsaved.json"}, 409)
            (backups / f"edl_{stamp}.json").write_bytes(edl_p.read_bytes())
            for old in sorted(backups.glob("edl_2*[0-9].json"))[:-20]:  # keep the 20 newest Studio saves
                old.unlink()
            edl_p.write_text(json.dumps(edl, indent=2, ensure_ascii=False))
            return h.json({"ok": True, "backup": f"backups/edl_{stamp}.json", "version": version()})
        if path == "/preview":
            q = parse_qs(urlparse(h.path).query)
            try:
                edl = json.loads(body)
            except ValueError:
                return h.json({"error": "that was not valid JSON"}, 400)
            err = validate(edl)
            if err:
                return h.json({"error": err}, 400)
            try:
                return h.json(build_preview(edl, float(q["src"][0]) if "src" in q else None, q.get("play", ["0"])[0] == "1"))
            except PreviewError as e:
                return h.json({"error": str(e)}, 409)
            except (ValueError, KeyError, OSError) as e:   # e.g. a footage copy ffmpeg can't measure
                return h.json({"error": f"the preview couldn't be built ({type(e).__name__}: {str(e)[:120]})"}, 500)
        if path == "/ai-edit":
            q = json.loads(body or b"{}")
            try:
                return h.json(ai_edit(q["edl"], int(q["beat"]), q.get("element", ""), q.get("text", ""), q["request"].strip()))
            except PreviewError as e:
                return h.json({"error": str(e)}, 502)
            except subprocess.TimeoutExpired:
                return h.json({"error": "Claude took too long; try a simpler request"}, 504)
            except FileNotFoundError:
                return h.json({"error": "the claude command isn't installed on this Mac"}, 501)
        if path == "/ai-edit-multi":
            q = json.loads(body or b"{}")
            try:
                if not q.get("scenes"):
                    return h.json({"error": "pick at least one scene"}, 400)
                if not (q.get("request") or "").strip() and not any((s.get("request") or "").strip() for s in q["scenes"]):
                    return h.json({"error": "tell Claude what you want first"}, 400)
                return h.json(ai_edit_multi(q["edl"], q["scenes"][:12], q.get("request") or ""))
            except PreviewError as e:
                return h.json({"error": str(e)}, 502)
            except subprocess.TimeoutExpired:
                return h.json({"error": "Claude took too long; try fewer scenes at once"}, 504)
            except FileNotFoundError:
                return h.json({"error": "the claude command isn't installed on this Mac"}, 501)
            except (IndexError, KeyError, ValueError):
                return h.json({"error": "one of those scenes no longer exists; reselect them"}, 400)
        if path == "/ai-command":
            q = json.loads(body or b"{}")
            if not (q.get("request") or "").strip():
                return h.json({"error": "tell Claude what you want first"}, 400)
            try:
                return h.json(ai_command(q["edl"], q["request"].strip(), q.get("playhead", 0), q.get("selection")))
            except PreviewError as e:
                return h.json({"error": str(e)}, 502)
            except subprocess.TimeoutExpired:
                return h.json({"error": "Claude took too long; try a smaller request"}, 504)
            except FileNotFoundError:
                return h.json({"error": "the claude command isn't installed on this Mac"}, 501)
        if path == "/voice-sample":
            q = json.loads(body or b"{}")
            if not proxy_state["ready"]:
                return h.json({"error": "the preview copy of your footage is still being made"}, 409)
            try:
                return h.json(voice_sample(q.get("voice") or {}, q.get("at", 0)))
            except PreviewError as e:
                return h.json({"error": str(e)}, 500)
        if path == "/color/auto":
            q = json.loads(body or b"{}")
            try:
                return h.json({"clips": [{"start": a, "end": b, "look": color_auto(a, b)} for a, b in q["clips"]]})
            except PreviewError as e:
                return h.json({"error": str(e)}, 500)
        if path == "/color/match":
            q = json.loads(body or b"{}")
            try:
                return h.json({"clips": color_match(q["ref"], q["clips"])})
            except PreviewError as e:
                return h.json({"error": str(e)}, 500)
        if path == "/history/load":
            try:
                return h.json({"edl": history_edl(json.loads(body or b"{}")["id"])})
            except (PreviewError, KeyError, ValueError) as e:
                return h.json({"error": str(e) or "that version can't be read"}, 404)
        if path == "/upload-media":
            name = re.sub(r"[^\w.\- ]", "_", Path(unquote(parse_qs(urlparse(h.path).query).get("name", ["file"])[0])).name)
            if Path(name).suffix.lower() not in MEDIA_EXT:
                return h.json({"error": "that file type isn't supported (video, photo or audio)"}, 400)
            media_dir.mkdir(exist_ok=True)
            dst, k = media_dir / name, 2
            while dst.exists():
                dst = media_dir / f"{Path(name).stem}-{k}{Path(name).suffix}"
                k += 1
            dst.write_bytes(body)
            return h.json({"ok": True, "path": str(dst)})
        if path == "/upload-image":
            name = Path(unquote(parse_qs(urlparse(h.path).query).get("name", ["image.png"])[0])).name
            name = re.sub(r"[^\w.\- ]", "_", name)
            if Path(name).suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"):
                return h.json({"error": "that isn't an image (png, jpg, webp, gif, svg)"}, 400)
            up = wd / "overlays"
            up.mkdir(exist_ok=True)
            dst = up / name
            k = 2
            while dst.exists():
                dst = up / f"{Path(name).stem}-{k}{Path(name).suffix}"
                k += 1
            dst.write_bytes(body)
            return h.json({"ok": True, "path": str(dst), "url": url_of(dst)})
        if path == "/sfx/make":
            q = json.loads(body or b"{}")
            try:
                return h.json(make_sfx((q.get("description") or "").strip() or "soft tap"))
            except (PreviewError, ValueError) as e:
                return h.json({"error": str(e) or "that recipe didn't work, try describing it differently"}, 502)
            except subprocess.TimeoutExpired:
                return h.json({"error": "Claude took too long; try again"}, 504)
        if path == "/music/gen":
            if gen["running"]:
                return h.json({"error": "a beat is already being generated"}, 409)
            if job["running"]:
                return h.json({"error": "wait for the render to finish (this Mac can't do both at once)"}, 409)
            if not MUSIC_GEN.exists():
                return h.json({"error": "the music generator (capcut) isn't installed"}, 404)
            busy = guard() if guard else None
            if busy:
                return h.json({"error": busy}, 409)
            q = json.loads(body or b"{}")
            prompt = (q.get("prompt") or "").strip()
            if not prompt:
                return h.json({"error": "describe the sound first"}, 400)
            threading.Thread(target=run_gen, args=(prompt, q.get("bpm"), q.get("duration") or 60, q.get("seed")), daemon=True).start()
            return h.json({"ok": True})
        if path == "/music/upload":
            name = Path(unquote(parse_qs(urlparse(h.path).query).get("name", ["track.mp3"])[0])).name
            name = re.sub(r"[^\w.\- ]", "_", name)
            if Path(name).suffix.lower() not in AUDIO_EXT:
                return h.json({"error": "that isn't an audio file (wav, mp3, m4a, aac, flac, aiff, ogg)"}, 400)
            up = music_dir / "uploads"
            up.mkdir(parents=True, exist_ok=True)
            (up / name).write_bytes(body)
            return h.json({"ok": True, "path": str(up / name)})
        if path == "/render":
            if job["running"]:
                return h.json({"error": "already rendering"}, 409)
            if gen["running"]:
                return h.json({"error": "a new beat is being generated; render when it's done (this Mac can't do both at once)"}, 409)
            busy = guard() if guard else None
            if busy:
                return h.json({"error": busy}, 409)
            draft = json.loads(body or b"{}").get("draft", True)
            threading.Thread(target=run_render, args=(draft,), daemon=True).start()
            return h.json({"ok": True})
        h.send(404, "not found")

    return SimpleNamespace(get=get, post=post, job=job, gen=gen, wd=wd, edl_p=edl_p, proxy_state=proxy_state)


def open_in_app(port, edl_p):
    """The Reel app already serves this port: ask it to open this reel. Returns the URL, or None if it isn't the app."""
    import urllib.request
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/open-external", method="POST",
                                     data=json.dumps({"edl": str(edl_p)}).encode())
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read()).get("url")
    except (OSError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    edl_p = Path(a.edl).resolve()
    if not (edl_p.parent / "render.json").exists():
        die("render this edl once first: reel render " + a.edl)
    studio = make_studio(edl_p)

    class H(Handler):
        def do_GET(self):
            studio.get(self, self.path.split("?")[0])

        do_HEAD = do_GET

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            studio.post(self, self.path.split("?")[0], body)

    try:
        srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    except OSError:
        url = open_in_app(a.port, edl_p)
        if not url:
            die(f"port {a.port} is busy (another Studio?). Try --port {a.port + 1}")
        print(f"Reel app is running: opened this reel in it, {url}")
        if not a.no_open:
            open_target(url)
        return
    url = f"http://localhost:{a.port}/"
    print(f"Reel Studio: {url}  (edits save to {edl_p}, notes to {edl_p.parent / 'notes.json'})")
    if not a.no_open:
        open_target(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
