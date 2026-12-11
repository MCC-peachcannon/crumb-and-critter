"""Draws the placeholder pixel art for Crumb & Critter.

You never need to run this. It only exists so the placeholder art can be
re-made. To use your own art, just replace the PNG files in the art/ folder
(see art/README.md for the sizes).

Run with:  python3 tools/make_placeholder_art.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

ART = Path(__file__).resolve().parent.parent / "art"

# A small warm palette: creams, butter yellows, toasted browns, berry pinks.
OUT = (58, 36, 32)          # outline / darkest brown
DARK = (94, 58, 40)
TOAST = (160, 96, 58)
GOLD = (214, 146, 74)
BUTTER = (242, 196, 100)
CREAM = (246, 232, 200)
CREAM2 = (234, 214, 176)
PINK = (224, 122, 143)
PINK2 = (240, 176, 180)
TEAL = (62, 91, 102)
SKY = (156, 206, 220)
WHITE = (255, 250, 240)
BRICK = (170, 80, 60)
BRICK2 = (140, 62, 48)
FIRE1 = (250, 140, 40)
FIRE2 = (255, 214, 90)
GREY = (120, 110, 110)
BEAR = (150, 98, 64)
BEAR2 = (196, 140, 96)
MOUSE = (168, 160, 170)
MOUSE2 = (210, 200, 205)


def px(d, x, y, c):
    d.point((x, y), fill=c)


def rect(d, x0, y0, x1, y1, c):
    """Filled rectangle, inclusive corners."""
    d.rectangle((x0, y0, x1, y1), fill=c)


def save(img, name):
    img.save(ART / name)
    print("wrote", name, img.size)


def background():
    W, H = 480, 270
    img = Image.new("RGBA", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    FLOOR = 230
    # ceiling beam
    rect(d, 0, 0, W - 1, 15, DARK)
    rect(d, 0, 16, W - 1, 17, OUT)
    # kitchen wall: cream tiles
    rect(d, 0, 18, 199, FLOOR - 1, CREAM2)
    for y in range(18, FLOOR, 12):
        d.line((0, y, 199, y), fill=(220, 198, 160))
    for y in range(18, FLOOR, 12):
        off = 0 if ((y - 18) // 12) % 2 == 0 else 6
        for x in range(off, 200, 12):
            d.line((x, y, x, min(y + 11, FLOOR - 1)), fill=(220, 198, 160))
    # shop wall: striped wallpaper
    rect(d, 200, 18, W - 1, FLOOR - 1, CREAM)
    for x in range(204, W, 16):
        rect(d, x, 18, x + 5, FLOOR - 1, PINK2)
    # divider post between kitchen and shop
    rect(d, 196, 18, 203, FLOOR - 1, TOAST)
    rect(d, 196, 18, 196, FLOOR - 1, OUT)
    rect(d, 203, 18, 203, FLOOR - 1, OUT)
    # wainscot on shop wall
    rect(d, 204, 196, W - 1, FLOOR - 1, TOAST)
    rect(d, 204, 196, W - 1, 197, DARK)
    # kitchen shelf with jars
    rect(d, 16, 90, 180, 93, TOAST)
    rect(d, 16, 94, 180, 94, OUT)
    for i, col in enumerate([BUTTER, PINK, CREAM, GOLD, SKY, PINK, BUTTER]):
        x = 24 + i * 22
        rect(d, x, 76, x + 11, 89, col)
        rect(d, x, 76, x + 11, 76, OUT)
        rect(d, x + 1, 73, x + 10, 75, DARK)
        d.rectangle((x, 73, x + 11, 89), outline=OUT)
    # hanging lamp in the shop
    d.line((330, 18, 330, 40), fill=OUT)
    d.polygon([(320, 48), (340, 48), (334, 40), (326, 40)], fill=BUTTER, outline=OUT)
    # window in the shop
    wx, wy = 300, 70
    rect(d, wx - 3, wy - 3, wx + 63, wy + 53, DARK)
    rect(d, wx, wy, wx + 60, wy + 50, SKY)
    rect(d, wx + 29, wy, wx + 31, wy + 50, DARK)
    rect(d, wx, wy + 24, wx + 60, wy + 26, DARK)
    rect(d, wx + 6, wy + 6, wx + 14, wy + 9, WHITE)  # cloud
    rect(d, wx + 38, wy + 32, wx + 50, wy + 35, WHITE)
    rect(d, wx - 6, wy + 54, wx + 66, wy + 57, TOAST)  # sill
    # door on the right
    dx0, dy0, dx1 = 434, 140, 474
    rect(d, dx0 - 3, dy0 - 3, dx1 + 3, FLOOR - 1, DARK)
    rect(d, dx0, dy0, dx1, FLOOR - 1, GOLD)
    rect(d, dx0 + 6, dy0 + 6, dx1 - 6, dy0 + 30, SKY)
    rect(d, dx0 + 6, dy0 + 40, dx1 - 6, FLOOR - 10, TOAST)
    rect(d, dx0 + 4, dy0 + 50, dx0 + 6, dy0 + 54, OUT)  # knob
    # wooden floor
    rect(d, 0, FLOOR, W - 1, H - 1, TOAST)
    rect(d, 0, FLOOR, W - 1, FLOOR + 1, OUT)
    for y in range(FLOOR + 10, H, 10):
        d.line((0, y, W - 1, y), fill=DARK)
    for row, y in enumerate(range(FLOOR + 2, H, 10)):
        for x in range((row % 2) * 30, W, 60):
            d.line((x, y, x, min(y + 7, H - 1)), fill=DARK)
    save(img, "background.png")


def oven():
    """3 frames of 48x48: cold, fire A, fire B."""
    img = Image.new("RGBA", (48 * 3, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for f in range(3):
        ox = f * 48
        # brick dome
        d.ellipse((ox + 2, 2, ox + 45, 60), fill=BRICK, outline=OUT)
        rect(d, ox + 2, 30, ox + 45, 47, BRICK)
        d.line((ox + 2, 30, ox + 2, 47), fill=OUT)
        d.line((ox + 45, 30, ox + 45, 47), fill=OUT)
        d.line((ox + 2, 47, ox + 45, 47), fill=OUT)
        # brick lines
        for y in range(10, 46, 7):
            for x in range(ox + 3, ox + 45):
                if img.getpixel((x, y))[:3] == BRICK:
                    px(d, x, y, BRICK2)
        # mouth
        d.ellipse((ox + 12, 22, ox + 35, 52), fill=OUT)
        rect(d, ox + 12, 37, ox + 35, 44, OUT)
        rect(d, ox + 8, 44, ox + 39, 47, GREY)
        if f > 0:
            flick = f == 1
            d.ellipse((ox + 15, 32 if flick else 34, ox + 32, 44), fill=FIRE1)
            d.ellipse((ox + (19 if flick else 18), 36, ox + 28, 44), fill=FIRE2)
            px(d, ox + 23, 31 if flick else 33, FIRE2)
        # chimney
        rect(d, ox + 30, 0, ox + 37, 6, BRICK2)
        d.rectangle((ox + 30, 0, ox + 37, 6), outline=OUT)
    save(img, "oven.png")


def bear():
    """4 frames of 16x24: idle, knead A, knead B, nap."""
    img = Image.new("RGBA", (16 * 4, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for f in range(4):
        ox = f * 16
        nap = f == 3
        bob = 1 if f == 2 else 0
        hy = 2 + bob + (2 if nap else 0)
        # ears
        rect(d, ox + 3, hy, ox + 5, hy + 2, BEAR)
        rect(d, ox + 10, hy, ox + 12, hy + 2, BEAR)
        # head
        d.ellipse((ox + 3, hy + 1, ox + 12, hy + 10), fill=BEAR, outline=OUT)
        rect(d, ox + 6, hy + 6, ox + 9, hy + 8, BEAR2)  # snout
        px(d, ox + 7, hy + 6, OUT)
        if nap:
            d.line((ox + 5, hy + 4, ox + 6, hy + 4), fill=OUT)
            d.line((ox + 9, hy + 4, ox + 10, hy + 4), fill=OUT)
        else:
            px(d, ox + 5, hy + 4, OUT)
            px(d, ox + 10, hy + 4, OUT)
        # chef hat
        rect(d, ox + 4, hy - 2, ox + 11, hy + 1, WHITE)
        d.rectangle((ox + 4, hy - 2, ox + 11, hy + 1), outline=OUT)
        # body + apron
        d.ellipse((ox + 2, 12, ox + 13, 23), fill=BEAR, outline=OUT)
        rect(d, ox + 5, 14, ox + 10, 21, WHITE)
        # arms
        ay = 13 if f == 1 else 16
        if nap:
            ay = 18
        rect(d, ox + 1, ay, ox + 2, ay + 3, BEAR)
        rect(d, ox + 13, ay, ox + 14, ay + 3, BEAR)
    save(img, "baker_bear.png")


def mouse():
    """2 walking frames of 16x16, facing left."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for f in range(2):
        ox = f * 16
        # ears
        d.ellipse((ox + 3, 1, ox + 7, 5), fill=MOUSE2, outline=OUT)
        d.ellipse((ox + 8, 1, ox + 12, 5), fill=MOUSE2, outline=OUT)
        # head
        d.ellipse((ox + 3, 3, ox + 12, 10), fill=MOUSE, outline=OUT)
        px(d, ox + 5, 6, OUT)
        px(d, ox + 2, 8, PINK)  # nose
        # body with scarf
        d.ellipse((ox + 4, 8, ox + 12, 15), fill=MOUSE, outline=OUT)
        rect(d, ox + 5, 9, ox + 11, 10, PINK)
        # tail
        d.line((ox + 12, 13, ox + 15, 11 if f else 12), fill=PINK)
        # feet
        if f == 0:
            rect(d, ox + 5, 15, ox + 6, 15, OUT)
            rect(d, ox + 10, 15, ox + 11, 15, OUT)
        else:
            rect(d, ox + 7, 15, ox + 9, 15, OUT)
    save(img, "customer_mouse.png")


