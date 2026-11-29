"""Cutout glitch check (his rule, Nov 8 2026: "check and correct glitches like this whenever you do an overlay thing").
Every shot where his cutout is drawn over graphics (layout "pop" = the box, or a beat with "front": true) gets checked frame by
frame, after the final render and before anything is sent:
  - flicker: a piece of the mask that appears or vanishes for a few frames only (a jacket on the door, a bite out of his beanie,
    a hand that blinks), measured against the median of the 9 frames around it;
  - holes: see-through pixels enclosed by him (a logo, a beanie bite), which the edge cleaner should have filled.
It writes <reel>/check/cutout.jpg: the flagged frames from the final, cropped around where he breaks out (worst first), and
prints them. Read the sheet: a real glitch gets fixed (popedge.py, or the cut) and re-rendered; then run it again.
usage: cutcheck.py <reel dir> [--all] [--masks <dir>]   (--all: a sheet of every 5th cutout frame too, to eyeball the whole thing)"""
import json, subprocess, sys
from pathlib import Path


def done(res, msg):
    """check/cutout.json (the Reel app reads it) + a line for the log"""
    (wd / "check").mkdir(exist_ok=True)
    (wd / "check" / "cutout.json").write_text(json.dumps(res))
    print(msg)
    sys.exit(0)
import numpy as np
from PIL import Image, ImageFilter

wd = Path(sys.argv[1]).resolve()
edl = json.loads((wd / "edl.json").read_text())
rj = json.loads((wd / "render.json").read_text())
out = Path(rj["output"]) if Path(rj["output"]).is_absolute() else wd / rj["output"]
fps = 30
shots = [(b["s"], b["e"]) for b in rj["beats"] if b.get("layout") == "pop" or b.get("front")]
fronts = {i for i, b in enumerate(edl.get("beats", [])) if b.get("front")}
shots += [(rj["beats"][i]["s"], rj["beats"][i]["e"]) for i in fronts if i < len(rj["beats"])]
if not shots:
    done({"shots": 0, "flagged": [], "sheet": None}, "no cutout shots in this reel: nothing to check")
mdir = next((d / "pop" for d in (wd / "frames4k", wd / "frames") if (d / "pop").is_dir()), None)
if "--masks" in sys.argv:   # check another set of masks (e.g. pop/raw, to see what the cleaner removed)
    mdir = Path(sys.argv[sys.argv.index("--masks") + 1]).resolve()
if mdir is None:
    sys.exit("no cutout masks yet: render the final first")
total = len(list(mdir.glob("*.png")))


