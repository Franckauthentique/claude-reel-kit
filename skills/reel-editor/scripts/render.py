"""reel render <edl.json> [--draft]

Pass 1: cut the kept ranges (snapped to real silence), crop to 9:16, punch-ins, loudness.
Pass 2: draw the HTML beats + captions frame by frame in headless Chrome and composite them
        over the speaker (full / card / split / broll layouts).
Writes <stem>_reel.mp4 and render.json (what check.py verifies against).
"""
import argparse
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import unquote, urlparse

from PIL import Image
from playwright.sync_api import sync_playwright

from audio import master, splice_filter
from contrast import audit
import safezone
from common import (FPS, H, SKILL_DIR, TEMPLATES, W, TimeMap, die, load_json, make_segments, run, save_json, seg_len,
                    snap_keep, trim_pauses)

# speaker boxes cut by ffmpeg; must match the CSS in stage.html
SPLIT_BOX = (40, 1030, 1000, 780)
STYLES = Path.home() / ".claude" / "skills" / "reel-style" / "styles"
# REEL_FINALS: only the Reel app's tests set it, so test renders never land in his real Final Reels
FINALS = Path(os.environ.get("REEL_FINALS") or Path.home() / "Documents" / "Claude Records" / "Final Reels")
CHUNK_MAX_WORDS, CHUNK_MAX_SEC = 3, 1.1


def crop_expr(info, edl):
    if edl.get("crop"):
        x, y, w, h = edl["crop"]
        return f"crop={w}:{h}:{x}:{y}"
    sw, sh = info["width"], info["height"]
    fx, fy = edl.get("focus", [0.5, 0.5])
    if sw / sh > 9 / 16:
        cw = int(sh * 9 / 16) // 2 * 2
        return f"crop={cw}:{sh}:{int((sw - cw) * fx)}:0"
    ch = int(sw * 16 / 9) // 2 * 2
    return f"crop={sw}:{ch}:0:{int((sh - ch) * fy)}"


def between(intervals):
    """ffmpeg enable for "a beat of these layouts is on at t", with the stage page's rule: start included, end
    excluded (the page shows the next beat from its first frame; an inclusive end left the cut frame blurred).
    Full precision and the page's 1e-6 slack, so a frame sitting exactly on a beat edge agrees with the page."""
    return "+".join(f"gte(t,{s - 1e-6:.6f})*lt(t,{e - 1e-6:.6f})" for s, e in intervals) or "0"


def build_captions(words, tm, keep, emph, emph_at=(), plain_at=()):
    """emph: words shown as emphasis wherever they're said; emph_at / plain_at: source times of single words
    made big or kept small in the Studio. A word fixed to "" (deleted from a caption line) shows nothing."""
    near = lambda t, ts: any(abs(t - x) < 0.06 for x in ts)
    out_words = []
    for w in words:
        if not w["w"].strip():
            continue
        seg = next((k for k, (s, e) in enumerate(keep) if s <= w["s"] and w["e"] <= e + 0.02), None)
        if seg is not None:
            em = (w["w"].strip(".,!?").lower() in emph or near(w["s"], emph_at)) and not near(w["s"], plain_at)
            ow = {"w": w["w"], "s": round(tm.to_out(w["s"]), 3), "e": round(tm.to_out(min(w["e"], keep[seg][1])), 3),
                  "seg": seg, "emph": em, "src": round(w["s"], 3)}
            out_words.append(ow)
    chunks, cur = [], []
    for i, w in enumerate(out_words):
        if cur and (len(cur) >= CHUNK_MAX_WORDS or w["e"] - cur[0]["s"] > CHUNK_MAX_SEC
                    or w["s"] - cur[-1]["e"] > 0.3 or cur[-1]["w"][-1:] in ".,!?:;" or w["emph"] or cur[-1]["emph"] or w["seg"] != cur[-1]["seg"]):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    caps = []
    for i, c in enumerate(chunks):
        nxt = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else c[-1]["e"] + 0.4
        end = nxt if nxt - c[-1]["e"] < 0.35 else c[-1]["e"] + 0.15
        caps.append({"s": c[0]["s"], "e": round(end, 3), "words": c})
    return caps


def reveals(b):
    """Output times of things that appear inside a beat on their own clock (word-synced kinetic text,
    staggered entrances). Counted as visual changes by the dead-zone check."""
    html = b.get("html", "")
    ds = [float(x) for x in re.findall(r'data-delay-out="([\d.]+)"', html)]
    ds += [float(x) for x in re.findall(r"animation-delay:\s*([\d.]+)s", html)]
    ds += [int(x) / 10 for x in re.findall(r"\bd([1-8])\b", html)]
    # a playing clip is change on screen: one every second while it runs
    for n, fps in re.findall(r'data-n="(\d+)" data-fps="(\d+)"', html):
        ds += [float(k) for k in range(1, int(n) // int(fps) + 1)]
    return sorted({round(b["s"] + d, 2) for d in ds if d >= 0.4 and b["s"] + d < b["e"] - 0.2})


# pop layout (lab-v2, Oct 21 2026): graphics full screen, his footage in a rounded box at the bottom, and his cutout
# (Apple Vision person segmentation, tools/cutout) drawn on top so his head and hands break out over the graphics.
POP_DEFAULTS = {"scale": 0.86, "cut_y": 760, "box_top": 1250, "bottom": 40, "radius": 44, "cap_y": 1000, "eye_drop": 300}
CUTOUT = SKILL_DIR / "tools" / "cutout"
VISION_PY = SKILL_DIR / "tools" / "vision.py"   # MediaPipe stand-in for the Apple Vision tools (Windows, Linux)


def vision_tool(tool):
    """The command that runs a vision tool: the compiled Apple Vision binary on a Mac (built on first use),
    tools/vision.py with this Python everywhere else."""
    if sys.platform != "darwin" or os.environ.get("REEL_VISION") == "mediapipe":
        return [sys.executable, str(VISION_PY), tool.name]
    if not tool.exists():
        run(["swiftc", "-O", str(tool) + ".swift", "-o", str(tool)])
    return [str(tool)]


def source_mask_file(src, art):
    """where the whole clip's cutout lives (one per source file and version)"""
    import hashlib
    key = json.dumps([str(src), os.path.getmtime(src), "cfr30", "smooth.12"], default=str)
    return art / "cutout" / f"source_{hashlib.sha1(key.encode()).hexdigest()[:12]}.mp4"


def build_source_mask(src, art, log=print):
    """The cutout of the WHOLE clip, once (about 2.6 s per second of clip). Run it in the background right after
    transcribing (`reel precut <edl>`): every later render then slices it per cut in seconds instead of re-running
    Apple Vision each time a cut edge moves (Nov 2 2026: re-cuts cost 7-50 min, mostly this step under memory pressure).
    The clip is made constant 30 fps first: iPhone clips drop a frame now and then, and the mask must keep time."""
    out = source_mask_file(src, art)
    if out.exists():
        return out
    cutout_cmd = vision_tool(CUTOUT)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp, part = out.with_name(out.stem + ".cfr.mp4"), out.with_name(out.stem + ".part.mp4")
    log("  cutting the whole clip out once (Apple Vision)...")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", f"fps={FPS},scale={W}:{H}", "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(tmp)])
    run([*cutout_cmd, str(tmp), str(part), "--smooth", "0.12"])
    tmp.unlink(missing_ok=True)
    part.replace(out)
    return out


def plain_geometry(P):
    """True when cut.mp4 is just the clip's own frames, trimmed and joined (no punch-in, move, popout, reframe,
    speed change or crop): then a cutout of the whole clip, trimmed the same way, IS the cutout of the cut."""
    info, edl = P.info, P.edl
    segs = P.segs or [{"s": s, "e": e} for s, e in P.keep]
    return (not P.punches and not P.popouts and not P.moves and not P.reframe
            and (info.get("width"), info.get("height")) == (W, H) and crop_expr(info, edl) == f"crop={W}:{H}:0:0"
            and all(float(g.get("rate", 1.0)) == 1.0 and not g.get("hold") for g in segs))


