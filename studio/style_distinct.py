#!/usr/bin/env python3
"""Count distinct looks among rendered style frames: RGB at 96x54, mean abs diff >= 6 (0-255) between any pair.
Usage: python3 studio/style_distinct.py <frames dir> [--thr 6]. Greedy clustering; prints the groups of look-alikes."""
import argparse
import glob
from pathlib import Path

import numpy as np
from PIL import Image


def clusters(frames, thr=6.0):
    names = sorted(n for n in (Path(f).stem for f in glob.glob(str(Path(frames) / "*.png"))) if "__" in n and not n.startswith("_"))
    arr = np.stack([np.asarray(Image.open(Path(frames) / f"{n}.png").convert("RGB").resize((96, 54), Image.BOX), np.float32)
                    for n in names])
    flat = arr.reshape(len(names), -1)
    parent = list(range(len(names)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(names)):
        d = np.abs(flat[i + 1:] - flat[i]).mean(1)
        for j in np.nonzero(d < thr)[0]:
            parent[find(i)] = find(i + 1 + int(j))
    groups = {}
    for i, n in enumerate(names):
        groups.setdefault(find(i), []).append(n)
    return sorted(groups.values(), key=len, reverse=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames")
    ap.add_argument("--thr", type=float, default=6.0)
    a = ap.parse_args()
    g = clusters(a.frames, a.thr)
    print(f"{len(g)} distinct looks of {sum(map(len, g))}")
    for x in g:
        if len(x) > 1:
            print(len(x), ", ".join(x))


if __name__ == "__main__":
    main()
