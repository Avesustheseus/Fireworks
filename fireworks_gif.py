"""
✨ fireworks.py — a tiny generative fireworks show ✨

Run me and watch: I launch rockets from a dark city skyline, each one
exploding into physics-driven sparks (gravity + drag + fade).
The finale paints a secret word in the sky. I also export the whole
show as a looping GIF so you can keep it.

Usage:
    python fireworks.py            # run the show, save fireworks.gif
    python fireworks.py "HELLO"    # custom finale word
"""

import math
import random
import sys
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- config
W, H = 480, 360
FRAMES = 150
SKYLINE_BASE = H - 40
random.seed()  # a fresh sky every run


def hsv(h, s, v):
    """h in [0,1), s/v in [0,1] -> (r,g,b) 0..255"""
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return int(r * 255), int(g * 255), int(b * 255)


# ---------------------------------------------------------------- skyline
def build_skyline():
    buildings, windows, x = [], [], 0
    while x < W:
        bw = random.randint(24, 52)
        bh = random.randint(25, 85)
        buildings.append((x, bw, bh))
        for wy in range(SKYLINE_BASE - bh + 8, SKYLINE_BASE - 4, 9):
            for wx in range(x + 5, x + bw - 6, 9):
                if random.random() < 0.5:
                    windows.append((wx, wy, random.random() * math.tau))
        x += bw + random.randint(2, 6)
    return buildings, windows


BUILDINGS, WINDOWS = build_skyline()


# ---------------------------------------------------------------- particles
class Rocket:
    def __init__(self, x, target_y, hue):
        self.x, self.y = float(x), float(H)
        self.vx = random.uniform(-0.3, 0.3)
        self.vy = -random.uniform(6.0, 7.5)
        self.target_y = target_y
        self.hue = hue
        self.trail = []

    def step(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.12  # gravity decelerates the climb
        return self.y <= self.target_y or self.vy >= -0.5


class Spark:
    def __init__(self, x, y, angle, speed, hue, life):
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(angle) * speed, math.sin(angle) * speed
        self.hue = hue
        self.life = self.max_life = life

    def step(self):
        self.vx *= 0.985
        self.vy = self.vy * 0.985 + 0.09  # drag + gravity
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        return self.life > 0


def explode(sparks, x, y, hue, count=70, power=1.0):
    for _ in range(count):
        a = random.uniform(0, 2 * math.pi)
        s = random.uniform(0.6, 3.4) * power
        sparks.append(Spark(x, y, a, s, hue + random.uniform(-0.05, 0.05),
                            random.randint(28, 55)))


def word_sparks(word, cx, cy, font_size=46):
    """Sample pixel positions of `word` and turn them into hanging sparks."""
    try:
        font = ImageFont.truetype("arialbd.ttf", font_size)
    except OSError:
        font = ImageFont.load_default()
    tmp = Image.new("L", (W, 120), 0)
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), word, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((W - tw) / 2 - bbox[0], (120 - th) / 2 - bbox[1]), word,
           fill=255, font=font)
    px = tmp.load()
    hue = random.random()
    for yy in range(0, 120, 3):
        for xx in range(0, W, 3):
            if px[xx, yy] > 128:
                s = Spark(cx + (xx - W / 2) * 0.4, cy, 0, 0,
                          hue + random.uniform(-0.04, 0.04),
                          random.randint(60, 90))
                s.tx, s.ty = xx, cy - 60 + yy  # target position in the sky
                pts_spark_word.append(s)
    return pts_spark_word


pts_spark_word = []


# ---------------------------------------------------------------- the show
def run_show(export_gif="fireworks.gif"):
    canvas = Image.new("RGB", (W, H), (8, 8, 20))
    frame_imgs = []
    rockets, sparks = [], []
    finale_word = sys.argv[1] if len(sys.argv) > 1 else "YESSS!"
    finale_done = False
    twinkle = 0

    for f in range(FRAMES):
        # --- sky fade (motion trails) ---
        canvas = Image.eval(canvas, lambda p: int(p * 0.82))
        d = ImageDraw.Draw(canvas)

        # --- spawn rockets ---
        if f % random.choice([18, 22, 26]) == 0 and not finale_done:
            rockets.append(Rocket(random.uniform(60, W - 60),
                                  random.uniform(60, 160), random.random()))
        if f == FRAMES - 60 and not finale_done:
            finale_done = True
            word_sparks(finale_word, W // 2, H // 2)

        # --- word sparks fly to their target and hang ---
        for s in pts_spark_word[:]:
            if hasattr(s, "tx"):
                s.x += (s.tx - s.x) * 0.12
                s.y += (s.ty - s.y) * 0.12
                s.vx = s.vy = 0
            else:
                s.step()
            fade = s.life / s.max_life
            r, g, b = hsv(s.hue, 0.7, min(1.0, fade + 0.2))
            d.ellipse([s.x - 1, s.y - 1, s.x + 1, s.y + 1], fill=(r, g, b))
            if s.life <= 0 and not hasattr(s, "tx"):
                pts_spark_word.remove(s)

        # --- rockets ---
        for rkt in rockets[:]:
            d.line(rkt.trail + [(rkt.x, rkt.y)],
                   fill=hsv(rkt.hue, 0.4, 0.9), width=1)
            d.point((rkt.x, rkt.y), fill=(255, 255, 220))
            if rkt.step():
                explode(sparks, rkt.x, rkt.y, rkt.hue)
                rockets.remove(rkt)

        # --- sparks ---
        for s in sparks[:]:
            if not s.step():
                sparks.remove(s)
                continue
            fade = s.life / s.max_life
            r, g, b = hsv(s.hue, 0.85, min(1.0, fade * 1.4))
            d.ellipse([s.x - 1, s.y - 1, s.x + 1, s.y + 1], fill=(r, g, b))

        # --- skyline: solid silhouettes + twinkling windows ---
        twinkle += 0.35
        d.rectangle([0, SKYLINE_BASE, W, H], fill=(4, 4, 10))
        for bx, bw, bh in BUILDINGS:
            d.rectangle([bx, SKYLINE_BASE - bh, bx + bw, SKYLINE_BASE + 2],
                        fill=(10, 10, 22))
        for wx, wy, ph in WINDOWS:
            if math.sin(twinkle + ph) > -0.4:
                d.rectangle([wx, wy, wx + 2, wy + 3], fill=(255, 214, 130))

        frame_imgs.append(canvas.copy())

    if export_gif:
        frames = [im.convert("P", palette=Image.ADAPTIVE) for im in frame_imgs]
        frames[0].save(export_gif, save_all=True, append_images=frames[1:],
                       duration=55, loop=0, optimize=True)
        print(f"Saved show as {export_gif} ({FRAMES} frames, {W}x{H})")
    return frame_imgs


if __name__ == "__main__":
    run_show()