def croissant(size=16):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((1, 5, 14, 13), fill=GOLD, outline=OUT)
    d.ellipse((4, 4, 11, 12), fill=BUTTER, outline=OUT)
    for x in (4, 7, 10):
        d.line((x, 6, x + 1, 11), fill=TOAST)
    px(d, 6, 5, WHITE)
    return img


def counter():
    """96x40 display counter."""
    img = Image.new("RGBA", (96, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rect(d, 0, 0, 95, 5, DARK)  # top
    d.rectangle((0, 0, 95, 5), outline=OUT)
    rect(d, 2, 6, 93, 39, GOLD)
    d.rectangle((2, 6, 93, 39), outline=OUT)
    rect(d, 6, 10, 89, 22, SKY)  # glass
    d.rectangle((6, 10, 89, 22), outline=OUT)
    px(d, 9, 12, WHITE)
    px(d, 10, 13, WHITE)
    for x in range(10, 90, 16):  # panels
        d.rectangle((x - 2, 26, x + 10, 35), outline=TOAST)
    save(img, "counter.png")


def coin():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 2, 13, 13), fill=BUTTER, outline=OUT)
    d.ellipse((4, 4, 11, 11), outline=GOLD)
    rect(d, 7, 5, 8, 10, GOLD)
    px(d, 5, 4, WHITE)
    save(img, "coin.png")


