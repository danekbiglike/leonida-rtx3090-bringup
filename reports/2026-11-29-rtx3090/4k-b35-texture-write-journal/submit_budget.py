"""Summarize the eleven additive native submission timers from a photographed route."""
import csv
import json
import statistics
import sys
from pathlib import Path


PARTS = ("write_watch", "merge_title_writes", "list_steps", "snapshots", "gpu_copy_preparation",
         "send_lists", "wait_submit_lock", "plan_gpu_steps", "wait_flights",
         "heap_records_and_sweep", "wait_heap_records")
DETAIL = ("refresh_in_steps", "copy_fill_in_steps", "other_list_work", "find_watch_ranges", "after_send_excluded")


def summarize(path):
    with path.open() as source:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(source)]
    if not rows:
        raise ValueError(f"No native submission samples in {path}")
    for row in rows:
        row["other_list_work"] = row["list_steps"] - row["refresh_in_steps"] - row["copy_fill_in_steps"]
    rounding = max(abs(row["total"] - sum(row[k] for k in PARTS)) for row in rows)
    if rounding > 0.61:
        raise ValueError(f"The eleven printed timers disagree with the submitted total by {rounding} ms")
    keys = ("total", *PARTS, *DETAIL)
    center = statistics.median(r["total"] for r in rows)
    brackets = (max((r for r in rows if r["total"] <= center), key=lambda r: r["total"]),
                min((r for r in rows if r["total"] >= center), key=lambda r: r["total"]))
    return {"samples": len(rows), "median_ms": {k: round(statistics.median(r[k] for r in rows),3) for k in keys},
            "mean_ms": {k: round(statistics.mean(r[k] for r in rows),3) for k in keys},
            "observations_bracketing_median": [r for i, r in enumerate(brackets) if i == 0 or r is not brackets[0]],
            "max_abs_printed_rounding_ms": round(rounding,3)}


if __name__ == "__main__":
    dest, *inputs = map(Path, sys.argv[1:])
    result = {f.stem: summarize(f) for f in inputs}
    dest.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
