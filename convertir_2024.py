"""Convertit les CDF NDA en PNG en conservant les noms attendus par YOLO."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from cdflib import CDF
from PIL import Image


def convert(source, destination):
    cdf = CDF(source)
    epoch = cdf.varget("Epoch")
    minutes = (epoch - epoch[0]) / 60_000_000_000
    frequency = cdf.varget("Frequency")
    signal = cdf.varget("RR") + cdf.varget("LL")
    figure = plt.figure(figsize=(12, 5), dpi=100)
    try:
        axes = figure.add_axes((0, 0, 1, 1))
        axes.pcolormesh(minutes, frequency, signal.T, cmap="gray", shading="auto")
        axes.set_axis_off()
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(".tmp.png")
        figure.savefig(temporary, dpi=100)
        with Image.open(temporary) as image:
            image.verify()
        temporary.replace(destination)
    finally:
        plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    sources = sorted(p for p in args.source.rglob("*.cdf") if not p.name.startswith("."))
    if not sources:
        parser.error("Aucun CDF source")
    failures = []
    for index, source in enumerate(sources, 1):
        destination = args.destination / source.relative_to(args.source).with_suffix(".png")
        try:
            if destination.exists():
                with Image.open(destination) as image:
                    image.verify()
            else:
                convert(source, destination)
            print(f"{index}/{len(sources)} OK {source.name}", flush=True)
        except Exception as error:
            failures.append(source)
            print(f"{index}/{len(sources)} ERREUR {source.name}: {error}", flush=True)
    print(f"{len(sources) - len(failures)}/{len(sources)} PNG valides")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
