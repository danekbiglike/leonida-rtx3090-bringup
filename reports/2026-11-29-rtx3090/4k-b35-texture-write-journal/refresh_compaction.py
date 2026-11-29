"""Measure cumulative renderer counters between photographed corridor landmarks."""
import csv
import json
import re
import sys
from bisect import bisect_left
from datetime import datetime
from pathlib import Path


def measure(folder, output, journal=False, texture_only=False):
    trial = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    route = json.loads((folder / "profile.json").read_text())["route"]
    first, last = [int(Path(route[key]).stem)*1000 for key in ("start_image", "end_image")]
    with (trial / "frame-times.csv").open(encoding="utf-8-sig") as stream:
        clock = [int(row["utc_us"]) for row in csv.DictReader(stream)]
    keys = ("textures", "examined", "changed", "flight_ranges") if journal else ("steps", "adjacent", "removed")
    if texture_only:
        keys = ("textures", "examined", "changed")
    line_label = "write journal summaries" if journal else "command list refresh compaction"
    filename = "journal" if journal else "compaction"
    reports = []
    with (trial / "runtime.log").open(encoding="utf-8", errors="replace") as stream:
        for line in stream:
            if line_label not in line:
                continue
            line = re.sub(r"\x1b\[[0-9;]*m", "", line)
            t = round(datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp()*1e6)
            if first <= t < last:
                counts = dict(re.findall(r"\b([a-z_]+)=(\d+)", line))
                reports.append((t, {key:int(counts[key]) for key in keys}))
    if len(reports) < 2:
        raise ValueError("Missing in-route cumulative counters")
    rows = []
    for (a, prev), (b, curr) in zip(reports, reports[1:]):
        delta = {key:curr[key]-prev[key] for key in keys}
        if min(delta.values()) < 0:
            raise ValueError("Cumulative counters went backwards")
        if not journal and not (delta["removed"] <= delta["adjacent"] <= delta["steps"]):
            raise ValueError("Unexpected counter deltas")
        rows.append({"from_s":(a-first)/1e6, "to_s":(b-first)/1e6,
                     "presents":bisect_left(clock,b)-bisect_left(clock,a), **delta})
    with (output / (filename+"-intervals.csv")).open("w",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    totals = {key:sum(r[key] for r in rows) for key in ("presents", *keys)}
    result = {"route_seconds":route["seconds"], "route_presents":route["presents"],
              "sample_seconds":(reports[-1][0]-reports[0][0])/1e6, "reports":len(reports), **totals}
    if not journal:
        result["steps_removed_percent"] = 100*totals["removed"]/totals["steps"]
        result["steps_removed_per_present"] = totals["removed"]/totals["presents"]
    (output / (filename+".json")).write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    texture_only = "--texture-only" in sys.argv[3:]
    measure(Path(sys.argv[1]), Path(sys.argv[2]), texture_only or "--journal" in sys.argv[3:], texture_only)
