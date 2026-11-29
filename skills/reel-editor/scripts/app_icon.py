"""app_icon.py <out.iconset> : draws the Reel App icon (a play mark on his yellow, Montserrat) at every macOS size."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = Path(__file__).resolve().parent.parent / "fonts" / "Montserrat-Variable.ttf"


def draw(n):
    s = 1024
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    pad = 92
    g.rounded_rectangle([pad, pad, s - pad, s - pad], radius=190, fill=(17, 17, 20, 255))
    g.rounded_rectangle([pad + 70, pad + 70, s - pad - 70, s - pad - 70], radius=130, fill=(255, 210, 63, 255))
    # a phone-shaped frame with a play mark: a vertical reel
    cx, cy = s // 2, s // 2 - 40
    g.polygon([(cx - 95, cy - 150), (cx - 95, cy + 150), (cx + 165, cy)], fill=(17, 17, 20, 255))
    try:
        f = ImageFont.truetype(str(FONT), 120)
        f.set_variation_by_axes([900])
    except Exception:
        f = ImageFont.load_default()
    g.text((cx, s - pad - 175), "REEL", font=f, fill=(17, 17, 20, 255), anchor="mm")
    return im.resize((n, n), Image.LANCZOS)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for base in (16, 32, 128, 256, 512):
        draw(base).save(out / f"icon_{base}x{base}.png")
        draw(base * 2).save(out / f"icon_{base}x{base}@2x.png")


if __name__ == "__main__":
    main()
