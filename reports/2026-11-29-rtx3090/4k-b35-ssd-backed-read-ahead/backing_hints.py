"""Count actual SSD-pool page hints within complete native log intervals."""
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path


def save(folder, output):
    trial = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    route = json.loads((folder / "profile.json").read_text())["route"]
    start, end = [int(Path(route[key]).stem) for key in ("start_image", "end_image")]
    cell = int((trial / "cell-begin-ms.txt").read_text())
    keys = ("attempted", "checked", "cold_pages", "issued", "hinted_bytes", "unavailable")
    reports = []
    with (trial / "runtime.log").open(encoding="utf-8", errors="replace") as source:
        for line in source:
            if "SSD pool read ahead" not in line:
                continue
            clean = re.sub(r"\x1b\[[\d;]*m", "", line)
            fields = dict(re.findall(r"\b([a-z_]+)=(\d+)", clean))
            if all(k in fields for k in keys):
                t = round(datetime.fromisoformat(clean.split()[0].replace("Z", "+00:00")).timestamp() * 1000)
                reports.append((t, {k: int(fields[k]) for k in keys}))
    summary = {}
    for name, low, high in (("approach", cell, start), ("corridor", start, end)):
        points = [(t, counts) for t, counts in reports if low <= t <= high]
        rows = []
        for (a, before), (b, after) in zip(points, points[1:]):
            delta = {k: after[k] - before[k] for k in keys}
            if b < a or min(delta.values()) < 0:
                raise ValueError("Unordered or reset counters")
            rows.append({"start_s": (a-low)/1000, "end_s": (b-low)/1000, **delta})
        with (output / (name + "-backing-hints.csv")).open("w", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=("start_s", "end_s", *keys))
            writer.writeheader()
            writer.writerows(rows)
        summary[name] = {"reports": len(points), "complete_intervals": len(rows),
                         "segment_s": (high-low)/1000,
                         "covered_s": (points[-1][0]-points[0][0])/1000 if rows else 0,
                         "deltas": {k: sum(row[k] for row in rows) for k in keys} if rows else None}
    summary["reports_in_entire_process_log"] = len(reports)
    (output / "backing-hints.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    save(*(Path(arg) for arg in sys.argv[1:]))
