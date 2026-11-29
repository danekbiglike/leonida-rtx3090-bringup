"""Read native per-frame indirect execution counts during the photographed walk."""
import csv
import json
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path


def extract(folder, out):
    route = json.loads((folder / "profile.json").read_text())["route"]
    trial = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    begin, end = (int(Path(route[k]).stem)/1000 for k in ("start_image", "end_image"))
    counts = re.compile(r"indirect executions per frame: (\d+), (\d+) could join.*?now (on|off)\), (\d+) joined")
    rows = []
    with (trial/"runtime.log").open(encoding="utf8", errors="replace") as source:
        for line in source:
            if "indirect executions per frame:" not in line:
                continue
            line = re.sub(r"\x1b\[[\d;]*m", "", line)
            stamp = datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp()
            if begin <= stamp <= end:
                match = counts.search(line)
                if match is None or match[3] != "on":
                    raise ValueError("Indirect diagnostics missing their active mode")
                rows.append((round(stamp-begin, 5), int(match[1]), int(match[2]), int(match[4])))
    if not rows or rows[-1][0] - rows[0][0] < .75*(end-begin):
        raise ValueError("Insufficient indirect counter coverage")
    with (out/"indirect-merges.csv").open("w",newline="") as target:
        w = csv.writer(target)
        w.writerow(("relative_s","executions_per_frame","eligible_per_frame","joined_per_frame"))
        w.writerows(rows)
    result = {"reports": len(rows), "median_executions": statistics.median(r[1] for r in rows),
              "median_eligible": statistics.median(r[2] for r in rows),
              "median_joined": statistics.median(r[3] for r in rows),
              "max_joined": max(r[3] for r in rows)}
    (out/"indirect-merges.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(result)


if __name__ == "__main__":
    extract(Path(sys.argv[1]), Path(sys.argv[2]))
