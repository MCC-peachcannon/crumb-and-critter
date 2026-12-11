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


# --- Isometric ("2D that looks 3D") helpers -------------------------------
# The floor is a grid of diamond tiles, 32 x 16 pixels each. A spot on the
# floor is written as (gx, gy): gx runs down-right, gy runs down-left.
# The back corner of the room, (0, 0), is at the top middle of the screen.
TILE_W, TILE_H = 32, 16
ORIGIN = (240, 40)
ROOM = 14            # the room is 14 x 14 tiles
SHOP_DEPTH = 6       # gx 0..6 is the shop, gx 6..14 is the kitchen
WALL_H = 56

# Where each object stands on the floor (also used to build the scene).
LAYOUT = {
    "door": (0.0, 9.2, 0.0, 10.8),          # on the left wall, gy from..to
    "counter": (5.0, 4.0, 6.0, 9.0, 18),    # gx0, gy0, gx1, gy1, height
    "belt": (6.0, 6.0, 13.8, 7.0, 6),
    "oven": (10.3, 4.0, 11.8, 5.5, 30),
    "mixing_spot": (12.3, 4.0, 13.7, 5.5),
    "decorating_spot": (6.8, 4.0, 8.4, 5.5),
}


def iso(gx, gy, h=0.0):
    """Screen position of floor spot (gx, gy), raised h pixels."""
    return (ORIGIN[0] + (gx - gy) * TILE_W / 2,
            ORIGIN[1] + (gx + gy) * TILE_H / 2 - h)


def ipoly(*pts):
    return [tuple(round(v) for v in p) for p in pts]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def iso_box(d, gx0, gy0, gx1, gy1, h, top, left, right, outline=OUT):
    """A box on the floor. 'left' is the face looking down-left (+gy side),
    'right' the face looking down-right (+gx side)."""
    a, b = iso(gx0, gy1), iso(gx1, gy1)
    c = iso(gx1, gy0)
    # +gy face
    d.polygon(ipoly(a, b, iso(gx1, gy1, h), iso(gx0, gy1, h)), fill=left, outline=outline)
    # +gx face
    d.polygon(ipoly(b, c, iso(gx1, gy0, h), iso(gx1, gy1, h)), fill=right, outline=outline)
    # top
    d.polygon(ipoly(iso(gx0, gy0, h), iso(gx1, gy0, h), iso(gx1, gy1, h), iso(gx0, gy1, h)),
              fill=top, outline=outline)


def wall_quad(gx0, gy0, gx1, gy1, z0, z1):
    return ipoly(iso(gx0, gy0, z0), iso(gx1, gy1, z0), iso(gx1, gy1, z1), iso(gx0, gy0, z1))


def dashed_diamond(d, gx0, gy0, gx1, gy1, col):
    pts = [iso(gx0, gy0), iso(gx1, gy0), iso(gx1, gy1), iso(gx0, gy1), iso(gx0, gy0)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)))
        for i in range(n):
            if (i // 4) % 2 == 0:
                t = i / n
                x, y = round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)
                rect(d, x, y, x + 1, y, col)


def crop_object(img, name, anchor):
    """Saves just the drawn part of a full-screen layer. Returns the offset
    (top-left corner relative to the anchor) for the scene file."""
    box = img.getbbox()
    part = img.crop(box)
    save(part, name)
    return (box[0] - round(anchor[0]), box[1] - round(anchor[1])), part.size


KITCHEN_FLOOR = (240, 238, 232)
KITCHEN_GRID = (176, 214, 232)
WOOD_A = (196, 132, 84)
WOOD_B = (184, 122, 76)
STEEL = (120, 140, 156)
STEEL2 = (92, 110, 124)
BELT = (70, 76, 86)


