"""Count translated root setters recorded while the player traversed the photographed escort."""
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import sys


def extract(folder, out):
    walk=json.loads((folder/"profile.json").read_text())["route"]
    start,end=(int(Path(walk[k]).stem)*1000 for k in ("start_image","end_image"))
    trial=Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    frames=[start+round(float(r["elapsed_s"])*1e6) for r in csv.DictReader((folder/"frames.csv").open())]
    events=[]
    for line in (trial/"runtime.log").open(encoding="utf8",errors="replace"):
        if "recorded root setters" not in line: continue
        line=re.sub(r"\x1b\[[0-9;]*m","",line)
        now=round(datetime.fromisoformat(line.split()[0].replace("Z","+00:00")).timestamp()*1e6)
        if start<=now<=end:
            counters={k:int(v) for k,v in re.findall(r"(same_constants|sent_constants|same_resources|sent_resources)=(\d+)",line)}
            if len(counters)!=4: raise ValueError("Missing recording counters")
            events.append((now,"enabled=true" in line,counters))
    if len(events)<2:raise ValueError("Too few reports")
    if len({on for _,on,_ in events})!=1:raise ValueError("Changed mode during the walk")
    rows=[]
    for (a,_,ac),(b,_,bc) in zip(events,events[1:]):
        delta={key:bc[key]-ac[key] for key in ac}
        if min(delta.values())<0:raise ValueError("Counter discontinuity")
        rows.append(dict(from_s=(a-start)/1e6,to_s=(b-start)/1e6,frames=sum(a<x<=b for x in frames),**delta))
    with (out/"root-setters-intervals.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    counts={key:sum(r[key] for r in rows) for key in events[0][2]}
    total=sum(counts.values()); omitted=counts["same_constants"]+counts["same_resources"]
    result=dict(cache_enabled=events[0][1],covered_seconds=(events[-1][0]-events[0][0])/1e6,
                recorded_argument_checks=total,skipped_setters=omitted,omitted_percent=round(100*omitted/total,3),
                native_presents=sum(r["frames"] for r in rows),counter_batch=128,**counts)
    (out/"root-setters.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    extract(*(Path(v) for v in sys.argv[1:]))
