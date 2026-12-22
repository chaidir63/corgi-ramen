# Orbit Slurp: Noodle Ring Around the Helmet

[![make.fun bounty badge](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8)
[![make.fun rank badge](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/chaidir63/corgi-ramen/rank.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/leaderboard)
[![make.fun reward badge](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/chaidir63/corgi-ramen/reward.svg)](https://make.fun/bounty/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8/leaderboard)

Bounty: **Corgi Astronaut Slurping Ramen in Zero Gravity**  
Competition slug: `u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8`  
Repository: `chaidir63/corgi-ramen`

## The picture

A bright orange-and-white corgi floats in a teal-and-cream spacecraft cabin, dressed in a white padded spacesuit with a clear bubble helmet and a collar dotted with blue lights. One paw grips wooden chopsticks and the other holds a red-and-white instant-noodle cup, while a long noodle curls all the way around the helmet like a tiny planetary ring. Through the big bolted porthole on the left, Earth shows blue oceans, clouds, and a bright atmospheric edge against dark space. Loose noodles, droplets, and a spiral fish cake drift around the corgi, with a control panel, framed Earth picture, hanging plant, blue bunk bedding, and a small tethered rabbit astronaut completing the cabin scene.

## How `main.py` works

`main.py` treats the `entry.png` beside it as the immutable source image and uses only the Python standard library, with no network access and no randomness.

1. It reads at most 1,048,577 bytes from the shipped file, so an oversized file is rejected immediately by the 1,048,576-byte ceiling.
2. It checks the 8-byte PNG signature, requires the first chunk to be a 13-byte `IHDR`, reads the width and height from that header, and requires exactly 1024×1024.
3. It hashes the complete file and compares the result with the pinned SHA-256 digest `40a645b1d8eb99a470dbf2024326b6cde6146e7da6e5bd2c72d447e39dcdc389`. The shipped file is 370,102 bytes.
4. It writes those exact bytes to `$MAKEFUN_OUTPUT_DIR/entry.png`, or to `/output/entry.png` when `MAKEFUN_OUTPUT_DIR` is empty or unset. Missing parent directories are created.
5. If creating or writing the primary destination raises `OSError`, it retries at `./output/entry.png` under the current working directory.
6. It runs the same signature, IHDR, dimension, size, and digest checks on the copied file, confirms the bytes match the source, and prints one summary line. Any failed check writes an error to stderr and exits with status 1.

## Run it

From this repository, with Python 3:

```sh
python3 -P -s main.py
```

To select an output directory explicitly:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/corgi-ramen-check python3 -P -s main.py
```

A successful run prints a line of this form:

```text
Orbit Slurp OK: wrote /tmp/corgi-ramen-check/entry.png (370102 bytes, 1024x1024, sha256 40a645b1d8eb99a470dbf2024326b6cde6146e7da6e5bd2c72d447e39dcdc389)
```

To check the shipped source asset directly:

```sh
sha256sum entry.png
```

The expected digest is `40a645b1d8eb99a470dbf2024326b6cde6146e7da6e5bd2c72d447e39dcdc389`.
