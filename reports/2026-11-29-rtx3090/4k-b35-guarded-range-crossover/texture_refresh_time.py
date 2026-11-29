"""Extract all-worker texture refresh timers between two matching landmarks."""
import csv
import json
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path


def sample(folder, destination):
    native = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    route = json.loads((folder / "profile.json").read_text())["route"]
    start, end = [int(Path(route[key]).stem) for key in ("start_image","end_image")]
    measurements = []
    label = "texture refreshes per frame, all threads:"
    with (native / "runtime.log").open(encoding="utf-8",errors="replace") as log:
        for line in log:
            if label not in line:
                continue
            line = re.sub(r"\x1b\[[\d;]*m","",line)
            t = round(datetime.fromisoformat(line.split()[0].replace("Z","+00:00")).timestamp()*1000)
            if start <= t < end:
                numbers = re.findall(r"(\d+(?:\.\d+)?) ms", line.split(label,1)[1])
                if len(numbers)!=4:
                    raise ValueError("Unexpected texture refresh timer")
                measurements.append(((t-start)/1000, *map(float,numbers)))
    if not measurements:
        raise ValueError("No texture timers inside route")
    columns = ["elapsed_s","total_ms","wait_texture_ms","write_watch_ms","wait_title_ms"]
    with (destination / (folder.name+"-texture-times.csv")).open("w",newline="") as target:
        writer=csv.writer(target)
        writer.writerow(columns)
        writer.writerows(measurements)
    return {"samples":len(measurements), "medians":dict(zip(columns[1:],
            [statistics.median(r[i] for r in measurements) for i in range(1,5)]))}


if __name__ == "__main__":
    destination, *folders = map(Path,sys.argv[1:])
    outcome = {f.name:sample(f,destination) for f in folders}
    (destination / "texture-times.json").write_text(json.dumps(outcome,indent=2)+"\n",encoding="utf8")
