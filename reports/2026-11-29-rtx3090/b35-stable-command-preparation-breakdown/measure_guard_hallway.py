"""Measure native presents between two photographed landmarks in an existing VIctory trial."""
import argparse
import csv
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageStat


def thumbnail(path):
    with Image.open(path) as image:
        return image.convert("RGB").resize((32, 20)).crop((0, 1, 32, 20))


def distance(observed, reference):
    return sum(ImageStat.Stat(ImageChops.difference(observed, reference)).mean) / 3


def measure(trial, start_reference, end_reference):
    pictures = [(path, thumbnail(path)) for path in sorted((trial / "approach-views").glob("*.jpg"))
                if path.stem.isdecimal()]
    if len(pictures) < 2:
        raise ValueError("This trial needs timestamped approach images for both landmarks.")
    start_view, end_view = thumbnail(start_reference), thumbnail(end_reference)
    start, _ = min(pictures, key=lambda pair: distance(pair[1], start_view))
    later = [pair for pair in pictures if int(pair[0].stem) > int(start.stem)]
    if not later:
        raise ValueError("No captured image follows the closest starting view.")
    end, _ = min(later, key=lambda pair: distance(pair[1], end_view))
    start_us, end_us = int(start.stem) * 1000, int(end.stem) * 1000
    with (trial / "frame-times.csv").open(encoding="utf-8-sig", newline="") as file:
        frames = [(int(row["utc_us"]), int(row["present_interval_us"])) for row in csv.DictReader(file)
                  if start_us <= int(row["utc_us"]) < end_us]
    if not frames:
        raise ValueError("No recorded presents between the selected images.")
    intervals = sorted(interval for _, interval in frames)
    seconds = (end_us - start_us) / 1_000_000
    windows = [0] * int(seconds // 5)
    for stamp, _ in frames:
        index = (stamp - start_us) // 5_000_000
        if index < len(windows):
            windows[index] += 1
    return {"start_image": start.name, "end_image": end.name,
            "seconds": seconds, "presents": len(frames), "fps": len(frames) / seconds,
            "p95_ms": intervals[math.ceil(0.95 * len(frames)) - 1] / 1000,
            "five_second_fps": [count / 5 for count in windows]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, epilog="Inspect the selected image pair before comparing runs.")
    parser.add_argument("trial", type=Path)
    parser.add_argument("start_reference", type=Path)
    parser.add_argument("end_reference", type=Path)
    args = parser.parse_args()
    print(json.dumps(measure(args.trial, args.start_reference, args.end_reference), indent=2))
