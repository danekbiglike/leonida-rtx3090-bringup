"""Pair consecutive renderer mode markers with native presents and CPU phase reports."""
import csv
import json
import re
import statistics
import sys
from bisect import bisect_right
from datetime import datetime
from pathlib import Path

MODES = (False, True, True, False, True, False, False, True)

def summarize(rows):
    duration = sum(r["seconds"] for r in rows)
    frames = sum(r["presents"] for r in rows)
    return {"intervals": len(rows), "seconds": round(duration, 6), "presents": frames,
            "fps": round(frames/duration, 3),
            "mean_draws_per_present": round(sum(r["draws"] for r in rows)/frames, 1),
            **{k: round(statistics.mean(r[k] for r in rows), 3)
               for k in ("refresh_ms", "prepare_ms", "watch_ms", "list_ms")}}

def compare(folder, destination):
    route = json.loads((folder/"profile.json").read_text())["route"]
    trial = Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    start, end = [int(Path(route[key]).stem)*1000 for key in ("start_image", "end_image")]
    with (folder/"frames.csv").open() as f:
        frames = [(start+round(float(r["elapsed_s"])*1000000), int(r["draw_calls"])) for r in csv.DictReader(f)]
    ticks = [t for t, _ in frames]
    with (folder/"submission-phases.csv").open() as f:
        phases = list(csv.DictReader(f))
    previous = None
    rows = []
    # The game log profile includes host::slow_refresh. Its GPU-counter message is emitted
    # immediately after every range_pass_interval() call in this exact executable.
    boundaries=[]
    phase_reports=[]
    with (trial/"runtime.log").open(encoding="utf8", errors="replace") as f:
        for line in f:
            is_boundary="completed buffer GPU timestamps" in line
            if not is_boundary and "preparing per frame, the submitting thread:" not in line:
                continue
            line = re.sub(r"\x1b\[[0-9;]*m","",line)
            t = round(datetime.fromisoformat(line.split()[0]).timestamp()*1000000)
            if is_boundary: boundaries.append(t)
            else: phase_reports.append(t)
    cell=int((trial/"cell-begin-ms.txt").read_text(encoding="utf-8-sig"))*1000
    markers=[t for t in boundaries if t<=end]
    if not markers: raise ValueError("No native range scheduler markers")
    reports=[t for t in phase_reports if cell<=t<=markers[-1]+150000]
    if markers[0]<cell or len(markers)!=len(reports) or any(abs(t-p)>150000 for t,p in zip(markers,reports)):
        raise ValueError("Incomplete mode sequence since cell entry")
    for index,t in enumerate(markers):
        mode=MODES[index%8]
        if previous and start <= previous[2] < t <= end:
            elapsed = (t-start)/1000000
            cost = min(phases,key=lambda p:abs(float(p["elapsed_s"])-elapsed))
            if abs(float(cost["elapsed_s"])-elapsed) > 0.18:
                raise ValueError("Unable to align CPU and mode boundaries")
            a,b = bisect_right(ticks,previous[2]),bisect_right(ticks,t)
            rows.append(dict(index=previous[0],direct=previous[1],
                        seconds=(t-previous[2])/1000000,presents=b-a,
                        draws=sum(d for _,d in frames[a:b]),
                        refresh_ms=float(cost["refresh_in_steps"]),prepare_ms=float(cost["total"]),
                        watch_ms=float(cost["write_watch"]),list_ms=float(cost["list_steps"])))
        previous = index,mode,t
    if {r["direct"] for r in rows}!={False,True}: raise ValueError("Incomplete comparison")
    with (destination/"worker-intervals.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    result={key:summarize([r for r in rows if r["direct"]==mode])
            for key,mode in (("original",False),("direct",True))}
    groups=[]
    for index in sorted({r["index"]//4 for r in rows}):
        block=[r for r in rows if r["index"]//4==index]
        if len(block)!=4 or sum(r["direct"] for r in block)!=2: continue
        old,new=(summarize([r for r in block if r["direct"]==m]) for m in (False,True))
        groups.append(dict(group=index,**{k:round(new[k]-old[k],3) for k in ("fps","prepare_ms","refresh_ms")}))
    result["balanced_four_interval_groups"]=groups
    result["verified_mode_boundaries_since_cell"]=len(markers)
    (destination/"worker-modes.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")

if __name__=="__main__":
    compare(*(Path(s) for s in sys.argv[1:]))
