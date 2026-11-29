"""reel transcribe <video> [more clips...] [--into joined.mp4] [--audio mic.wav] [--lang en|fr|auto]

Word-level transcript + real silence map, written to <video>_reel/:
  words.json      every word with start/end, the silences, duration, audio offset
  transcript.txt  readable lines "L07 [12.40 - 15.90] text" for picking keep ranges

Several clips (takes filmed as separate files): they are joined in the order given into
<first clip>_takes.mp4 next to the first one (each scaled and padded to the first clip's upright size,
30 fps, audio and video trimmed to the same length so nothing drifts), and that file is transcribed.
clips.json in the _reel folder says where each clip starts and ends on the joined timeline, and
transcript.txt marks each clip start. Everything after this (keep ranges, render, Studio, check) works on
the one joined video. The original clips are only read.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from common import extract_wav, probe, place_words, run, save_json, silence_db, silences, whisper_words, workdir_for, die

FPS = 30


def audio_offset(cam, mic, secs=90):
    """Seconds to delay the mic track so it lines up with the camera audio (cross-correlation)."""
    with tempfile.TemporaryDirectory() as td:
        a, b = Path(td) / "a.wav", Path(td) / "b.wav"
        for src, dst in ((cam, a), (mic, b)):
            extract_wav(src, dst)
        sr = 16000
        x = np.frombuffer(a.read_bytes()[44:], dtype=np.int16)[: sr * secs].astype(np.float32)
        y = np.frombuffer(b.read_bytes()[44:], dtype=np.int16)[: sr * secs].astype(np.float32)
    # 2 kHz envelope is plenty for alignment and keeps the FFT small
    k = 8
    x, y = np.abs(x[: len(x) // k * k]).reshape(-1, k).mean(1), np.abs(y[: len(y) // k * k]).reshape(-1, k).mean(1)
    x, y = x - x.mean(), y - y.mean()
    n = 1 << int(np.ceil(np.log2(len(x) + len(y))))
    c = np.fft.irfft(np.fft.rfft(x, n) * np.conj(np.fft.rfft(y, n)), n)
    lag = int(np.argmax(c))
    if lag > n // 2:
        lag -= n
    conf = float(c.max() / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9))
    return lag * k / sr, conf


def join_clips(clips, dst=None):
    """Join several takes into one video; returns (joined path, clip spans on its timeline)."""
    infos = [probe(c) for c in clips]
    for c, i in zip(clips, infos):
        if not i["has_video"]:
            die(f"not a video: {c}")
        if not i["has_audio"]:
            die(f"{c.name} has no audio track: each clip needs its own sound to be joined")
    W, H = infos[0]["w"] // 2 * 2, infos[0]["h"] // 2 * 2
    dst = Path(dst) if dst else clips[0].parent / f"{clips[0].stem}_takes.mp4"
    chains, spans, t = [], [], 0.0
    for k, (c, i) in enumerate(zip(clips, infos)):
        d = i["duration"]
        # ffmpeg turns phone footage upright by itself (autorotate); then fit inside the first clip's frame
        chains.append(f"[{k}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,"
                      f"setsar=1,fps={FPS},trim=duration={d:.3f},setpts=PTS-STARTPTS,format=yuv420p[v{k}];"
                      f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={d:.3f},"
                      f"asetpts=PTS-STARTPTS[a{k}]")
        spans.append({"clip": k + 1, "file": str(c), "name": c.name, "start": round(t, 3), "end": round(t + d, 3),
                      "w": i["w"], "h": i["h"]})
        t += d
    fc = ";".join(chains) + ";" + "".join(f"[v{k}][a{k}]" for k in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=1[v][a]"
    big = W * H > 3_000_000
    inputs = [x for c in clips for x in ("-i", str(c))]
    base = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[v]", "-map", "[a]"]
    tail = ["-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(dst)]
    print(f"joining {len(clips)} clips into {dst.name} ({W}x{H}, {t:.1f}s)...")
    # Apple's hardware encoder is fast on 4K; libx264 if it isn't available
    hw = subprocess.run(base + ["-c:v", "hevc_videotoolbox", "-b:v", "30M" if big else "14M", "-tag:v", "hvc1", *tail],
                        capture_output=True, text=True)
    if hw.returncode != 0:
        run(base + ["-c:v", "libx264", "-preset", "fast", "-crf", "16", *tail])
    return dst, spans


def lines_from_words(words, gap=0.25, max_words=18):
    lines, cur = [], []
    for i, w in enumerate(words):
        if cur and (w["s"] - words[i - 1]["e"] > gap or len(cur) >= max_words):
            lines.append(cur)
            cur = []
        cur.append(i)
        if w["w"][-1:] in ".?!" and len(cur) >= 3:
            lines.append(cur)
            cur = []
    if cur:
        lines.append(cur)
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="+", help="one video, or several clips (takes) to join in this order")
    ap.add_argument("--audio", help="separate mic recording to sync and use instead of the camera audio")
    ap.add_argument("--lang", default="auto")
    ap.add_argument("--into", help="several clips: where to write the joined video (default <first clip>_takes.mp4 "
                                   "next to it); its _reel folder goes next to that file")
    a = ap.parse_args()

    clips = [Path(v).resolve() for v in a.video]
    for c in clips:
        if not c.exists():
            die(f"not found: {c}")
    spans = None
    if len(clips) > 1:
        if a.audio:
            die("a separate mic file works with one video: join the clips first, or transcribe them one by one")
        video, spans = join_clips(clips, a.into)
    else:
        video = clips[0]
    info = probe(video)
    wd = workdir_for(video)
    src_audio, offset, conf = video, 0.0, None
    if a.audio:
        mic = Path(a.audio).resolve()
        if info["has_audio"]:
            offset, conf = audio_offset(video, mic)
            print(f"mic offset {offset:+.3f}s (match {conf:.2f})")
            if conf < 0.2:
                print("warning: weak sync match, check the first cut by ear")
        src_audio = mic
    elif not info["has_audio"]:
        die("this video has no audio track. Pass the mic recording with --audio.")

    wav = wd / "speech.wav"
    extract_wav(src_audio, wav, offset)
    print("transcribing (whisper large-v3-turbo)...")
    words, lang = whisper_words(wav, a.lang)
    db = silence_db(wav)
    sil = silences(wav, db, 0.12)
    words = place_words(words, sil, info["duration"])

    out = wd / "transcript.txt"
    rows = []
    marks = list(spans or [])
    for n, idx in enumerate(lines_from_words(words), 1):
        s, e = words[idx[0]]["s"], words[idx[-1]]["e"]
        while marks and marks[0]["start"] <= s + 0.05:
            m = marks.pop(0)
            rows.append(f"== clip {m['clip']}: {m['name']} (starts {m['start']:.2f}s) ==")
        rows.append(f"L{n:02d} [{s:6.2f} - {e:6.2f}] " + " ".join(words[i]["w"] for i in idx))
    out.write_text("\n".join(rows) + "\n")
    save_json(wd / "words.json", {"video": str(video), "audio": str(src_audio), "audio_offset": offset,
                                  "language": lang, "silence_db": db, "duration": info["duration"], "width": info["w"],
                                  "height": info["h"], "words": words, "silences": sil,
                                  **({"clips": spans} if spans else {})})
    if spans:
        save_json(wd / "clips.json", {"video": str(video), "clips": spans})
    print(f"{len(words)} words, {len(sil)} silences, language {lang}, {info['w']}x{info['h']}, "
          f"{info['duration']:.1f}s")
    print(f"wrote {out}")
    print(out.read_text())


if __name__ == "__main__":
    main()
