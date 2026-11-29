"""Compare completed per-frame refresh counts in the earlier same-binary runs."""
import csv
import json
import statistics
import sys
from pathlib import Path


def summarize(path):
    with path.open() as stream:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(stream)]
    keys = ("checked", "clean", "flushes", "refresh_in_steps", "wait_flights", "total")
    means = {k: round(statistics.mean(row[k] for row in rows), 3) for k in keys}
    return {"reports": len(rows), "means_of_frame_normalized_reports": means,
            "reports_above_35ms_refresh": sum(row["refresh_in_steps"] > 35 for row in rows)}


if __name__ == "__main__":
    source, target = map(Path, sys.argv[1:])
    result = {name: summarize(source / (name + "-native.csv")) for name in ("slower", "faster")}
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
