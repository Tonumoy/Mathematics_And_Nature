"""Rebuild the Shorts gallery on the repo's front page.

Add one line to shorts.json (newest first) and a 360x640 thumbs/<date>.jpg, then run:
    python shorts/_gallery/build_gallery.py
It redraws banner.jpg, replaces only the text between the GALLERY markers in the root
README.md, and adds any missing row to shorts/README.md. Nothing else is touched.
To make a thumbnail from any cover:
    python shorts/_gallery/build_gallery.py --thumb path/to/cover.jpg 2026-12-21
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

COLUMNS = 4
SHOW_FIRST = 16                 # the rest go in a fold-out
THUMB_SIZE = (360, 640)
BANNER_SIZE = (1600, 560)
BANNER_TILT = 9
BANNER_THUMB = (200, 356)
BG_COLOR = (6, 8, 16)
YELLOW = (255, 214, 10)
FONTS = ["Poppins-ExtraBold.ttf", "Poppins-Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
START, END = "<!-- GALLERY:START -->", "<!-- GALLERY:END -->"

HERE = os.path.dirname(os.path.abspath(__file__))
SHORTS = os.path.dirname(HERE)
ROOT = os.path.dirname(SHORTS)


def font(size):
    for name in FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def make_thumb(src, date):
    im = ImageOps.fit(Image.open(src).convert("RGB"), THUMB_SIZE, Image.LANCZOS)
    im.save(os.path.join(HERE, "thumbs", date + ".jpg"), quality=84, progressive=True)


def banner(items):
    w, h = BANNER_SIZE
    tw, th = BANNER_THUMB
    gap = 16
    cols, rows = 12, 4
    wall = Image.new("RGB", (cols * (tw + gap), rows * (th + gap)), BG_COLOR)
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, th - 1), 16, fill=255)
    for i in range(cols * rows):
        c, r = i % cols, i // cols
        date = items[(i * 5 + r) % len(items)][0]
        im = Image.open(os.path.join(HERE, "thumbs", date + ".jpg")).resize((tw, th), Image.LANCZOS)
        wall.paste(im, (c * (tw + gap), r * (th + gap)), mask)
    wall = wall.rotate(BANNER_TILT, Image.BICUBIC, expand=False, fillcolor=BG_COLOR)
    x, y = (wall.width - w) // 2, (wall.height - h) // 2
    img = wall.crop((x, y, x + w, y + h))
    shade = Image.new("L", (w, h), 25)
    ImageDraw.Draw(shade).ellipse((w * .12, -h * .1, w * .88, h * 1.1), fill=205)
    img = Image.composite(Image.new("RGB", (w, h), BG_COLOR), img, shade.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(img)
    d.text((w / 2, h * .42), "CODED COSMOS", font=font(120), fill="white", anchor="mm")
    d.text((w / 2, h * .62), "nature is running on code", font=font(44), fill=YELLOW, anchor="mm")
    img.save(os.path.join(HERE, "banner.jpg"), quality=86, progressive=True)


def cell(item):
    date, folder, title, yt, ig, _ = item
    links = [f'<a href="https://youtube.com/shorts/{yt}">▶ Watch</a>']
    if ig:
        links.append(f'<a href="https://www.instagram.com/reel/{ig}/">Reel</a>')
    if folder:
        links.append(f'<a href="shorts/{folder}/">Code</a>')
    return (f'<td align="center" valign="top" width="{100 // COLUMNS}%">'
            f'<a href="https://youtube.com/shorts/{yt}"><img src="shorts/_gallery/thumbs/{date}.jpg" width="190" alt="{title}"></a>'
            f'<br><b>{title}</b><br><sub>{" · ".join(links)}</sub></td>')


def grid(items):
    rows = [items[i:i + COLUMNS] for i in range(0, len(items), COLUMNS)]
    return "<table>\n" + "\n".join("<tr>\n" + "\n".join(map(cell, r)) + "\n</tr>" for r in rows) + "\n</table>"


def gallery(items):
    return "\n".join([
        START, "## 🎬 Coded Cosmos Shorts", "",
        '<a href="https://www.youtube.com/@cosmoscoded"><img src="shorts/_gallery/banner.jpg" width="100%" alt="Coded Cosmos: nature is running on code"></a>', "",
        f"{len(items)} short films about nature, space and maths, made with code. Tap a picture to watch, or open **Code** to see how it was made. "
        "[All code](shorts/) · [YouTube](https://www.youtube.com/@cosmoscoded) · [Instagram](https://www.instagram.com/tonumoy_mukherjee/)", "",
        grid(items[:SHOW_FIRST]), "",
        f"<details>\n<summary><b>Show the {len(items) - SHOW_FIRST} earlier Shorts</b></summary>\n<br>\n",
        grid(items[SHOW_FIRST:]), "\n</details>", END])


def update_readme(items):
    path = os.path.join(ROOT, "README.md")
    with open(path, encoding="utf-8", newline="") as f:
        text = f.read()
    nl = "\r\n" if "\r\n" in text else "\n"
    block = gallery(items).replace("\n", nl)
    if START in text:
        text = text[:text.index(START)] + block + text[text.index(END) + len(END):]
    else:
        at = text.index(nl, text.index("# "))        # right under the title
        text = text[:at] + nl + nl + block + text[at:]
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def update_index(items):
    path = os.path.join(SHORTS, "README.md")
    with open(path, encoding="utf-8", newline="") as f:
        lines = f.read().split("\n")
    at = [i for i, l in enumerate(lines) if l.startswith("| 20")]
    rows = [lines[i] for i in at]
    for date, folder, title, yt, ig, domain in items:
        if folder and not any(f"]({folder}/)" in r for r in rows):
            watch = f"[YouTube](https://youtube.com/shorts/{yt})"
            if ig:
                watch += f" · [Instagram](https://www.instagram.com/reel/{ig}/)"
            rows.append(f"| {date} | [{title}]({folder}/) | {domain} | {watch} |")
    rows.sort(key=lambda r: r[2:12], reverse=True)
    lines[at[0]:at[-1] + 1] = rows
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--thumb":
        make_thumb(sys.argv[2], sys.argv[3])
        sys.exit()
    with open(os.path.join(HERE, "shorts.json"), encoding="utf-8") as f:
        ITEMS = json.load(f)
    banner(ITEMS)
    update_readme(ITEMS)
    update_index(ITEMS)
    print(len(ITEMS), "Shorts in the gallery")