def cutout_mask(cut, art, P, log=print):
    """A grayscale mask video of the speaker for cut.mp4 (white = him), cached per cut geometry, so a re-render
    of the same keep/punches skips the segmentation (about 2.5 s per second of video on his M4).
    If the whole clip's cutout exists (`reel precut`), it is trimmed the same way as the cut instead: seconds."""
    import hashlib
    src = P.info["video"]
    if plain_geometry(P) and source_mask_file(src, art).exists():
        smask = source_mask_file(src, art)
        segs = P.segs or [{"s": s, "e": e} for s, e in P.keep]
        key = json.dumps([smask.name, [[round(g["s"], 3), round(g["e"], 3)] for g in segs]])
        out = art / "cutout" / f"slice_{hashlib.sha1(key.encode()).hexdigest()[:12]}.mp4"
        if out.exists():
            log("pass 1b: cutout reused (same cut)")
            return out
        for old in out.parent.glob("slice_*.mp4"):
            old.unlink()
        log("pass 1b: cutout sliced from the clip's cutout (no Apple Vision)")
        n = len(segs)
        g = ["[0:v]split=%d%s;" % (n, "".join(f"[s{i}]" for i in range(n))) if n > 1 else "[0:v]null[s0];"]
        g += [f"[s{i}]trim={x['s']:.3f}:{x['e']:.3f},setpts=PTS-STARTPTS[v{i}];" for i, x in enumerate(segs)]
        g.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,fps={FPS}[o]")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(smask), "-filter_complex", "".join(g), "-map", "[o]",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(out)])
        return out
    if plain_geometry(P):
        log("  tip: `reel precut <edl>` right after transcribing turns this step into a few seconds on every re-cut")
    cutout_cmd = vision_tool(CUTOUT)
    key = json.dumps([str(src), os.path.getmtime(src), P.keep, P.punches, P.popouts, P.edl.get("crop"), P.edl.get("focus"),
                      P.edl.get("auto_punch", True), "smooth.12"], default=str)
    cache = art / "cutout" / f"mask_{hashlib.sha1(key.encode()).hexdigest()[:12]}.mp4"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        for old in cache.parent.glob("mask_*.mp4"):
            old.unlink()
        log("pass 1b: cutting him out (Apple Vision on a Mac, MediaPipe elsewhere)...")
        run([*cutout_cmd, str(cut), str(cache), "--smooth", "0.12"])
    else:
        log("pass 1b: cutout reused (same cut)")
    return cache


VIDEO_TAG = re.compile(r"<video\b([^>]*)>(?:\s*</video>)?", re.I)


def video_frames(beats, root, fps, wd):
    """<video src="..." data-from="12.5"> in a beat: ffmpeg pulls the clip's frames at the render fps (frame-exact,
    any codec ffmpeg reads, phone rotation applied, no audio) and the tag becomes an <img> the page steps through,
    like the glass background. data-from is the clip second at the beat start; past the clip's end, its last frame holds."""
    for b in beats:
        k = 0

        def swap(m):
            nonlocal k
            attrs = m.group(1)
            src = re.search(r"""\ssrc=["']([^"']+)["']""", attrs)
            if not src:
                die(f"beat {b['id']} ({b['note']}): <video> has no src")
            clip = src.group(1)
            clip = Path(unquote(urlparse(clip).path)) if clip.startswith("file:") else Path(clip).expanduser()
            clip = clip if clip.is_absolute() else wd / clip
            if not clip.exists():
                die(f"beat {b['id']} ({b['note']}): video not found: {clip}")
            frm = re.search(r"""data-from=["']([\d.]+)["']""", attrs)
            start = float(frm.group(1)) if frm else 0.0
            out = root / f"{b['id']}_{k}"
            k += 1
            if out.exists():
                for f in out.glob("*.jpg"):
                    f.unlink()
            out.mkdir(parents=True, exist_ok=True)
            # never upscaled, never bigger than what covers the whole 1080x1920 frame
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.3f}", "-i", str(clip),
                 "-t", f"{b['e'] - b['s'] + 1 / fps:.3f}", "-an",
                 "-vf", f"fps={fps},scale='trunc(min(iw,max({W},{H}*iw/ih))/2)*2':-2", "-q:v", "2", str(out / "%05d.jpg")])
            n = len(list(out.glob("*.jpg")))
            if not n:
                die(f"beat {b['id']} ({b['note']}): no frames from {clip.name} at {start}s (past the end of the clip?)")
            print(f"  video {clip.name} from {start:.2f}s: {n} frames for beat {b['note'] or b['id']}")
            attrs = re.sub(r"""\ssrc=["'][^"']*["']""", "", attrs)
            return (f'<img{attrs} src="{(out / "00001.jpg").as_uri()}" data-frames="{out.as_uri()}/" '
                    f'data-n="{n}" data-fps="{fps}">')

        b["html"] = VIDEO_TAG.sub(swap, b["html"])


# ---------- the Studio's CapCut-style tools (Oct 28 2026): colour look, zoom/pan moves ----------
# Filters are starting points scaled by "strength"; the adjust sliders add on top. Values are CapCut-like -50..50.
FILTERS = {
    "warm": {"temperature": 20, "saturation": 6},
    "golden": {"temperature": 32, "brightness": 4, "saturation": 10},
    "cool": {"temperature": -20, "saturation": -4},
    "film": {"contrast": -10, "saturation": -16, "temperature": 8, "brightness": 3},
    "moody": {"brightness": -8, "contrast": 14, "saturation": -14, "temperature": -6},
    "vivid": {"saturation": 20, "contrast": 8},
    "clean": {"brightness": 5, "contrast": 6, "saturation": 4},
    "mono": {"saturation": -50, "contrast": 14},
}


def _merge_looks(*looks):
    """Looks add up: the reel's look, then a clip's own (auto adjust, color match, his per-clip grade)."""
    out = {}
    for lk in looks:
        for k, v in (lk or {}).items():
            if k in ("brightness", "contrast", "saturation", "temperature"):
                out[k] = out.get(k, 0) + float(v or 0)
            elif k in ("rgb_gain", "rgb_lift"):
                base = out.get(k, [1, 1, 1] if k == "rgb_gain" else [0, 0, 0])
                out[k] = [a * b for a, b in zip(base, v)] if k == "rgb_gain" else [a + b for a, b in zip(base, v)]
            elif k == "wheels":
                w = out.setdefault("wheels", {})
                for r, pt in (v or {}).items():
                    q = w.setdefault(r, {"x": 0, "y": 0, "l": 0})
                    for c in ("x", "y", "l"):
                        q[c] = q[c] + float((pt or {}).get(c, 0))
            else:
                out[k] = v
    return out


def wheel_rgb(pt):
    """A colour wheel point (x, y in the unit disk) -> an offset per channel (red at 0 deg, green 120, blue 240)."""
    import math
    x, y = float((pt or {}).get("x", 0)), float((pt or {}).get("y", 0))
    m, a = min(1.0, math.hypot(x, y)), math.atan2(y, x)
    return [m * math.cos(a - ph) for ph in (0, 2 * math.pi / 3, 4 * math.pi / 3)]


