"""Align named renderer thread CPU deltas to a photographed escort, including partial samples."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

def role(name):
    for prefix, label in (("victory-wide-", "refresh_helpers"), ("victory-list-", "list_recorders"),
                          ("victory-pipelines-", "pipeline_compilers"), ("D3D Background Thread", "driver_background")):
        if name.startswith(prefix): return label
    return "submitter" if name=="victory-submit" else "others"

def measure(folder, destination):
    route=json.loads((folder/"profile.json").read_text())["route"]
    trial=Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    begin,end=(int(Path(route[k]).stem)*1000 for k in ("start_image","end_image"))
    cpu=defaultdict(float)
    samples=defaultdict(lambda: defaultdict(int))
    coverage=set()
    with (trial/"thread-cpu.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            b=int(r["utc_us"]); span=int(r["interval_us"]); a=b-span
            dt=max(0,min(b,end)-max(a,begin))
            if dt and span>0:
                coverage.add((max(a,begin),min(b,end)))
                group=role(r["thread_name"])
                samples[a,b,dt][group]+=int(r["cpu_us"])
                cpu[group]+=int(r["cpu_us"])*dt/span
    spans=sorted(coverage); pos=begin
    for a,b in spans:
        if a>pos+100_000: raise ValueError("Unobserved portion of the route")
        pos=max(pos,b)
    if end-pos>100_000: raise ValueError("Missing end of route CPU measurements")
    groups=("refresh_helpers","list_recorders","pipeline_compilers","driver_background","submitter","others")
    with (destination/(folder.name+"-thread-samples.csv")).open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(("begin_relative_us","end_relative_us","overlap_us",*groups))
        for (a,b,dt), group in sorted(samples.items()):
            w.writerow((a-begin,b-begin,dt,*(group[k] for k in groups)))
    cpu["all_threads"]=sum(cpu.values())
    return {k:dict(cpu_seconds=round(t/1e6,4),mean_logical_cpus=round(t/(end-begin),4),
                   cpu_ms_per_present=round(t/1000/route["presents"],3)) for k,t in sorted(cpu.items())}

if __name__=="__main__":
    out,*folders=map(Path,sys.argv[1:])
    out.write_text(json.dumps({folder.name:measure(folder,out.parent) for folder in folders},indent=2)+"\n",encoding="utf8")
