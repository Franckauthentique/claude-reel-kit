"""Shared helpers for the reel editor: paths, ffmpeg, whisper, silence detection, time mapping."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
MODELS = SKILL_DIR / "models"
TEMPLATES = SKILL_DIR / "templates"
W, H, FPS = 1080, 1920, 30


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        die(f"{cmd[0]} failed:\n{r.stderr[-2000:]}")
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)])
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    rot = 0
    if v:
        for sd in v.get("side_data_list", []):
            if "rotation" in sd:
                rot = int(sd["rotation"])
    w, h = (v["width"], v["height"]) if v else (0, 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    return {"duration": float(d["format"]["duration"]), "w": w, "h": h,
            "has_video": v is not None, "has_audio": a is not None}


def whisper_model():
    for name in ("ggml-large-v3-turbo.bin", "ggml-medium.bin", "ggml-small.bin"):
        p = MODELS / name
        if p.exists() and p.stat().st_size > 100_000_000:
            return p
    die(f"no whisper model in {MODELS}. Download one:\n  curl -L -o {MODELS}/ggml-large-v3-turbo.bin "
        "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin")


def extract_wav(src, dst, offset=0.0):
    """16 kHz mono wav. A positive offset delays the audio (pads the start)."""
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src)]
    af = "aresample=16000"
    if offset > 0:
        af = f"adelay={int(offset * 1000)}:all=1," + af
    elif offset < 0:
        af = f"atrim=start={-offset},asetpts=PTS-STARTPTS," + af
    run(cmd + ["-vn", "-ac", "1", "-af", af, "-c:a", "pcm_s16le", str(dst)])


DTW_PRESETS = {"ggml-large-v3-turbo.bin": "large.v3.turbo", "ggml-medium.bin": "medium", "ggml-small.bin": "small"}


def whisper_words(wav, lang="auto"):
    """Words with DTW token anchors from whisper.cpp. Plain whisper segment times drift by up to
    1.5 s around pauses; DTW anchors land on the real audio, so cuts are built from them."""
    model = whisper_model()
    out = Path(str(wav) + ".whisper")
    run(["whisper-cli", "-m", str(model), "-f", str(wav), "-l", lang, "-ojf", "-of", str(out), "-np",
         "-dtw", DTW_PRESETS.get(model.name, "large.v3.turbo"), "-nfa"])
    data = json.loads(Path(str(out) + ".json").read_text())
    words = []
    for seg in data.get("transcription", []):
        for tok in seg.get("tokens", []):
            t = tok["text"]
            if t.startswith("[_") or not t.strip():
                continue
            at = tok.get("t_dtw", -1)
            at = at / 100 if at >= 0 else tok["offsets"]["to"] / 1000
            new = t.startswith(" ") or not words
            if not new and re.fullmatch(r"[\w']+", t.strip()) is None:  # punctuation joins its word
                words[-1]["w"] += t.strip()
                continue
            if new:
                words.append({"w": t.strip(), "a0": at, "a1": at})
            else:
                words[-1]["w"] += t
                words[-1]["a1"] = at
    words = [w for w in words if not re.fullmatch(r"\[.*\]|\(.*\)", w["w"])]
    return words, data.get("result", {}).get("language", lang)


def place_words(words, sil, total):
    """Turn DTW anchors into start/end times, snapped to the silence map."""
    prev = 0.0
    for w in words:
        e = w["a1"] + 0.08
        for a, b in sil:  # speech ends where the next silence begins
            if w["a1"] - 0.15 <= a <= e:
                e = a
                break
        s = prev
        for a, b in sil:  # speech starts where the last silence before the word ends
            if prev - 0.01 <= b <= w["a0"] + 0.05:
                s = max(s, b - 0.03)
        s = min(s, w["a0"] - 0.04)
        s, e = max(prev, s), min(total, max(e, s + 0.06))
        w["s"], w["e"] = round(s, 3), round(e, 3)
        del w["a0"], w["a1"]
        prev = w["e"]
    return words


def silence_db(path):
    """Silence threshold that follows the room: about 8 dB under the mean level, kept in -40..-26 dB.
    A fixed -35 dB found 5 pauses in 49 s of a fan-noisy room where -30 found 19 (Oct 18 2026)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"mean_volume: (-?[\d.]+) dB", r.stderr)
    return max(-40.0, min(-26.0, float(m.group(1)) - 8)) if m else -35.0


