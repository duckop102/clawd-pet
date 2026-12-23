"""Clawd 400: 400 more animations, by 风花叶 (CC BY 4.0, https://github.com/khiqwq/clawd-400).
tools/pack_clawd400.py made sprites/clawd400/ from them. Each GIF is read the
first time he plays it, so having 400 costs nothing at startup."""
import json
import os

from PyQt6.QtGui import QImage, QImageReader

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sprites", "clawd400")
GRID, HOME = 40, (8, 20)        # their canvas; where his idle pose stands in it
PLAY_FOR = 5000                 # ms: short loops go round until about this long
THEMES = {"video": "Classics", "summer": "Summer", "emotions": "Emotions", "life": "Daily life", "dev": "Coding",
          "sports": "Sports", "costumes": "Costumes", "seasons": "Seasons and holidays"}

with open(os.path.join(ROOT, "manifest.json"), encoding="utf-8") as _f:
    SCENES = {f"c400_{i['n']:03d}": i for i in json.load(_f)}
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
            self.frames.append(im.convertToFormat(QImage.Format.Format_ARGB32))
            self.ms.append(max(20, reader.nextImageDelay()))
        if not self.frames:
            raise OSError(f"can't read {SCENES[name]['file']}: {reader.errorString()}")
        self.heads = [None] * len(self.frames)      # no hat: many wear their own


def add_menus(play, trigger):
    """A submenu of `play` for each theme."""
    play.addSeparator()
    sub = play.addMenu("Clawd 400")
    sub.addAction("Surprise me").triggered.connect(lambda _=False: trigger("c400"))
    for theme, label in THEMES.items():
        menu = type(play)(label, sub)
        sub.addMenu(menu)
        for k, i in SCENES.items():
            if i["theme"] == theme:
                menu.addAction(i["en"].replace("&", "&&")).triggered.connect(lambda _=False, k=k: trigger(k))
