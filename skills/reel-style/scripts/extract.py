"""style extract <url | video file | image files...> --name <slug> [--every 1.0]

"Watch" a reference so Claude can turn it into a style pack. Downloads a link with yt-dlp (YouTube,
Instagram, X, TikTok...), then pulls frames two ways: one every N seconds, and one at every scene change
(where the motion design actually happens). Tiles them into contact sheets Claude reads.
Everything lands in refs/<slug>/.
"""
import argparse
import glob
import subprocess
import sys
from pathlib import Path

REFS = Path(__file__).resolve().parent.parent / "refs"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"error: {cmd[0]} failed\n{r.stderr[-1500:]}")
    return r


def sheets(frames, out_prefix, cols=6, rows=4):
    per = cols * rows
    made = []
    for i in range(0, len(frames), per):
        group = frames[i:i + per]
        lst = out_prefix.parent / f".{out_prefix.name}_{i // per}.txt"
        lst.write_text("".join(f"file '{f}'\nduration 1\n" for f in group) + f"file '{group[-1]}'\n")
        out = out_prefix.parent / f"{out_prefix.name}_{i // per + 1:02d}.jpg"
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
             "-vf", f"scale=300:-2:force_original_aspect_ratio=decrease,pad=300:534:(ow-iw)/2:(oh-ih)/2:color=white,"
                    f"tile={cols}x{rows}:padding=6:color=white", "-frames:v", "1", "-fps_mode", "passthrough", str(out)])
        lst.unlink()
        made.append(out)
    return made


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--name", required=True)
    ap.add_argument("--every", type=float, default=1.0, help="seconds between timed frames")
    a = ap.parse_args()
    wd = REFS / a.name
    (wd / "timed").mkdir(parents=True, exist_ok=True)
    (wd / "scenes").mkdir(exist_ok=True)

    src = a.inputs[0]
    images = [p for p in a.inputs if Path(p).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    if images:
        print(f"{len(images)} image(s) given; making a sheet")
        for s in sheets([str(Path(p).resolve()) for p in images], wd / "images"):
            print(f"sheet: {s}")
        return
    if src.startswith("http"):
        print("downloading reference...")
        run(["yt-dlp", "-f", "b[height<=1280]/bv*[height<=1280]+ba/b", "--write-info-json", "--write-description",
             "-o", str(wd / "ref.%(ext)s"), src])
        src = next(p for p in glob.glob(str(wd / "ref.*")) if p.endswith((".mp4", ".webm", ".mkv", ".mov")))
    video = str(Path(src).resolve())
    # format=yuvj420p: Instagram clips are limited-range YUV, which the JPEG encoder refuses.
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf", f"fps=1/{a.every},scale=540:-2,format=yuvj420p",
         str(wd / "timed" / "%04d.jpg")])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf", "select='gt(scene,0.28)',scale=540:-2,format=yuvj420p",
         "-fps_mode", "vfr", str(wd / "scenes" / "%04d.jpg")])
    timed = sorted(glob.glob(str(wd / "timed" / "*.jpg")))
    scenes = sorted(glob.glob(str(wd / "scenes" / "*.jpg")))
    print(f"{len(timed)} timed frames (every {a.every}s), {len(scenes)} scene-change frames")
    for s in sheets(timed, wd / "timed_sheet") + (sheets(scenes, wd / "scene_sheet") if scenes else []):
        print(f"sheet: {s}")
    print(f"single frames for close-ups: {wd / 'timed'} (frame N = second N x {a.every})")


if __name__ == "__main__":
    main()
