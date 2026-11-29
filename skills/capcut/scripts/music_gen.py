"""music gen "<what it should sound like>" [options]

Generates original music locally with ACE-Step 1.5 (MIT code and weights, runs on the Mac's GPU via
MPS + MLX, nothing uploaded, free). Default is instrumental, which is what a reel bed needs.
  --duration 30          seconds (10 to 600)
  --bpm 90 --key "A minor"   pin tempo / key (otherwise the model picks)
  --vocals               a song with sung lyrics the model writes from the description
  --lyrics file.txt      a song with the creator's own lyrics ([Verse] / [Chorus] tags work)
  --n 1                  how many takes (different seeds); over 1 is untested on 16 GB
  --seed 42              repeat a take exactly
  --fade 1.5             fade in and out (seconds)
  --out <folder>         default ~/Music/ACE-Step/<date>_<slug>/
Writes <slug>_<n>.wav plus prompt.json (everything needed to regenerate a take).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


def slugify(text, limit=40):
    """Short filesystem-safe name from the prompt."""
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:limit].rstrip("-") or "track"


def trim_tail(wav):
    """Cut trailing silence (the model often ends early): a silent tail would leave a hole
    every time reel-sound loops the bed. Returns the new length in seconds."""
    tmp = wav.with_suffix(".trim.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af",
                    "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.3,areverse",
                    str(tmp)], check=True)
    tmp.replace(wav)
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(wav)], capture_output=True, text=True, check=True)
    return round(float(out.stdout.strip()), 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--ace", required=True)
    ap.add_argument("--duration", type=float, default=30)
    ap.add_argument("--bpm", type=int)
    ap.add_argument("--key", default="")
    ap.add_argument("--vocals", action="store_true")
    ap.add_argument("--lyrics")
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--fade", type=float, default=0.0)
    ap.add_argument("--out")
    a = ap.parse_args()

    ace = Path(a.ace)
    sys.path.insert(0, str(ace))
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, create_sample, generate_music
    from acestep.llm_inference import LLMHandler

    slug = slugify(a.prompt)
    out = Path(a.out).expanduser() if a.out else (
        Path.home() / "Music" / "ACE-Step" / f"{datetime.now():%Y-%m-%d_%H%M}_{slug}")
    out.mkdir(parents=True, exist_ok=True)
    raw = out / ".raw"
    raw.mkdir(exist_ok=True)

    t0 = time.time()
    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=str(ace), config_path="acestep-v15-turbo", device="auto")
    if ok and getattr(dit, "mlx_decoder", None) is not None:
        # On Apple Silicon the diffusion runs on the MLX copy of the decoder. The PyTorch copy
        # (fp32 on MPS, several GB) is only needed for lyric scoring, so free it or 16 GB runs out.
        import gc, torch
        dit.model.decoder.to_empty(device="meta")
        gc.collect()
        torch.mps.empty_cache()
    if not ok:
        sys.exit(f"DiT failed to load: {msg}")
    llm = LLMHandler()
    msg, ok = llm.initialize(checkpoint_dir=str(ace / "checkpoints"),
                             lm_model_path="acestep-5Hz-lm-1.7B",
                             backend="mlx" if sys.platform == "darwin" else "pt", device="auto")
    if not ok:
        sys.exit(f"LM failed to load: {msg}")
    print(f"models loaded in {time.time() - t0:.0f}s")

    caption, lyrics, instrumental = a.prompt, "[Instrumental]", True
    if a.lyrics:
        lyrics, instrumental = Path(a.lyrics).expanduser().read_text(), False
    elif a.vocals:
        sample = create_sample(llm, a.prompt, instrumental=False, vocal_language="en")
        if not sample.success:
            sys.exit(f"lyric writing failed: {sample.error}")
        caption, lyrics, instrumental = sample.caption or a.prompt, sample.lyrics, False
        print(f"lyrics written by the model:\n{lyrics}\n")

    params = GenerationParams(
        caption=caption, lyrics=lyrics, instrumental=instrumental, duration=a.duration,
        bpm=a.bpm, keyscale=a.key, fade_in_duration=a.fade, fade_out_duration=a.fade,
        vocal_language="en" if not instrumental else "unknown",
    )
    seeds = [a.seed + i for i in range(a.n)] if a.seed is not None else None
    config = GenerationConfig(batch_size=a.n, audio_format="wav",
                              use_random_seed=seeds is None, seeds=seeds)
    t1 = time.time()
    result = generate_music(dit, llm, params, config, save_dir=str(raw))
    if not result.success:
        sys.exit(f"generation failed: {result.error}")
    print(f"generated {len(result.audios)} take(s) in {time.time() - t1:.0f}s")

    takes = []
    for i, audio in enumerate(result.audios, 1):
        dest = out / f"{slug}_{i}.wav"
        shutil.move(audio["path"], dest)
        length = trim_tail(dest)
        p = audio.get("params", {})
        takes.append({"file": dest.name, "seed": p.get("seed"), "bpm": p.get("bpm"),
                      "key": p.get("keyscale"), "length": length})
        print(f"OUT: {dest}  ({length}s, seed {p.get('seed')})")
    shutil.rmtree(raw, ignore_errors=True)

    (out / "prompt.json").write_text(json.dumps({
        "prompt": a.prompt, "caption": caption, "lyrics": lyrics, "instrumental": instrumental,
        "duration": a.duration, "bpm": a.bpm, "key": a.key, "fade": a.fade,
        "model": "ACE-Step 1.5 turbo + LM 1.7B", "takes": takes,
        "made": datetime.now().isoformat(timespec="seconds"),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