def background():
    W, H = 480, 270
    img = Image.new("RGBA", (W, H), (74, 48, 40, 255))
    d = ImageDraw.Draw(img)

    # floor tiles
    for gx in range(ROOM + 10):
        for gy in range(ROOM + 10):
            shop = gx < SHOP_DEPTH
            col = (WOOD_A if (gx + gy) % 2 else WOOD_B) if shop else KITCHEN_FLOOR
            d.polygon(ipoly(iso(gx, gy), iso(gx + 1, gy), iso(gx + 1, gy + 1), iso(gx, gy + 1)), fill=col)
    # kitchen grid lines (light blue, like tape on a factory floor)
    for gx in range(SHOP_DEPTH, ROOM + 11):
        d.line(ipoly(iso(gx, 0), iso(gx, ROOM + 10)), fill=KITCHEN_GRID)
    for gy in range(0, ROOM + 11):
        d.line(ipoly(iso(SHOP_DEPTH, gy), iso(ROOM + 10, gy)), fill=KITCHEN_GRID)
    # plank seams in the shop
    for gy in range(0, ROOM + 11):
        d.line(ipoly(iso(0, gy), iso(SHOP_DEPTH, gy)), fill=TOAST)
    # edge between shop and kitchen floor
    d.line(ipoly(iso(SHOP_DEPTH, 0), iso(SHOP_DEPTH, ROOM + 10)), fill=DARK)

    # left wall (shop): striped wallpaper with wood wainscot
    left_wall = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lw = ImageDraw.Draw(left_wall)
    lw.polygon(wall_quad(0, 0, 0, ROOM + 4, 0, WALL_H), fill=CREAM)
    mask = left_wall.split()[3]
    stripes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripes)
    for x in range(0, 240, 12):
        rect(sd, x, 0, x + 4, H, PINK2)
    left_wall.paste(stripes, (0, 0), Image.composite(stripes, Image.new("RGBA", (W, H)), mask).split()[3])
    lw.polygon(wall_quad(0, 0, 0, ROOM + 4, 0, 14), fill=TOAST)
    lw.line(ipoly(iso(0, 0, 14), iso(0, ROOM + 4, 14)), fill=DARK)
    img.alpha_composite(left_wall)

    # back wall: shop part (wallpaper) + kitchen part (tiles)
    back = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(back)
    bd.polygon(wall_quad(0, 0, SHOP_DEPTH, 0, 0, WALL_H), fill=CREAM)
    for gx in [i * 0.5 for i in range(SHOP_DEPTH * 2)]:
        if int(gx * 2) % 2 == 0:
            bd.polygon(wall_quad(gx, 0, gx + 0.18, 0, 14, WALL_H), fill=PINK2)
    bd.polygon(wall_quad(0, 0, SHOP_DEPTH, 0, 0, 14), fill=TOAST)
    bd.polygon(wall_quad(SHOP_DEPTH, 0, ROOM + 6, 0, 0, WALL_H), fill=CREAM2)
    for z in range(8, WALL_H, 8):  # tile rows
        bd.line(ipoly(iso(SHOP_DEPTH, 0, z), iso(ROOM + 6, 0, z)), fill=(220, 198, 160))
    for gx in [SHOP_DEPTH + i * 0.5 for i in range((ROOM + 6 - SHOP_DEPTH) * 2)]:
        bd.line(ipoly(iso(gx, 0, 0), iso(gx, 0, WALL_H)), fill=(220, 198, 160))
    img.alpha_composite(back)
    d = ImageDraw.Draw(img)
    # post where shop meets kitchen
    d.polygon(wall_quad(SHOP_DEPTH - 0.12, 0, SHOP_DEPTH + 0.12, 0, 0, WALL_H), fill=TOAST, outline=OUT)
    # wall tops and the corner
    d.line(ipoly(iso(0, 0, WALL_H), iso(0, ROOM + 4, WALL_H)), fill=OUT)
    d.line(ipoly(iso(0, 0, WALL_H), iso(ROOM + 6, 0, WALL_H)), fill=OUT)
    d.line(ipoly(iso(0, 0, 0), iso(0, 0, WALL_H)), fill=DARK)
    d.line(ipoly(iso(0, 0), iso(0, ROOM + 10)), fill=OUT)
    d.line(ipoly(iso(0, 0), iso(ROOM + 6, 0)), fill=OUT)

    # shop: window on the left wall
    d.polygon(wall_quad(0, 3.0, 0, 6.0, 20, 46), fill=DARK)
    d.polygon(wall_quad(0, 3.15, 0, 5.85, 22, 44), fill=SKY)
    d.line(ipoly(iso(0, 4.5, 22), iso(0, 4.5, 44)), fill=DARK)
    d.line(ipoly(iso(0, 3.15, 33), iso(0, 5.85, 33)), fill=DARK)
    d.polygon(wall_quad(0, 3.6, 0, 4.0, 38, 40), fill=WHITE)  # cloud
    d.polygon(wall_quad(0, 2.8, 0, 6.2, 18, 20), fill=TOAST)  # sill
    # shop: door on the left wall
    _, gy0, _, gy1 = LAYOUT["door"]
    d.polygon(wall_quad(0, gy0 - 0.15, 0, gy1 + 0.15, 0, 44), fill=DARK)
    d.polygon(wall_quad(0, gy0, 0, gy1, 0, 41), fill=GOLD)
    d.polygon(wall_quad(0, gy0 + 0.25, 0, gy1 - 0.25, 24, 37), fill=SKY)
    kx, ky = iso(0, gy1 - 0.3, 18)
    rect(d, round(kx), round(ky), round(kx) + 1, round(ky) + 1, OUT)
    # doormat
    d.polygon(ipoly(iso(0.1, gy0), iso(1.1, gy0), iso(1.1, gy1), iso(0.1, gy1)), fill=PINK)
    # shop: menu board on the back wall
    d.polygon(wall_quad(1.5, 0, 4.5, 0, 22, 46), fill=DARK)
    d.polygon(wall_quad(1.7, 0, 4.3, 0, 24, 44), fill=(60, 74, 66))
    for z in (38, 32, 27):
        d.line(ipoly(iso(2.0, 0, z), iso(3.6 if z != 32 else 4.0, 0, z)), fill=CREAM)
    # shop: a little round table with a plant
    tx, ty = iso(2.2, 12.2)
    d.ellipse((tx - 12, ty - 20, tx + 12, ty - 12), fill=GOLD, outline=OUT)
    rect(d, round(tx) - 1, round(ty) - 12, round(tx) + 1, round(ty), DARK)
    d.ellipse((tx - 6, ty - 2, tx + 6, ty + 2), fill=DARK)
    d.ellipse((tx - 4, ty - 27, tx + 4, ty - 19), fill=(110, 150, 90), outline=OUT)
    rect(d, round(tx) - 2, round(ty) - 20, round(tx) + 2, round(ty) - 16, BRICK)

    # kitchen: shelf with jars on the back wall
    d.polygon(wall_quad(7.5, 0, 13.5, 0, 30, 33), fill=TOAST, outline=OUT)
    for i, col in enumerate([BUTTER, PINK, CREAM, GOLD, SKY, PINK, BUTTER, CREAM]):
        gx = 7.8 + i * 0.7
        d.polygon(wall_quad(gx, 0, gx + 0.4, 0, 33, 44), fill=col, outline=OUT)
        d.polygon(wall_quad(gx, 0, gx + 0.4, 0, 44, 46), fill=DARK)

    # kitchen: taped spots where future stations will go
    for key in ("mixing_spot", "decorating_spot"):
        dashed_diamond(d, *LAYOUT[key], BUTTER)

    # kitchen: conveyor belt from the stations to the shop counter
    gx0, gy0, gx1, gy1, bh = LAYOUT["belt"]
    for gx in (gx0 + 0.6, (gx0 + gx1) / 2, gx1 - 0.4):  # legs
        lx, ly = iso(gx, gy1 - 0.1)
        rect(d, round(lx), round(ly) - 2, round(lx) + 1, round(ly), STEEL2)
    belt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bdr = ImageDraw.Draw(belt)
    iso_box(bdr, gx0, gy0, gx1, gy1, bh, BELT, STEEL, STEEL2)
    for i in range(int((gx1 - gx0) * 3)):  # slats across the belt
        gx = gx0 + 0.15 + i / 3
        bdr.line(ipoly(iso(gx, gy0 + 0.08, bh), iso(gx, gy1 - 0.08, bh)), fill=(90, 98, 110))
    img.alpha_composite(belt)

    save(img, "background.png")


