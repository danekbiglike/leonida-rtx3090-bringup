"""Attribute sampled queue timestamps to a list's set of bound pipelines on one native walk."""
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from collections import defaultdict


def read_walk(folder, output):
    route = json.loads((folder/"profile.json").read_text())["route"]
    if "start_image" in route:
        first, last = [int(Path(route[k]).stem)*1000 for k in ("start_image","end_image")]
    else:
        first, last = route["start_utc_us"], route["end_utc_us"]
    trial = Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    batches = []
    previews = {}
    current = None
    with (trial/"runtime.log").open(encoding="utf8",errors="replace") as f:
        for raw in f:
            if not any(label in raw for label in ("title list GPU sample", "sampled list pipeline names")):
                continue
            line = re.sub(r"\x1b\[[0-9;]*m","",raw)
            fields = {k:int(v) for k,v in re.findall(r"\b([a-z_]+)=(\d+)",line)}
            if "sampled list pipeline names" in line:
                m = re.search(r"preview=(.*)$",line.rstrip())
                if m: previews[fields["signature"]]=m[1]
                continue
            if "title list GPU sample batch" in line:
                t=round(datetime.fromisoformat(line.split()[0].replace("Z","+00:00")).timestamp()*1e6)
                current={"timestamp":t, "groups":[], **fields}
                batches.append(current)
            elif current and current["batch"]==fields["batch"]:
                current["groups"].append(fields)
            else:
                raise ValueError("GPU sample group without a matching header")
    complete=[(a,b) for a,b in zip(batches,batches[1:]) if first<=a["timestamp"]<b["timestamp"]<=last]
    if not complete: raise ValueError("No complete native sample intervals")
    totals=defaultdict(lambda:[0,0])
    eligible=selected=skipped=invalid=0
    with (output/"title-list-groups.csv").open("w",newline="") as file:
        writer=csv.writer(file);writer.writerow(("from_s","to_s","pipeline_names","signature","samples","gpu_ns"))
        for a,b in complete:
            captured=sum(g["count"] for g in b["groups"])
            if b["selected"]-b["skipped"]+a["pending"]-b["pending"] != captured+b["invalid"]:
                raise ValueError("Selected, pending and completed samples do not reconcile")
            eligible+=b["eligible"];selected+=b["selected"];skipped+=b["skipped"];invalid+=b["invalid"]
            for g in b["groups"]:
                k=g["names"],g["signature"]
                totals[k][0]+=g["count"];totals[k][1]+=g["nanos"]
                writer.writerow(((a["timestamp"]-first)/1e6,(b["timestamp"]-first)/1e6,*k,g["count"],g["nanos"]))
    ns=sum(v[1] for v in totals.values())
    if not ns: raise ValueError("No resolved title GPU time")
    top=[dict(pipeline_names=k[0],signature=str(k[1]),samples=n,
              sampled_gpu_ms=round(t/1e6,4),percent_of_sampled_gpu_time=round(100*t/ns,3),
              mean_ms=round(t/n/1e6,4)) for k,(n,t) in sorted(totals.items(),key=lambda v:-v[1][1])]
    frame_rows=csv.DictReader((folder/"frames.csv").open())
    times=[first+round(float(r["elapsed_s"])*1e6) for r in frame_rows]
    covered=sum(1 for t in times if complete[0][0]["timestamp"] < t <= complete[-1][1]["timestamp"])
    classes=defaultdict(lambda:[0,0])
    for (n,key),(count,ticks) in totals.items():
        hint=previews.get(key,"")
        kinds=set(re.findall(r"\[(compute|mesh|vertex|pixel) ",hint))
        compute="compute" in kinds
        graphics=bool(kinds-{"compute"})
        if n==0: label="no recorded pipeline names"
        elif compute and graphics: label="mixed compute and graphics"
        elif n>4: label="partially named group"
        elif compute: label="compute"
        elif graphics: label="graphics"
        else: label="unclassified"
        classes[label][0]+=count
        classes[label][1]+=ticks
    breakdown={label:dict(samples=count,sampled_ms=round(ticks/1e6,4),percent=round(100*ticks/ns,3))
               for label,(count,ticks) in sorted(classes.items(),key=lambda item:-item[1][1])}
    summary=dict(route=route,complete_intervals=len(complete),native_presents_in_intervals=covered,
                 coverage_seconds=round((complete[-1][1]["timestamp"]-complete[0][0]["timestamp"])/1e6,6),
                 estimated_title_gpu_ms_per_present=round(32*ns/1e6/covered,4) if covered and not skipped and not invalid else None,
                 pipeline_classes=breakdown,eligible=eligible,selected=selected,
                 skips=skipped,invalid=invalid,completed_samples=sum(v[0] for v in totals.values()),
                 distinct_pipeline_sets=len(top),total_sampled_gpu_ms=round(ns/1e6,4),groups=top)
    (output/"title-list-summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    # Keep pipeline debug names local. They can include title-specific data.
    (folder/"local-pipeline-sets.json").write_text(json.dumps({str(k):v for k,v in previews.items()},indent=2)+"\n")


if __name__ == "__main__":
    read_walk(*(Path(a) for a in sys.argv[1:]))