def look_values(look):
    """A look -> the numbers both the render (ffmpeg lutrgb + eq) and the Live view (an SVG filter) apply, so they match:
    per channel v -> v1 = (v - .5) * c + .5 + b ; v2 = v1 * gain + lift * (1 - v1) ; out = v2 ^ (1 / gamma); then saturation s.
    Filters are starting points scaled by strength; adjust sliders, temperature, the lift / gamma / gain wheels and the
    per-channel gains from auto adjust / color match all fold into those. vig = vignette 0..1. None if nothing changes."""
    if not look:
        return None
    base = FILTERS.get(look.get("filter") or "", {})
    k = float(look.get("strength", 100)) / 100
    val = lambda n: base.get(n, 0) * k + float(look.get(n) or 0)
    B, C, S, T = (max(-50.0, min(50.0, val(n))) for n in ("brightness", "contrast", "saturation", "temperature"))
    wh = look.get("wheels") or {}
    lo, mid, hi = (wheel_rgb(wh.get(r)) for r in ("lift", "gamma", "gain"))
    ll, ml, hl = (float((wh.get(r) or {}).get("l", 0)) for r in ("lift", "gamma", "gain"))
    rg, rl = look.get("rgb_gain") or [1, 1, 1], look.get("rgb_lift") or [0, 0, 0]
    temp = [1 + T / 250, 1, 1 - T / 250]
    gain = [round(temp[i] * float(rg[i]) * (1 + 0.25 * hi[i] + 0.3 * hl), 4) for i in range(3)]
    lift = [round(float(rl[i]) + 0.08 * lo[i] + 0.1 * ll, 4) for i in range(3)]
    gamma = [round(max(0.3, 1 + 0.3 * mid[i] + 0.35 * ml), 4) for i in range(3)]
    v = {"b": round(B / 250, 4), "c": round(1 + C / 100, 4), "s": round(1 + S / 50, 4), "gain": gain, "lift": lift, "gamma": gamma,
         "vig": round(max(0.0, min(100.0, float(look.get("vignette") or 0))) / 100, 3)}
    still = v["b"] == 0 and v["c"] == 1 and v["s"] == 1 and gain == [1, 1, 1] and lift == [0, 0, 0] and gamma == [1, 1, 1]
    v["still"] = still
    return None if still and not v["vig"] else v


def look_filter(v):
    """The colour of a look as ffmpeg filters (the vignette is drawn by the stage, the same in both views)."""
    if not v or v.get("still"):
        return ""
    ch = []
    for i, c in enumerate("rgb"):
        v1 = f"((val/255-0.5)*{v['c']}+0.5+{v['b']})"
        ch.append(f"{c}='clip(pow(clip({v1}*{v['gain'][i]}+{v['lift'][i]}*(1-{v1}),0,1),{1 / v['gamma'][i]:.5f}),0,1)*255'")
    f = ",format=rgb24,lutrgb=" + ":".join(ch)
    if v["s"] != 1:
        f += f",eq=saturation={v['s']}"
    return f


# keyframe curves (CapCut "graphs"): an ease between two keyframes, the same maths as stage.html ovEase / preview.js
EASES = {"linear": (0, 0, 1, 1), "in": (0.42, 0, 1, 1), "out": (0, 0, 0.58, 1), "inout": (0.42, 0, 0.58, 1),
         "smooth": (0.42, 0, 0.58, 1), "back": (0.34, 1.56, 0.64, 1)}


def ease_at(kf, u):
    """Progress 0..1 -> eased 0..1 for the curve on keyframe kf (ease name, or "bez": [x1, y1, x2, y2]); hold = jump at the end."""
    u = max(0.0, min(1.0, u))
    e = kf.get("ease", "inout")
    if e == "hold":
        return 0.0 if u < 1 else 1.0
    x1, y1, x2, y2 = kf.get("bez") or EASES.get(e, EASES["inout"])
    lo, hi = 0.0, 1.0
    for _ in range(30):   # find the curve parameter whose x is u, then read its y
        m = (lo + hi) / 2
        x = 3 * (1 - m) ** 2 * m * x1 + 3 * (1 - m) * m * m * x2 + m ** 3
        lo, hi = (m, hi) if x < u else (lo, m)
    m = (lo + hi) / 2
    return 3 * (1 - m) ** 2 * m * y1 + 3 * (1 - m) * m * m * y2 + m ** 3


def footage_keyframes(fkf, keep, tm):
    """Footage keyframes (edl "fkf": [{at, z, x, y, ease, bez}], source seconds) -> short linear moves on the edited
    timeline, sampled every 0.1 s along each curve. Keyframes belong to the clip (kept range) they sit in and hold their
    value from the clip's start to the first keyframe and from the last to the clip's end."""
    out = []
    for s, e in keep:
        ks = sorted((k for k in fkf if s - 0.01 <= float(k["at"]) <= e + 0.01), key=lambda k: float(k["at"]))
        if not ks:
            continue
        pts = [{**ks[0], "at": s}] + ks + [{**ks[-1], "at": e}]
        for a, b in zip(pts, pts[1:]):
            ta, tb = tm.to_out(float(a["at"])), tm.to_out(float(b["at"]), "prev")
            if tb - ta < 0.02:
                continue
            n = max(1, int((tb - ta) / 0.1))
            for i in range(n):
                u0, u1 = i / n, (i + 1) / n
                g0, g1 = ease_at(a, u0), ease_at(a, u1)
                lv = lambda key, g: float(a.get(key, 1 if key == "z" else 0)) + (float(b.get(key, 1 if key == "z" else 0)) - float(a.get(key, 1 if key == "z" else 0))) * g
                out.append({"s": round(ta + (tb - ta) * u0, 3), "e": round(ta + (tb - ta) * u1, 3), "ease": "linear",
                            "z0": max(1.0, lv("z", g0)), "z1": max(1.0, lv("z", g1)), "x0": lv("x", g0), "x1": lv("x", g1),
                            "y0": lv("y", g0), "y1": lv("y", g1)})
    return out


def move_exprs(moves):
    """Zoom/pan moves (output seconds) as ffmpeg expressions in t: (zoom factor, pan x, pan y).
    A move goes from {z0, x0, y0} to {z1, x1, y1} over its span (ease smooth / linear; "none" holds the start);
    x / y shift the view by that fraction of the zoomed frame (only visible when zoomed in)."""
    z, x, y = "1", "0", "0"
    for m in moves:
        s, e = m["s"], max(m["e"], m["s"] + 0.05)
        u = f"clip((t-{s:.3f})/{e - s:.3f},0,1)"
        E = "0" if m.get("ease") == "none" else u if m.get("ease") == "linear" else f"({u}*{u}*(3-2*{u}))"
        w = f"(gte(t,{s:.3f})*lt(t,{e:.3f}))"
        lerp = lambda a, b: f"({a:.4f}+({b - a:.4f})*{E})" if b != a else f"{a:.4f}"
        z += f"+{w}*({lerp(m['z0'], m['z1'])}-1)"
        if m["x0"] or m["x1"]:
            x += f"+{w}*{lerp(m['x0'], m['x1'])}"
        if m["y0"] or m["y1"]:
            y += f"+{w}*{lerp(m['y0'], m['y1'])}"
    return f"({z})", f"({x})", f"({y})"


TRACK = SKILL_DIR / "tools" / "track"


def subject_track(video, wd):
    """Where his face (or body) is, 3 times a second, from Apple Vision (tools/track): [[t, cx, cy, w, h]], cached."""
    video = Path(video)
    cache = wd / "preview" / f"track_{video.stat().st_mtime:.0f}.json"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        run([*vision_tool(TRACK), str(video), str(cache), "--fps", "3"])
    return load_json(cache)


def _smooth(rows, col, win=1.5):
    out = []
    for t, *_ in rows:
        near = [r[col] for r in rows if abs(r[0] - t) <= win / 2]
        out.append((t, sum(near) / len(near)))
    return out


def _interp(pts, t):
    if not pts:
        return None
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if a <= t <= b:
            return va + (vb - va) * (t - a) / max(1e-6, b - a)
    return pts[-1][1]


def reframe_points(edl, info, wd, tm):
    """Auto reframe (edl "reframe": "auto"): footage wider than 9:16 is cropped where his face is, the crop gliding
    as he moves. Returns [[output t, focus x 0..1]] every 0.5 s, or None (vertical footage, or reframe off)."""
    if edl.get("reframe") != "auto" or not info.get("width") or info["width"] / info["height"] <= 9 / 16 + 0.01:
        return None
    sw, sh = info["width"], info["height"]
    cw = sh * 9 / 16
    track = _smooth(subject_track(info["video"], wd), 1)
    pts, t = [], 0.0
    while t <= tm.duration + 0.5:
        cx = _interp(track, tm.to_src(min(t, tm.duration)))
        fx = 0.5 if cx is None else min(1.0, max(0.0, (cx * sw - cw / 2) / (sw - cw)))
        pts.append([round(t, 2), round(fx, 4)])
        t += 0.5
    return pts


