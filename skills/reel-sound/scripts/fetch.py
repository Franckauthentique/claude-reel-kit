"""sound fetch: real recorded sound effects from Openverse (openverse.org) into the creator's local library.

  sound fetch "whoosh" [--n 6] [--license cc0|by] [--max-dur 6] [--cat whoosh]
  sound fetch --starter            # the starter set: one folder per kind of sound his reels use

Searches the Openverse audio API (no key, no account), keeps short clips, downloads them, converts each to
48 kHz WAV peak-normalised to -6 dBFS (same as the kit, so gain_db means the same) and records the licence,
creator and source page in credits.json next to them. CC0 only by default (no credit needed in the reel);
--license by also takes CC-BY, whose credits.json lines must go in the caption when one is used.
Library: ~/Music/SFX Library/openverse/<cat>/  (registered with real-sfx as its main library).
"""
import argparse, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

LIB = Path.home() / "Music" / "SFX Library" / "openverse"
API = "https://api.openverse.org/v1/audio/"
UA = {"User-Agent": "reel-sound-fetch/1.0 (local sfx library)"}

STARTER = {  # folder: search query  (sounds you could touch: reel-sound's rule)
    "whoosh": "whoosh", "swoosh": "swoosh swipe", "click": "mouse click", "button": "button click",
    "keyboard": "keyboard typing", "keypress": "single key press", "tap": "finger tap", "pop": "pop",
    "paper": "paper", "page-turn": "page turn", "coin": "coin drop", "cash-register": "cash register",
    "notification": "notification ding", "chime": "chime", "impact": "impact hit", "thud": "thud",
    "riser": "riser", "camera-shutter": "camera shutter", "swipe-phone": "phone swipe", "glass": "glass clink",
}


def get(url, timeout=90):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:      # anonymous rate limit: back off
                time.sleep(15 * (attempt + 1)); continue
            raise
        except (TimeoutError, urllib.error.URLError, ConnectionError):
            if attempt < 3:                        # the API is slow at times: try again
                time.sleep(5 * (attempt + 1)); continue
            raise


def search(q, licence, max_dur, want):
    params = {"q": q, "license": licence, "page_size": 20}
    data = json.loads(get(API + "?" + urllib.parse.urlencode(params)))
    out = []
    for r in data.get("results", []):
        d = (r.get("duration") or 0) / 1000
        if not r.get("url") or d <= 0 or d > max_dur:
            continue
        out.append(r)
        if len(out) >= want:
            break
    return out


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "sound"


def fetch(q, cat, n, licence, max_dur):
    folder = LIB / slug(cat or q)
    folder.mkdir(parents=True, exist_ok=True)
    credits_path = folder / "credits.json"
    credits = json.loads(credits_path.read_text()) if credits_path.exists() else {}
    have = {c["openverse_id"] for c in credits.values()}
    got = []
    for r in search(q, licence, max_dur, 20):
        if len(got) >= n:
            break
        if r["id"] in have:
            continue
        name = f"{slug(cat or q)}_{slug(r.get('title') or '')}_{r['id'][:6]}.wav"
        dst = folder / name
        raw = folder / (".tmp_" + r["id"])
        try:
            raw.write_bytes(get(r["url"], timeout=60))
            subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(raw),
                            "-ac", "2", "-ar", "48000", str(dst)], check=True)
            # peak-normalise to -6 dBFS like the kit
            vol = subprocess.run(["ffmpeg", "-nostdin", "-i", str(dst), "-af", "volumedetect", "-f", "null", "-"],
                                 capture_output=True, text=True).stderr
            m = re.search(r"max_volume: (-?[\d.]+) dB", vol)
            if m:
                g = -6.0 - float(m.group(1))
                tmp = dst.with_suffix(".n.wav")
                subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(dst),
                                "-af", f"volume={g:.2f}dB", str(tmp)], check=True)
                tmp.replace(dst)
        except Exception as e:
            print(f"  skip {r.get('title')!r}: {e}", file=sys.stderr)
            dst.unlink(missing_ok=True)
            continue
        finally:
            raw.unlink(missing_ok=True)
        credits[name] = {"openverse_id": r["id"], "title": r.get("title"), "creator": r.get("creator"),
                         "license": r.get("license"), "license_version": r.get("license_version"),
                         "license_url": r.get("license_url"), "source": r.get("source"),
                         "page": r.get("foreign_landing_url"), "duration_s": (r.get("duration") or 0) / 1000,
                         "query": q}
        got.append(dst)
        print(f"  {dst.name}  ({credits[name]['duration_s']:.1f}s, {r.get('license')}, {r.get('creator')})")
    credits_path.write_text(json.dumps(credits, indent=1, ensure_ascii=False))
    return got


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query", nargs="?")
    ap.add_argument("--cat", help="library folder (default: the query)")
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--license", default="cc0", help="cc0 (default) or a comma list like cc0,by")
    ap.add_argument("--max-dur", type=float, default=6.0, help="longest clip kept, seconds")
    ap.add_argument("--starter", action="store_true", help="fill the starter set")
    a = ap.parse_args()
    if not a.query and not a.starter:
        ap.error("give a query or --starter")
    jobs = STARTER.items() if a.starter else [(a.cat or a.query, a.query)]
    total = 0
    for cat, q in jobs:
        print(f"{cat}: '{q}'")
        try:
            total += len(fetch(q, cat, a.n, a.license, a.max_dur))
        except Exception as e:
            print(f"  {cat} failed ({e}); run it again later: sound fetch \"{q}\" --cat {cat}", file=sys.stderr)
        time.sleep(1)
    print(f"{total} new sound(s) in {LIB}")
    print("next: real-sfx re-index ->  cd ~/.claude/skills/real-sfx && python3 scripts/build_index.py")


if __name__ == "__main__":
    main()
