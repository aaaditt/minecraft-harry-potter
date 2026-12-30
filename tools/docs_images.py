"""Draws the guide's recipe and control pictures. Usage: python tools/docs_images.py [output folder]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "docs", "images")
BG, PANEL, SLOT, EDGE, INK, GOLD = "#1b1626", "#2a2338", "#3a3150", "#5c4f7d", "#f3ecd9", "#e0b95b"

def font(size, bold=False):
    for name in (("georgiab.ttf", "DejaVuSerif-Bold.ttf") if bold else ("segoeui.ttf", "DejaVuSans.ttf")):
        try: return ImageFont.truetype(name, size)
        except OSError: pass
    return ImageFont.load_default(size)

def center(d, box, text, f, fill):
    lines = text.split("\n"); h = f.size * 1.2; y = (box[1] + box[3] - h * len(lines)) / 2
    for line in lines:
        d.text(((box[0] + box[2] - d.textlength(line, font=f)) / 2, y), line, font=f, fill=fill); y += h

ITEMS = {"D": ("Diamond", "#5fd6d0"), "A": ("Amethyst\nShard", "#a678e8"), "B": ("Book", "#a5673f"), "O": ("Oak\nPlanks", "#b98d52"),
 "H": ("Honey-\ncomb", "#e59a28"), "G": ("Gold\nIngot", "#f0cd4a"), "F": ("Feather", "#e8e8ee"), "M": ("Magma\nCream", "#d9772b"),
 "S": ("Fermented\nSpider Eye", "#9b3f4e"), "C": ("Crimson\nHyphae", "#a02c45"), "T": ("Ghast\nTear", "#cfe3e6"), "E": ("Echo\nShard", "#2f8f96"),
 "P": ("Phantom\nMembrane", "#b9b39a"), "L": ("Leather", "#b0643a"), "N": ("Gold\nNugget", "#f0cd4a")}
RECIPES = {"wand-crafting-table": ("Wand Crafting Table", [" D ", "ABA", "OOO"]), "phoenix-feather": ("Phoenix Feather", ["HGH", "AFA", "HGH"]),
 "dragon-heartstring": ("Dragon Heartstring", ["MSM", "ACA", "MSM"]), "unicorn-hair": ("Unicorn Hair", ["TET", "APA", "TET"]), "field-guide": ("Field Guide", ["LLL", "NAN", "LLL"])}

def recipe(name, title, rows):
    im = Image.new("RGB", (760, 420), BG); d = ImageDraw.Draw(im)
    d.rounded_rectangle((16, 16, 744, 404), 18, fill=PANEL, outline=EDGE, width=2)
    for r, row in enumerate(rows):
        for c, k in enumerate(row):
            x, y = 44 + c * 116, 40 + r * 116; box = (x, y, x + 106, y + 106)
            d.rounded_rectangle(box, 10, fill=SLOT, outline=EDGE, width=2)
            if k != " ":
                label, color = ITEMS[k]; d.ellipse((x + 33, y + 10, x + 73, y + 50), fill=color, outline="#120e1a", width=2)
                center(d, (x, y + 50, x + 106, y + 106), label, font(16), INK)
    d.polygon([(410, 198), (450, 198), (450, 184), (480, 210), (450, 236), (450, 222), (410, 222)], fill=GOLD)
    d.rounded_rectangle((500, 140, 724, 280), 14, fill=SLOT, outline=GOLD, width=3)
    center(d, (500, 140, 724, 280), title.replace(" ", "\n", title.count(" ")), font(28, True), GOLD); im.save(os.path.join(OUT, f"recipe-{name}.png"))

def wheel():
    im = Image.new("RGB", (1000, 330), BG); d = ImageDraw.Draw(im)
    center(d, (0, 16, 1000, 66), "One spell wheel page", font(30, True), GOLD)
    for i, (a, b) in enumerate([("Left click", "once"), ("Left click", "twice"), ("Right click", "once"), ("Right click", "twice")]):
        x = 40 + i * 236; d.rounded_rectangle((x, 84, x + 212, 236), 14, fill=PANEL, outline=EDGE, width=2)
        center(d, (x, 92, x + 212, 142), f"Slot {i+1}", font(22), INK); center(d, (x, 142, x + 212, 226), f"{a}\n{b}", font(26, True), GOLD)
    center(d, (0, 254, 1000, 310), "Scroll: change page     Q: Protego     Hotbar slot 9 + left click: close", font(21), INK); im.save(os.path.join(OUT, "spell-wheel.png"))

os.makedirs(OUT, exist_ok=True)
for k, (t, r) in RECIPES.items(): recipe(k, t, r)
wheel()