def counter():
    gx0, gy0, gx1, gy1, h = LAYOUT["counter"]
    layer = Image.new("RGBA", (480, 270), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    iso_box(d, gx0, gy0, gx1, gy1, h, (232, 220, 196), GOLD, TOAST)
    # glass front on the shop-facing... and panels on the kitchen side
    d.polygon(wall_quad(gx1, gy0 + 0.3, gx1, gy1 - 0.3, 5, 13), fill=SKY, outline=OUT)
    d.polygon(wall_quad(gx0 + 0.1, gy1, gx1 - 0.1, gy1, 4, 14), fill=GOLD, outline=DARK)
    # tray along the top
    d.polygon(ipoly(iso(gx0 + 0.15, gy0 + 0.15, h), iso(gx1 - 0.15, gy0 + 0.15, h),
                    iso(gx1 - 0.15, gy1 - 0.15, h), iso(gx0 + 0.15, gy1 - 0.15, h)), fill=WHITE, outline=CREAM2)
    anchor = iso(gx1, gy1)
    return crop_object(layer, "counter.png", anchor)


def oven():
    gx0, gy0, gx1, gy1, h = LAYOUT["oven"]
    frames = []
    for f in range(3):
        layer = Image.new("RGBA", (480, 270), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        iso_box(d, gx0, gy0, gx1, gy1, h, (196, 96, 72), BRICK, BRICK2)
        # brick lines on both faces
        for z in range(6, h, 6):
            d.line(ipoly(iso(gx0, gy1, z), iso(gx1, gy1, z)), fill=BRICK2)
            d.line(ipoly(iso(gx1, gy1, z), iso(gx1, gy0, z)), fill=(120, 52, 40))
        # chimney
        cx0, cy0 = gx0 + 1.0, gy0 + 0.15
        iso_box(d, cx0, cy0, cx0 + 0.35, cy0 + 0.35, h + 7, GREY, (150, 140, 136), (110, 100, 98))
        # oven mouth on the face looking at the belt
        d.polygon(wall_quad(gx0 + 0.35, gy1, gx1 - 0.35, gy1, 5, 20), fill=OUT)
        if f > 0:
            hi = 13 if f == 1 else 11
            d.polygon(wall_quad(gx0 + 0.45, gy1, gx1 - 0.45, gy1, 6, hi), fill=FIRE1)
            d.polygon(wall_quad(gx0 + 0.6, gy1, gx1 - 0.6, gy1, 6, hi - 4), fill=FIRE2)
        d.polygon(wall_quad(gx0 + 0.25, gy1, gx1 - 0.25, gy1, 3, 5), fill=GREY, outline=OUT)
        frames.append(layer)
    box = frames[0].getbbox()
    for fr in frames[1:]:
        b = fr.getbbox()
        box = (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    w, hgt = box[2] - box[0], box[3] - box[1]
    strip = Image.new("RGBA", (w * 3, hgt), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        strip.alpha_composite(fr.crop(box), (i * w, 0))
    save(strip, "oven.png")
    anchor = iso(gx0, gy1)
    return (box[0] - round(anchor[0]), box[1] - round(anchor[1])), (w, hgt)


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


def croissant():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((1, 5, 14, 13), fill=GOLD, outline=OUT)
    d.ellipse((4, 4, 11, 12), fill=BUTTER, outline=OUT)
    for x in (4, 7, 10):
        d.line((x, 6, x + 1, 11), fill=TOAST)
    px(d, 6, 5, WHITE)
    return img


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
    layout = {"oven": oven(), "counter": counter()}
    bear()
    mouse()
    save(croissant(), "croissant.png")
    coin()
    ui_panel()
    big = croissant().resize((64, 64), Image.NEAREST)
    big.save(ART.parent / "icon.png")
    print("wrote icon.png")
    splash = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    splash.alpha_composite(croissant().resize((96, 96), Image.NEAREST), (32, 32))
    save(splash, "splash.png")
    print("sprite offsets (top-left relative to where it stands):", layout)


if __name__ == "__main__":
    main()
