"""
🎆 TERMINAL FIREWORKS 🎆
A colorful, random fireworks show for your terminal.

Run:  python fun_fireworks.py
Quit: Ctrl+C

No dependencies — just the Python standard library!
"""

import os
import sys
import time
import random
import math

# Enable ANSI colors on Windows (Python 3.6+)
if os.name == "nt":
    os.system("")

COLORS = [
    "\033[91m",  # red
    "\033[92m",  # green
    "\033[93m",  # yellow
    "\033[94m",  # blue
    "\033[95m",  # magenta
    "\033[96m",  # cyan
    "\033[97m",  # white
]
RESET = "\033[0m"

SPARKS = ["✦", "✧", "*", "+", "•", "°"]


class Firework:
    def __init__(self, width, height):
        self.x = random.randint(5, width - 6)
        # Launch from the bottom toward a target y position
        self.target_y = random.randint(int(height * 0.1), int(height * 0.6))
        self.y = float(height - 1)
        self.speed = random.uniform(0.8, 1.6)
        self.color = random.choice(COLORS)
        self.exploded = False
        self.particles = []

    def step(self):
        if not self.exploded:
            self.y -= self.speed
            if self.y <= self.target_y:
                self.explode()
        else:
            for p in self.particles:
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["vy"] += 0.05   # gravity
                p["life"] -= 1

    def explode(self):
        self.exploded = True
        count = random.randint(24, 48)
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(0.5, 2.2)
            self.particles.append({
                "x": self.x,
                "y": self.y,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed * 0.6,
                "life": random.randint(12, 30),
            })

    def draw(self, grid):
        h, w = len(grid), len(grid[0])
        if not self.exploded:
            # Rocket trail
            y = int(self.y)
            if 0 <= y < h and 0 <= self.x < w:
                grid[y][self.x] = (self.color + "↑" + RESET, True)
        else:
            for p in self.particles:
                if p["life"] > 0:
                    px, py = int(round(p["x"])), int(round(p["y"]))
                    if 0 <= py < h and 0 <= px < w:
                        spark = random.choice(SPARKS)
                        grid[py][px] = (self.color + spark + RESET, False)


def main():
    # Terminal size with a sane fallback
    try:
        width, height = os.get_terminal_size()
    except OSError:
        width, height = 80, 24
    width = min(width, 120)

    print("\033[2J\033[H", end="")  # clear screen
    print(f"{random.choice(COLORS)}🎆 Terminal Fireworks — press Ctrl+C to exit{RESET}")

    fireworks = []
    frame = 0
    next_launch = 0

    try:
        while True:
            grid = [[[" ", False] for _ in range(width)] for _ in range(height)]

            # Randomly launch new rockets
            if frame > next_launch and len(fireworks) < 8:
                fireworks.append(Firework(width, height))
                next_launch = frame + random.randint(5, 20)

            for fw in fireworks:
                fw.step()
                fw.draw(grid)

            # Remove finished fireworks
            fireworks = [fw for fw in fireworks if not (fw.exploded and all(p["life"] <= 0 for p in fw.particles))]

            # Render grid — bright cells overwrite everything else
            out_lines = []
            for row in grid:
                line_chars = "".join(cell[0] for cell in row)
                has_bright = any(cell[1] for cell in row)
                if has_bright:
                    line_chars = "".join(
                        cell[0] if cell[1] else " "
                        for cell in row
                    )
                out_lines.append(line_chars.rstrip())

            print("\033[H" + "\n".join(out_lines), end="")
            sys.stdout.flush()

            frame += 1
            time.sleep(0.05)

    except KeyboardInterrupt:
        print(f"\n{random.choice(COLORS)}✨ Boom! Thanks for watching! ✨{RESET}")


if __name__ == "__main__":
    main()