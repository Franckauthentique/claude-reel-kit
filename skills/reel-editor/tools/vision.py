"""Cross-platform stand-in for the Apple Vision helpers (cutout, track, face), used on Windows and Linux.

    python vision.py cutout <in.mp4> <out_mask.mp4> [--smooth 0.5] [--quality ...]
    python vision.py track  <video> <out.json> [--fps 3]
    python vision.py face   <dir of jpgs>

Same arguments and outputs as tools/cutout, tools/track and the style packs' standard/face on a Mac, so the
renderer can call either. Uses Google's MediaPipe models on the CPU (nothing uploaded). Models are downloaded once
into tools/models/ (about 17 MB). Edges are a little softer than Apple Vision's, especially around hair.
"""
from __future__ import annotations

import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MODELS = HERE / "models"
URLS = {
    "segment": "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite",
    "face": "https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/latest/blaze_face_short_range.tflite",
}


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)


def model(name):
    p = MODELS / Path(URLS[name]).name
    if not p.exists():
        MODELS.mkdir(parents=True, exist_ok=True)
        print(f"downloading {p.name}...", file=sys.stderr)
        urllib.request.urlretrieve(URLS[name], p)
    return str(p)


def mp_tasks():
    try:
        import mediapipe as mp
        from mediapipe.tasks.python import BaseOptions, vision
    except ImportError:
        die("mediapipe is missing: install it in the editor's Python (pip install mediapipe)")
    return mp, BaseOptions, vision


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    w, h = int(s["width"]), int(s["height"])
    rot = 0
    for sd in s.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0)
    if abs(rot) in (90, 270):          # ffmpeg auto-rotates on decode
        w, h = h, w
    return w, h, s["r_frame_rate"]


def frames(path, w, h, fps=None):
    vf = ["-vf", f"fps={fps}"] if fps else []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), *vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    p.wait()


def segmenter():
    mp, BaseOptions, vision = mp_tasks()
    opts = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=model("segment")),
                                        output_confidence_masks=True, output_category_mask=False)
    seg = vision.ImageSegmenter.create_from_options(opts)

    def person(rgb):
        r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
        return 1.0 - np.squeeze(r.confidence_masks[0].numpy_view())   # category 0 is the background
    return person


def face_detector():
    mp, BaseOptions, vision = mp_tasks()
    det = vision.FaceDetector.create_from_options(
        vision.FaceDetectorOptions(base_options=BaseOptions(model_asset_path=model("face")), min_detection_confidence=0.5))

    def biggest(rgb):
        r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
        boxes = [d.bounding_box for d in r.detections]
        if not boxes:
            return None
        b = max(boxes, key=lambda b: b.width)
        hh, ww = rgb.shape[:2]
        return ((b.origin_x + b.width / 2) / ww, (b.origin_y + b.height / 2) / hh, b.width / ww, b.height / hh)
    return biggest


def cmd_cutout(args):
    src, dst = args[0], args[1]
    smooth = float(args[args.index("--smooth") + 1]) if "--smooth" in args else 0.5
    w, h, rate = probe(src)
    person = segmenter()
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}",
                            "-r", rate, "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(dst)],
                           stdin=subprocess.PIPE)
    prev, n = None, 0
    for rgb in frames(src, w, h):
        m = person(rgb)
        if m.shape != (h, w):
            from PIL import Image
            m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)) / 255.0
        m = np.clip((m - 0.2) / 0.6, 0, 1)      # crush the faint background haze, keep soft edges
        if prev is not None and smooth > 0:
            m = smooth * prev + (1 - smooth) * m
        prev = m
        enc.stdin.write((np.clip(m, 0, 1) * 255).astype(np.uint8).tobytes())
        n += 1
    enc.stdin.close()
    if enc.wait() != 0:
        die("ffmpeg could not write the mask")
    print(f"cutout: {n} frames")


def cmd_track(args):
    src, dst = args[0], args[1]
    fps = float(args[args.index("--fps") + 1]) if "--fps" in args else 3.0
    w, h, _ = probe(src)
    face = face_detector()
    person = None
    rows = []
    for i, rgb in enumerate(frames(src, w, h, fps)):
        t = round(i / fps, 3)
        b = face(rgb)
        if b is None:                       # no face: the person's box from the segmentation
            person = person or segmenter()
            m = person(rgb) > 0.5
            ys, xs = np.nonzero(m)
            if len(xs):
                mh, mw = m.shape
                x0, x1, y0, y1 = xs.min() / mw, xs.max() / mw, ys.min() / mh, ys.max() / mh
                b = ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
        if b:
            rows.append([t, *(round(float(v), 4) for v in b)])
    Path(dst).write_text(json.dumps(rows))
    print(f"tracked {len(rows)} frames")


def cmd_face(args):
    from PIL import Image
    face = face_detector()
    for f in sorted(Path(args[0]).glob("*.jpg")):
        b = face(np.asarray(Image.open(f).convert("RGB")))
        print(f.name, f"{b[0]:.3f} {b[1]:.3f} {b[2]:.3f}" if b else "none")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("cutout", "track", "face"):
        die(__doc__)
    {"cutout": cmd_cutout, "track": cmd_track, "face": cmd_face}[sys.argv[1]](sys.argv[2:])
