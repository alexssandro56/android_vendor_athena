#!/usr/bin/env python3
#
# SPDX-FileCopyrightText: The ATHENA Project
# SPDX-License-Identifier: Apache-2.0
#
"""Draw ATHENA's boot animations and default wallpaper (Pillow only).

The mark is Athena's owl inside the Aegis shield: a shield outline, the owl's brow
as a V, two eye rings and pupils. Run from anywhere:

    python3 vendor/athena/tools/generate_athena_art.py

It rewrites vendor/athena/bootanimation/bootanimation{,-dark}.zip and
vendor/athena/overlay/AthenaFrameworkOverlay/res/drawable-nodpi/default_wallpaper.png.
The outputs are committed; nothing here runs at build time.
"""

import io
import math
import os
import random
import zipfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Palette
NIGHT = (7, 9, 22)
INDIGO = (24, 31, 74)
GOLD = (226, 184, 92)
GOLD_LIGHT = (255, 226, 160)
IVORY = (246, 241, 230)
INK = (28, 36, 82)

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/inter/Inter-Light.otf",
    "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-ExtraLight.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# ---------------------------------------------------------------- geometry
# The mark lives in a 1000x1000 box.

def _bezier(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in (i / n for i in range(n + 1))]


def shield_path():
    pts = []
    pts += _bezier((500, 110), (650, 190), (810, 190))
    pts += _bezier((810, 190), (840, 560), (500, 900))[1:]
    pts += _bezier((500, 900), (160, 560), (190, 190))[1:]
    pts += _bezier((190, 190), (350, 190), (500, 110))[1:]
    return pts


BROW = [(270, 330), (500, 450), (730, 330)]
EYES = [(375, 500), (625, 500)]
EYE_R = 92
PUPIL_R = 34
BEAK = [(500, 590), (528, 640), (500, 700), (472, 640)]


def partial(path, frac):
    """The first `frac` (0..1) of a polyline, by length."""
    if frac <= 0:
        return []
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]
    total = sum(seg)
    want = total * min(frac, 1.0)
    out = [path[0]]
    for (a, b), d in zip(zip(path, path[1:]), seg):
        if want >= d:
            out.append(b)
            want -= d
        else:
            t = want / d if d else 0
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            break
    return out


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def phase(t, start, end):
    return ease((t - start) / (end - start))


# ---------------------------------------------------------------- the mark

def draw_mark(size, color, progress=1.0, glow=0.0, ss=2):
    """The mark on a transparent square of `size` px. progress 0..1 animates it in."""
    s = size * ss
    k = s / 1000.0
    layer = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    w = max(2, int(16 * k))

    def P(p):
        return (p[0] * k, p[1] * k)

    sh = partial(shield_path(), phase(progress, 0.0, 0.55))
    if len(sh) > 1:
        d.line([P(p) for p in sh], fill=color + (255,), width=w, joint="curve")

    br = partial(BROW, phase(progress, 0.35, 0.7))
    if len(br) > 1:
        d.line([P(p) for p in br], fill=color + (255,), width=w, joint="curve")

    er = phase(progress, 0.55, 0.85)
    if er > 0:
        for c in EYES:
            r = EYE_R * er
            d.ellipse([P((c[0] - r, c[1] - r)), P((c[0] + r, c[1] + r))], outline=color + (255,), width=w)

    pa = phase(progress, 0.8, 1.0)
    if pa > 0:
        a = int(255 * pa)
        for c in EYES:
            r = PUPIL_R
            d.ellipse([P((c[0] - r, c[1] - r)), P((c[0] + r, c[1] + r))], fill=color + (a,))
        d.polygon([P(p) for p in BEAK], fill=color + (a,))

    layer = layer.resize((size, size), Image.LANCZOS)

    if glow > 0:
        halo = layer.filter(ImageFilter.GaussianBlur(size / 40))
        alpha = halo.getchannel("A").point(lambda v: int(v * glow))
        halo.putalpha(alpha)
        out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        out.alpha_composite(halo)
        out.alpha_composite(layer)
        layer = out
    return layer


