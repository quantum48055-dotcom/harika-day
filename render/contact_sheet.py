"""8-frame contact sheet (4x2) for a shot from state/previews/latest/<shot>_keys/*.png.
Usage: python3 render/contact_sheet.py s06  -> state/previews/latest/contact_sheets/<shot>.png
Functions only. Needs Pillow."""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LATEST = os.path.join(ROOT, "state", "previews", "latest")


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/freefont/FreeSans.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def contact_sheet(shot_id, cols=4, pad=6, label_h=18):
    keys = sorted(glob.glob(os.path.join(LATEST, f"{shot_id}_keys", "*.png")))
    if not keys:
        raise SystemExit(f"no keyframes for {shot_id}")
    ims = [Image.open(p).convert("RGB") for p in keys]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + pad + label_h) + pad + 24), "#2b2522")
    d = ImageDraw.Draw(sheet)
    d.text((pad, 4), f"Harika's Day  {shot_id}  keyframes", fill="#f7f1e3", font=font(14))
    for i, (p, im) in enumerate(zip(keys, ims)):
        x = pad + (i % cols) * (w + pad)
        y = 24 + pad + (i // cols) * (h + pad + label_h)
        sheet.paste(im, (x, y))
        frame = os.path.basename(p).split("_f")[-1].split(".")[0]
        d.text((x + 2, y + h + 2), f"frame {int(frame)}", fill="#f7f1e3", font=font(12))
    out_dir = os.path.join(LATEST, "contact_sheets")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{shot_id}.png")
    sheet.save(out)
    print("CONTACT_SHEET", out)
    return out


if __name__ == "__main__":
    contact_sheet(sys.argv[1])
