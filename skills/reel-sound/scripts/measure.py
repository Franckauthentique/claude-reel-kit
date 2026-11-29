"""sound measure <file or _reel folder> [--voice voice-only-file --bed music-file-at-mixed-level]

Given a _reel folder, measures the delivered reel and reads the levels the master applied from
render.json (bed gain included), so the bed-to-voice gap is the real one.

Integrated loudness (LUFS) and true peak (dBTP) of a delivered file; the target is -14 LUFS and
at most -1.5 dBTP. With --voice and --bed it also reports the bed-to-voice ratio (house range: bed
9 to 14 dB under the voice, ~11 dB typical). Measure the encoded deliverable, not a WAV on the way.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "reel-editor" / "scripts"))
from audio import TARGET_LUFS, TARGET_TP, measure  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--voice")
    ap.add_argument("--bed")
    a = ap.parse_args()
    p = Path(a.file).expanduser().resolve()
    if p.is_dir():
        import json
        rep = json.loads((p / "render.json").read_text())
        audio = rep.get("audio", {})
        i, tp = measure(rep["output"])
        print(f"{Path(rep['output']).name}: {i:.1f} LUFS, {tp:.1f} dBTP")
        if "bed_lufs" in audio:
            gap = audio["voice_lufs"] - (audio["bed_lufs"] + audio["bed_gain_db"])
            print(f"bed sits {gap:.1f} dB under the voice before ducking ({'ok' if 9 <= gap <= 14 else 'house range is 9-14 dB'})")
        else:
            print("no music bed in this reel")
        return
    i, tp = measure(a.file)
    ok = abs(i - TARGET_LUFS) <= 1.0 and tp <= TARGET_TP + 0.2
    print(f"{Path(a.file).name}: {i:.1f} LUFS, {tp:.1f} dBTP  ({'ok' if ok else f'target {TARGET_LUFS} LUFS / <= {TARGET_TP} dBTP'})")
    if a.voice and a.bed:
        v, _ = measure(a.voice)
        b, _ = measure(a.bed)
        gap = v - b
        print(f"bed sits {gap:.1f} dB under the voice ({'ok' if 9 <= gap <= 14 else 'house range is 9-14 dB'})")


if __name__ == "__main__":
    main()
