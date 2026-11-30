"""Summarize GPU clock-limit observations made inside a photographed escort."""
import csv
import json
import statistics
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def collect(folder):
    route = load(folder / "profile.json")["route"]
    first, last = [int(Path(route[k]).stem) / 1000 for k in ("start_image", "end_image")]
    native = Path(load(folder / "local-trial.json")["trial"])
    with (native / "gpu-clock-reasons.csv").open(encoding="utf-8-sig") as src:
        rows = [r for r in csv.DictReader(src, skipinitialspace=True)
                if r.get("temperature.gpu") and first <=
                datetime.strptime(r["timestamp"], "%Y/%m/%d %H:%M:%S.%f").timestamp() < last]
    if not rows:
        raise ValueError("No GPU clock samples within the walk")
    clocks = [float(r["clocks.current.graphics [MHz]"]) for r in rows]
    watts = [float(r["power.draw [W]"]) for r in rows]
    reasons = {k.split(".")[-1]: dict(Counter(r[k] for r in rows))
               for k in rows[0] if k.startswith("clocks_event_reasons.") and not k.endswith(".active")}
    return {"samples": len(rows), "graphics_mhz_min_median_max": [min(clocks), statistics.median(clocks), max(clocks)],
            "reported_pstates": dict(Counter(r["pstate"] for r in rows)),
            "clock_reason_samples": reasons, "board_power_w_median": statistics.median(watts),
            "board_power_w_peak": max(watts), "configured_power_limit_w": sorted({float(r["power.limit [W]"]) for r in rows}),
            "maximum_gpu_temperature_c": max(int(r["temperature.gpu"]) for r in rows)}


if __name__ == "__main__":
    folder, output = map(Path, sys.argv[1:])
    data = collect(folder)
    output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
