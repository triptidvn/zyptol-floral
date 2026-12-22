"""Draws the botanical illustrations used across the site as plain SVG files.

Run:  python design/render-scripts/botanicals.py
Writes static/images/botanicals.svg (one <symbol> per drawing, used with <use href="...#palm">),
static/images/garland.svg (a repeating floral border) and static/images/mandala.svg (line pattern for arches).

The drawings are generated from simple rules (a leaf is two curves, a flower is rings of petals) with a fixed
random seed, so they look hand-made but come out the same every time.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "static/images"
rnd = random.Random(7)
PTS = []  # leaf points drawn so far, for fitting a viewBox

LEAF = ["#2f6b3a", "#3f7f44", "#4f8f4a", "#5f9e52"]
LEAF_DARK = "#24502c"
MARIGOLD = ["#d9660b", "#e8800f", "#f29a16", "#f7b42c", "#fbc94c"]
LOTUS = ["#f7d3dc", "#f0b0c2", "#e68aa5", "#d86c8d"]
PLUM = "#4a1942"


def f(n):
    return f"{n:.1f}".rstrip("0").rstrip(".")


def leaf(x, y, angle, length, width, fill, vein=None, curl=0.0):
    """A pointed leaf from (x, y), pointing at `angle` degrees (0 = up)."""
    a = math.radians(angle)
    ux, uy = math.sin(a), -math.cos(a)          # along the leaf
    px, py = -uy, ux                            # across the leaf
    tx, ty = x + ux * length + px * curl * length, y + uy * length + py * curl * length
    m1 = (x + ux * length * .35 + px * width, y + uy * length * .35 + py * width)
    m2 = (x + ux * length * .35 - px * width, y + uy * length * .35 - py * width)
    c1 = (x + ux * length * .8 + px * width * .55 + px * curl * length * .6, y + uy * length * .8 + py * width * .55 + py * curl * length * .6)
    c2 = (x + ux * length * .8 - px * width * .55 + px * curl * length * .6, y + uy * length * .8 - py * width * .55 + py * curl * length * .6)
    d = (f"M{f(x)} {f(y)}C{f(m1[0])} {f(m1[1])} {f(c1[0])} {f(c1[1])} {f(tx)} {f(ty)}"
         f"C{f(c2[0])} {f(c2[1])} {f(m2[0])} {f(m2[1])} {f(x)} {f(y)}Z")
    PTS.extend([(x, y), (tx, ty)])
    out = f'<path d="{d}" fill="{fill}"/>'
    if vein:
        mx, my = x + ux * length * .55 + px * curl * length * .3, y + uy * length * .55 + py * curl * length * .3
        out += f'<path d="M{f(x)} {f(y)}Q{f(mx)} {f(my)} {f(tx)} {f(ty)}" fill="none" stroke="{vein}" stroke-width="{f(max(.6, width * .12))}" stroke-linecap="round" opacity=".55"/>'
    return out


def quad(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t ** 2 * c for a, b, c in zip(p0, p1, p2))


def quad_tangent(p0, p1, p2, t):
    return tuple(2 * (1 - t) * (b - a) + 2 * t * (c - b) for a, b, c in zip(p0, p1, p2))


def palm(p0=(40, 390), p1=(110, 120), p2=(380, 70), count=34, max_len=150, droop=.55, palette=LEAF):
    """A coconut palm frond: an arching midrib with long, drooping leaflets on both sides."""
    back, front = [], []
    for i in range(count):
        t = .06 + .92 * i / (count - 1)
        x, y = quad(p0, p1, p2, t)
        dx, dy = quad_tangent(p0, p1, p2, t)
        base = math.degrees(math.atan2(dx, -dy))
        size = math.sin(math.pi * min(1, t * 1.08)) ** .6 * max_len * (0.86 + rnd.random() * .2) + 14
        for side, bucket in ((-1, back), (1, front)):
            ang = base + side * (48 - 22 * t + rnd.uniform(-5, 5))
            ang += droop * .5 * (((180 - ang + 180) % 360) - 180)  # pull towards hanging straight down
            bucket.append(leaf(x, y, ang, size, 4.2 + size * .03, palette[rnd.randrange(len(palette))] if side > 0 else palette[0],
                               curl=side * .07 * droop))
    rib = (f'<path d="M{f(p0[0])} {f(p0[1])}Q{f(p1[0])} {f(p1[1])} {f(p2[0])} {f(p2[1])}" fill="none" stroke="{LEAF_DARK}" '
           f'stroke-width="3.2" stroke-linecap="round"/>')
    return "".join(back) + rib + "".join(front)


def sprig(n=7, length=150, colours=LEAF):
    """A thin branch with alternating leaves, used behind product bottles."""
    p0, p1, p2 = (60, 196), (48, 110), (70, 8)
    out = [f'<path d="M{f(p0[0])} {f(p0[1])}Q{f(p1[0])} {f(p1[1])} {f(p2[0])} {f(p2[1])}" fill="none" stroke="{LEAF_DARK}" stroke-width="2" stroke-linecap="round"/>']
    for i in range(n):
        t = .14 + .8 * i / (n - 1)
        x, y = quad(p0, p1, p2, t)
        side = -1 if i % 2 else 1
        size = (1 - t * .45) * length * .32
        out.append(leaf(x, y, side * (52 - t * 20), size, size * .26, colours[i % len(colours)], vein=LEAF_DARK, curl=-side * .06))
    out.append(leaf(70, 10, 8, 26, 7, colours[1], vein=LEAF_DARK))
    return "".join(out)


def petal_path(length, width, notch=0.0):
    """A petal in local space, base at 0,0, tip straight up."""
    L, w = length, width
    if notch:
        return (f"M0 0C{f(w)} {f(-L*.2)} {f(w*1.05)} {f(-L*.78)} {f(w*.45)} {f(-L)}Q0 {f(-L*(1-notch))} {f(-w*.45)} {f(-L)}"
                f"C{f(-w*1.05)} {f(-L*.78)} {f(-w)} {f(-L*.2)} 0 0Z")
    return f"M0 0C{f(w)} {f(-L*.25)} {f(w*.85)} {f(-L*.72)} 0 {f(-L)}C{f(-w*.85)} {f(-L*.72)} {f(-w)} {f(-L*.25)} 0 0Z"


def marigold(r=46, rings=5):
    """A round, ruffled marigold head seen from the front, centred on 0,0."""
    out = []
    for k in range(rings):
        frac = 1 - k / rings
        radius = r * frac
        n = int(10 + 16 * frac)
        length = radius * .62 + 4
        colour = MARIGOLD[k % len(MARIGOLD)]
        rot = rnd.uniform(0, 360 / n)
        for i in range(n):
            a = rot + 360 * i / n + rnd.uniform(-3, 3)
            dist = radius - length
            out.append(f'<path d="{petal_path(length, length * .42, notch=.16)}" fill="{colour}" stroke="#b9530a" stroke-width=".7" '
                       f'stroke-opacity=".45" transform="rotate({f(a)}) translate(0 {f(-max(dist, 0))})"/>')
    out.append(f'<circle r="{f(r*.16)}" fill="#c4600c"/>')
    for i in range(9):
        a = rnd.uniform(0, math.tau)
        d = rnd.uniform(0, r * .12)
        out.append(f'<circle cx="{f(math.cos(a)*d)}" cy="{f(math.sin(a)*d)}" r="1.3" fill="#8f3f06"/>')
    return "".join(out)


def lotus():
    """A lotus in bloom on a pad, about 220 x 170."""
    cx, cy = 110, 128
    out = [f'<ellipse cx="{cx}" cy="{cy+16}" rx="96" ry="18" fill="#4f8a49"/>',
           f'<path d="M{cx} {cy+16}L{cx+40} {cy+4}L{cx+44} {cy+18}Z" fill="#fbf5ea"/>',
           f'<ellipse cx="{cx}" cy="{cy+13}" rx="84" ry="12" fill="#5f9b55"/>']
    layers = [  # angle, length, width, colour
        [(-78, 74, 20, LOTUS[0]), (78, 74, 20, LOTUS[0]), (-56, 92, 24, LOTUS[0]), (56, 92, 24, LOTUS[0]), (-30, 104, 26, LOTUS[0]), (30, 104, 26, LOTUS[0])],
        [(-42, 96, 26, LOTUS[1]), (42, 96, 26, LOTUS[1]), (-14, 108, 26, LOTUS[1]), (14, 108, 26, LOTUS[1])],
        [(-62, 70, 24, LOTUS[2]), (62, 70, 24, LOTUS[2]), (-24, 88, 28, LOTUS[2]), (24, 88, 28, LOTUS[2]), (0, 100, 28, LOTUS[3])],
    ]
    for layer in layers:
        for a, L, w, c in layer:
            out.append(f'<g transform="translate({cx} {cy}) rotate({a})"><path d="{petal_path(L, w)}" fill="{c}" stroke="{PLUM}" '
                       f'stroke-opacity=".28" stroke-width="1"/><path d="M0 -4Q{f(w*.12)} {f(-L*.5)} 0 {f(-L*.9)}" fill="none" stroke="{PLUM}" '
                       f'stroke-opacity=".18" stroke-width="1"/></g>')
    return "".join(out)


def mogra():
    """A jasmine (mogra) sprig: small white star flowers, buds and leaves, about 160 x 160."""
    out = ['<path d="M20 150Q70 110 140 30" fill="none" stroke="#3d6b33" stroke-width="2.2" stroke-linecap="round"/>',
           '<path d="M70 108Q50 80 40 54M98 76Q118 62 136 70M96 82Q101 64 102 46M64 104Q57 88 59 72" fill="none" stroke="#3d6b33" '
           'stroke-width="1.8" stroke-linecap="round"/>']
    for x, y, a, L in ((46, 132, -70, 40), (62, 118, 40, 36), (88, 88, -60, 32), (112, 62, 50, 30)):
        out.append(leaf(x, y, a, L, 10, LEAF[(x // 10) % 4], vein=LEAF_DARK))
    for x, y, s in ((40, 52, 1), (138, 30, .9), (136, 70, .8)):
        out.append(f'<g transform="translate({x} {y}) scale({s})">')
        for i in range(5):
            out.append(f'<path d="{petal_path(16, 7)}" fill="#fffdf6" stroke="#d9cdb8" stroke-width=".9" transform="rotate({i*72+10})"/>')
        out.append('<circle r="3.2" fill="#e9cf6a"/></g>')
    for x, y, a in ((102, 48, 8), (59, 74, -10)):
        out.append(f'<g transform="translate({x} {y}) rotate({a})"><path d="M0 0C5 -4 5 -14 0 -20C-5 -14 -5 -4 0 0Z" fill="#fffaf2" '
                   f'stroke="#d9cdb8" stroke-width=".9"/><path d="M0 -14C2 -16 2 -18 0 -20C-2 -18 -2 -16 0 -14Z" fill="#f1c8d2"/></g>')
    return "".join(out)


def coconut():
    """Half a coconut, cut face towards the viewer, about 240 x 160."""
    # flat layers only: gradients inside a symbol used from another file do not show in every browser
    out = ['<path d="M12 72C14 128 64 156 120 156C176 156 226 128 228 72Z" fill="#6e3f20"/>',
           '<path d="M40 72C46 120 84 148 120 150C70 140 44 110 40 72Z" fill="#8a5532" opacity=".8"/>']
    drawn = 0
    while drawn < 70:
        x, y, L = rnd.uniform(24, 216), rnd.uniform(80, 150), rnd.uniform(6, 16)
        if y + L > 72 + 82 * math.sqrt(max(0, 1 - ((x - 120) / 106) ** 2)) - 4:
            continue  # would poke out of the shell
        drawn += 1
        out.append(f'<path d="M{f(x)} {f(y)}l{f(rnd.uniform(-3,3))} {f(L)}" stroke="{rnd.choice(["#4a2812", "#9c6440", "#6e3f20"])}" '
                   f'stroke-width="{f(rnd.uniform(.8,1.6))}" stroke-linecap="round" opacity=".7"/>')
    out += ['<ellipse cx="120" cy="72" rx="108" ry="40" fill="#3b2110"/>',
            '<ellipse cx="120" cy="72" rx="100" ry="35" fill="#fffbf3"/>',
            '<ellipse cx="120" cy="75" rx="84" ry="27" fill="#e6d6b8"/>',
            '<ellipse cx="120" cy="78" rx="76" ry="22" fill="#efe3cc"/>',
            '<ellipse cx="116" cy="82" rx="58" ry="15" fill="#f7efdf"/>',
            '<path d="M48 70Q120 52 192 70" fill="none" stroke="#fff" stroke-width="3" opacity=".7" stroke-linecap="round"/>']
    return "".join(out)


def peacock():
    """A single peacock feather, about 120 x 320, eye at the top."""
    out = []
    stem = ((60, 318), (52, 180), (62, 70))
    for i in range(70):
        t = .04 + .94 * i / 69
        x, y = quad(*stem, t)
        span = 26 + 40 * math.sin(math.pi * min(1, t * 1.15)) ** 1.4
        for side in (-1, 1):
            ang = side * (58 - 26 * t)
            a = math.radians(ang)
            ex, ey = x + math.sin(a) * span, y - math.cos(a) * span - 10 * t
            col = rnd.choice(["#2e7d5b", "#3f9a6a", "#6aa84f", "#2a8c88", "#8fb84a"])
            out.append(f'<path d="M{f(x)} {f(y)}Q{f(x + math.sin(a)*span*.5)} {f(y - 6)} {f(ex)} {f(ey)}" fill="none" stroke="{col}" '
                       f'stroke-width="1.5" opacity=".8" stroke-linecap="round"/>')
    out.append(f'<path d="M60 318Q52 180 62 70" fill="none" stroke="#7a6a3a" stroke-width="2" stroke-linecap="round"/>')
    for rx, ry, dy, c in ((30, 40, 0, "#3e8a4e"), (24, 33, 3, "#d9a62e"), (19, 26, 5, "#2a8c88"), (12, 17, 8, "#23408e"), (7, 9, 10, "#121e4a")):
        out.append(f'<ellipse cx="62" cy="{62+dy}" rx="{rx}" ry="{ry}" fill="{c}"/>')
    return "".join(out)


def mandala(size=600, rings=7):
    """Fine line pattern of concentric petal rings, for the inside of the arches."""
    c = size / 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" fill="none" stroke="{PLUM}" stroke-width="1">']
    for k in range(1, rings + 1):
        r = k * c / (rings + .4)
        n = 8 + 4 * k
        L = c / (rings + .4) * 1.05
        out.append(f'<circle cx="{c}" cy="{c}" r="{f(r)}" stroke-opacity=".5"/>')
        for i in range(n):
            a = 360 * i / n + (180 / n if k % 2 else 0)
            out.append(f'<path d="{petal_path(L, L * .32)}" transform="translate({c} {c}) rotate({f(a)}) translate(0 {f(-r)}) scale(1 -1)"/>')
    out.append("</svg>")
    return "".join(out)


def garland(w=160, h=44):
    """A repeating border: a vine with marigolds, leaves and jasmine buds."""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">',
           f'<path d="M0 {h/2}C{w*.25} {h*.12} {w*.25} {h*.88} {w/2} {h/2}S{w*.75} {h*.12} {w} {h/2}" fill="none" stroke="#3d6b33" stroke-width="1.6"/>']
    for x, y, a in ((18, 16, -60), (58, 30, 120), (98, 15, -50), (138, 30, 130)):
        out.append(leaf(x, y, a, 15, 4.5, LEAF[1], vein=None))
    for x, s in ((w * .25, .3), (w * .75, .24)):
        out.append(f'<g transform="translate({f(x)} {h/2}) scale({s})">{marigold(46, 4)}</g>')
    for x in (w * .5, 0, w):
        out.append(f'<g transform="translate({f(x)} {h/2})">' + "".join(
            f'<path d="{petal_path(7, 3.2)}" fill="#fffdf6" transform="rotate({i*72})"/>' for i in range(5)) + '<circle r="1.6" fill="#e9cf6a"/></g>')
    out.append("</svg>")
    return "".join(out)


def fitted(body_fn):
    """Draw, then return a viewBox that holds every leaf point with a small margin."""
    PTS.clear()
    body = body_fn()
    xs, ys = [p[0] for p in PTS], [p[1] for p in PTS]
    x0, y0 = min(xs) - 8, min(ys) - 8
    return f"{f(x0)} {f(y0)} {f(max(xs) - x0 + 8)} {f(max(ys) - y0 + 8)}", body


def main():
    symbols = {
        "palm": fitted(palm),
        "palm-b": fitted(lambda: palm(p0=(30, 400), p1=(150, 150), p2=(400, 120), count=30, max_len=130, droop=.7,
                                      palette=["#3a7444", "#4b8a4c", "#5c9a57", "#6ea862"])),
        "sprig": ("0 0 130 200", sprig()),
        "lotus": ("0 0 220 170", lotus()),
        "marigold": ("-50 -50 100 100", marigold()),
        "mogra": ("0 0 170 160", mogra()),
        "coconut": ("0 0 240 160", coconut()),
        "peacock": ("0 0 124 324", peacock()),
    }
    sprite = ['<svg xmlns="http://www.w3.org/2000/svg">']
    for name, (box, body) in symbols.items():
        sprite.append(f'<symbol id="{name}" viewBox="{box}">{body}</symbol>')
    sprite.append("</svg>")
    (OUT / "botanicals.svg").write_text("".join(sprite), encoding="utf-8")
    (OUT / "mandala.svg").write_text(mandala(), encoding="utf-8")
    (OUT / "garland.svg").write_text(garland(), encoding="utf-8")
    for name in ("botanicals.svg", "mandala.svg", "garland.svg"):
        print(name, (OUT / name).stat().st_size, "bytes")


if __name__ == "__main__":
    main()
