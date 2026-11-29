"""Compare both implementations between complete telemetry boundaries on one photographed walk."""
import csv
import json
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def utc_microseconds(text):
    return round(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1_000_000)


def arm_summary(rows):
    duration = sum(r["seconds"] for r in rows)
    frames = sum(r["frames"] for r in rows)
    phases = ("watch_ms", "refresh_ms", "total_ms")
    return dict(intervals=len(rows), seconds=round(duration, 6), frames=frames,
                fps=round(frames / duration, 3), skipped=sum(r["skipped"] for r in rows),
                **{k:round(statistics.mean(r[k] for r in rows),3) for k in phases})


def compare(source, destination):
    route = read(source / "profile.json")["route"]
    start, end = [int(Path(route[key]).stem) * 1000 for key in ("start_image", "end_image")]
    trial = Path(read(source / "local-trial.json")["trial"])
    with (source / "frames.csv").open() as f:
        native = [start + round(float(r["elapsed_s"]) * 1_000_000) for r in csv.DictReader(f)]
    with (source / "submission-phases.csv").open() as f:
        costs = list(csv.DictReader(f))
    rows = []
    previous = None
    with (trial / "runtime.log").open(encoding="utf8", errors="replace") as f:
        for line in f:
            if "guarded range crossover" not in line:
                continue
            line = re.sub(r"\x1b\[[0-9;]*m", "", line)
            t = utc_microseconds(line.split()[0])
            event = {k:int(v) for k,v in re.findall(r"\b(block|previous|next|skipped)=(\d+)",line)}
            if previous and start <= previous["time"] < t <= end:
                if event["block"] != previous["block"]+1 or event["previous"] != previous["next"]:
                    raise ValueError("Missing mode transition")
                elapsed=(t-start)/1_000_000
                cost=min(costs, key=lambda r:abs(float(r["elapsed_s"])-elapsed))
                if abs(float(cost["elapsed_s"])-elapsed) > .15:
                    raise ValueError("Unmatched CPU phase")
                rows.append(dict(block=event["block"],arm=event["previous"],
                               seconds=(t-previous["time"])/1_000_000,
                               frames=sum(previous["time"] < n <= t for n in native),
                               watch_ms=float(cost["write_watch"]),refresh_ms=float(cost["refresh_in_steps"]),
                               total_ms=float(cost["total"]),skipped=event["skipped"]-previous["skipped"]))
            previous=dict(time=t, **event)
    if {r["arm"] for r in rows} != {0,1}:
        raise ValueError("Both modes need complete observations")
    with (destination / "guarded-range-intervals.csv").open("w",newline="") as f:
        w=csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    pairs=[]
    for idx in sorted({(r["block"]-1)//4 for r in rows}):
        group=[r for r in rows if (r["block"]-1)//4==idx]
        if len(group)!=4 or sum(r["arm"] for r in group)!=2:
            continue
        a,b=(arm_summary([r for r in group if r["arm"]==arm]) for arm in (0,1))
        pairs.append(dict(group=idx, **{k:round(b[k]-a[k],3) for k in ("fps","watch_ms","refresh_ms","total_ms")}))
    result=dict(original=arm_summary([r for r in rows if not r["arm"]]),
                shortcut=arm_summary([r for r in rows if r["arm"]]), balanced_blocks=pairs)
    (destination / "guarded-range.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__ == "__main__":
    compare(*(Path(s) for s in sys.argv[1:]))
