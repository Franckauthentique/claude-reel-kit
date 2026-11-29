"""style menu [--open]

Builds the creator's visual style menu from menu.json: one card per look (packs and recipes saved from validated
reels) with its approval sheet, the inspo videos it came from and the final reels he validated in it.
Writes ~/Documents/Claude Records/Style Menu/index.html (+ thumbs/). Every card has a "Use this" button that
copies the line to paste to Claude ("Edit this in <id>"). Re-run after any change to menu.json.
"""
import argparse
import json
import os
import subprocess
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "refs"
STYLES = ROOT / "styles"
# REEL_RECORDS / REEL_FINALS / REEL_MENU: only the Reel app's tests set them (a test folder and a copy of the menu)
RECORDS = Path(os.environ.get("REEL_RECORDS") or Path.home() / "Documents" / "Claude Records")
FINALS = Path(os.environ.get("REEL_FINALS") or RECORDS / "Final Reels")
MENU = Path(os.environ.get("REEL_MENU") or ROOT / "menu.json")
OUT = RECORDS / "Style Menu"
FONTS = ROOT.parent / "reel-editor" / "fonts"


def uri(path):
    """Thumbnails are embedded so the page works anywhere (a snapshot, another folder, a phone)."""
    import base64
    return "data:image/jpeg;base64," + base64.b64encode(Path(path).read_bytes()).decode()


def ff(args):
    # Every output is a JPEG; Instagram clips are limited-range YUV, which the JPEG encoder refuses.
    args = [a + ",format=yuvj420p" if i and args[i - 1] == "-vf" else a for i, a in enumerate(args)]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=False)


def seek_in(video, at=30.0):
    """30 s in, or the middle of a shorter clip."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                       capture_output=True, text=True)
    try:
        return f"{min(at, float(r.stdout) / 2):.2f}"
    except ValueError:
        return "0"


def ref_video(d):
    return next((p for p in d.glob("ref.*") if p.suffix in (".mp4", ".webm", ".mkv", ".mov")), None)


def ref_info(d):
    j = next(iter(d.glob("*.info.json")), None)
    if not j:
        return {}
    try:
        info = json.loads(j.read_text())
    except Exception:
        return {}
    return {"url": info.get("webpage_url", ""), "by": info.get("uploader") or info.get("channel") or "",
            "title": (info.get("title") or "").strip(), "w": info.get("width"), "h": info.get("height")}


def thumb_ref(name, thumbs):
    d = REFS / name
    out = thumbs / f"ref_{name}.jpg"
    if out.exists():
        return out
    timed = sorted((d / "timed").glob("*.jpg")) if (d / "timed").exists() else []
    if timed:
        ff(["-i", str(timed[min(2, len(timed) - 1)]), "-vf", "scale=360:-2", "-q:v", "4", str(out)])
    elif ref_video(d):
        ff(["-ss", seek_in(ref_video(d)), "-i", str(ref_video(d)), "-frames:v", "1", "-vf", "scale=360:-2", "-q:v", "4", str(out)])
    return out if out.exists() else None


def thumb_file(src, out, at="1.6", width=360):
    if not out.exists() and src.exists():
        if src.suffix.lower() in (".jpg", ".jpeg", ".png"):
            ff(["-i", str(src), "-vf", f"scale={width}:-2", "-q:v", "4", str(out)])
        else:
            ff(["-ss", at, "-i", str(src), "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "4", str(out)])
    return out if out.exists() else None


def sheet_thumb(pack, thumbs):
    """The top row of the pack's approval sheet (its first beats), as a wide strip."""
    src = STYLES / pack / "preview.jpg"
    out = thumbs / f"sheet_{pack}.jpg"
    if src.exists() and (not out.exists() or out.stat().st_mtime < src.stat().st_mtime):
        ff(["-i", str(src), "-vf", "crop=iw:min(ih\\,iw*0.46):0:0,scale=900:-2", "-q:v", "4", str(out)])
    return out if out.exists() else None


def desc_of(pack):
    md = STYLES / pack / "style.md"
    if not md.exists():
        return ""
    return next((l.split(":", 1)[1].strip() for l in md.read_text().splitlines() if l.startswith("description:")), "")