def silences(path, db=-35, min_dur=0.2):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn",
                        "-af", f"silencedetect=noise={db}dB:d={min_dur}", "-f", "null", "-"],
                       capture_output=True, text=True)
    out, start = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and start is not None:
            out.append([round(start, 3), round(float(m.group(1)), 3)])
            start = None
    return out


def snap_keep(keep, sil, words, total, locks=()):
    """Move every cut boundary into real silence so no word gets clipped and no pause is left.
    locks: edges he set by hand in the Studio (dragging a clip's end): those stay exactly where he put them."""
    snapped = []
    locked = lambda x: any(abs(x - l) < 0.02 for l in locks)
    for s, e in keep:
        s, e = max(0.0, s), min(total, e)
        s0, e0 = s, e
        # start: if we are inside a silence, start just before the speech resumes
        for a, b in sil:
            if a - 0.25 <= s <= b + 0.05:
                s = max(a, b - 0.08)
                break
        # end: if we are inside a silence (or just before one), stop shortly after speech ends
        for a, b in sil:
            if a - 0.25 <= e <= b + 0.05:
                e = min(b, a + 0.12)
                break
        # never cut through a word: move a boundary that splits one to that word's nearer edge.
        # (Always widening cascaded through touching words: a cut meant to drop "ton argent" kept it.)
        for w in words:
            if w["s"] < s < w["e"]:
                s = w["s"] - 0.04 if s - w["s"] < w["e"] - s else w["e"]
                break
        for w in words:
            if w["s"] < e < w["e"]:
                e = w["s"] if e - w["s"] < w["e"] - e else w["e"] + 0.06
                break
        if locked(s0):
            s = s0
        if locked(e0):
            e = e0
        if e - s > 0.1:
            snapped.append([round(max(0, s), 3), round(min(total, e), 3)])
    snapped.sort()
    merged = []
    for s, e in snapped:
        if merged and s <= merged[-1][1] + 0.02:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return merged


def trim_pauses(keep, sil, max_pause, hold=()):
    """Pacing: split kept ranges around any silence longer than max_pause, so at most ~max_pause
    of air survives between words (the creator's default is tight, 0.25 s).
    hold: the edl's "keep_pauses", pauses he gave back in the Studio: [s, e] keeps a silence touching that
    range whole, [s, e, air] keeps `air` seconds of it."""
    out = []
    lead, tail = 0.1, 0.08  # air kept after the last word / before the next one
    for s, e in keep:
        cur = s
        for a, b in sil:
            if a > cur + 0.05 and b < e - 0.05 and b - a > max_pause:
                h = next((x for x in hold if x[0] < b and x[1] > a), None)
                if h is not None and (len(h) < 3 or b - a <= h[2]):
                    continue
                l, t = (lead, tail) if h is None else (h[2] / 2, h[2] / 2)
                out.append([round(cur, 3), round(a + l, 3)])
                cur = b - t
        out.append([round(cur, 3), round(e, 3)])
    return [r for r in out if r[1] - r[0] > 0.08]


def seg_len(g):
    """Output length of one segment: a kept range played at its rate, or a freeze frame held for `hold` s."""
    return float(g["hold"]) if g.get("hold") else (g["e"] - g["s"]) / float(g.get("rate", 1.0))


