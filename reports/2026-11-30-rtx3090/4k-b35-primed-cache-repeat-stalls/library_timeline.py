"""Timestamp the renderer's own library loads and saves relative to a photographed walk."""
from datetime import datetime
import csv
import json
from pathlib import Path
import re
import sys


def summarize(folder, output):
    route = json.loads((folder / "profile.json").read_text())["route"]
    trial = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    first, last = (int(Path(route[key]).stem) for key in ("start_image", "end_image"))
    cell = int((trial / "cell-begin-ms.txt").read_text(encoding="utf-8-sig"))
    columns = ("event", "phase", "seconds_from_b35", "bytes", "made", "loaded", "early", "samplers")
    events = []
    with (trial / "runtime.log").open(encoding="utf8", errors="replace") as log:
        for line in log:
            if "victory_gpu::pipeline::" not in line:
                continue
            line = re.sub(r"\x1b\[[0-9;]*m", "", line)
            for marker, name in (("host pipeline library loaded", "load"), ("host pipeline library saved", "save"),
                                 ("static samplers made in the order", "prime")):
                if marker not in line:
                    continue
                stamp = datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp() * 1000
                phase = "before cell" if stamp < cell else "approach" if stamp < first else "escort" if stamp <= last else "after gate"
                counts = {k: int(v) for k,v in re.findall(r"\b(bytes|made|loaded|early|samplers)=(\d+)", line)}
                events.append(dict(event=name, phase=phase, seconds_from_b35=round((stamp-first)/1000, 3), **counts))
                break
    if not any(row["event"] == "load" for row in events):
        raise ValueError("No confirmation that the game loaded the primed library")
    with (output / "library-timeline.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(events)
    return events


if __name__ == "__main__":
    rows = summarize(*(Path(arg) for arg in sys.argv[1:]))
    print(json.dumps(rows[-4:]))