def ui_panel():
    """16x16 nine-slice: 4px border on each side."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 1, 15, 14), fill=OUT)
    d.rectangle((1, 0, 14, 15), fill=OUT)
    rect(d, 1, 1, 14, 14, CREAM)
    rect(d, 1, 12, 14, 14, CREAM2)  # bottom shade
    rect(d, 2, 1, 13, 1, WHITE)  # top highlight
    save(img, "ui_panel.png")
    # a hovered and a pressed variant for buttons
    hov = img.copy()
    hd = ImageDraw.Draw(hov)
    rect(hd, 1, 1, 14, 11, (252, 240, 214))
    rect(hd, 2, 1, 13, 1, WHITE)
    save(hov, "ui_panel_hover.png")
    pr = img.copy()
    pd = ImageDraw.Draw(pr)
    rect(pd, 1, 1, 14, 14, CREAM2)
    save(pr, "ui_panel_pressed.png")


def main():
    ART.mkdir(exist_ok=True)
    background()
    oven()
    bear()
    mouse()
    save(croissant(), "croissant.png")
    counter()
    coin()
    ui_panel()
    big = croissant().resize((64, 64), Image.NEAREST)
    big.save(ART.parent / "icon.png")
    print("wrote icon.png")


if __name__ == "__main__":
    main()