def reframe_crop(info, pts):
    """The 9:16 crop that follows the reframe points, as an ffmpeg crop with x as an expression in t."""
    sw, sh = info["width"], info["height"]
    cw = int(sh * 9 / 16) // 2 * 2
    x = "+".join(f"gte(t,{a:.2f})*lt(t,{b:.2f})*({fa:.4f}+({fb - fa:.4f})*(t-{a:.2f})/{b - a:.2f})"
                 for (a, fa), (b, fb) in zip(pts, pts[1:]))
    return f"crop={cw}:{sh}:'({sw - cw})*({x or pts[0][1]})':0"


def overlay_video_frames(overlays, root, fps, wd):
    """Video overlays (the second video track: b-roll, picture in picture) get their frames pulled like a scene's
    <video>: frame-exact at the render fps, silent; the stage steps through them on the overlay's clock."""
    for o in overlays:
        if o.get("kind") != "video" or not o.get("src"):
            continue
        clip = Path(unquote(urlparse(o["src"]).path)) if str(o["src"]).startswith("file:") else Path(o["src"]).expanduser()
        clip = clip if clip.is_absolute() else wd / clip
        if not clip.exists():
            die(f"overlay video not found: {clip}")
        out = root / o["id"]
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{float(o.get('from', 0)):.3f}", "-i", str(clip),
             "-t", f"{o['e'] - o['s'] + 1 / fps:.3f}", "-an", "-vf", f"fps={fps},scale='min(1080,iw)':-2", "-q:v", "3", str(out / "%05d.jpg")])
        o.update(frames=out.as_uri() + "/", n=len(list(out.glob("*.jpg"))), fps=fps)


FORMATS = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080), "16:9": (1920, 1080)}


def format_pass(out, edl, info, wd, dur):
    """Output format (edl "format"): 9:16 as made; 4:5 and 1:1 either crop a window of the vertical reel ("fill",
    centred on his face unless he set format_y) or fit the whole reel on a blurred copy of itself ("fit"); 16:9 always fits."""
    fmt = edl.get("format") or "9:16"
    if fmt == "9:16" or fmt not in FORMATS:
        return None
    w, h = FORMATS[fmt]
    mode = "fit" if fmt == "16:9" else edl.get("format_mode", "fill")
    if mode == "fill":
        fy = edl.get("format_y")
        if fy is None:   # his face, for footage filmed upright: the median height of the face box
            try:
                ys = sorted(r[2] for r in subject_track(info["video"], wd))
                fy = ys[len(ys) // 2] if ys else 0.45
            except SystemExit:
                fy = 0.45
        y = int(max(0, min(H - h, float(fy) * H - h / 2)))
        vf = f"crop={w}:{h}:0:{y}"
    else:
        vf = (f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=30:4,eq=brightness=-0.12[bg];"
              f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    tmp = Path(str(out) + ".fmt.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out), "-filter_complex", f"[0:v]{vf},format=yuv420p[v]", "-map", "[v]",
         "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "copy", "-movflags", "+faststart", str(tmp)])
    tmp.replace(out)
    return f"{fmt} ({mode})"


VERSIONS_KEPT = 10


def keep_version(out, edl_path, wd):
    """Every final render is kept with the edit that made it, in <_reel>/versions/<stamp>/, so the Studio's History
    can show it and bring that edit back. The newest 10 are kept."""
    vd = wd / "versions" / time.strftime("%Y%m%d_%H%M%S")
    vd.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out, vd / "reel.mp4")
    shutil.copy2(edl_path, vd / "edl.json")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", str(out), "-frames:v", "1", "-vf", "scale=216:-2",
                    str(vd / "thumb.jpg")])
    for old in sorted((wd / "versions").iterdir())[:-VERSIONS_KEPT]:
        shutil.rmtree(old, ignore_errors=True)


def cut_pass(edl, info, keep, punches, out, draft, popouts=(), segs=None, moves=(), seg_looks=None, reframe=None):
    src = info["video"]
    segs = segs or [{"s": s, "e": e, "rate": 1.0} for s, e in keep]
    audio, off = info.get("audio", src), info.get("audio_offset", 0.0)
    ins = ["-i", src]
    a_in = "0:a"
    pre_a = ""
    if audio != src:
        ins += ["-i", audio]
        a_in = "1:a"
    if off > 0:
        pre_a = f"[{a_in}]adelay={int(off * 1000)}:all=1[A];"
    elif off < 0:
        pre_a = f"[{a_in}]atrim=start={-off},asetpts=PTS-STARTPTS[A];"
    else:
        pre_a = f"[{a_in}]anull[A];"
    n = len(segs)
    # each segment carries its own colour (the reel's look + its clip's grade), applied before the join
    lk = lambda i: (look_filter((seg_looks or [None] * n)[i]) + ",format=yuv420p") if seg_looks and look_filter(seg_looks[i]) else ""
    parts = [pre_a, splice_filter("A", segs, info["duration"]),
             "[0:v]split=" + str(n) + "".join(f"[vs{i}]" for i in range(n)) + ";" if n > 1 else "[0:v]null[vs0];"]
    for i, g in enumerate(segs):
        if g.get("hold"):   # freeze frame: the frame at g.s, held
            parts.append(f"[vs{i}]trim=start={g['s']:.3f}:end={g['s'] + 0.25:.3f},setpts=PTS-STARTPTS,trim=end_frame=1,"
                         f"fps={FPS},tpad=stop_mode=clone:stop_duration={g['hold']:.3f},trim=end={g['hold']:.3f},setpts=PTS-STARTPTS{lk(i)}[v{i}];")
        else:
            r = float(g.get("rate", 1.0))
            parts.append(f"[vs{i}]trim={g['s']:.3f}:{g['e']:.3f},setpts=(PTS-STARTPTS)/{r:.5f}{lk(i)}[v{i}];")
    parts.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[cv];")
    zoom = "1" + "".join(f"+{p['scale'] - 1:.3f}*between(t,{p['s']:.3f},{p['e']:.3f})" for p in punches)
    mz, mx, my = move_exprs(moves)
    # popout: an eased push-in (1 -> 1.22 over 0.5 s, back over 0.4 s) that also slides the framing down,
    # so the face clears the glass panel at the top. R is a smoothstep ramp for each popout window.
    ramp = ""
    for s0, e0 in popouts:
        x = f"(clip((t-{s0:.3f})/0.5,0,1)*clip(({e0:.3f}-t)/0.4,0,1))"
        ramp += f"+({x}*{x}*(3-2*{x}))"
    R = f"(0{ramp})"
    zoom = f"(({zoom})+0.22*{R})*{mz}"
    parts.append(f"[cv]{reframe or crop_expr(info, edl)},scale={W}:{H},setsar=1,fps={FPS},"
                 f"scale=w='trunc({W}*({zoom})/2)*2':h='trunc({H}*({zoom})/2)*2':eval=frame,"
                 f"crop={W}:{H}:'clip((iw-{W})/2+{mx}*iw,0,iw-{W})':'clip((ih-{H})*(0.4+0.45*{R})+{my}*ih,0,ih-{H})'[vout]")
    # the voice stays raw here (crossfaded joins only); loudness is set once, in the final master
    run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", "".join(parts),
         "-map", "[vout]", "-map", "[ca]", "-c:v", "libx264", "-preset", "ultrafast" if draft else "veryfast",
         "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", str(out)])


