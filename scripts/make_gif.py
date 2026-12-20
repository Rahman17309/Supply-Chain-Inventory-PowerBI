"""Draws the animated supply-network GIFs used in the Supply Chain & Inventory dashboard.
Original artwork made with Pillow: suppliers -> port -> DC hub -> dealers, plus express
cross-shipping to a regional DC and a pulsing "late supplier" alert.
  python make_gif.py            -> images/supply_network.gif (wide, for the README)
  python make_gif.py portrait   -> images/supply_network_portrait.gif (for the report's filter panel)
"""
import sys


def wide():
    import math
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H, SS = 640, 400, 2           # final size, supersampling
    BG = (22, 24, 31)
    TEAL, MAG, VIOLET, YEL = (25, 211, 197), (225, 75, 215), (139, 124, 246), (245, 213, 71)
    FR = 40
    try:
        FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13 * SS)
        FONTS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10 * SS)
    except Exception:
        FONT = FONTS = ImageFont.load_default()
    S = 26 * SS
    CX, CY = W * SS // 2 - 40 * SS, 105 * SS


    def iso(x, y, z=0.0):
        return (CX + (x - y) * S * math.cos(math.pi / 6), CY + (x + y) * S * 0.5 - z * S)


    def shade(c, f):
        return tuple(max(0, min(255, int(v * f))) for v in c)


    def block(d, x, y, w, l, h, color):
        p = lambda a, b, c: iso(a, b, c)
        top = [p(x, y, h), p(x + w, y, h), p(x + w, y + l, h), p(x, y + l, h)]
        left = [p(x, y + l, h), p(x + w, y + l, h), p(x + w, y + l, 0), p(x, y + l, 0)]
        right = [p(x + w, y, h), p(x + w, y + l, h), p(x + w, y + l, 0), p(x + w, y, 0)]
        d.polygon(left, fill=shade(color, 0.45))
        d.polygon(right, fill=shade(color, 0.65))
        d.polygon(top, fill=shade(color, 0.95), outline=shade(color, 1.25))


    # nodes: name, (x, y), kind
    NODES = {"sup": ("Suppliers", (0, 0)), "port": ("Port", (6, 0)), "dc": ("DC hub", (6, 5)),
             "dc2": ("Regional DC", (0, 5)), "dealer": ("Dealers", (11, 5))}


    def node(d, key, frame):
        name, (x, y) = NODES[key]
        block(d, x - 1.2, y - 1.2, 2.4, 2.4, 0.25, (32, 60, 72))       # platform
        t = frame / FR * 2 * math.pi
        if key == "sup":      # factory: two halls + chimney
            block(d, x - 0.9, y - 0.8, 0.9, 1.6, 0.8, (20, 150, 140))
            block(d, x + 0.1, y - 0.8, 0.8, 1.6, 1.1, (24, 180, 168))
            block(d, x + 0.5, y + 0.3, 0.25, 0.25, 1.9, (90, 220, 210))
        elif key == "port":   # cranes + containers
            for i, c in enumerate([TEAL, MAG, VIOLET, TEAL]):
                block(d, x - 0.9 + (i % 2) * 0.75, y - 0.2 + (i // 2) * 0.6, 0.65, 0.45, 0.35 + 0.35 * (i // 2), shade(c, 0.8))
            block(d, x + 0.6, y - 0.9, 0.18, 0.18, 1.8, (120, 230, 220))
            block(d, x - 0.2, y - 0.9, 0.98, 0.18, 0.15 + 1.65, (60, 120, 140))
        elif key in ("dc", "dc2"):   # warehouse
            block(d, x - 0.9, y - 0.9, 1.8, 1.8, 0.9, (26, 170, 160) if key == "dc" else (110, 96, 220))
            for i in range(3):
                block(d, x - 0.8 + i * 0.55, y + 1.0, 0.4, 0.3, 0.3, shade(YEL, 0.85))
        else:                 # dealer store
            block(d, x - 0.8, y - 0.8, 1.6, 1.6, 1.3, (30, 190, 175))
            block(d, x - 0.8, y - 0.8, 1.6, 1.6, 1.45, shade(MAG, 0.9))
            block(d, x - 0.7, y - 0.7, 1.4, 1.4, 1.5, (30, 190, 175))
        lx, ly = iso(x + 1.4, y + 1.4, 0)
        d.text((lx, ly + 4 * SS), name, font=FONT, fill=(230, 232, 238), anchor="mt")
        # pulsing ring
        r = (0.55 + 0.15 * math.sin(t * 2)) * S


    # paths as polylines on the ground plane
    PATHS = [
        ([(1.3, 0), (4.7, 0)], TEAL, MAG, 1.0, 3),           # supplier -> port (sea/road)
        ([(6, 1.3), (6, 3.7)], MAG, TEAL, 1.0, 2),           # port -> DC hub
        ([(7.3, 5), (9.7, 5)], TEAL, VIOLET, 1.0, 2),        # DC -> dealers
        ([(4.7, 5), (1.3, 5)], MAG, YEL, 1.6, 3),            # express cross-ship (fast)
    ]


    def lerp(a, b, f):
        return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


    def along(pts, f):
        (x0, y0), (x1, y1) = pts
        return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f


    frames = []
    for fr in range(FR):
        base = Image.new("RGB", (W * SS, H * SS), BG)
        d = ImageDraw.Draw(base)
        # faint iso grid dots
        for gx in range(-2, 14):
            for gy in range(-2, 8):
                px, py = iso(gx, gy, 0)
                if 0 < px < W * SS and 0 < py < H * SS:
                    d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(40, 44, 56))
        glow = Image.new("RGB", base.size, (0, 0, 0))
        g = ImageDraw.Draw(glow)
        # paths with gradient
        for pts, c1, c2, speed, n in PATHS:
            steps = 40
            for i in range(steps):
                a, b = along(pts, i / steps), along(pts, (i + 1) / steps)
                col = lerp(c1, c2, i / steps)
                for dd in (d, g):
                    dd.line([iso(*a), iso(*b)], fill=col, width=7 * SS if dd is d else 12 * SS)
        for key in ["sup", "port", "dc2", "dc", "dealer"]:
            node(d, key, fr)
        # moving shipments
        for pts, c1, c2, speed, n in PATHS:
            for k in range(n):
                f = ((fr / FR) * speed + k / n) % 1.0
                px, py = iso(*along(pts, f), 0.25)
                col = lerp(c1, c2, f)
                for dd, r in ((g, 13 * SS), (d, 6 * SS)):
                    dd.ellipse([px - r, py - r, px + r, py + r], fill=col if dd is g else (255, 255, 255))
                d.ellipse([px - 4 * SS, py - 4 * SS, px + 4 * SS, py + 4 * SS], fill=col)
        # pulsing alert on the delayed supplier leg + a tag
        t = fr / FR * 2 * math.pi
        px, py = iso(3, 0, 0)
        rr = (10 + 5 * (0.5 + 0.5 * math.sin(t))) * SS
        d.ellipse([px - rr, py - rr * 0.55 - 34 * SS, px + rr, py + rr * 0.55 - 34 * SS], outline=YEL, width=2 * SS)
        d.text((px, py - 34 * SS), "!", font=FONT, fill=YEL, anchor="mm")
        d.text((px, py - 52 * SS), "late +15 d", font=FONTS, fill=YEL, anchor="mm")
        mx, my = iso(2.0, 3.6, 0)
        d.text((mx, my + 4 * SS), "express cross-ship", font=FONTS, fill=(240, 140, 230), anchor="mm")
        glow = glow.filter(ImageFilter.GaussianBlur(10 * SS))
        img = Image.blend(base, Image.composite(glow, base, Image.new("L", base.size, 0)), 0)
        img = Image.eval(Image.merge("RGB", [Image.eval(c, lambda v: v) for c in base.split()]), lambda v: v)
        from PIL import ImageChops
        img = ImageChops.add(base, glow.point(lambda v: int(v * 0.55)))
        frames.append(img.resize((W, H), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=128))

    out = "images/supply_network.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=60, loop=0, optimize=True, disposal=2)
    import os; print(os.path.getsize(out))


def portrait():
    import math
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H, SS = 440, 520, 2           # final size, supersampling
    BG = (22, 24, 31)
    TEAL, MAG, VIOLET, YEL = (25, 211, 197), (225, 75, 215), (139, 124, 246), (245, 213, 71)
    FR = 40
    try:
        FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13 * SS)
        FONTS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10 * SS)
    except Exception:
        FONT = FONTS = ImageFont.load_default()
    S = 33 * SS
    CX, CY = W * SS // 2, 100 * SS


    def iso(x, y, z=0.0):
        return (CX + (x - y) * S * math.cos(math.pi / 6), CY + (x + y) * S * 0.5 - z * S)


    def shade(c, f):
        return tuple(max(0, min(255, int(v * f))) for v in c)


    def block(d, x, y, w, l, h, color):
        p = lambda a, b, c: iso(a, b, c)
        top = [p(x, y, h), p(x + w, y, h), p(x + w, y + l, h), p(x, y + l, h)]
        left = [p(x, y + l, h), p(x + w, y + l, h), p(x + w, y + l, 0), p(x, y + l, 0)]
        right = [p(x + w, y, h), p(x + w, y + l, h), p(x + w, y + l, 0), p(x + w, y, 0)]
        d.polygon(left, fill=shade(color, 0.45))
        d.polygon(right, fill=shade(color, 0.65))
        d.polygon(top, fill=shade(color, 0.95), outline=shade(color, 1.25))


    # nodes: name, (x, y), kind
    NODES = {"sup": ("Suppliers", (0, 0)), "port": ("Port", (5, 0)), "dc": ("DC hub", (5, 5)),
             "dc2": ("Regional DC", (5, 10)), "dealer": ("Dealers", (10, 5))}


    def node(d, key, frame):
        name, (x, y) = NODES[key]
        block(d, x - 1.2, y - 1.2, 2.4, 2.4, 0.25, (32, 60, 72))       # platform
        t = frame / FR * 2 * math.pi
        if key == "sup":      # factory: two halls + chimney
            block(d, x - 0.9, y - 0.8, 0.9, 1.6, 0.8, (20, 150, 140))
            block(d, x + 0.1, y - 0.8, 0.8, 1.6, 1.1, (24, 180, 168))
            block(d, x + 0.5, y + 0.3, 0.25, 0.25, 1.9, (90, 220, 210))
        elif key == "port":   # cranes + containers
            for i, c in enumerate([TEAL, MAG, VIOLET, TEAL]):
                block(d, x - 0.9 + (i % 2) * 0.75, y - 0.2 + (i // 2) * 0.6, 0.65, 0.45, 0.35 + 0.35 * (i // 2), shade(c, 0.8))
            block(d, x + 0.6, y - 0.9, 0.18, 0.18, 1.8, (120, 230, 220))
            block(d, x - 0.2, y - 0.9, 0.98, 0.18, 0.15 + 1.65, (60, 120, 140))
        elif key in ("dc", "dc2"):   # warehouse
            block(d, x - 0.9, y - 0.9, 1.8, 1.8, 0.9, (26, 170, 160) if key == "dc" else (110, 96, 220))
            for i in range(3):
                block(d, x - 0.8 + i * 0.55, y + 1.0, 0.4, 0.3, 0.3, shade(YEL, 0.85))
        else:                 # dealer store
            block(d, x - 0.8, y - 0.8, 1.6, 1.6, 1.3, (30, 190, 175))
            block(d, x - 0.8, y - 0.8, 1.6, 1.6, 1.45, shade(MAG, 0.9))
            block(d, x - 0.7, y - 0.7, 1.4, 1.4, 1.5, (30, 190, 175))
        lx, ly = iso(x + 1.4, y + 1.4, 0)
        d.text((lx, ly + 4 * SS), name, font=FONT, fill=(230, 232, 238), anchor="mt")
        # pulsing ring
        r = (0.55 + 0.15 * math.sin(t * 2)) * S


    # paths as polylines on the ground plane
    PATHS = [
        ([(1.3, 0), (3.7, 0)], TEAL, MAG, 1.0, 3),           # supplier -> port
        ([(5, 1.3), (5, 3.7)], MAG, TEAL, 1.0, 3),           # port -> DC hub
        ([(6.3, 5), (8.7, 5)], TEAL, VIOLET, 1.0, 3),        # DC -> dealers
        ([(5, 6.3), (5, 8.7)], MAG, YEL, 1.6, 3),            # express cross-ship (fast)
    ]


    def lerp(a, b, f):
        return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


    def along(pts, f):
        (x0, y0), (x1, y1) = pts
        return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f


    frames = []
    for fr in range(FR):
        base = Image.new("RGB", (W * SS, H * SS), BG)
        d = ImageDraw.Draw(base)
        # faint iso grid dots
        for gx in range(-4, 16):
            for gy in range(-4, 14):
                px, py = iso(gx, gy, 0)
                if 0 < px < W * SS and 0 < py < H * SS:
                    d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(40, 44, 56))
        glow = Image.new("RGB", base.size, (0, 0, 0))
        g = ImageDraw.Draw(glow)
        # paths with gradient
        for pts, c1, c2, speed, n in PATHS:
            steps = 40
            for i in range(steps):
                a, b = along(pts, i / steps), along(pts, (i + 1) / steps)
                col = lerp(c1, c2, i / steps)
                for dd in (d, g):
                    dd.line([iso(*a), iso(*b)], fill=col, width=7 * SS if dd is d else 12 * SS)
        for key in ["sup", "port", "dc2", "dc", "dealer"]:
            node(d, key, fr)
        # moving shipments
        for pts, c1, c2, speed, n in PATHS:
            for k in range(n):
                f = ((fr / FR) * speed + k / n) % 1.0
                px, py = iso(*along(pts, f), 0.25)
                col = lerp(c1, c2, f)
                for dd, r in ((g, 13 * SS), (d, 6 * SS)):
                    dd.ellipse([px - r, py - r, px + r, py + r], fill=col if dd is g else (255, 255, 255))
                d.ellipse([px - 4 * SS, py - 4 * SS, px + 4 * SS, py + 4 * SS], fill=col)
        # pulsing alert on the delayed supplier leg + a tag
        t = fr / FR * 2 * math.pi
        px, py = iso(2.5, 0, 0)
        rr = (10 + 5 * (0.5 + 0.5 * math.sin(t))) * SS
        d.ellipse([px - rr, py - rr * 0.55 - 34 * SS, px + rr, py + rr * 0.55 - 34 * SS], outline=YEL, width=2 * SS)
        d.text((px, py - 34 * SS), "!", font=FONT, fill=YEL, anchor="mm")
        d.text((px, py - 52 * SS), "late +15 d", font=FONTS, fill=YEL, anchor="mm")
        mx, my = iso(6.6, 7.6, 0)
        d.text((mx, my + 4 * SS), "express cross-ship", font=FONTS, fill=(240, 140, 230), anchor="mm")
        glow = glow.filter(ImageFilter.GaussianBlur(10 * SS))
        img = Image.blend(base, Image.composite(glow, base, Image.new("L", base.size, 0)), 0)
        img = Image.eval(Image.merge("RGB", [Image.eval(c, lambda v: v) for c in base.split()]), lambda v: v)
        from PIL import ImageChops
        img = ImageChops.add(base, glow.point(lambda v: int(v * 0.55)))
        frames.append(img.resize((W, H), Image.LANCZOS).convert("P", palette=Image.ADAPTIVE, colors=128))

    out = "images/supply_network_portrait.gif"
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=60, loop=0, optimize=True, disposal=2)
    import os; print(os.path.getsize(out))


if __name__ == "__main__":
    portrait() if "portrait" in sys.argv else wide()
