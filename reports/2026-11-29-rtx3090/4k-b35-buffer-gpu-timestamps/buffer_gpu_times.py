"""Match completed D3D12 timestamp totals to native presents between two route photographs."""
from bisect import bisect_left
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import sys


COUNTERS = ("uploads", "checks", "upload_ns", "rehash_ns", "compare_ns", "full", "invalid", "unsampled")


def collect(folder, out):
    route = json.loads((folder / "profile.json").read_text())["route"]
    begin, end = [int(Path(route[k]).stem) * 1000 for k in ("start_image", "end_image")]
    trial = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    with (trial / "frame-times.csv").open(encoding="utf-8-sig") as file:
        frames = [int(row["utc_us"]) for row in csv.DictReader(file)]
    observations = []
    with (trial / "runtime.log").open(encoding="utf-8", errors="replace") as file:
        for line in file:
            if "completed buffer GPU timestamps" not in line:
                continue
            line = re.sub(r"\x1b\[[\d;]*m", "", line)
            stamp = round(datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp()*1e6)
            if begin <= stamp < end:
                fields = dict(re.findall(r"\b([a-z_]+)=(\d+)", line))
                observations.append((stamp, {key: int(fields[key]) for key in COUNTERS}))
    if len(observations) < 2:
        raise ValueError("No consecutive GPU samples between the landmarks")
    rows = []
    for (first, before), (last, after) in zip(observations, observations[1:]):
        delta = {k: after[k] - before[k] for k in COUNTERS}
        if last <= first or min(delta.values()) < 0:
            raise ValueError("Invalid counter sequence")
        count = bisect_left(frames, last) - bisect_left(frames, first)
        rows.append(dict(from_s=(first-begin)/1e6, to_s=(last-begin)/1e6, presents=count, **delta))
    total = {k: sum(r[k] for r in rows) for k in ("presents", *COUNTERS)}
    if min(total["uploads"], total["checks"], total["presents"]) <= 0:
        raise ValueError("Missing GPU results or presents")
    averages = {k[:-3]: round(total[k]/1e6/total["presents"], 4) for k in ("upload_ns","rehash_ns","compare_ns")}
    with (out/(folder.name+"-buffer-gpu.csv")).open("w",newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    return dict(route_presents=route["presents"], reports=len(observations),
                coverage_seconds=(observations[-1][0]-observations[0][0])/1e6,
                totals=total, gpu_ms_per_present=averages)


if __name__ == "__main__":
    target, *folders = map(Path,sys.argv[1:])
    result = {folder.name: collect(folder,target) for folder in folders}
    (target/"buffer-gpu.json").write_text(json.dumps(result,indent=2)+"\n")
