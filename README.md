![Glowing fireworks over a dark sky](my-fireworks.png)

# Fireworks

A Python script that simulates fireworks and renders their glowing particle trails into a PNG.

## Run it

Open a terminal in the project folder and run these commands.

```sh
python -m pip install Pillow
python fireworks.py 1600 900 42 example.png
```

The arguments are width and height in pixels, a random seed, and the output filename. Change the seed to generate a different scene.

Run `python fireworks.py` to generate a 1200 × 800 image named `fireworks.png` next to the script.

## Terminal animation

Run this command from the project folder to watch a live fireworks show in your terminal.

```sh
python fun_fireworks.py
```

The terminal animation uses only the Python standard library. Press **Ctrl+C** to stop it.

## Animated GIF

Use the Pillow installation above and run this command from the project folder.

```sh
python fireworks_gif.py "Aves"
```

This writes `fireworks.gif` in the current folder. Replace `Aves` with your own finale message.

[Watch the example GIF](fireworks.gif).
