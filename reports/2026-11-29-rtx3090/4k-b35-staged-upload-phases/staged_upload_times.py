"""Separate title reads and mapped upload writes inside a photographed escort."""
import bisect
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path


def fields(line):
    return {k:int(v) for k,v in re.findall(r"\b([a-z_]+)=(\d+)",line)}


def overlap(intervals, lower, upper):
    intervals = sorted((max(a,lower),min(b,upper)) for a,b in intervals if a < upper and b > lower)
    last = lower
    length = 0
    for a,b in intervals:
        length += max(0,b-max(last,a))
        last = max(last,b)
    return length


def measure(folder, output, approach=False):
    native = Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    route = json.loads((folder/"profile.json").read_text())["route"]
    start,end = (int(Path(route[k]).stem)*1000 for k in ("start_image","end_image"))
    prefix = "approach-" if approach else ""
    if approach:
        start,end = int((native/"cell-begin-ms.txt").read_text())*1000,start
    with (native/"frame-times.csv").open(encoding="utf-8-sig") as f:
        frames = [(int(r["utc_us"]),int(r["present_interval_us"])) for r in csv.DictReader(f)
                  if start<=int(r["utc_us"])<end]
    presents = [t for t,_ in frames]
    assert presents == sorted(presents)
    columns = ("copies","bytes","scratch_us","source_us","store_us")
    spans = {"scratch":[],"source":[],"store":[]}
    samples = []
    events = []
    with (native/"runtime.log").open(encoding="utf8",errors="replace") as f:
        for line in f:
            if "staged GPU upload" not in line:
                continue
            line = re.sub(r"\x1b\[[\d;]*m","",line)
            t = round(datetime.fromisoformat(line.split()[0].replace("Z","+00:00")).timestamp()*1e6)
            row = fields(line)
            if "staged GPU upload totals" in line:
                if start <= t <= end:
                    samples.append((t,row))
                continue
            a = t-row["scratch_us"]-row["source_us"]-row["store_us"]
            if a < start or t > end:
                continue
            events.append({"end_s":round((t-start)/1e6,6),"bytes":row["bytes"],
                           **{k+"_us":row[k+"_us"] for k in spans}})
            for k in spans:
                b = a+row[k+"_us"]
                spans[k].append((a,b))
                a = b
    if len(samples)<2:
        raise ValueError("Two cumulative reports inside the route are required")
    left, right = samples[0],samples[-1]
    result = {"native_presents":len(frames),"route_seconds":(end-start)/1e6,
              "reports":len(samples),"sample_seconds":(right[0]-left[0])/1e6,
              "sample_presents":bisect.bisect_right(presents,right[0])-bisect.bisect_right(presents,left[0]),
              "sample_deltas":{k:right[1][k]-left[1][k] for k in columns},
              "slow_events_in_entire_route":len(events)}
    if min(result["sample_deltas"].values()) < 0:
        raise ValueError("Cumulative counters decreased")
    with (output/(prefix+"upload-stage-totals.csv")).open("w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("elapsed_s",*columns))
        writer.writerows(((t-start)/1e6,*(row[k] for k in columns)) for t,row in samples)
    gaps = []
    for t,duration in frames:
        if duration<250_000 or t-duration<start:
            continue
        gaps.append({"end_s":(t-start)/1e6,"frame_ms":duration/1000,
                     **{k+"_overlap_ms":overlap(intervals,t-duration,t)/1000 for k,intervals in spans.items()}})
    for name,data in (("upload-stage-summary",result),("upload-slow-stages",events),("upload-stages-in-long-frames",gaps)):
        (output/(prefix+name+".json")).write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    print(json.dumps(result))
    print(json.dumps(sorted(gaps,key=lambda g:-g["frame_ms"])[:3]))


if __name__ == "__main__":
    for approach in (False,True):
        measure(Path(sys.argv[1]),Path(sys.argv[2]),approach)
