"""Measure all possible five-second windows between two route landmarks."""
import csv
import json
import sys
from bisect import bisect_right
from pathlib import Path


def pacing(folder):
    route = json.loads((folder / "profile.json").read_text())["route"]
    length = round(route["seconds"] * 1_000_000)
    with (folder / "frames.csv").open() as source:
        rows = list(csv.DictReader(source))
    times = [round(float(row["elapsed_s"]) * 1_000_000) for row in rows]
    assert times == sorted(times) and len(rows) == route["presents"]
    width = 5_000_000
    if length < width:
        raise ValueError("Walk is too short")
    # With (start, end] each lower count is reached when a present
    # leaves the window. Include both photograph boundaries as well.
    starts = [0, *(t for t in times if 0 <= t <= length-width), length-width]
    minimum, at = min((bisect_right(times, t+width) - bisect_right(times, t), t) for t in starts)
    inside = [int(r["present_interval_us"]) for r,t in zip(rows,times)
              if t - int(r["present_interval_us"]) >= 0]
    return {"presents": len(rows), "seconds": route["seconds"], "sliding_five_second_min_fps": minimum/5,
            "worst_window_start_seconds": at/1e6, "complete_intervals": len(inside),
            "complete_intervals_at_or_below_40ms_percent": round(sum(t <= 40_000 for t in inside)*100/len(inside), 2)}


if __name__ == "__main__":
    out = Path(sys.argv[1])
    results = {Path(arg).name: pacing(Path(arg)) for arg in sys.argv[2:]}
    out.write_text(json.dumps(results, indent=2)+"\n", encoding="utf8")