def plan(edl_path, edl=None, until=None, log=print):
    """Turn an edl into the edited timeline: snapped keep ranges, beats, punch-ins, captions, cues.
    No ffmpeg and no browser, so the Studio's live preview can call it on every edit."""
    edl_path = Path(edl_path).resolve()
    edl = load_json(edl_path) if edl is None else edl
    # the creator's taste file supplies defaults (pace, style, captions); anything in the edl wins
    taste = SKILL_DIR / "taste.json"
    if taste.exists():
        edl = {**load_json(taste).get("defaults", {}), **edl}
    wd = edl_path.parent
    info = load_json(wd / "words.json")
    words, sil, total = info["words"], info["silences"], info["duration"]
    if not edl.get("keep"):
        die("edl has no keep ranges")

    # caption corrections for words whisper got wrong: {"at": source time of the word, "w": "right text"}
    for fx in edl.get("fix", []):
        hit = min(words, key=lambda w: abs(w["s"] - fx["at"]))
        if abs(hit["s"] - fx["at"]) > 0.15:
            die(f"fix at {fx['at']}s matches no word (nearest: {hit['w']!r} at {hit['s']}s)")
        log(f"  caption fix {hit['s']:.2f}s: {hit['w']!r} -> {fx['w']!r}")
        hit["w"] = fx["w"]

    keep = snap_keep(edl["keep"], sil, words, total, edl.get("locks", [])) if edl.get("snap", True) else edl["keep"]
    clip_ranges = [list(r) for r in keep]   # his clips (before pace trimming): footage keyframes and clip grades live on them
    tm = TimeMap(keep)
    dur = tm.duration
    log(f"{len(keep)} kept ranges after snapping -> {dur:.2f}s")
    for (s0, e0), (s, e) in zip(edl["keep"], keep) if len(keep) == len(edl["keep"]) else []:
        if abs(s - s0) > 0.01 or abs(e - e0) > 0.01:
            log(f"  snapped {s0:.2f}-{e0:.2f} -> {s:.2f}-{e:.2f}")

    if edl.get("max_pause"):  # after the snap report, so that report pairs ranges 1:1
        n0 = len(keep)
        keep = trim_pauses(keep, sil, edl["max_pause"], edl.get("keep_pauses", []))
        if len(keep) > n0:
            log(f"pace: cut {len(keep) - n0} pause(s) longer than {edl['max_pause']}s")
    # Studio clip tools: speed ramps and freeze frames turn the kept ranges into segments (common.make_segments)
    segs = make_segments(keep, edl.get("speed", []), edl.get("freeze", []))
    if until:  # keep only what plays in the first N output seconds
        cut, acc = [], 0.0
        for g in segs:
            if acc >= until - 1e-3:
                break
            ln = seg_len(g)
            if acc + ln > until:
                g = {**g, "hold": round(until - acc, 3)} if g.get("hold") else {**g, "e": round(g["s"] + (until - acc) * g["rate"], 3)}
            if seg_len(g) >= 0.02:
                cut.append(g)
            acc += seg_len(g)
        segs = cut
    tm = TimeMap(keep, segs)
    keep = tm.keep
    dur = tm.duration
    log(f"final length {dur:.2f}s")
    # beats and punch-ins live in source time; map them onto the output timeline
    beats = []
    for i, b in enumerate(edl.get("beats", [])):
        s, e = tm.to_out(b["start"]), tm.to_out(b["end"], prefer="prev")
        if e - s < 0.1:
            log(f"warning: beat {i} ({b.get('note', '')}) falls in a cut, skipped")
            continue
        # word sync: data-at="<source time>" on any element becomes its delay on the edited timeline,
        # so kinetic text lands on the spoken word even when pace cuts fall inside the beat
        b = dict(b)
        b["html"] = re.sub(r"""data-at=["']([\d.]+)["']""",
                           lambda m: f'data-at="{m.group(1)}" data-delay-out="{max(0.0, tm.to_out(float(m.group(1))) - s):.3f}"',
                           b.get("html", ""))
        beats.append({"id": f"b{i}", "s": round(s, 3), "e": round(e, 3), "layout": b.get("layout", "full"),
                      "html": b.get("html", ""), "caption": b.get("caption", "auto"), "note": b.get("note", ""),
                      "bg_filter": b.get("bg_filter"), "focus": b.get("focus"),
                      "tin": b.get("in"), "tout": b.get("out"), "pop": b.get("pop"), "front": b.get("front"),   # front: his cutout over this beat's graphics, in place
                      # the scene's graphics as a whole: size and position (Studio "Graphics size")
                      "gscale": b.get("gscale"), "gx": b.get("gx"), "gy": b.get("gy")})
    punches = [{"s": tm.to_out(p["start"]), "e": tm.to_out(p["end"], "prev"), "scale": p.get("scale", 1.12)}
               for p in edl.get("punch", [])]
    if edl.get("auto_punch", True):  # alternate framing on every jump cut so cuts feel deliberate
        # one framing per kept range: the pieces of a range split by a speed edge or a freeze stay on the same framing
        k, last_e = -1, None
        for g, off in zip(tm.segs, tm.offsets):
            if g.get("hold"):
                if k % 2 == 1:
                    punches.append({"s": off, "e": off + g["hold"], "scale": 1.1})
                continue
            if last_e is None or abs(g["s"] - last_e) > 1e-6:
                k += 1
            last_e = g["e"]
            if k % 2 == 1:
                punches.append({"s": off, "e": off + seg_len(g), "scale": 1.1})
    # zoom / pan moves from the Studio (source seconds) on the edited timeline
    moves = []
    for m in edl.get("moves", []):
        s, e = tm.to_out(float(m["start"])), tm.to_out(float(m["end"]), "prev")
        if e - s >= 0.05:
            f0, f1 = m.get("from") or {}, m.get("to") or m.get("from") or {}
            moves.append({"s": round(s, 3), "e": round(e, 3), "ease": m.get("ease", "smooth"),
                          "z0": max(1.0, float(f0.get("z", 1))), "z1": max(1.0, float(f1.get("z", 1))),
                          "x0": float(f0.get("x", 0)), "x1": float(f1.get("x", 0)),
                          "y0": float(f0.get("y", 0)), "y1": float(f1.get("y", 0))})
    moves += footage_keyframes(edl.get("fkf", []), clip_ranges, tm)
    # transitions at the joins between clips (edl "transitions": [{at: source start of the clip after the cut, type, dur}]),
    # built from what the renderer already draws: a flash, a dip to black or a blur on the stage, a zoom or shake of the footage
    tr_overlays = []
    for i, x in enumerate(edl.get("transitions", [])):
        c, d = tm.to_out(float(x["at"])), max(0.1, min(1.5, float(x.get("dur", 0.4))))
        kind = x.get("type", "flash")
        if kind in ("flash", "dip", "blur"):
            tr_overlays.append({"id": f"tr{i}", "kind": "effect", "effect": {"flash": "flash", "dip": "dip", "blur": "blur"}[kind],
                                "s": round(max(0, c - (0.02 if kind == "flash" else d / 2)), 3), "e": round(min(dur, c + d / 2 + 0.02), 3),
                                "peak": round(c, 3), "amount": 100 if kind != "flash" else 85, "transition": True})
        if kind in ("zoom", "blur"):
            z = 1.35 if kind == "zoom" else 1.15
            moves += [{"s": round(max(0, c - d / 2), 3), "e": round(c, 3), "ease": "linear", "z0": 1, "z1": z, "x0": 0, "x1": 0, "y0": 0, "y1": 0},
                      {"s": round(c, 3), "e": round(c + d / 2, 3), "ease": "linear", "z0": z, "z1": 1, "x0": 0, "x1": 0, "y0": 0, "y1": 0}]
        if kind == "shake":
            n = 8
            for k in range(n):
                a0, a1 = c - d / 2 + d * k / n, c - d / 2 + d * (k + 1) / n
                amp = 0.035 * (1 - abs((k + 0.5) / n - 0.5) * 2)
                moves.append({"s": round(a0, 3), "e": round(a1, 3), "ease": "linear", "z0": 1.1, "z1": 1.1,
                              "x0": amp * (1 if k % 2 else -1), "x1": amp * (-1 if k % 2 else 1), "y0": 0, "y1": amp / 2 * (1 if k % 3 else -1)})
    # colour per segment: the reel's look + the grade of the clip it belongs to (auto adjust, color match, his own)
    grades = edl.get("clip_looks", [])
    seg_looks = []
    for g in tm.segs:
        mid = g["s"] if g.get("hold") else (g["s"] + g["e"]) / 2
        own = next((c.get("look") for c in grades if float(c["start"]) - 0.01 <= mid <= float(c["end"]) + 0.01), None)
        seg_looks.append(look_values(_merge_looks(edl.get("look"), own)))
    # extra audio tracks (music, voice-over, ambience) on the edited timeline
    tracks = []
    for a in edl.get("audio_tracks", []):
        s, e = tm.to_out(float(a["start"])), tm.to_out(float(a["end"]), "prev")
        if e - s >= 0.1:
            tracks.append({**a, "s": round(s, 3), "e": round(e, 3)})
    # overlays from the Studio (text, stickers, shapes, images, effects), source seconds -> edited timeline
    overlays = []
    for o in edl.get("overlays", []):
        s, e = tm.to_out(float(o["start"])), tm.to_out(float(o["end"]), "prev")
        if e - s < 0.1:
            continue
        o = {**o, "s": round(s, 3), "e": round(e, 3)}
        if o.get("src") and not str(o["src"]).startswith(("file:", "http")):
            p = Path(o["src"]).expanduser()
            o["src"] = (p if p.is_absolute() else wd / p).as_uri()
        overlays.append(o)
    overlays += tr_overlays
    layouts = [{"s": b["s"], "e": b["e"], "type": b["layout"], "caption": b["caption"]}
               for b in beats if b["layout"] != "full" or b["caption"] != "auto"]
    emph = {w.lower() for w in edl.get("emphasis", [])}
    captions = build_captions(words, tm, keep, emph, edl.get("emph_at", []), edl.get("plain_at", [])) if edl.get("captions", True) else []
    badge = edl.get("badge")
    if isinstance(badge, str):
        badge = {"text": badge, "s": 0, "e": dur}
    elif badge:
        badge = {"text": badge["text"], "s": tm.to_out(badge.get("start", 0)), "e": tm.to_out(badge.get("end", total), "prev")}

    cues = []
    for c in edl.get("sfx", []):
        t_out = c["out"] if "out" in c else tm.to_out(float(c["at"]))
        if 0 <= t_out < dur:
            cues.append({"t": t_out, "file": c["file"], "gain_db": c.get("gain_db", -12) + float(edl.get("sfx_level", 0))})   # sfx_level: all effects up or down
    return SimpleNamespace(edl=edl, edl_path=edl_path, wd=wd, info=info, words=words, keep=keep, tm=tm, dur=dur,
                           segs=tm.segs, moves=moves, overlays=overlays, look=look_values(edl.get("look")),
                           seg_looks=seg_looks, tracks=tracks, clip_ranges=clip_ranges,
                           reframe_pts=(rp := reframe_points(edl, info, wd, tm)), reframe=reframe_crop(info, rp) if rp else None,
                           beats=beats, punches=punches, layouts=layouts, captions=captions, badge=badge, cues=cues,
                           popouts=[(b["s"], b["e"]) for b in beats if b["layout"] == "popout"],
                           music_pieces=music_pieces(edl.get("music"), tm, dur))