def make_segments(keep, speed=(), freeze=()):
    """The kept ranges as segments the renderer plays (Studio clip tools, Oct 28 2026):
    speed: [{start, end, rate}] (source seconds) plays that part faster or slower (0.25x to 4x, pitch kept);
    freeze: [{at, dur}] holds the frame at `at` for `dur` seconds, in silence, then the clip carries on.
    A range is split at every speed edge and freeze point; returns [{s, e, rate}] and holds {s: at, e: at, hold}."""
    rates = sorted(([float(x["start"]), float(x["end"]), max(0.25, min(4.0, float(x.get("rate", 1.0))))]
                    for x in speed if float(x["end"]) > float(x["start"])), key=lambda r: r[0])
    holds = sorted((float(f["at"]), max(0.1, min(10.0, float(f.get("dur", 1.0))))) for f in freeze)
    segs = []
    hold = lambda x: {"s": round(x, 3), "e": round(x, 3), "hold": 0.0, "rate": 1.0}
    holds_at = lambda x: [d for a, d in holds if abs(a - x) < 0.02]
    for s, e in keep:
        cuts = sorted({s, e, *[x for r in rates for x in r[:2] if s < x < e], *[a for a, _ in holds if s + 0.02 <= a <= e - 0.02]})
        for d in holds_at(s):   # a freeze on the first frame of this range
            segs.append({**hold(s), "hold": round(d, 3)})
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 0.02:
                continue
            mid = (a + b) / 2
            rate = next((r[2] for r in rates if r[0] <= mid < r[1]), 1.0)
            prev = segs[-1] if segs else None
            if prev and not prev.get("hold") and abs(prev["e"] - a) < 1e-6 and prev["rate"] == rate:
                prev["e"] = round(b, 3)   # same rate on both sides of a speed edge: still one segment
            else:
                segs.append({"s": round(a, 3), "e": round(b, 3), "rate": rate})
            for d in holds_at(b):   # a freeze after the piece that ends on it (inside the range, or on its last frame)
                segs.append({**hold(b), "hold": round(d, 3)})
    return segs


class TimeMap:
    """Maps source time to output time. keep: kept ranges [s, e]; segs (from make_segments): the same ranges with
    a playback rate, plus freeze frames, so the edited timeline can be longer or shorter than what was kept."""

    def __init__(self, keep, segs=None):
        self.segs = segs if segs is not None else [{"s": s, "e": e, "rate": 1.0} for s, e in keep]
        self.offsets, acc = [], 0.0
        for g in self.segs:
            self.offsets.append(acc)
            acc += seg_len(g)
        self.duration = acc
        self.keep = [[g["s"], g["e"]] for g in self.segs if not g.get("hold")]

    def to_out(self, t, prefer="next"):
        for g, off in zip(self.segs, self.offsets):
            if g.get("hold"):   # something that starts on a frozen frame starts with the freeze
                if prefer == "next" and abs(t - g["s"]) < 1e-6:
                    return off
                continue
            s, e = g["s"], g["e"]
            if t < s:
                return off if prefer == "next" else max(0.0, off - 1e-3)
            if s <= t <= e:
                return off + (t - s) / g["rate"]
        return self.duration

    def to_src(self, t):
        for g, off in zip(self.segs, self.offsets):
            if t < off + seg_len(g):
                return g["s"] if g.get("hold") else g["s"] + (t - off) * g["rate"]
        return self.segs[-1]["e"] if self.segs else 0.0

    def inside(self, t):
        return any(s <= t <= e for s, e in self.keep)


def load_json(p):
    return json.loads(Path(p).read_text())


def save_json(p, data):
    Path(p).write_text(json.dumps(data, indent=2, ensure_ascii=False))


def workdir_for(video):
    v = Path(video).resolve()
    d = v.parent / f"{v.stem}_reel"
    d.mkdir(exist_ok=True)
    return d


def env_python():
    return os.environ.get("REEL_PY", sys.executable)


def open_target(target, reveal=False):
    """Open a URL or file in the default app (reveal=True shows a file in Finder / Explorer). Works on macOS,
    Windows and Linux."""
    t = str(target)
    if sys.platform == "darwin":
        subprocess.run(["open", "-R", t] if reveal else ["open", t])
    elif os.name == "nt":
        if reveal:
            subprocess.run(["explorer", "/select,", t])
        else:
            os.startfile(t)
    else:
        subprocess.run(["xdg-open", str(Path(t).parent) if reveal else t])


CLAUDE_BIN = shutil.which("claude") or "claude"   # claude.exe / claude.cmd on Windows need the full path


def kill_tree(p):
    """Stop a started process and everything it started (ffmpeg, Chrome...)."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        else:
            import signal
            os.killpg(p.pid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError, OSError):
        pass


def sh(launcher):
    """How to run one of the kit's bash launchers (reel, style, music...): directly on macOS / Linux, through Git
    Bash on Windows (CreateProcess can't run a script). Use as [*sh(path), "render", ...]."""
    if os.name != "nt":
        return [str(launcher)]
    for b in (os.environ.get("CLAUDE_CODE_GIT_BASH_PATH"),
              os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Git", "bin", "bash.exe"),
              os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Git", "bin", "bash.exe")):
        if b and os.path.exists(b):
            return [b, str(launcher)]
    return [shutil.which("bash") or "bash", str(launcher)]