def alpha(n):
    p = mdir / f"{n:05d}.png"
    if not p.exists():
        return None
    im = Image.open(p).getchannel("A")
    return np.asarray(im.resize((im.width // 4, im.height // 4), Image.BILINEAR), dtype=np.float32) / 255


def frame(n, shape):
    p = mdir.parent / f"{n:05d}.jpg"
    if not p.exists():
        p = (mdir.parent.parent if mdir.name == "raw" else mdir.parent) / f"{n:05d}.jpg"
    if not p.exists():
        return None
    return np.asarray(Image.open(p).convert("RGB").resize((shape[1], shape[0]), Image.BILINEAR), dtype=np.float32)


def picture_still(n, shape):
    """True where the footage barely changes against both the frame before and after (quarter size, blurred)"""
    f, fp, fn = frame(n, shape), frame(n - 1, shape), frame(n + 1, shape)
    if f is None or fp is None or fn is None:
        return np.ones(shape, bool)
    d = np.maximum(np.abs(f - fp).sum(2), np.abs(f - fn).sum(2))
    return np.asarray(Image.fromarray(np.clip(d, 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)), dtype=np.float32) < 40


def holes(a):
    """see-through cells enclosed by him: not reachable from the frame's border through see-through cells"""
    free = a < 0.5
    r = np.zeros_like(free); r[0], r[-1], r[:, 0], r[:, -1] = free[0], free[-1], free[:, 0], free[:, -1]
    while True:
        g = r.copy(); g[1:] |= r[:-1]; g[:-1] |= r[1:]; g[:, 1:] |= r[:, :-1]; g[:, :-1] |= r[:, 1:]
        g &= free
        if (g == r).all():
            break
        r = g
    return free & ~r


sys.path.insert(0, str(Path(__file__).parent))
from render import POP_DEFAULTS   # the box the renderer draws: its edge sits eye_drop below his head top, in his frame
pop = {**POP_DEFAULTS, **(edl.get("pop") or {})}
pop_spans = [(b["s"], b["e"]) for b in rj["beats"] if b.get("layout") == "pop"]


flags = []
for s0, e0 in shots:
    ns = list(range(int(s0 * fps) + 1, min(int(e0 * fps), total) + 1))
    A = {n: alpha(n) for n in range(ns[0] - 4, ns[-1] + 5) if 1 <= n <= total}
    # where the box edge falls in his frame for this shot (the renderer's rule: median head top + eye_drop)
    h_, w_ = next(iter(A.values())).shape
    region = np.zeros((h_, w_), bool)
    if any(abs(s0 - x) < 1e-3 for x, _ in pop_spans):
        tops = [int(np.argmax((A[n] > 0.5).sum(1) > 1)) for n in ns[::6] if n in A and (A[n] > 0.5).any()]
        cut = (int(np.median(tops)) if tops else 0) + int(pop.get("eye_drop", 300) * w_ / 1080) + int(12 * w_ / 1080)
        side = pop.get("side")
        region[:cut] = True   # above the box's top edge: his head (and a raised hand) are drawn over the graphics
        if side is None:      # a box without side margins lets his sides out too (stage.html trims them when side is set)
            region[:, :int(72 * w_ / 1080)] = True
            region[:, w_ - int(72 * w_ / 1080):] = True
    else:
        region[:h_ // 2] = True
    cuts = [round(c * fps) + 1 for c in rj.get("cuts", [])] + [ns[0], ns[-1]]
    for n in ns:
        a = A.get(n)
        if a is None:
            continue
        # the picture jumps at a cut (and the mask with it): skip the frames right at a cut, and compare only with
        # neighbours on the same side of every cut (one frame of slack for rounding)
        if min(abs(n - c) for c in cuts) <= 2:
            continue
        nb = [A[k] for k in range(n - 4, n + 5) if k != n and k in A
              and not any(min(n, k) - 1 <= c <= max(n, k) + 1 for c in cuts)]
        if len(nb) < 4:
            continue
        med = np.median(np.stack(nb), 0)
        # only what is drawn over graphics counts (region), and only solid pieces: a thin band along his edge is just him
        # moving (the median of a few frames lags it), a jacket or a bite is a blob; 2 cells (8 px) are peeled off first
        # and only where the picture itself holds still: a hand passing by changes the pixels (real motion, not a glitch);
        # a jacket the mask grabs, or a bite out of a still head, doesn't
        still = picture_still(n, a.shape)
        dif = Image.fromarray(((np.abs(a - med) > 0.3) & region & still).astype(np.uint8) * 255).filter(ImageFilter.MinFilter(5))
        flick = (np.asarray(dif) > 0).sum() * 16       # px at full size
        hole = (holes(a) & region).sum() * 16
        if flick > 600 or hole > 300:
            flags.append((max(flick / 600, hole / 300), n, int(flick), int(hole)))

flags.sort(reverse=True)
print(f"cutout shots: {len(shots)}, frames checked against their neighbours; flagged {len(flags)}")
for sc, n, fl, ho in flags[:20]:
    print(f"  {(n - 1) / fps:6.2f}s  frame {n}: flicker {fl} px, holes {ho} px")
box_top = (edl.get("pop") or {}).get("box_top", 1398)
y0 = max(0, box_top - 420)
pick = [n for _, n, _, _ in flags[:24]]
if "--all" in sys.argv:
    pick += [n for s0, e0 in shots for n in range(int(s0 * fps) + 1, int(e0 * fps), 5)]
if pick:
    tmp = wd / "check" / "cutout_frames"; tmp.mkdir(parents=True, exist_ok=True)
    for old in tmp.glob("*.jpg"):
        old.unlink()   # its own scratch frames from the last run
    tiles = []
    vw = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width", "-of", "csv=p=0", str(out)],
                        capture_output=True, text=True).stdout.strip()
    sc = int((vw or "1080").split(",")[0]) / 1080   # a 4K final: the stage's 1080 coordinates scale up
    for k, n in enumerate(pick[:60]):
        f = tmp / f"{k:03d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(n - 1) / fps:.3f}", "-i", str(out), "-frames:v", "1",
                        "-vf", f"crop={1080 * sc:.0f}:{700 * sc:.0f}:0:{y0 * sc:.0f},scale=360:-1", str(f)], check=True)
        tiles.append(Image.open(f))
    cols = 4
    W, H = tiles[0].size
    sheet = Image.new("RGB", (W * cols, H * ((len(tiles) + cols - 1) // cols)), "black")
    for k, t in enumerate(tiles):
        sheet.paste(t, ((k % cols) * W, (k // cols) * H))
    sheet.save(wd / "check" / "cutout.jpg", quality=88)
    print("sheet:", wd / "check" / "cutout.jpg", "(flagged frames first, in that order)")
res = {"shots": len(shots), "sheet": str(wd / "check" / "cutout.jpg") if pick else None,
       "flagged": [{"at": round((n - 1) / fps, 2), "flicker": fl, "holes": ho} for _, n, fl, ho in flags[:20]]}
done(res, "clean: nothing flagged" if not flags else f"{len(flags)} frames to look at")