def music_pieces(music, tm, dur):
    """Where the bed plays on the edited timeline, as [output start, position in the track, length] pieces.
    music.start / music.end (source seconds) bound the bed (default: the whole reel); music.offset starts the track
    that many seconds in; music.drops [{start, end, mode}] (source seconds) silence it: "pause" stops the beat and
    picks it up where it left off, "mute" (a cut) lets it keep time silently. The track loops as long as needed."""
    if not music or not music.get("file"):
        return []
    a = tm.to_out(float(music["start"])) if music.get("start") is not None else 0.0
    b = tm.to_out(float(music["end"]), "prev") if music.get("end") is not None else dur
    a, b = max(0.0, a), min(dur, b)
    drops = []
    for d in music.get("drops", []):
        ds, de = max(a, tm.to_out(float(d["start"]))), min(b, tm.to_out(float(d["end"]), "prev"))
        if de - ds >= 0.05:
            drops.append([ds, de, d.get("mode", "pause")])
    drops.sort()
    pieces, pos, cur = [], float(music.get("offset", 0.0)), a
    for ds, de, mode in drops:
        if ds < cur:   # overlapping drops: the later one starts where the earlier one ends
            ds = cur
        if de <= ds:
            continue
        if ds - cur >= 0.05:
            pieces.append([round(cur, 3), round(pos, 3), round(ds - cur, 3)])
            pos += ds - cur
        if mode == "mute":
            pos += de - ds
        cur = de
    if b - cur >= 0.05:
        pieces.append([round(cur, 3), round(pos, 3), round(b - cur, 3)])
    return pieces


def stage_data(p):
    return {"duration": p.dur, "beats": p.beats, "layouts": p.layouts, "captions": p.captions, "badge": p.badge,
            "caption_style": p.edl.get("caption_style", "glass" if p.edl.get("glass", False) else "bold"),
            "caption_y": p.edl.get("caption_y"), "caption_look": p.edl.get("caption_look"),
            "caption_anim": p.edl.get("caption_anim"), "overlays": p.overlays,
            "vignette": (p.look or {}).get("vig", 0)}


def pack_assets(sd):
    """A pack's CSS and JS, after those of the packs it extends (an "extends" file listing pack names):
    windows reuses lab's neon pieces this way."""
    css, js = "", ""
    ext = sd / "extends"
    for base in (ext.read_text().split() if ext.exists() else []):
        bd = STYLES / base
        css += (bd / "style.css").read_text().replace("__STYLE__", bd.as_uri()) + "\n"
        js += ((bd / "style.js").read_text() + "\n") if (bd / "style.js").exists() else ""
    css += (sd / "style.css").read_text().replace("__STYLE__", sd.as_uri())
    js += (sd / "style.js").read_text() if (sd / "style.js").exists() else ""
    return css, js