def draw_wordmark(text, size, color, alpha=1.0, tracking=0.42):
    f = font(size)
    letters = list(text)
    widths = [f.getbbox(ch)[2] - f.getbbox(ch)[0] for ch in letters]
    gap = int(size * tracking)
    total = sum(widths) + gap * (len(letters) - 1)
    h = int(size * 1.4)
    img = Image.new("RGBA", (total + 4, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 0
    for ch, cw in zip(letters, widths):
        d.text((x - f.getbbox(ch)[0], 0), ch, font=f, fill=color + (int(255 * alpha),))
        x += cw + gap
    return img


# ---------------------------------------------------------------- boot animation

W, H, FPS = 1080, 2160, 60
MARK = 520
MARK_Y = 760
WORD_Y = 1360


def frame(bg, fg, progress, glow, word_alpha, fade=1.0, sweep=None):
    img = Image.new("RGBA", (W, H), bg + (255,))
    mark = draw_mark(MARK, fg, progress, glow)
    if sweep is not None:
        # a soft band of light crossing the mark
        band = Image.new("L", (MARK, MARK), 0)
        bd = ImageDraw.Draw(band)
        x = int(-MARK * 0.4 + sweep * MARK * 1.8)
        bd.polygon([(x, 0), (x + MARK // 6, 0), (x + MARK // 6 - MARK // 3, MARK), (x - MARK // 3, MARK)], fill=150)
        band = band.filter(ImageFilter.GaussianBlur(MARK / 25))
        shine = Image.new("RGBA", (MARK, MARK), GOLD_LIGHT + (0,))
        shine.putalpha(ImageChops.multiply(band, mark.getchannel("A")))
        mark.alpha_composite(shine)
    img.alpha_composite(mark, ((W - MARK) // 2, MARK_Y))
    if word_alpha > 0:
        word = draw_wordmark("ATHENA", 64, fg, word_alpha)
        img.alpha_composite(word, ((W - word.width) // 2, WORD_Y))
    if fade < 1.0:
        black = Image.new("RGBA", (W, H), bg + (int(255 * (1 - fade)),))
        img.alpha_composite(black)
    return img.convert("RGB")


def png_bytes(img):
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def bootanimation(path, bg, fg):
    intro, loop, outro = 96, 90, 24
    parts = {"part0": [], "part1": [], "part2": []}
    for i in range(intro):
        t = i / (intro - 1)
        parts["part0"].append(frame(bg, fg, t, 0.6 * phase(t, 0.8, 1.0), phase(t, 0.7, 1.0)))
    for i in range(loop):
        t = i / loop
        glow = 0.6 + 0.35 * math.sin(2 * math.pi * t)
        sweep = t * 1.6 if t < 0.62 else None
        parts["part1"].append(frame(bg, fg, 1.0, glow, 1.0, sweep=sweep))
    for i in range(outro):
        t = i / (outro - 1)
        parts["part2"].append(frame(bg, fg, 1.0, 0.6, 1.0, fade=1 - ease(t)))

    desc = f"{W} {H} {FPS}\nc 1 0 part0\nc 0 0 part1\nc 1 0 part2\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        z.writestr("desc.txt", desc)
        for part, frames in parts.items():
            for n, img in enumerate(frames):
                z.writestr(f"{part}/athena_{n:03d}.png", png_bytes(img))
    print("wrote", path)


# ---------------------------------------------------------------- wallpaper

def wallpaper(path, w=1440, h=3200):
    rnd = random.Random(1717)
    # vertical night gradient with a warm glow behind the mark
    grad = Image.linear_gradient("L").resize((w, h))
    img = Image.composite(Image.new("RGB", (w, h), NIGHT), Image.new("RGB", (w, h), INDIGO), grad)
    glow = Image.new("L", (w, h), 0)
    gd = ImageDraw.Draw(glow)
    cx, cy = w // 2, int(h * 0.42)
    gd.ellipse([cx - w * 0.75, cy - w * 0.75, cx + w * 0.75, cy + w * 0.75], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(w / 5))
    img = Image.composite(Image.new("RGB", (w, h), (92, 70, 40)), img, glow)
    img = img.convert("RGBA")

    # stars
    stars = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)
    for _ in range(260):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.9))
        r = rnd.choice([1, 1, 1, 2, 2, 3])
        a = rnd.randrange(60, 200)
        sd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 210, a))
    img.alpha_composite(stars)

    # the mark, glowing over the warm light
    small = draw_mark(int(w * 0.34), GOLD, 1.0, 0.7)
    img.alpha_composite(small, ((w - small.width) // 2, int(h * 0.42) - small.height // 2))

    # light dithering so the gradient does not band
    noise = Image.effect_noise((w, h), 6).convert("RGBA")
    noise.putalpha(10)
    img.alpha_composite(noise)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.convert("RGB").save(path, "PNG", optimize=True)
    print("wrote", path)


def main():
    bootanimation(os.path.join(ROOT, "bootanimation", "bootanimation.zip"), IVORY, INK)
    bootanimation(os.path.join(ROOT, "bootanimation", "bootanimation-dark.zip"), (0, 0, 0), GOLD)
    wallpaper(os.path.join(ROOT, "overlay", "AthenaFrameworkOverlay", "res", "drawable-nodpi", "default_wallpaper.png"))
    # previews for the README
    prev = os.path.join(ROOT, "art")
    os.makedirs(prev, exist_ok=True)
    frame((0, 0, 0), GOLD, 1.0, 0.8, 1.0).resize((540, 1080)).save(os.path.join(prev, "boot-dark.png"))
    frame(IVORY, INK, 1.0, 0.3, 1.0).resize((540, 1080)).save(os.path.join(prev, "boot-light.png"))
    Image.open(os.path.join(ROOT, "overlay", "AthenaFrameworkOverlay", "res", "drawable-nodpi",
                            "default_wallpaper.png")).resize((540, 1200)).save(os.path.join(prev, "wallpaper.png"))
    logo = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    logo.alpha_composite(draw_mark(512, GOLD, 1.0, 0.0))
    logo.save(os.path.join(prev, "logo.png"))


if __name__ == "__main__":
    main()
