"""Align disk counters with native frame freezes. Use only fully bounded PDH intervals."""
import csv
import json
import statistics
import sys
from pathlib import Path


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def summarize(rows):
    if not rows:
        return {"samples": 0}
    def median(name, scale=1):
        return round(statistics.median(float(row[name]) * scale for row in rows), 3)
    def total_reads(name):
        return round(sum(float(row[name]) * row["interval_s"] for row in rows) / 2**20, 3)
    return {
        "samples": len(rows),
        "paging_volume_read_mib_s": median("paging_disk_read_bytes_s", 1 / 2**20),
        "paging_volume_total_read_mib": total_reads("paging_disk_read_bytes_s"),
        "paging_volume_write_mib_s": median("paging_disk_write_bytes_s", 1 / 2**20),
        "paging_volume_mean_read_latency_ms": median("paging_disk_read_latency_s", 1000),
        "game_volume_read_mib_s": median("game_disk_read_bytes_s", 1 / 2**20),
        "game_volume_total_read_mib": total_reads("game_disk_read_bytes_s"),
        "cache_volume_read_mib_s": median("cache_volume_read_bytes_s", 1 / 2**20),
        "system_pages_in_per_s": median("system_pages_in_s"),
        "free_physical_mib": median("available_physical_mib"),
    }


def walk(folder):
    route = load(folder / "profile.json")["route"]
    first, last = (int(Path(route[k]).stem) / 1000 for k in ("start_image", "end_image"))
    native = Path(load(folder / "local-trial.json")["trial"])
    with (folder / "frames.csv").open(encoding="utf-8-sig") as file:
        gaps = [(first + float(r["elapsed_s"]) - int(r["present_interval_us"]) / 1e6,
                 first + float(r["elapsed_s"])) for r in csv.DictReader(file)
                if int(r["present_interval_us"]) >= 1_000_000]
    freezes = [[] for _ in gaps]
    ordinary = []
    with (native / "disk-faults.csv").open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    for left, right in zip(rows, rows[1:]):
        a, b = float(left["utc_s"]), float(right["utc_s"])
        if a < first or b > last or b <= a or b - a > 1.6 or any(v == "" for v in right.values()):
            continue
        right = {**right, "interval_s": b - a}
        overlaps = [i for i, (start, end) in enumerate(gaps) if a < end and b > start]
        if not overlaps:
            ordinary.append(right)
        elif len(overlaps) == 1:
            i = overlaps[0]
            if gaps[i][0] <= a and b <= gaps[i][1]:
                freezes[i].append(right)
    return {"native_fps": route["fps"], "ordinary": summarize(ordinary),
            "gaps": [{"duration_s": round(end - start, 3), **summarize(inside)}
                     for (start, end), inside in zip(gaps, freezes)]}


if __name__ == "__main__":
    out, *folders = map(Path, sys.argv[1:])
    data = {folder.name: walk(folder) for folder in folders}
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
