"""Audio for the reel: clean joins, the music bed and sound effects, and the final master.

Splices: every join between kept ranges is an equal-power crossfade (default 35 ms) into the
room's own tone at the cut, never a hard butt or inserted digital silence. A hard join against
a word's decay is heard as a stutter even when every word is technically there.

Master: voice (+ optional music bed ducked under speech) (+ optional sound effects) is
normalized in two passes (measure, then linear) to -14 LUFS with a -1.5 dBTP limiter, then
measured again on the delivered file, since the encoded file is what ships.
"""
import json
import re
import subprocess
from pathlib import Path

from common import die, run

TARGET_LUFS, TARGET_TP = -14.0, -1.5
XFADE = 0.035


def atempo(rate):
    """atempo filters for any rate (one atempo stage only takes 0.5x to 2x); pitch stays the same."""
    out = []
    while rate > 2.0:
        out.append("atempo=2.0")
        rate /= 2.0
    while rate < 0.5:
        out.append("atempo=0.5")
        rate /= 0.5
    if abs(rate - 1.0) > 1e-4:
        out.append(f"atempo={rate:.5f}")
    return ",".join(out)


def splice_filter(a_label, keep, src_dur):
    """Filter-graph text that cuts `keep` ranges out of [a_label] and joins them with crossfades.
    Each range except the last is extended by XFADE into the cut, so after the crossfades the
    audio is exactly as long as the video (no drift).
    keep: [s, e] pairs, or segments {s, e, rate} / {hold} from common.make_segments: a sped-up or slowed part is
    time-stretched (pitch kept), a freeze frame is silence for its hold."""
    segs = [g if isinstance(g, dict) else {"s": g[0], "e": g[1], "rate": 1.0} for g in keep]
    played = [g for g in segs if not g.get("hold")]
    n, nh = len(segs), len(played)
    parts = [f"[{a_label}]asplit={nh}" + "".join(f"[as{i}]" for i in range(nh)) + ";"] if nh > 1 else []
    k = 0
    for i, g in enumerate(segs):
        last = i == n - 1
        if g.get("hold"):
            parts.append(f"aevalsrc=0:c=stereo:s=48000:d={g['hold'] + (0 if last else XFADE):.4f},"
                         f"aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}];")
            continue
        src = f"as{k}" if nh > 1 else a_label
        k += 1
        s, e, rate = g["s"], g["e"], float(g.get("rate", 1.0))
        tail = min(XFADE * rate, max(0.0, src_dur - e)) if not last else 0.0
        tempo = atempo(rate)
        parts.append(f"[{src}]atrim={s:.4f}:{e + tail:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
                     f"aformat=sample_fmts=fltp:channel_layouts=stereo{',' + tempo if tempo else ''}[a{i}];")
    if n == 1:
        parts.append("[a0]anull[ca];")
        return "".join(parts)
    chain = "a0"
    for i in range(1, n):
        out = "ca" if i == n - 1 else f"x{i}"
        parts.append(f"[{chain}][a{i}]acrossfade=d={XFADE}:c1=qsin:c2=qsin[{out}];")
        chain = out
    return "".join(parts)


def _loudnorm_json(stderr):
    j = stderr[stderr.rfind("{"): stderr.rfind("}") + 1]
    return json.loads(j)


def measure(path):
    """Integrated loudness (LUFS) and true peak (dBTP) of a file's audio."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af",
                        f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = _loudnorm_json(r.stderr)
    return float(m["input_i"]), float(m["input_tp"])


def build_bed(track, pieces, duration, dst):
    """Lay the music track along the reel as pieces [output start, track position, length], looping the track as
    far as needed, with the drop/return fades. Returns the wav, exactly `duration` long."""
    n = len(pieces)
    need = max(pos + ln for _, pos, ln in pieces) + 1.0
    loops = max(0, int(need // max(0.5, probe_len(track))) + 1)
    parts = [f"[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asplit={n}" + "".join(f"[s{i}]" for i in range(n)) + ";"
             if n > 1 else "[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[s0];"]
    for i, (o, pos, ln) in enumerate(pieces):
        fin = min(0.6 if i == 0 else 0.05, ln / 3)
        fout = min(1.2 if i == n - 1 else 0.1, ln / 3)
        ms = int(round(o * 1000))
        parts.append(f"[s{i}]atrim=start={pos:.3f}:duration={ln:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={fin:.3f},"
                     f"afade=t=out:st={max(0.0, ln - fout):.3f}:d={fout:.3f},adelay={ms}|{ms}[p{i}];")
    parts.append("".join(f"[p{i}]" for i in range(n)) + (f"amix=inputs={n}:normalize=0:duration=longest," if n > 1 else "anull,")
                 + f"apad=whole_dur={duration:.3f}[o]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", str(loops), "-i", str(track), "-filter_complex", "".join(parts),
         "-map", "[o]", "-t", f"{duration:.3f}", "-c:a", "pcm_s16le", str(dst)])
    return dst


def probe_len(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 30.0


def voice_chain(voice):
    """The Studio's voice polish (edl "voice"), as audio filters: denoise 0-100 (FFT noise reduction, 6 to 26 dB,
    follows the room's own noise) and enhance (rumble cut, a little less mud, more presence, gentle compression).
    Shared by the master and the Studio's "Listen" sample, so what he hears there is what ships."""
    voice = voice or {}
    out = []
    d = float(voice.get("denoise") or 0)
    if d > 0:
        out.append(f"afftdn=nr={6 + 0.2 * min(100.0, d):.1f}:nf=-40:tn=1")
    if voice.get("enhance"):
        out += ["highpass=f=80", "equalizer=f=250:t=q:w=1:g=-2", "equalizer=f=3500:t=q:w=1.2:g=3",
                "acompressor=threshold=0.1:ratio=3:attack=5:release=120:makeup=1.5"]
    return ",".join(out)


