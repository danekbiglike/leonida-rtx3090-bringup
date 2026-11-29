"""Export the submitting thread's reported phase times between the B35 and A-102 photographs."""
import argparse
import csv
import datetime as dt
import json
import re
import statistics
from pathlib import Path

from measure_guard_hallway import measure


# The first eleven fields in TOTAL are the disjoint parts in submit_split_line.
# The refresh and write-watch detail is already included in those parts.
TOTAL = ("write_watch", "merge_title_writes", "list_steps", "snapshots", "gpu_copy_preparation",
         "send_lists", "wait_submit_lock", "plan_gpu_steps", "wait_flights",
         "heap_records_and_sweep", "wait_heap_records")
FIELDS = {
    "total": r"submitting thread: ([\d.]+) ms in its submissions",
    "write_watch": r"([\d.]+) asking the write watch",
    "find_watch_ranges": r"([\d.]+) of them finding what to ask",
    "merge_title_writes": r"([\d.]+) putting the title's bytes",
    "list_steps": r"([\d.]+) in the lists' steps",
    "refresh_in_steps": r"refreshes ([\d.]+) in",
    "flushes": r"in (\d+) flushes of",
    "checked": r"flushes of (\d+)",
    "clean": r"(\d+) of them known to copy nothing",
    "copy_fill_in_steps": r"copies and fills ([\d.]+),",
    "snapshots": r"([\d.]+) snapshots",
    "gpu_copy_preparation": r"([\d.]+) for copies in the card's memory",
    "send_lists": r"([\d.]+) sending the lists",
    "wait_submit_lock": r"([\d.]+) waiting for the submission lock",
    "plan_gpu_steps": r"([\d.]+) planning steps done on the card",
    "wait_flights": r"([\d.]+) waiting for flights",
    "heap_records_and_sweep": r"([\d.]+) the heaps' records and what is swept",
    "wait_heap_records": r"([\d.]+) waiting for the heaps' records",
    "after_send_excluded": r"after the sending ([\d.]+)",
}


def profile(trial, start_reference, end_reference, output):
    route = measure(trial, start_reference, end_reference)
    start, end = (int(Path(route[k]).stem) for k in ("start_image", "end_image"))
    rows = []
    with (trial / "runtime.log").open(encoding="utf8", errors="replace") as file:
        for line in file:
            if "preparing per frame, the submitting thread:" not in line:
                continue
            line = re.sub(r"\x1b\[[0-9;]*m", "", line)
            stamp = dt.datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp() * 1000
            if not start <= stamp < end:
                continue
            row = {"elapsed_s": round((stamp - start) / 1000, 4)}
            for key, pattern in FIELDS.items():
                match = re.search(pattern, line)
                if not match:
                    raise ValueError(f"Missing telemetry field {key}")
                row[key] = float(match[1])
            if abs(sum(row[k] for k in TOTAL) - row["total"]) > 0.61:
                raise ValueError("The reported phases do not sum to the submission total.")
            rows.append(row)
    if not rows:
        raise ValueError("No submission samples in the photographed interval.")
    output.mkdir(parents=True, exist_ok=True)
    with (output / "submission-phases.csv").open("w", newline="", encoding="utf8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    medians = {k: statistics.median(row[k] for row in rows) for k in FIELDS}
    nearest = min(rows, key=lambda row: abs(row["total"] - medians["total"]))
    result = {"route": route, "samples": len(rows), "medians": medians, "sample_nearest_median_total": nearest}
    (output / "profile.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    print(f"{len(rows)} samples, {medians['total']:.2f} ms, {route['fps']:.2f} FPS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("trial", "start_reference", "end_reference", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    profile(args.trial, args.start_reference, args.end_reference, args.output)
