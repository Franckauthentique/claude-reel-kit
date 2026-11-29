"""brand_sheet.py [library dir]: contact sheet of every logo and card (on dark and on light), saved as preview.png"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
L = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / ".claude/skills/reel-style/brand-assets"
files = sorted(list((L / "cards").iterdir()) + list((L / "logos").iterdir()))
tiles = "".join(f"<div class='t'><div class='d'><img src='{f.as_uri()}'></div><div class='l'><img src='{f.as_uri()}'></div><span>{f.parent.name}/{f.name}</span></div>"
                for f in files if f.suffix.lower() in (".svg", ".png", ".jpg", ".webp"))
html = ("<html><body style='margin:0;background:#202020;font:14px Menlo;color:#ddd'><div style='display:grid;grid-template-columns:repeat(6,1fr);gap:10px;padding:10px'>"
        + tiles + "</div><style>.t{background:#2a2a2a;border-radius:8px;padding:6px}.d,.l{height:90px;display:flex;align-items:center;justify-content:center;border-radius:6px}"
        ".d{background:#0b0b0b}.l{background:#f2f2f2;margin-top:4px}img{max-width:90%;max-height:80px}span{display:block;margin-top:4px;word-break:break-all}</style></body></html>")
p = L / "_sheet.html"; p.write_text(html)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(viewport={"width": 1500, "height": 800})
    pg.goto(p.as_uri()); pg.wait_for_timeout(1500)
    pg.screenshot(path=str(L / "preview.png"), full_page=True); b.close()
p.unlink()
print("ok", len(files))