def master(video, out, duration, music=None, sfx=(), sfx_dir=None, voice=None, tracks=()):
    """Mix voice (from `video`) + optional bed + optional cues, normalize, remux over the video.
    music: {"file", "level" (dB under voice, default -11), "duck" (True)}.
    sfx: [{"t": output seconds, "file": path or kit name, "gain_db": -12}].
    voice: {"denoise": 0-100, "enhance": bool} (voice_chain).
    Returns a report dict with measured loudness and the bed-to-voice ratio."""
    inputs, graph, mix = ["-i", str(video)], [], ["[v]"]
    vc = voice_chain(voice)
    graph.append(f"[0:a]aresample=48000,aformat=channel_layouts=stereo{',' + vc if vc else ''},asplit=2[v][sc];")
    report = {}
    voice_lufs, _ = measure(video)
    report["voice_lufs"] = round(voice_lufs, 1)
    k = 1
    if music and music.get("pieces") == []:   # the whole bed sits inside cuts
        music = None
    if music:
        f = Path(music["file"]).expanduser()
        if not f.exists():
            die(f"music file not found: {f}")
        bed_lufs, _ = measure(f)
        level = float(music.get("level", -11))
        gain = (voice_lufs + level) - bed_lufs
        # the bed as pieces on the reel's timeline [output start, track position, length]: pauses and cuts from the
        # Studio's sound track. The first piece fades in over 0.6 s and the last out over 1.2 s; around a pause or
        # cut the music drops in 0.1 s and comes back in 0.05 s, so the silence lands as a hit, not a fade.
        # The bed is built into its own file first: splitting an endlessly looped input inside the mix graph spins forever.
        bed = build_bed(f, music.get("pieces") or [[0.0, 0.0, duration]], duration, Path(str(out) + ".bed.wav"))
        inputs += ["-i", str(bed)]
        graph.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{duration:.3f},volume={gain:.2f}dB[bed0];")
        if music.get("duck", True):
            # bed dips a further ~4-6 dB while the voice is talking, recovers in the gaps
            graph.append("[bed0][sc]sidechaincompress=threshold=0.04:ratio=5:attack=25:release=350:makeup=1[bed];")
        else:
            graph.append("[sc]anullsink;[bed0]anull[bed];")
        mix.append("[bed]")
        report.update(bed_lufs=round(bed_lufs, 1), bed_level_db=level, bed_gain_db=round(gain, 1))
        k += 1
    else:
        graph.append("[sc]anullsink;")
    for e in sfx:
        f = Path(e["file"]).expanduser()
        if not f.exists() and sfx_dir:
            f = Path(sfx_dir) / (e["file"] if e["file"].endswith(".wav") else e["file"] + ".wav")
        if not f.exists():
            die(f"sound effect not found: {e['file']}")
        ms = max(0, int(round(float(e["t"]) * 1000)))
        inputs += ["-i", str(f)]
        graph.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,"
                     f"volume={float(e.get('gain_db', -12)):.1f}dB,adelay={ms}|{ms}[s{k}];")
        mix.append(f"[s{k}]")
        k += 1
    for tr in tracks:   # extra audio tracks: {file, s, e (output seconds), offset (into the file), gain_db, fade_in, fade_out}
        f = Path(tr["file"]).expanduser()
        if not f.exists():
            die(f"audio track not found: {f}")
        ln = tr["e"] - tr["s"]
        fi, fo = min(float(tr.get("fade_in", 0.05)), ln / 2), min(float(tr.get("fade_out", 0.3)), ln / 2)
        ms = max(0, int(round(tr["s"] * 1000)))
        inputs += ["-i", str(f)]
        graph.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={float(tr.get('offset', 0)):.3f}:{float(tr.get('offset', 0)) + ln:.3f},"
                     f"asetpts=PTS-STARTPTS,afade=t=in:d={max(0.01, fi):.3f},afade=t=out:st={max(0.0, ln - fo):.3f}:d={max(0.01, fo):.3f},"
                     f"volume={float(tr.get('gain_db', -6)):.1f}dB,adelay={ms}|{ms}[t{k}];")
        mix.append(f"[t{k}]")
        k += 1
    graph.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{duration:.3f}[m]")
    base = "".join(graph)
    # pass 1: measure the mix
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *inputs, "-filter_complex",
                        base + f";[m]loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:print_format=json[o]",
                        "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True)
    if r.returncode != 0:
        die("audio mix failed:\n" + r.stderr[-1500:])
    m = _loudnorm_json(r.stderr)
    # pass 2: linear gain to the target, then a true-peak limiter as a safety net
    lim = 10 ** ((TARGET_TP - 0.2) / 20)
    af = (f"loudnorm=I={TARGET_LUFS}:TP={TARGET_TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
          f"alimiter=limit={lim:.3f}:level=false,aresample=48000")
    tmp = Path(str(out) + ".master.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", base + f";[m]{af}[o]",
         "-map", "0:v", "-map", "[o]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
         "-movflags", "+faststart", "-t", f"{duration:.3f}", str(tmp)])
    tmp.replace(out)
    Path(str(out) + ".bed.wav").unlink(missing_ok=True)
    final_i, final_tp = measure(out)
    report.update(final_lufs=round(final_i, 1), final_tp=round(final_tp, 1), cues=len(list(sfx)))
    return report
