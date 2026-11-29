"""Cleans the edge of his cutout in the pop layout (his call Nov 7 2026: "a small thing surrounding my head when I move").
Apple Vision's person mask is soft and a few pixels wide of him, more so when he moves fast, so a sliver of the wall
behind him rode along over the graphics. Near the mask's edge only, a pixel that looks like his background (bright and
grey, the usual wall; or whatever colour the frame's own border has) loses its alpha (when it connects to the outside); then the edge is choked a hair.
Inside the box the cutout sits over the same footage, so only what breaks out above the box changes on screen.
Nov 8 2026 (his note on v26: "it glitches sometimes around my head, hands and shoulders"): "looks like the wall" is now
measured against the real background right around him (its local colour, from the pixels the mask calls outside), not a
fixed light-grey rule that bit holes in his grey beanie; and the 3-frame median only takes away wall-coloured pixels the
mask adds for one frame, so his fast hands and fingers are never dropped."""
import numpy as np
from PIL import Image, ImageFilter


def _band(a, r):
    """every half-sure pixel of the mask, plus r into the sure part from its edge (the core is found at quarter size,
    it is only a region)"""
    h, w = a.shape
    small = Image.fromarray(((a > 0.5) * 255).astype(np.uint8)).resize((w // 4, h // 4), Image.BILINEAR)
    k = 2 * max(1, round(r / 4)) + 1
    core = np.asarray(Image.fromarray(((np.asarray(small.filter(ImageFilter.MinFilter(k))) > 127) * 255).astype(np.uint8))
                      .resize((w, h), Image.NEAREST)) > 0
    return (a > 0.02) & ~core


def _near(m, r):
    """m grown by r (at quarter size: a region test, not an edge)"""
    h, w = m.shape
    small = Image.fromarray((m * 255).astype(np.uint8)).resize((w // 4, h // 4), Image.BILINEAR)
    k = 2 * max(1, round(r / 4)) + 1
    return np.asarray(small.filter(ImageFilter.MaxFilter(k)).resize((w, h), Image.BILINEAR)) > 0


def _outside(a):
    """what is really around him: the not-him pixels joined to the frame's border (at quarter size, where a 4x4 cell
    counts as outside only if none of it is him, so a thin gap in his outline doesn't let the outside leak in)"""
    h, w = a.shape
    q = a[:h // 4 * 4, :w // 4 * 4].reshape(h // 4, 4, w // 4, 4).max((1, 3)) < 0.5
    r = np.zeros_like(q); r[0], r[-1], r[:, 0], r[:, -1] = q[0], q[-1], q[:, 0], q[:, -1]
    while True:
        g = r.copy(); g[1:] |= r[:-1]; g[:-1] |= r[1:]; g[:, 1:] |= r[:, :-1]; g[:, :-1] |= r[:, 1:]
        g &= q
        if (g == r).all():
            break
        r = g
    up = np.repeat(np.repeat(r, 4, 0), 4, 1)
    out = np.ones((h, w), bool)   # the few rows/columns past a multiple of 4 count as outside
    # a cell next to his edge was "him" at quarter size; at full size its not-him pixels still count as outside when a
    # neighbouring cell is outside
    near = r.copy(); near[1:] |= r[:-1]; near[:-1] |= r[1:]; near[:, 1:] |= r[:, :-1]; near[:, :-1] |= r[:, 1:]
    out[:up.shape[0], :up.shape[1]] = up | (np.repeat(np.repeat(near, 4, 0), 4, 1) & (a[:up.shape[0], :up.shape[1]] < 0.5))
    return out


def _like_bg(f, bgm):
    """how much each pixel looks like the background right around it: the local colour of the sure-outside pixels
    (a normalised blur at quarter size, wider where few are near), compared with the pixel's own colour"""
    h, w = bgm.shape
    q = (w // 4, h // 4)
    fs = np.asarray(Image.fromarray(f.astype(np.uint8)).resize(q, Image.BILINEAR), dtype=np.float32)
    ms = np.asarray(Image.fromarray((bgm * 255).astype(np.uint8)).resize(q, Image.BILINEAR), dtype=np.float32) / 255

    def box(x, r, ax):   # a running mean of width 2r+1 along one axis (edges padded)
        x = np.moveaxis(x, ax, 0)
        p = np.concatenate([np.repeat(x[:1], r + 1, 0), x, np.repeat(x[-1:], r, 0)])
        c = np.cumsum(p, 0, dtype=np.float64)
        return np.moveaxis(((c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)).astype(np.float32), 0, ax)

    def blur(x, r):   # three box passes ~ a gaussian of radius r
        k = max(1, int(r * 0.6))
        for _ in range(3):
            x = box(box(x, k, 0), k, 1)
        return x

    bg = np.zeros_like(fs)
    got = np.zeros(ms.shape, bool)
    for r in (6, 14, 30, 60):
        den = blur(ms, r)
        num = np.stack([blur(fs[..., c] * ms, r) for c in range(3)], -1)
        new = (den > 0.04) & ~got
        bg[new] = num[new] / den[new][:, None]
        got |= new
    bg[~got] = fs[~got]   # nowhere near any background: compare with itself (counts as background: band only)
    bg = np.asarray(Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), dtype=np.float32)
    d = np.sqrt(((f - bg) ** 2).sum(2))
    return np.clip((32 - d) / 16, 0, 1)   # within ~16 of the wall's colour: wall; past ~32 away: him


def _alpha(p):
    return np.asarray(Image.open(p).getchannel("A"), dtype=np.float32) / 255


def clean(mask_png, frame_jpg, out_png=None, near=()):
    """near: the masks of the frames just before and after; the median of the three drops a one-frame glitch of the
    mask (it grabs a slab of wall for an instant when he moves fast) without lagging his motion"""
    m = Image.open(mask_png)
    a = _alpha(mask_png)
    f = np.asarray(Image.open(frame_jpg).convert("RGB").resize(m.size), dtype=np.float32)
    s = m.size[0] / 1080
    out_ = _outside(a)
    wall = _like_bg(f, (a < 0.05) & out_)   # 1 = this pixel has the colour of the background right around it
    still = np.ones(a.shape, bool)
    if len(near) >= 2:   # a slab of wall for a frame or two goes; a fast hand (not wall-coloured, and moving) stays
        med = np.median(np.stack([_alpha(q) for q in near] + [a]), 0)
        # a one-frame addition goes when it is wall-coloured, or when that part of the picture didn't move (a jacket on the
        # door, a hanger): his hands move, so their pixels change between frames and they stay
        from pathlib import Path
        fr = [np.asarray(Image.open(Path(frame_jpg).parent / (Path(q).stem + ".jpg")).convert("RGB").resize(m.size), dtype=np.float32)
              for q in near[len(near) // 2 - 1:len(near) // 2 + 1]]   # the frames right before and after
        diff = np.max(np.stack([np.abs(f - x).sum(2) for x in fr]), 0)   # unchanged against BOTH: the room, not a hand passing
        still = np.asarray(Image.fromarray(np.clip(diff, 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(3 * s)), dtype=np.float32) < 40
        a = np.where((a - med > 0.3) & still, med, a)   # (wall colour alone isn't enough: a blurred moving finger looks like the wall)
        a = np.where((a < 0.9) & still, np.minimum(a, med), a)   # a half-sure patch of the still room can't flash in (a blurred moving finger can)
        out_ = _outside(a)
    a = np.where(_near(a > 0.6, 20 * s) | ~still, a, 0)   # a half-sure blob of the still room away from the solid part of him (a hanger, a jacket) goes; a blurred moving hand stays
    band = _band(a, 12 * s)   # a thin rim (was 34: deep enough to bite into a beanie the colour of the poster behind it)
    # only wall that touches the outside goes: a light patch inside him (the logo on his cap) is cut off from it by
    # darker pixels, so it stays
    a = np.where(~out_ & (a < 0.5), 1.0, a)   # a hole inside him (the mask often drops the white logo on his cap) is him
    ok = (a < 0.5) | (band & (wall > 0.35))
    reach = (a < 0.05) & out_
    for _ in range(int(16 * s)):
        g = reach.copy(); g[1:] |= reach[:-1]; g[:-1] |= reach[1:]; g[:, 1:] |= reach[:, :-1]; g[:, :-1] |= reach[:, 1:]
        g &= ok
        if (g == reach).all():
            break
        reach = g
    a = np.where(band & reach & (a < 0.9), a * (1 - wall), a)   # only where Vision itself is unsure: it is right about the rest (Nov 8)
    a = np.clip((a - 0.2) / 0.8, 0, 1)   # a hair of choke on what is left
    out = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8 * s))
    black = Image.new("RGBA", m.size, (0, 0, 0, 0)); black.putalpha(out)
    black.save(out_png or mask_png, compress_level=3)


def _one(job):
    src, frame, out, near = job
    clean(src, frame, out, near)


def run(mdir, fdir):
    """every mask in mdir, against the bg frame of the same number in fdir. The raw masks move to mdir/raw (the median
    reads them, and a re-run starts from them again)"""
    from concurrent.futures import ProcessPoolExecutor
    from pathlib import Path
    mdir, fdir = Path(mdir), Path(fdir)
    raw = mdir / "raw"
    raw.mkdir(exist_ok=True)
    for p in mdir.glob("*.png"):
        p.replace(raw / p.name)
    files = sorted(raw.glob("*.png"))
    nb = lambda i, d: files[min(max(0, i + d), len(files) - 1)]
    jobs = [(p, fdir / (p.stem + ".jpg"), mdir / p.name, tuple(nb(i, d) for d in (-4, -3, -2, -1, 1, 2, 3, 4)))   # a 9-frame window (Nov 8)
            for i, p in enumerate(files)]
    with ProcessPoolExecutor() as ex:
        list(ex.map(_one, jobs, chunksize=16))


if __name__ == "__main__":   # popedge.py <pop dir> <frames dir>
    import sys
    run(sys.argv[1], sys.argv[2])
