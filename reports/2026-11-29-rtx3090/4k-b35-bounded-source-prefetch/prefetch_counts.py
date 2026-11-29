"""Read per-process prefetch totals over the intervals enclosed by route photographs."""
import bisect
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path


def collect(folder, output):
    route = json.loads((folder/"profile.json").read_text())["route"]
    trial = Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    start, end = (int(Path(route[k]).stem)/1000 for k in ("start_image","end_image"))
    names = ("probes","queries","cold","accepted","hint_us")
    samples = []
    with (trial/"runtime.log").open(encoding="utf8",errors="replace") as file:
        for line in file:
            if "bounded source page read-ahead" not in line:
                continue
            line = re.sub(r"\x1b\[[\d;]*m","",line)
            stamp = datetime.fromisoformat(line.split()[0].replace("Z","+00:00")).timestamp()
            if start <= stamp <= end:
                counters = {k:int(v) for k,v in re.findall(r"\b([a-z_]+)=(\d+)",line)}
                samples.append((stamp-start,*[counters[k] for k in names]))
    if len(samples)<2 or samples[-1][0]-samples[0][0] < .75*(end-start):
        raise ValueError("Not enough measured samples")
    with (folder/"frames.csv").open() as file:
        frames = [float(r["elapsed_s"]) for r in csv.DictReader(file)]
    with (output/"prefetch-counter.csv").open("w",newline="") as file:
        w = csv.writer(file)
        w.writerow(("elapsed_s",*names))
        w.writerows(samples)
    first, last = samples[0], samples[-1]
    deltas = {k:last[i]-first[i] for i,k in enumerate(names,1)}
    count = bisect.bisect_right(frames,last[0])-bisect.bisect_right(frames,first[0])
    result = {"reports":len(samples),"sample_seconds":round(last[0]-first[0],4),
              "presents_between_samples":count,**deltas}
    (output/"prefetch-counter.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(result)


if __name__ == "__main__":
    collect(Path(sys.argv[1]),Path(sys.argv[2]))