def card(e, thumbs, web=False):
    pack = e.get("pack", e["id"])
    sheet = sheet_thumb(pack, thumbs)
    if e["kind"] == "recipe" and e.get("finals") and (FINALS / e["finals"][0]).exists():
        # a recipe is shown by its own validated reel: 4 moments side by side
        src, out = FINALS / e["finals"][0], thumbs / f"strip_{e['id']}.jpg"
        if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
            ff(["-i", str(src), "-vf", "select='eq(n\\,18)+eq(n\\,60)+eq(n\\,180)+eq(n\\,360)',scale=220:-2,tile=4x1:padding=6:color=0x151518",
                "-fps_mode", "vfr", "-frames:v", "1", "-q:v", "4", str(out)])
        sheet = out if out.exists() else sheet
    inspo = []
    for r in e.get("inspo", []):
        d = REFS / r
        if not d.exists():
            continue
        info, t, v = ref_info(d), thumb_ref(r, thumbs), ref_video(d)
        landscape = (info.get("w") or 0) > (info.get("h") or 1)
        label = info.get("by") or r
        title = info.get("title") if info.get("title") and not info["title"].startswith("Video by") else ""
        inspo.append(f"""<figure class="ins{' land' if landscape else ''}">
          <a href="{escape(info.get('url', '#') if web else (v.as_uri() if v else '#'))}" target="_blank" rel="noopener">{f'<img src="{uri(t)}" loading="lazy">' if t else ''}</a>
          <figcaption><b>{escape(label)}</b>{f'<span>{escape(title[:60])}</span>' if title else ''}
          {f'<a class="src" href="{escape(info["url"])}" target="_blank">source</a>' if info.get('url') else ''}</figcaption></figure>""")
    finals = []
    for f in e.get("finals", []):
        p = FINALS / f
        if not p.exists():
            continue
        t = thumb_file(p, thumbs / f"final_{p.stem}.jpg")
        if web:  # the published page can't reach his Mac: a still, the video stays in Final Reels
            finals.append(f"""<figure class="fin">{f'<img src="{uri(t)}" alt="">' if t else ''}<figcaption>{escape(p.stem.replace('_reel', ''))}
              <span>video in Final Reels on the Mac</span></figcaption></figure>""")
        else:
            finals.append(f"""<figure class="fin"><video src="{escape(p.as_uri())}" {f'poster="{uri(t)}"' if t else ''}
          preload="none" controls playsinline></video><figcaption>{escape(p.stem.replace('_reel', ''))}</figcaption></figure>""")
    kind = "Recipe from a validated reel" if e["kind"] == "recipe" else "Style"
    if e.get("status") == "pending":
        kind = "New, waiting for your OK"
    base = f' · built on <b>{escape(pack)}</b>' if e["kind"] == "recipe" else ""
    line = f"Edit this in {e['id']}"
    return f"""<article class="card" id="{escape(e['id'])}">
      <header><div><p class="kind">{kind}{base} · added {escape(e.get('added', ''))}</p>
        <h2>{escape(e['name'])} <code>{escape(e['id'])}</code></h2>
        <p class="use">{escape(e.get('use') or desc_of(pack))}</p></div>
        <button data-line="{escape(line)}">Use this</button></header>
      {f'<img class="sheet" src="{uri(sheet)}" alt="{escape(pack)} sample beats" loading="lazy">' if sheet else ''}
      <section><h3>Inspo <span>{len(inspo)}</span></h3>
        <div class="row">{''.join(inspo) or '<p class="none">His own feedback, no inspo video.</p>'}</div></section>
      <section><h3>Validated reels <span>{len(finals)}</span></h3>
        <div class="row">{''.join(finals) or '<p class="none">None yet: the first reel he validates in this look lands here.</p>'}</div></section>
    </article>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--open", action="store_true")
    ap.add_argument("--web", help="also write the claude.ai version (no local links, web fonts) to this path")
    a = ap.parse_args()
    menu = json.loads(MENU.read_text())
    thumbs = OUT / "thumbs"
    thumbs.mkdir(parents=True, exist_ok=True)
    page = build(menu, thumbs, web=False)
    (OUT / "index.html").write_text(page)
    print(f"menu: {OUT / 'index.html'} ({len(menu['entries'])} looks, {len(menu.get('library', []))} in the library)")
    if a.web:
        Path(a.web).expanduser().write_text(build(menu, thumbs, web=True))
        print(f"web: {a.web}")
    if a.open:
        __import__("webbrowser").open((OUT / "index.html").as_uri())


def build(menu, thumbs, web):
    cards = "\n".join(card(e, thumbs, web) for e in menu["entries"])
    lib = []
    for p in menu.get("library", []):
        s = sheet_thumb(p, thumbs)
        lib.append(f"""<figure class="lib"><img src="{uri(s)}" loading="lazy"><figcaption><b>{escape(p)}</b>
          <span>{escape(desc_of(p)[:110])}</span><button data-line="Edit this in {escape(p)}">Use this</button></figcaption></figure>""" if s else "")
    nav = "".join(f'<a href="#{escape(e["id"])}">{escape(e["name"])}</a>' for e in menu["entries"])
    head = ('<title>Style Menu</title><meta name="claude:viewport-fit-sides" content="cover">'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,400..900;1,400..700&display=swap">'
            if web else '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Style Menu</title>')
    font = "" if web else f'@font-face{{font-family:Montserrat;src:url("{FONTS.as_uri()}/Montserrat-Variable.ttf");font-weight:100 900}}'
    html = f"""{head}<style>
{font}
/* one dark studio look on purpose: his reels live on black; every colour is a token */
:root{{--bg:#0b0b0d;--card:#151518;--ink:#f3f1ea;--dim:#9a988f;--line:#2a2a2e;--acc:#ffd23f;--ok:#35f08a;--btn-ink:#111;color-scheme:dark}}
*{{box-sizing:border-box;margin:0}}body{{background:var(--bg);color:var(--ink);font-family:Montserrat,-apple-system,"Helvetica Neue",sans-serif;
padding-block:32px 80px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}}
main{{max-width:1080px;margin:0 auto}}h1{{font-size:44px;font-weight:900;letter-spacing:-.02em;text-wrap:balance}}.card,.card header>div{{min-width:0}}
.lede{{color:var(--dim);margin:8px 0 18px;font-size:16px;max-width:720px;line-height:1.5}}
nav{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:28px}}nav a{{color:var(--ink);text-decoration:none;font-size:14px;font-weight:600;
padding:8px 14px;border:1px solid var(--line);border-radius:999px}}nav a:hover{{border-color:var(--acc)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:24px;margin-bottom:24px}}
.card header{{display:flex;justify-content:space-between;gap:20px;align-items:flex-start}}
.kind{{color:var(--dim);font-size:13px;font-weight:600;letter-spacing:.02em}}.kind b{{color:var(--ink)}}
h2{{font-size:30px;font-weight:800;margin:4px 0 8px;letter-spacing:-.01em}}h2 code{{font-size:15px;color:var(--acc);font-weight:600;margin-left:6px}}
.use{{color:#cfcdc4;font-size:16px;line-height:1.5;max-width:680px}}
button{{flex:none;background:var(--acc);color:var(--btn-ink);border:0;border-radius:999px;padding:12px 20px;font:800 15px Montserrat,sans-serif;cursor:pointer}}
button.done{{background:var(--ok)}}button:focus-visible,nav a:focus-visible{{outline:2px solid var(--acc);outline-offset:2px}}.sheet{{width:100%;border-radius:14px;margin:18px 0 6px;display:block}}
h3{{font-size:14px;text-transform:uppercase;letter-spacing:.12em;color:var(--dim);margin:18px 0 10px}}h3 span{{color:var(--acc)}}
.row{{display:flex;gap:12px;overflow-x:auto;padding-bottom:6px}}figure{{flex:none}}
.ins img{{width:140px;height:249px;object-fit:cover;border-radius:12px;display:block}}.ins.land img{{width:250px;height:141px}}
figcaption{{font-size:12px;color:var(--dim);margin-top:6px;max-width:250px;line-height:1.35}}figcaption b{{display:block;color:var(--ink)}}
figcaption span{{display:block}}.src{{color:var(--acc);font-size:12px}}
.fin video,.fin img{{width:180px;height:320px;object-fit:cover;border-radius:12px;background:var(--bg);display:block;max-width:100%}}
.none{{color:var(--dim);font-size:14px}}.libs{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}}
.lib img{{width:100%;border-radius:12px;display:block}}.lib figcaption{{max-width:none}}.lib button{{margin-top:8px;padding:8px 14px;font-size:13px}}
@media (max-width:640px){{.card header{{flex-direction:column}}h1{{font-size:34px}}}}
</style>""" + ("" if web else "</head><body>") + f"""<main>
<h1>Style Menu</h1>
<p class="lede">Every look you can pick, with the inspo videos it came from and the reels you validated in it. Tap
<b>Use this</b> and paste the copied line to Claude with your clip. New inspo videos and validated reels in a new look are added automatically.</p>
<nav>{nav}<a href="#library">Other looks</a></nav>
{cards}
<article class="card" id="library"><p class="kind">Library</p><h2>Other looks</h2>
<p class="use">Packs built Oct 18 from Claude's own references, no inspo video yet.</p><div class="libs" style="margin-top:16px">{''.join(lib)}</div></article>
</main><script>
document.querySelectorAll('button[data-line]').forEach(b=>b.onclick=async()=>{{
  let ok=false;try{{await navigator.clipboard.writeText(b.dataset.line);ok=true}}catch(e){{}}
  const o=b.textContent;b.textContent=(ok?'Copied: ':'Send Claude: ')+b.dataset.line;b.classList.add('done');
  setTimeout(()=>{{b.textContent=o;b.classList.remove('done')}},ok?2200:6000)}});
</script>""" + ("" if web else "</body></html>")
    if web:
        html = html.replace("New inspo videos and validated reels in a new look are added automatically.",
                            "New inspo videos and validated reels in a new look are added automatically. Reel videos play in the copy on the Mac.")
    return html


if __name__ == "__main__":
    main()
