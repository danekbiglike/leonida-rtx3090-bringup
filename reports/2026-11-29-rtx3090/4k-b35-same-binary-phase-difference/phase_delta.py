"""Compare reported submission time between two walks using one renderer."""
import csv
import json
import statistics
import sys
from pathlib import Path


def samples(folder):
    with (folder / "submission-phases.csv").open() as source:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(source)]
    quality = json.loads((folder / "quality.json").read_text())
    route = json.loads((folder / "profile.json").read_text())["route"]
    assert rows and all(0 <= row["elapsed_s"] <= route["seconds"] for row in rows)
    for row in rows:
        row["other_list_work"] = row["list_steps"] - row["refresh_in_steps"] - row["copy_fill_in_steps"]
    return quality["renderer_sha256"], route, rows


def summarize(rows, key):
    values = [r[key] for r in rows]
    return {
        "reports": len(rows), "mean": statistics.mean(values),
        "median": statistics.median(values), "maximum": max(values),
        "mean_without_largest": statistics.mean(sorted(values)[:-1]),
    }


if __name__ == "__main__":
    first, second, out = map(Path, sys.argv[1:])
    a, b = samples(first), samples(second)
    assert a[0] == b[0], "Renderer binaries differ"
    out.mkdir(exist_ok=True, parents=True)
    columns = ("total", "write_watch", "merge_title_writes", "refresh_in_steps", "copy_fill_in_steps",
               "other_list_work", "snapshots", "gpu_copy_preparation", "send_lists", "wait_submit_lock",
               "plan_gpu_steps", "wait_flights", "heap_records_and_sweep", "wait_heap_records")
    with (out / "phase-difference.csv").open("w", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(("phase", "slower_mean_ms", "faster_mean_ms", "difference_ms", "slower_median_ms", "faster_median_ms",
                         "slower_max_ms", "faster_max_ms", "difference_excluding_worst_report_each_ms"))
        for col in columns:
            x, y = (summarize(items[2], col) for items in (a, b))
            writer.writerow((col, *[round(v, 3) for v in (x["mean"], y["mean"], x["mean"] - y["mean"], x["median"],
                             y["median"], x["maximum"], y["maximum"], x["mean_without_largest"] - y["mean_without_largest"])]))
    (out / "routes.json").write_text(json.dumps({"renderer_sha256": a[0], "slower": a[1], "faster": b[1],
        "slower_reports": len(a[2]), "faster_reports": len(b[2])}, indent=2) + "\n")
