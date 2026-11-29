# Swap the music bed on a finished reel without redrawing frames: the final's video + cut.mp4's voice, re-mastered.
# usage: remix.py <reel dir> <bed wav> <level dB> <out mp4>
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude/skills/reel-editor/scripts"))
import render
from audio import master

wd, bed, level, out = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3]), Path(sys.argv[4])
edl = json.load(open(wd / "edl.json"))
P = render.plan(wd / "edl.json", log=lambda *a: None)
final = wd / Path(edl.get("output") or f"{wd.name}.mp4").name
src = out.with_suffix(".src.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final), "-i", str(wd / "cut.mp4"),
                "-map", "0:v", "-map", "1:a", "-c", "copy", "-shortest", str(src)], check=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)],
                           capture_output=True, text=True).stdout)
music = None if str(bed) == "none" else {**(edl.get("music") or {"duck": True}), "file": str(bed), "level": level, "pieces": P.music_pieces}
rep = master(src, out, dur, music=music, sfx=P.cues,
             sfx_dir=Path.home() / ".claude/skills/reel-sound/sfx", voice=edl.get("voice"), tracks=P.tracks)
src.unlink(missing_ok=True)
print(out, rep)