def stage_html(data, edl, log=print):
    """The stage page (beats, captions, style pack) with DATA filled in."""
    html = (TEMPLATES / "stage.html").read_text()
    html = html.replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False)).replace("/*__CSS__*/", edl.get("css", ""))
    html = html.replace("__FONTS__", (SKILL_DIR / "fonts").as_uri())
    html = html.replace("/*__ICONS__*/", (TEMPLATES / "icons.js").read_text())
    if edl.get("style"):  # a reel-style pack: its CSS goes in before the edl's own css
        sd = STYLES / edl["style"]
        if not (sd / "style.css").exists():
            die(f"style '{edl['style']}' not found in {STYLES} (reel-style list shows what exists)")
        css, js = pack_assets(sd)
        html = html.replace("/*__STYLECSS__*/", css)
        if js:
            html = html.replace("/*__STYLEJS__*/", js)
        html = html.replace('<body>', f'<body class="style-{edl["style"]}">', 1)
        log(f"style: {edl['style']}")
    return html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--draft", action="store_true", help="15 fps overlays, fast encode, for quick looks")
    ap.add_argument("--until", type=float, help="only render the first N seconds of the reel (opening tests)")
    ap.add_argument("--out", help="output file (overrides the edl's output)")
    ap.add_argument("--safe", action="store_true", help="shade Instagram's covered areas red (drafts only)")
    ap.add_argument("--4k", dest="k4", action="store_true",
                    help="export at 2160x3840 (his call Nov 5 2026): the page drawn at 2x so text, windows and screen "
                         "recordings are sharp, his footage upscaled (lanczos + a light sharpen), near-lossless frames, "
                         "a high-bitrate encode; writes <name>_4k.mp4, glass mode only, ~3-4x slower")
    ap.add_argument("--work", help="folder for this render's working files (default: the _reel folder); "
                                   "trial renders use their own so the main reel's render.json stays intact")
    a = ap.parse_args()
    if a.safe and not a.draft:
        die("--safe draws red guides on the video: use it with --draft only, never on a final")
    if a.k4 and (a.draft or a.until):
        die("--4k is for the final export: not with --draft or --until")
    t0 = time.time()

    P = plan(a.edl, until=a.until)
    edl, edl_path, wd, info = P.edl, P.edl_path, P.wd, P.info
    keep, tm, dur, beats, punches, layouts, captions, badge = P.keep, P.tm, P.dur, P.beats, P.punches, P.layouts, P.captions, P.badge
    art = Path(a.work).resolve() if a.work else wd  # where cut/stage/frames/render.json go
    art.mkdir(parents=True, exist_ok=True)

    # pass 1: cut
    cut = art / "cut.mp4"
    cut_key = json.dumps([str(info["video"]), os.path.getmtime(info["video"]), info.get("audio"), info.get("audio_offset"),
                          keep, P.segs, punches, P.popouts, P.moves, P.seg_looks, P.reframe, crop_expr(info, edl),
                          edl.get("focus"), bool(a.draft)], default=str)
    cut_keyf = art / "cut.key"
    if cut.exists() and cut_keyf.exists() and cut_keyf.read_text() == cut_key:
        print("pass 1: cut reused (same cut)")
    else:
        print("pass 1: cutting...")
        cut_keyf.unlink(missing_ok=True)
        cut_pass(edl, info, keep, punches, cut, a.draft, popouts=P.popouts, segs=P.segs, moves=P.moves, seg_looks=P.seg_looks, reframe=P.reframe)
        cut_keyf.write_text(cut_key)

    # pass 2: overlays
    glass = edl.get("glass", False)
    ofps = 15 if a.draft else FPS
    video_frames(beats, art / "frames" / "video", ofps, wd)
    overlay_video_frames(P.overlays, art / "frames" / "ovvideo", ofps, wd)
    data = stage_data(P)
    out = Path(a.out or edl.get("output") or wd / (Path(info["video"]).stem + ("_draft.mp4" if a.draft else "_reel.mp4")))
    if a.k4 and not a.out:
        out = out.with_name(out.stem + "_4k.mp4")
    if a.k4 and not edl.get("glass", False):
        die("--4k needs glass mode (every frame is drawn by the page)")
    if a.k4:
        data["k4"] = True   # the stage draws his cutout at 2x too
    by_type = lambda t: [(b["s"], b["e"]) for b in beats if b["layout"] == t]
    bg_on = between(by_type("card") + by_type("split") + by_type("broll"))
    sp_on = between(by_type("split"))
    bx, by, bw, bh = SPLIT_BOX
    crop_h = int(W * bh / bw) // 2 * 2
    # speaker framing in split boxes: the reel default, overridden per scene by a beat's "focus" (0 top, 1 bottom)
    f0 = float(edl.get("split_focus", 0.3))
    focus_y = f"{f0}" + "".join(f"+{float(b['focus']) - f0:.3f}*between(t,{b['s']:.3f},{b['e']:.3f})"
                                for b in beats if b["layout"] == "split" and b.get("focus") is not None)
    fc = (f"[0:v]split=3[full][b][s];"
          f"[b]scale=270:480,boxblur=12:3,scale={W}:{H},eq=brightness=-0.08:saturation=1.1[blur];"
          f"[s]crop={W}:{crop_h}:0:'(ih-{crop_h})*({focus_y})',scale={bw}:{bh},format=rgba[sp0];"
          f"[sp0][2:v]alphamerge[sp];"
          f"[full][blur]overlay=0:0:enable='{bg_on}'[l1];"
          f"[l1][sp]overlay={bx}:{by}:enable='{sp_on}'[l2];"
          f"[l2][1:v]overlay=0:0:format=auto,format=yuv420p[vout]")
    enc_args = ["-c:v", "libx264", "-preset", "veryfast" if a.draft else ("slow" if a.k4 else "medium"),
                "-crf", "26" if a.draft else ("16" if a.k4 else "18"),
                *(["-maxrate", "60M", "-bufsize", "120M"] if a.k4 else []),   # film grain at 4K ran to 160 Mbps (1.2 GB a minute)
                "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "copy", "-movflags", "+faststart", "-shortest", str(out)]

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": W, "height": H})
        # rounded-corner mask for the split speaker box
        page.set_content(f'<body style="margin:0;background:transparent"><div style="width:{bw}px;height:{bh}px;'
                         f'border-radius:44px;background:#fff"></div></body>')
        mask = art / "mask.png"
        page.locator("div").screenshot(path=str(mask), omit_background=True)
        if a.k4:   # the mask stays 1x (the split box filter works in 1080x1920); the stage page draws at 2x
            page.close()
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)

        pops = [b for b in beats if b["layout"] == "pop" or b.get("front")]
        if pops and not glass:
            die('the "pop" layout needs glass mode ("glass": true, the default in his taste file)')
        if glass:
            # glass mode: bake the speaker layers to frames and put them INSIDE the page, so
            # backdrop-filter refracts the real video. Each screenshot is then a finished frame.
            fdir = art / ("frames4k" if a.k4 else "frames")   # 4K frames live apart, so a normal render keeps its cache
            nfr = math.ceil(dur * ofps)
            up = f",scale={2 * W}:{2 * H}:flags=lanczos,unsharp=5:5:0.45:5:5:0" if a.k4 else ""   # footage upscaled for 4K
            bg_key = json.dumps([cut_key, fc, ofps, nfr, up])   # same cut, same layouts: the baked frames are the same
            bg_keyf = fdir / ".key"
            if fdir.exists() and bg_keyf.exists() and bg_keyf.read_text() == bg_key and len(list(fdir.glob("*.jpg"))) >= nfr:
                print("pass 2a: speaker frames reused (same cut and layouts)")
            else:
                if fdir.exists():
                    for f in fdir.glob("*.jpg"):
                        f.unlink()
                    bg_keyf.unlink(missing_ok=True)
                fdir.mkdir(exist_ok=True)
                print("pass 2a: baking speaker layers to frames...")
                # the footage goes to the page's frame rate FIRST (same -r pick as before, so the same footage frames
                # and still in step with the cutout masks below), then the layout filters run on those frames, so the
                # blur / split box switch on the frame the page switches on. At 15 fps -r takes frame i from ~0.1 s
                # earlier, and judging the blur on that footage time left the first box frame after a broll blurred (Nov 22)
                conv = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-i", str(cut), "-an", "-r", str(ofps),
                                         "-frames:v", str(nfr), "-c:v", "rawvideo", "-f", "nut", "pipe:1"], stdout=subprocess.PIPE)
                try:
                    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "nut", "-i", "pipe:0", "-f", "lavfi", "-i", f"color=c=black@0:s={W}x{H},format=rgba",
                         "-loop", "1", "-i", str(mask), "-filter_complex", fc.replace(",format=yuv420p[vout]", up + "[vout]"),
                         "-map", "[vout]", "-r", str(ofps), "-q:v", "1" if a.k4 else "2", "-frames:v", str(nfr), str(fdir / "%05d.jpg")],
                        stdin=conv.stdout)
                finally:
                    conv.stdout.close()
                    if conv.wait() != 0:
                        die("ffmpeg: converting the cut to the page's frame rate failed")
                bg_keyf.write_text(bg_key)
            data["bg"] = {"dir": fdir.as_uri() + "/", "n": len(list(fdir.glob("*.jpg"))), "fps": ofps}
            if pops:   # his cutout as a mask per frame; the page lays it over the same bg frame
                cmask = cutout_mask(cut, art, P)
                mdir = fdir / "pop"
                pop_key = json.dumps([cmask.name, os.path.getmtime(cmask), ofps, nfr, "edge7"])
                pop_keyf = fdir / ".popkey"
                pop_reuse = (mdir.exists() and pop_keyf.exists() and pop_keyf.read_text() == pop_key
                             and len(list(mdir.glob("*.png"))) >= nfr)
                if not pop_reuse:
                    if mdir.exists():
                        shutil.rmtree(mdir)
                    pop_keyf.unlink(missing_ok=True)
                    mdir.mkdir()
                # each mask becomes a black PNG whose alpha is his silhouette (tiny files: flat colour + alpha);
                # the page draws it and keeps the footage only inside it, no pixel read-back needed
                if pop_reuse:
                    print("  cutout frames reused (same cut)")
                else:
                    # frames picked with -r on the output, like the bg frames above: an fps filter here picked a
                    # different source frame at 15 fps, so in the draft his cutout ran a frame off his footage (Nov 7)
                    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(cmask), "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}",
                         "-filter_complex", f"[0:v]scale={W}:{H},format=gray,lut=y='clip((val-70)*255/115\\,0\\,255)',"
                         f"gblur=sigma=1.2[m];[1:v][m]alphamerge,format=rgba[o]", "-map", "[o]", "-r", str(ofps),
                         "-frames:v", str(nfr), "-compression_level", "3", str(mdir / "%05d.png")])
                    print("  cleaning the cutout's edge (no wall around him)...")
                    import popedge
                    popedge.run(mdir, fdir)
                    pop_keyf.write_text(pop_key)
                pop = {**POP_DEFAULTS, **(edl.get("pop") or {})}
                if "cut_y" not in (edl.get("pop") or {}):   # his framing changes per clip: find his head in the cutout
                    tops = []
                    for f in sorted(mdir.glob("*.png"))[::max(1, int(ofps))]:
                        alpha = Image.open(f).getchannel("A").resize((108, 192))   # not "a": that is the CLI args
                        rows = [y for y in range(192) if sum(1 for x in range(108) if alpha.getpixel((x, y)) > 128) > 4]
                        if rows:
                            tops.append(rows[0] * 10)
                    if tops:
                        tops.sort()
                        # the box edge at about eye level: head top + ~0.28 of his frame width below it
                        pop["cut_y"] = int(tops[len(tops) // 2] + pop.get("eye_drop", 300))
                        if "cap_y" not in (edl.get("pop") or {}):   # the caption word sits just above his head
                            head = pop["box_top"] - (pop["cut_y"] - tops[len(tops) // 2]) * pop["scale"]
                            pop["cap_y"] = int(max(760, head - 70))
                        print(f"  cutout: head top at y {tops[len(tops) // 2]}, box edge at y {pop['cut_y']} of his frame, "
                              f"caption at y {pop['cap_y']}")
                data["pop"] = {**pop, "dir": mdir.as_uri() + "/", "n": len(list(mdir.glob("*.png")))}
        html = stage_html(data, edl)
        stage = art / "stage.html"
        stage.write_text(html)

        page.goto(stage.as_uri())
        page.evaluate("window.ready")
        if a.safe:
            page.evaluate(safezone.GUIDE)
        if glass:
            enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(ofps),
                                    "-c:v", "mjpeg", "-i", "-", "-i", str(cut), "-map", "0:v", "-map", "1:a",
                                    *enc_args[:-2], "-frames:v", str(round(dur * FPS)), str(out)],   # exact count: -shortest dropped the last frames
                                   stdin=subprocess.PIPE)
        else:
            # raw RGBA, not PNG: Chrome saves fully opaque screenshots as RGB and the rest as RGBA, and each switch
            # made ffmpeg rebuild the filter graph mid-stream, losing or holding overlay frames (late beats, jitter).
            # An exact frame count replaces -shortest, which dropped the last frames here.
            enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-i", str(cut),
                                    "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-framerate", str(ofps), "-i", "-",
                                    "-loop", "1", "-i", str(mask), "-filter_complex", fc,
                                    "-map", "[vout]", "-map", "0:a", *enc_args[:-2], "-frames:v", str(round(dur * FPS)), str(out)],
                                   stdin=subprocess.PIPE)
        n = math.ceil(dur * ofps)
        last_sig, last_png, shots = None, None, 0
        audit_times = [b["s"] + 0.65 * (b["e"] - b["s"]) for b in beats] + [x * 2.0 + 1.0 for x in range(int(dur // 2))]
        audit_frames = {min(n - 1, int(round(x * ofps))) for x in audit_times}
        contrast_rows, safe_rows = [], []
        print(f"pass 2: drawing {n} frames{' (liquid glass)' if glass else ''}...")
        for i in range(n):
            t = i / ofps
            if glass:
                page.evaluate("async t => { await window.setBg(t); return window.seek(t); }", t)
                png = page.screenshot(type="jpeg", quality=97 if a.k4 else 93)
                shots += 1
                if i in audit_frames and not a.k4:  # contrast of every visible text element vs the pixels behind it (1x only)
                    contrast_rows += audit(page, png, t)
            else:
                sig = page.evaluate("async t => { await window.setBg(t); return window.seek(t); }", t)
                if sig[0] == "S" and sig == last_sig and last_png:
                    png = last_png
                else:
                    png = Image.open(io.BytesIO(page.screenshot(omit_background=True, type="png"))).convert("RGBA").tobytes()
                    shots += 1
                last_sig = sig
            if i in audit_frames:   # Instagram safe zone, both modes (the page is already at time t)
                safe_rows += safezone.check(page, t)
            enc.stdin.write(png)
            last_png = png
            if i and i % (ofps * 10) == 0:
                print(f"  {i / ofps:.0f}s / {dur:.0f}s")
        enc.stdin.close()
        if enc.wait() != 0:
            die("ffmpeg composite failed")
        browser.close()

    save_json(art / "contrast.json", {"glass": bool(glass), "rows": contrast_rows if glass else []})
    save_json(art / "safezone.json", {"rows": safe_rows})
    if safe_rows:
        print(f"safe zone: {len({(r['label'], tuple(r['zones'])) for r in safe_rows})} element(s) under Instagram's UI "
              f"(details in reel check)")

    # final audio: voice + optional bed + cues, two-pass normalized, measured on the delivered file
    cues = P.cues
    sound_dir = Path.home() / ".claude" / "skills" / "reel-sound" / "sfx"
    music = {**edl["music"], "pieces": P.music_pieces} if edl.get("music") else None
    report = master(out, out, dur, music=music, sfx=cues, sfx_dir=sound_dir, voice=edl.get("voice"), tracks=P.tracks)
    fmt = format_pass(out, edl, info, wd, dur)
    if fmt:
        print(f"format: {fmt}")
    print("audio: " + ", ".join(f"{k} {v}" for k, v in report.items()))

    merged = []   # the kept ranges as he cut them (pieces split at a speed edge joined back)
    for s0, e0 in keep:
        if merged and abs(merged[-1][1] - s0) < 1e-6:
            merged[-1][1] = e0
        else:
            merged.append([s0, e0])
    save_json(art / "render.json", {"edl": str(edl_path), "output": str(out), "keep": merged, "duration": dur,
                                   "segs": P.segs, "offsets": [round(o, 3) for o in tm.offsets],
                                   "audio": report,
                                   "beats": [{**{k: b[k] for k in ("id", "s", "e", "layout", "note")},
                                              "reveals": reveals(b)} for b in beats],
                                   "punches": [{"s": round(p["s"], 3), "e": round(p["e"], 3)} for p in punches],
                                   # a join in the footage (a speed edge inside one take is not a cut)
                                   "cuts": [o for (p, g), o in zip(zip(tm.segs, tm.segs[1:]), tm.offsets[1:])
                                            if p.get("hold") or g.get("hold") or abs(p["e"] - g["s"]) > 1e-6],
                                   "captions": len(captions),
                                   "caption_text": [{"s": c["s"], "e": c["e"], "text": " ".join(w["w"] for w in c["words"])}
                                                    for c in captions]})
    print(f"done in {time.time() - t0:.0f}s ({shots} unique frames drawn): {out}")
    # every finished reel also lands in the creator's Final Reels folder (his call, Oct 20 2026); drafts, openings tests
    # (--until) and trial renders (--work) don't
    if not (a.draft or a.until or a.work):
        keep_version(out, edl_path, wd)
        FINALS.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out, FINALS / out.name)
        print(f"copied to {FINALS / out.name}")


if __name__ == "__main__":
    main()
