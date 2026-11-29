"""Relate a device-only NVAPI request to clocks measured on the photographed route."""
import csv
import json
import re
import statistics
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

def measure(folder):
    trial = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    route = json.loads((folder / "profile.json").read_text())["route"]
    start, end = (int(Path(route[key]).stem) for key in ("start_image", "end_image"))
    readings = []
    with (trial / "gpu.csv").open(encoding="utf-8-sig") as source:
        for row in csv.DictReader(source, skipinitialspace=True):
            stamp = int(datetime.strptime(row["timestamp"], "%Y/%m/%d %H:%M:%S.%f").timestamp() * 1000)
            if start <= stamp < end:
                readings.append(row)
    if not readings:
        raise ValueError("No board samples inside the walk")
    clock = [float(row["clocks.current.graphics [MHz]"]) for row in readings]
    watts = [float(row["power.draw [W]"]) for row in readings]
    temperatures = [int(row["temperature.gpu"]) for row in readings if row.get("temperature.gpu", "").isdigit()]
    data = (trial / "runtime.log").read_bytes()
    encoding = "utf-16" if data.startswith(b"\xff\xfe") else "utf-8-sig"
    lines = re.sub(r"\x1b\[[0-9;]*m", "", data.decode(encoding, errors="replace")).splitlines()
    requests = []
    for line in lines:
        if "benchmark NVIDIA device boost request" not in line:
            continue
        stamp = datetime.fromisoformat(line.split()[0]).timestamp() * 1000
        mode = re.search(r"enabled=(true|false)", line)
        status = re.search(r"status=(-?\d+)", line)
        if mode is None or status is None:
            raise ValueError("Incomplete NVIDIA request record")
        requests.append(dict(seconds_from_route_start=round((stamp-start)/1000, 3),
                             boost=mode[1] == "true", nvapi_status=int(status[1])))
    return dict(board_samples=len(clock), clock_min_mhz=min(clock),
                clock_median_mhz=statistics.median(clock), clock_max_mhz=max(clock),
                board_mean_w=round(statistics.mean(watts), 2), board_peak_w=max(watts),
                peak_temp_c=max(temperatures) if temperatures else None,
                pstates=dict(Counter(row["pstate"] for row in readings)), requests=requests)

if __name__ == "__main__":
    output, *folders = map(Path, sys.argv[1:])
    result = {folder.name: measure(folder) for folder in folders}
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
