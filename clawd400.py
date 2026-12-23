"""Optional: "Clawd 400" by 风花叶 (CC BY 4.0, https://github.com/khiqwq/clawd-400),
read from a clone beside this folder. Without the clone there's simply nothing here.

Each GIF is read the first time he plays it, brought down to one pixel per
sprite pixel, and recoloured to his own orange."""
import json
import os

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QImage, QImageReader

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "clawd-400")
GRID, HOME = 40, (8, 20)        # their canvas; where his idle pose stands in it
RECOLOUR = {bytes((227, 126, 82)): bytes((216, 119, 86)),       # body, shaded side
            bytes((197, 112, 71)): bytes((191, 105, 77))}
PLAY_FOR = 5000                 # ms: short loops go round until about this long
THEMES = {"video": "Classics", "summer": "Summer", "emotions": "Emotions", "life": "Daily life", "dev": "Coding",
          "sports": "Sports", "costumes": "Costumes", "seasons": "Seasons and holidays"}

try:
    with open(os.path.join(ROOT, "manifest.json"), encoding="utf-8") as _f:
        SCENES = {f"c400_{i['n']:03d}": i for i in json.load(_f)}
except (OSError, ValueError, KeyError, TypeError):
    SCENES = {}
# On his own: anything but the seasonal ones, which would come up at odd times of year.
ANY_TIME = [k for k, i in SCENES.items() if i["theme"] != "seasons"]


class GifAnim:
    """One of the GIFs, with what claude_pet.Anim has."""

    def __init__(self, name):
        self.name, self.w, self.h, self.home = name, GRID, GRID, HOME
        self.loop = self.outro = None
        self.frames, self.ms = [], []
        reader = QImageReader(os.path.join(ROOT, SCENES[name]["file"]))
        while True:
            im = reader.read()
            if im.isNull():
                break
            self.frames.append(shrink(im))
            self.ms.append(max(20, reader.nextImageDelay()))
        if not self.frames:
            raise OSError(f"can't read {SCENES[name]['file']}: {reader.errorString()}")
        self.heads = [None] * len(self.frames)      # no hat: many wear their own


def shrink(im):
    im = im.scaled(QSize(GRID, GRID), Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.FastTransformation)
    im = im.convertToFormat(QImage.Format.Format_RGBA8888)
    buf = bytearray(im.constBits().asstring(im.sizeInBytes()))
    for i in range(0, len(buf), 4):
        if buf[i + 3] == 0:
            buf[i:i + 4] = b"\0\0\0\0"
        else:
            buf[i:i + 3] = RECOLOUR.get(bytes(buf[i:i + 3]), buf[i:i + 3])
    return QImage(bytes(buf), GRID, GRID, GRID * 4, QImage.Format.Format_RGBA8888).copy()


def add_menus(play, trigger):
    """A submenu of `play` for each theme."""
    if not SCENES:
        return
    play.addSeparator()
    sub = play.addMenu("Clawd 400")
    sub.addAction("Surprise me").triggered.connect(lambda _=False: trigger("c400"))
    for theme, label in THEMES.items():
        menu = type(play)(label, sub)
        sub.addMenu(menu)
        for k, i in SCENES.items():
            if i["theme"] == theme:
                menu.addAction(i["en"].replace("&", "&&")).triggered.connect(lambda _=False, k=k: trigger(k))
