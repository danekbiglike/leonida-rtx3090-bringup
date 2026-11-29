"""Compare observed presents in draw-count bands shared by two photographed walks."""
import argparse
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path


def group(file):
    bands = defaultdict(list)
    with file.open(encoding="utf-8") as source:
        for row in csv.DictReader(source):
            bands[int(row["draw_calls"]) // 500].append(int(row["present_interval_us"]) / 1000)
    return bands


def compare(control, candidate):
    a, b = group(control), group(candidate)
    matched = []
    for band in sorted(a.keys() & b.keys()):
        weight = min(len(a[band]), len(b[band]))
        if weight >= 10:
            matched.append({"min_draws": band * 500, "max_draws": band * 500 + 499,
                            "control_frames": len(a[band]), "candidate_frames": len(b[band]),
                            "weight": weight, "control_mean_ms": statistics.mean(a[band]),
                            "candidate_mean_ms": statistics.mean(b[band])})
    count = sum(row["weight"] for row in matched)
    result = {"bands": matched, "matched_weight": count}
    for label, bands in [("control", a), ("candidate", b)]:
        result[label + "_observed_frames"] = sum(map(len, bands.values()))
        if count:
            result[label + "_weighted_mean_ms"] = sum(
                row[label + "_mean_ms"] * row["weight"] for row in matched) / count
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("control", "candidate", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(compare(args.control, args.candidate), indent=2) + "\n", encoding="utf-8")
