"""
Pack Clawd 400 (https://github.com/khiqwq/clawd-400) into sprites/clawd400/.

The originals are 480x480, each sprite pixel drawn 12x12. This keeps one pixel
for each, and recolours his body and its shade to the ones he has here. Timing
and everything else stay as they were.

Artwork: Clawd 400 by 风花叶, CC BY 4.0 (sprites/clawd400/CREDITS.md).
Needs: Pillow.

Usage:  python tools/pack_clawd400.py PATH_TO_A_CLONE_OF_CLAWD_400
"""

import json
import os
import shutil
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "sprites", "clawd400")
GRID = 40
RECOLOUR = {(227, 126, 82): (216, 119, 86), (197, 112, 71): (191, 105, 77)}   # body, shaded side
CLEAR = 255                     # palette index for transparent


def read(path):
    """[(ms, pixels)], a pixel being (r, g, b) or None; held frames merged."""
    out = []
    im = Image.open(path)
    for i in range(im.n_frames):
        im.seek(i)
        ms = im.info["duration"]
        small = im.convert("RGBA").resize((GRID, GRID), Image.NEAREST)
        raw = small.tobytes()
        px = [None if raw[k + 3] == 0 else tuple(raw[k:k + 3]) for k in range(0, len(raw), 4)]
        px = [RECOLOUR.get(c, c) for c in px]
        if out and out[-1][1] == px:
            out[-1][0] += ms
        else:
            out.append([ms, px])
    return out


def write(frames, path):
    colours = sorted({c for _, px in frames for c in px if c is not None})
    if len(colours) >= CLEAR:
        raise ValueError(f"{path}: {len(colours)} colours don't fit in one palette")
    index = {c: i for i, c in enumerate(colours)}
    index[None] = CLEAR
    palette = [v for c in colours for v in c]
    images = []
    for _, px in frames:
        im = Image.new("P", (GRID, GRID))
        im.putpalette(palette + [0] * (768 - len(palette)))
        im.putdata([index[c] for c in px])
        images.append(im)
    images[0].save(path, save_all=True, append_images=images[1:], duration=[ms for ms, _ in frames],
                   loop=0, transparency=CLEAR, disposal=2, optimize=False)


def main():
    src = sys.argv[1]
    with open(os.path.join(src, "manifest.json"), encoding="utf-8") as f:
        items = json.load(f)
    os.makedirs(OUT, exist_ok=True)
    scenes = []
    for item in items:
        name = os.path.basename(item["file"])
        frames = read(os.path.join(src, "gifs", name))
        write(frames, os.path.join(OUT, name))
        if read(os.path.join(OUT, name)) != frames:
            raise RuntimeError(f"{name} came out different")
        scenes.append({"n": item["n"], "file": name, "theme": item["theme"], "en": item["en"]})
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("[\n" + ",\n".join(json.dumps(s, ensure_ascii=False) for s in scenes) + "\n]\n")
    shutil.copyfile(os.path.join(src, "LICENSE-ART"), os.path.join(OUT, "LICENSE-ART"))
    print(f"packed {len(scenes)} into {OUT}")


if __name__ == "__main__":
    main()
