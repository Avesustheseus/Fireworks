"""
fireworks.py — a tiny generative-art piece: glowing particle fireworks.

Simulates rockets, explosions, gravity, air drag and fading light trails,
accumulates every frame into one image, then adds a bloom pass and saves
a PNG.

Usage:
    python fireworks.py [width] [height] [seed] [output.png]
"""

import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

# ----------------------------------------------------------------- config
W, H = 1200, 800
FRAMES = 900          # total simulation steps
ROUNDS = 14           # number of rockets launched
GRAVITY = 0.045       # px / frame^2
DRAG = 0.985          # velocity kept per frame
SEED = 7
# default output goes next to this script, no matter which folder you run from
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fireworks.png")

# color pairs each explosion interpolates between
PALETTES = [
    ((255, 214, 96), (255, 122, 40)),    # gold -> orange
    ((130, 205, 255), (96, 130, 255)),   # ice  -> blue
    ((255, 96, 168), (170, 96, 255)),    # pink -> violet
    ((140, 255, 178), (96, 255, 224)),   # mint -> teal
    ((255, 250, 210), (255, 176, 64)),   # white-gold -> amber
]


def lerp3(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def scale3(c, f):
    return tuple(int(v * f) for v in c)


class Rocket:
    def __init__(self, x, target_y, palette, rng):
        self.x = x
        self.y = H - 10
        self.vy = -(rng.uniform(9.0, 12.0))
        self.vx = rng.uniform(-0.4, 0.4)
        self.target_y = target_y
        self.palette = palette
        self.rng = rng
        self.dead = False

    def update(self):
        self.x += self.vx + math.sin(self.y * 0.05) * 0.3  # slight wobble
        self.y += self.vy
        self.vy += GRAVITY * 0.35
        if self.y <= self.target_y or self.vy >= -1.5:
            self.dead = True


def explode(rockets, rng):
    """Consume every rocket and return the burst particles it spawns."""
    new_particles = []
    while rockets:
        r = rockets.pop()
        pa, pb = r.palette
        n = rng.randint(90, 150)
        for _ in range(n):
            ang = rng.uniform(0, 2 * math.pi)
            spd = math.sqrt(rng.random()) * rng.uniform(3.2, 6.2)
            new_particles.append({
                "x": r.x, "y": r.y,
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "life": rng.uniform(45, 95),
                "age": 0.0,
                "color": lerp3(pa, pb, rng.random()),
                "flicker": rng.uniform(0, 2 * math.pi),
            })
    return new_particles


def render(rockets, particles, rng):
    """One simulation frame -> small RGB image of glowing points."""
    frame = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(frame)

    # rocket bodies + spark trails
    for r in rockets:
        d.point((r.x, r.y), fill=(255, 240, 200))
        for _ in range(2):
            d.point((r.x + rng.uniform(-1, 1), r.y + rng.uniform(0, 4)),
                    fill=(255, 160, 60))

    # burst particles
    for p in particles:
        frac = 1.0 - p["age"] / p["life"]
        if frac <= 0:
            continue
        tw = 0.6 + 0.4 * math.sin(p["age"] * 1.7 + p["flicker"])  # twinkle
        d.point((p["x"], p["y"]), fill=scale3(p["color"], frac * tw))
    return frame


def main():
    global W, H, SEED, OUT
    if len(sys.argv) > 1:
        W, H = int(sys.argv[1]), int(sys.argv[2])
    if len(sys.argv) > 3:
        SEED = int(sys.argv[3])
    if len(sys.argv) > 4:
        OUT = sys.argv[4]

    rng = random.Random(SEED)
    rockets, particles = [], []
    sky = Image.new("RGB", (W, H), (6, 7, 14))

    # faint stars
    sd = ImageDraw.Draw(sky)
    for _ in range(W * H // 4500):
        v = rng.randint(28, 80)
        sd.point((rng.uniform(0, W - 1), rng.uniform(0, H - 1)), fill=(v, v, v + 10))

    accum = sky.copy()
    launch_frames = sorted(rng.randint(30, FRAMES - 140) + i * (FRAMES - 160) // ROUNDS
                           for i in range(ROUNDS))
    launches = iter(launch_frames)
    next_launch = next(launches, FRAMES + 1)
    pending_rockets = []

    for f in range(FRAMES):
        if f == next_launch:
            pending_rockets.append(Rocket(
                rng.uniform(W * 0.12, W * 0.88),
                rng.uniform(H * 0.12, H * 0.42),
                PALETTES[rng.randrange(len(PALETTES))], rng))
            try:
                next_launch = next(launches)
            except StopIteration:
                pass

        for r in pending_rockets:
            r.update()
        for r in list(pending_rockets):
            if r.dead:
                rockets.append(r)
        pending_rockets = [r for r in pending_rockets if not r.dead]

        # physics
        for p in particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vx"] *= DRAG
            p["vy"] = p["vy"] * DRAG + GRAVITY
            p["age"] += 1
        particles = [p for p in particles if p["age"] < p["life"] and p["y"] < H + 20]

        particles.extend(explode(rockets, rng))

        accum = ImageChops.add(accum, render(rockets, particles, rng))

    # bloom: screen-blend a blurred copy of the light
    glow = accum.filter(ImageFilter.GaussianBlur(6))
    out = ImageChops.screen(accum, glow)
    # gentle gamma lift so trails keep glowing
    out = out.point(lambda v: min(255, int(255 * (v / 255) ** 0.82)))
    out.save(OUT)
    print(f"saved {OUT} ({W}x{H})")


if __name__ == "__main__":
    main()