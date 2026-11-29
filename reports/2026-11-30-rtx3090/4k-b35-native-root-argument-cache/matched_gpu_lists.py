"""Compare GPU time for identical sets of bound pipelines, retaining their exact signatures."""
import csv
import json
from collections import defaultdict
from pathlib import Path
import sys


def groups(path, clocks=None):
    result=defaultdict(lambda:[0,0])
    for row in csv.DictReader(path.open(encoding="utf-8-sig")):
        key=(int(row["pipeline_names"]), row["signature"])
        if clocks is not None:
            mid=(float(row["from_s"])+float(row["to_s"]))/2
            nearest=min(clocks,key=lambda c:abs(c[0]-mid))
            if abs(nearest[0]-mid)>1.3:
                continue
            key+=((int(nearest[1])+75)//150*150,)
        result[key][0]+=int(row["samples"])
        result[key][1]+=int(row["gpu_ns"])
    return dict(result)


def compare(control,candidate,out,control_clocks=None,candidate_clocks=None):
    def read_clocks(path):
        if path is None: return None
        return [(float(r["elapsed_s"]),float(r["clock_mhz"])) for r in csv.DictReader(path.open())]
    a,b=groups(control,read_clocks(control_clocks)),groups(candidate,read_clocks(candidate_clocks))
    suffix="-by-clock" if control_clocks else ""
    rows=[]
    for key in a.keys() & b.keys():
        na,ta=a[key];nb,tb=b[key]
        rows.append(dict(pipeline_names=key[0],signature=key[1],original_samples=na,candidate_samples=nb,
                         original_ns=ta,candidate_ns=tb,original_mean_us=ta/(1000*na),candidate_mean_us=tb/(1000*nb)))
        if len(key)>2: rows[-1]["clock_band_mhz"]=key[2]
    rows.sort(key=lambda r:-r["original_ns"])
    if not rows: raise ValueError("No common GPU lists")
    with (out/("matched-gpu-groups"+suffix+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    summaries={}
    for least in (1,3,5):
        accepted=[r for r in rows if min(r["original_samples"],r["candidate_samples"])>=least]
        if not accepted:continue
        weight=sum(min(r["original_samples"],r["candidate_samples"]) for r in accepted)
        ms=lambda which:sum(min(r["original_samples"],r["candidate_samples"])*r[which+"_mean_us"]
                            for r in accepted)/weight/1000
        mean_a,mean_b=ms("original"),ms("candidate")
        summaries[least]=dict(groups=len(accepted),weight=weight,matched_mean_ms_original=round(mean_a,6),
             matched_mean_ms_candidate=round(mean_b,6),change_percent=round(100*(mean_b/mean_a-1),2),
             covered_sampled_gpu_percent_original=round(100*sum(r["original_ns"] for r in accepted)/sum(v[1] for v in a.values()),2),
             covered_sampled_gpu_percent_candidate=round(100*sum(r["candidate_ns"] for r in accepted)/sum(v[1] for v in b.values()),2))
    (out/("matched-gpu-groups"+suffix+".json")).write_text(json.dumps(summaries,indent=2)+"\n")


if __name__=="__main__":
    compare(*(Path(arg) for arg in sys.argv[1:]))
