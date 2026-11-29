"""sound kit [--force]

Synthesizes the house sound-effect palette locally with ffmpeg (original sounds, no downloads, no
paid generation): soft taps, dry clicks, paper, air, one warm tone, a dry stop, a gentle pop and a
soft impact. Every file is peak-normalized to -6 dBFS so cue gains mean the same thing across files.
Writes reel-sound/sfx/<name>.wav. Rule of the palette: things you could touch, not sci-fi. No lasers,
no pitch-drop plops, no whoosh on every cut.
"""
import argparse
import re
import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "sfx"

# name: (description, ffmpeg -f lavfi source, extra filter chain)
KIT = {
    "tap":      ("soft damped tap: a logo or card landing",
                 "aevalsrc='0.9*sin(2*PI*170*t)*exp(-38*t)+0.22*(random(1)*2-1)*exp(-170*t)':s=48000:d=0.35",
                 "lowpass=f=2600"),
    "tap2":     ("second tap, higher and drier, for list items after the first",
                 "aevalsrc='0.8*sin(2*PI*240*t)*exp(-46*t)+0.18*(random(2)*2-1)*exp(-220*t)':s=48000:d=0.3",
                 "lowpass=f=3200"),
    "click":    ("dry UI click: small interface element",
                 "aevalsrc='(random(3)*2-1)*exp(-420*t)+0.4*sin(2*PI*1900*t)*exp(-320*t)':s=48000:d=0.08",
                 "highpass=f=1200,lowpass=f=7500"),
    "click2":   ("softer second click, for repeats",
                 "aevalsrc='0.7*(random(4)*2-1)*exp(-360*t)+0.3*sin(2*PI*1400*t)*exp(-260*t)':s=48000:d=0.08",
                 "highpass=f=900,lowpass=f=6000"),
    "paper":    ("paper slide: tickets, receipts, documents",
                 "anoisesrc=color=pink:seed=11:d=0.42:r=48000",
                 "bandpass=f=2600:width_type=h:w=3200,volume='0.9*sin(PI*t/0.42)*(0.65+0.35*sin(2*PI*27*t))':eval=frame"),
    "whoosh":   ("soft air whoosh: a real spatial move (layout change, push)",
                 "anoisesrc=color=pink:seed=21:d=0.55:r=48000",
                 "lowpass=f=1800,highpass=f=180,volume='pow(sin(PI*t/0.55),2)':eval=frame"),
    "whoosh2":  ("shorter, brighter air for a second move",
                 "anoisesrc=color=pink:seed=22:d=0.38:r=48000",
                 "lowpass=f=2800,highpass=f=300,volume='pow(sin(PI*t/0.38),2)':eval=frame"),
    "tone":     ("one short warm tone: a check, a confirmation",
                 "aevalsrc='0.45*sin(2*PI*660*t)*exp(-6*t)+0.25*sin(2*PI*990*t)*exp(-8*t)':s=48000:d=0.9",
                 "afade=t=in:d=0.006"),
    "stop":     ("dry stop: an X, a loss, a wrong answer",
                 "aevalsrc='0.9*sin(2*PI*95*t)*exp(-30*t)+0.3*(random(5)*2-1)*exp(-90*t)':s=48000:d=0.3",
                 "lowpass=f=1300"),
    "pop":      ("gentle pop: a glass pill or chip appearing",
                 "aevalsrc='0.7*sin(2*PI*(300+900*t)*t)*exp(-30*t)':s=48000:d=0.22",
                 "lowpass=f=4000"),
    "ceramic":  ("light ceramic touch: a small precise landing",
                 "aevalsrc='0.5*sin(2*PI*2200*t)*exp(-34*t)+0.3*sin(2*PI*3300*t)*exp(-46*t)':s=48000:d=0.3",
                 "afade=t=in:d=0.002"),
    "impact":   ("soft low impact: the payoff landing (use once)",
                 "aevalsrc='0.9*sin(2*PI*58*t)*exp(-7*t)+0.25*(random(6)*2-1)*exp(-40*t)':s=48000:d=0.9",
                 "lowpass=f=900"),
}


def make(name, src, chain, force):
    out = OUT / f"{name}.wav"
    if out.exists() and not force:
        return out, "exists"
    raw = OUT / f".{name}.raw.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", src, "-af",
                    chain + ",aformat=channel_layouts=stereo", "-ar", "48000", str(raw)], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    peak = float(re.search(r"max_volume: (-?[\d.]+) dB", r.stderr).group(1))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", f"volume={-6 - peak:.2f}dB",
                    "-c:a", "pcm_s16le", str(out)], check=True)
    raw.unlink()
    return out, f"peak {peak:.1f} -> -6 dBFS"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    for name, (desc, src, chain) in KIT.items():
        out, note = make(name, src, chain, a.force)
        print(f"{name:<9} {desc:<62} {note}")
    print(f"\nkit: {OUT}")


if __name__ == "__main__":
    main()
