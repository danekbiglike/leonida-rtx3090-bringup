"""Rank command-list groups by their smallest measured time share across full escort runs."""
import csv
import json
from pathlib import Path
import sys


def rank(folders, destination):
    runs = {}
    for name, folder in folders.items():
        summary = json.loads((folder / "title-list-summary.json").read_text())
        if summary["invalid"] or summary["skips"] or not summary["completed_samples"]:
            raise ValueError(f"Incomplete GPU timestamps for {name}")
        runs[name] = {group["signature"]: group for group in summary["groups"]}
    shared = set.intersection(*(set(rows) for rows in runs.values()))
    ranking = []
    for key in shared:
        groups = [rows[key] for rows in runs.values()]
        if min(g["samples"] for g in groups) < 5:
            continue
        if len({g["pipeline_names"] for g in groups}) != 1:
            raise ValueError("Signature collision across runs")
        shares = [g["percent_of_sampled_gpu_time"] for g in groups]
        ranking.append((min(shares), key, groups[0]["pipeline_names"], shares))
    ranking.sort(reverse=True)
    with destination.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("signature", "pipeline_names", "smallest_percent", *runs))
        for floor, key, count, shares in ranking:
            writer.writerow((key, count, floor, *shares))
    return ranking


if __name__ == "__main__":
    out = Path(sys.argv[1])
    folders = {Path(item).name.removesuffix("-report"): Path(item) for item in sys.argv[2:]}
    for floor, key, count, values in rank(folders, out)[:5]:
        print(key, count, floor, values)
