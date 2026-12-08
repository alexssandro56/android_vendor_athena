#!/usr/bin/env python3
#
# SPDX-FileCopyrightText: The ATHENA Project
# SPDX-License-Identifier: Apache-2.0
#
"""ATHENA's boot animation: the cat from art/boot-cat.png, "athenaOS" and "onyx" (Pillow).

    python3 vendor/athena/tools/generate_athena_bootanimation.py

Writes vendor/athena/bootanimation/bootanimation.zip and bootanimation-dark.zip (the same
animation; it is dark) and art/boot.png. 1080x2160 at 30 fps: an intro, a loop while the
phone boots, and a fade out. Takes a few minutes. The outputs are committed.
"""
import io, math, os, random, sys, zipfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "art", "boot-cat.png")
OUT = [os.path.join(ROOT, "bootanimation", n) for n in ("bootanimation.zip", "bootanimation-dark.zip")]
W, H, FPS = 1080, 2160, 30
BG = (3, 8, 16)
GREEN = (38, 196, 56)
BLUE = (30, 80, 230)
GOLD = (214, 166, 48)
SILVER = (220, 224, 230)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
CX, CY = W // 2, 1060

def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def ph(t, a, b):
    return ease((t - a) / (b - a))

# ---- static layers
def background():
    rnd = random.Random(7)
    img = Image.new("RGB", (W, H), BG)
    noise = Image.effect_noise((W // 4, H // 4), 18).resize((W, H), Image.BICUBIC)
    tint = Image.new("RGB", (W, H), (10, 22, 44))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([CX - 520, CY - 620, CX + 520, CY + 620], fill=60)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    img = Image.composite(Image.new("RGB", (W, H), (12, 30, 60)), img, glow)
    return img.convert("RGBA")

def brush_text(text, size, fill, shade):
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = f.getbbox(text)
    pad = size // 3
    w, h = r - l + 2 * pad, b - t + 2 * pad
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), text, font=f, fill=255)
    # dry-brush texture: streaks across the letters
    rnd = random.Random(size)
    streak = Image.new("L", (w, h), 255)
    sd = ImageDraw.Draw(streak)
    for _ in range(int(h * 0.9)):
        y = rnd.randrange(h); x = rnd.randrange(-w // 2, w)
        sd.line([(x, y), (x + rnd.randrange(w // 6, w // 2), y - rnd.randrange(0, 6))], fill=rnd.randrange(120, 210), width=1)
    m = ImageChops.multiply(m, streak)
    col = Image.new("RGBA", (w, h), fill + (255,))
    grad = Image.linear_gradient("L").resize((w, h))
    col = Image.composite(Image.new("RGBA", (w, h), shade + (255,)), col, grad.point(lambda v: v // 2))
    col.putalpha(m)
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sa = m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 3 // 4)
    shadow.putalpha(sa)
    out = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    out.alpha_composite(shadow, (8, 8)); out.alpha_composite(col, (0, 0))
    return out

def stroke(w, h, color, thick, seed):
    """A tapered brush underline."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img); rnd = random.Random(seed)
    pts_top, pts_bot = [], []
    for i in range(41):
        t = i / 40; x = t * w
        y = h / 2 - math.sin(t * math.pi) * h * 0.25
        th = thick * math.sin(math.pi * min(1, t * 1.2)) ** 0.6 + 1
        pts_top.append((x, y - th / 2)); pts_bot.append((x, y + th / 2))
    d.polygon(pts_top + pts_bot[::-1], fill=color + (255,))
    return img

def crown(size):
    s = size; img = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    w = max(3, s // 16)
    base = [(s * .12, s * .78), (s * .88, s * .78)]
    pts = [(s * .14, s * .76), (s * .10, s * .32), (s * .32, s * .55), (s * .5, s * .22), (s * .68, s * .55), (s * .90, s * .32), (s * .86, s * .76)]
    d.line(pts, fill=GOLD + (255,), width=w, joint="curve")
    d.line(base, fill=GOLD + (255,), width=w)
    for (x, y) in [(s * .10, s * .26), (s * .5, s * .16), (s * .90, s * .26)]:
        r = s * .055; d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (255,))
    return img

def arcs(angle, reveal=1.0):
    """Two green and two blue brush arcs around the centre, rotated by angle."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rx, ry = 470, 600
    specs = [(GREEN, -60, 70, 16), (BLUE, 120, 70, 12), (BLUE, 175, 40, 8), (GREEN, 355, 40, 9)]
    for color, start, span, thick in specs:
        span *= reveal
        n = 60
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            a0 = math.radians(start + angle + span * t0); a1 = math.radians(start + angle + span * t1)
            th = max(1, thick * math.sin(math.pi * (t0 + t1) / 2))
            d.line([(CX + rx * math.cos(a0), CY + ry * math.sin(a0)), (CX + rx * math.cos(a1), CY + ry * math.sin(a1))],
                   fill=color + (230,), width=int(th))
    glow = img.filter(ImageFilter.GaussianBlur(10))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(glow); out.alpha_composite(glow); out.alpha_composite(img)
    return out

BGI = background()
cat = Image.open(ART).convert("RGBA")
CAT_W = 820
cat = cat.resize((CAT_W, int(cat.height * CAT_W / cat.width)), Image.LANCZOS)
CAT_POS = ((W - cat.width) // 2 + 20, 700)
TOP = brush_text("athenaOS", 190, SILVER, (150, 156, 168))
BOT = brush_text("onyx", 230, GREEN, (20, 120, 40))
UL1 = stroke(560, 50, GREEN, 22, 1)
UL2 = stroke(520, 40, BLUE, 16, 2)
UL3 = stroke(360, 30, BLUE, 8, 3)
CROWN = crown(170)
TOP_POS = ((W - TOP.width) // 2, 400)
BOT_POS = ((W - BOT.width) // 2 - 10, 1440)

def faded(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a))); return im

def wipe(im, t):
    """Reveal a stroke left to right."""
    if t >= 1: return im
    im = im.copy(); m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rectangle([0, 0, int(im.width * t), im.height], fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), m)); return im

def frame(t_intro, angle, glow=0.0, fade=1.0):
    t = t_intro
    img = BGI.copy()
    img.alpha_composite(arcs(angle, ph(t, 0.0, 0.5)))
    # cat: fade and rise
    a = ph(t, 0.15, 0.55)
    if a > 0:
        img.alpha_composite(faded(cat, a), (CAT_POS[0], CAT_POS[1] + int(40 * (1 - a))))
    # athenaOS slides from the left, onyx from the right
    a = ph(t, 0.35, 0.7)
    if a > 0:
        img.alpha_composite(faded(TOP, a), (TOP_POS[0] - int(120 * (1 - a)), TOP_POS[1]))
    a = ph(t, 0.5, 0.85)
    if a > 0:
        img.alpha_composite(faded(BOT, a), (BOT_POS[0] + int(120 * (1 - a)), BOT_POS[1]))
    w = ph(t, 0.6, 0.9)
    if w > 0:
        img.alpha_composite(wipe(UL1, w), ((W - UL1.width) // 2, TOP_POS[1] + TOP.height - 30))
        img.alpha_composite(wipe(UL2, w), ((W - UL2.width) // 2, BOT_POS[1] + BOT.height - 70))
        img.alpha_composite(wipe(UL3, w), ((W - UL3.width) // 2 + 20, BOT_POS[1] + BOT.height - 28))
    a = ph(t, 0.75, 1.0)
    if a > 0:
        c = faded(CROWN, a)
        if glow > 0:
            g = CROWN.filter(ImageFilter.GaussianBlur(12)); g = faded(g, glow)
            img.alpha_composite(g, ((W - CROWN.width) // 2, TOP_POS[1] - 150))
        img.alpha_composite(c, ((W - CROWN.width) // 2, TOP_POS[1] - 150 - int(60 * (1 - a))))
    if fade < 1:
        img.alpha_composite(Image.new("RGBA", (W, H), BG + (int(255 * (1 - fade)),)))
    return img.convert("RGB")

def png(img):
    # 256 colours keep the zip small; the art has no wide gradients that would band
    b = io.BytesIO()
    img.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(b, "PNG", compress_level=9)
    return b.getvalue()

def render(job):
    kind, i, n = job
    if kind == 0:
        t = i / (n - 1); return png(frame(t, -40 * (1 - ease(t))))
    if kind == 1:
        u = i / n; return png(frame(1.0, LOOP_DEG * u, glow=0.5 + 0.5 * math.sin(2 * math.pi * u)))
    u = i / (n - 1); return png(frame(1.0, 0, fade=1 - ease(u)))

LOOP_DEG = 180  # the arcs look the same after half a turn

if __name__ == "__main__":
    from multiprocessing import Pool
    counts = {"part0": 54, "part1": 60, "part2": 15}
    jobs = [(k, i, n) for k, (p, n) in enumerate(counts.items()) for i in range(n)]
    with Pool() as pool:
        frames = pool.map(render, jobs)
    desc = f"{W} {H} {FPS}\nc 1 0 part0\nc 0 0 part1\nc 1 0 part2\n"
    frame(1.0, 0, glow=1.0).resize((540, 1080), Image.LANCZOS).save(os.path.join(ROOT, "art", "boot.png"))
    names = [f"{p}/athena_{i:03d}.png" for p, n in counts.items() for i in range(n)]
    for path in OUT:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
            z.writestr("desc.txt", desc)
            for k, v in zip(names, frames): z.writestr(k, v)
        print("wrote", path, os.path.getsize(path) // 1024, "KiB")
