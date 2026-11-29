"""Join the native front-journal crossover reports to route presents and submission phases."""
import csv
from datetime import datetime
import json
from pathlib import Path
import re
import statistics
import sys


def sum_arm(rows):
    seconds=sum(r["seconds"] for r in rows)
    return dict(reports=len(rows),seconds=round(seconds,5),frames=sum(r["frames"] for r in rows),
                fps=round(sum(r["frames"] for r in rows)/seconds,3),
                mean_refresh_ms=round(statistics.mean(r["refresh_ms"] for r in rows),3),
                mean_submit_ms=round(statistics.mean(r["submit_ms"] for r in rows),3),
                mean_buffer_checks=round(statistics.mean(r["checked"] for r in rows),1),
                mature_clean=sum(r["clean"] for r in rows),mature_dirty=sum(r["dirty"] for r in rows),
                mature_fallback=sum(r["fallback"] for r in rows),
                fallback_by_reason={name:sum(r[name] for r in rows) for name in ("writer","expired","uncovered","unsupported") if name in rows[0]})


def measure(folder,out):
    route=json.loads((folder/"profile.json").read_text())["route"]
    start,end=[int(Path(route[k]).stem)*1000 for k in ("start_image","end_image")]
    trial=Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    times=[start+round(float(r["elapsed_s"])*1e6) for r in csv.DictReader((folder/"frames.csv").open())]
    phases=list(csv.DictReader((folder/"submission-phases.csv").open()))
    prev=None;rows=[]
    for line in (trial/"runtime.log").open(encoding="utf8",errors="replace"):
        if "front journal crossover" not in line:continue
        line=re.sub(r"\x1b\[[0-9;]*m","",line)
        now=round(datetime.fromisoformat(line.split()[0].replace("Z","+00:00")).timestamp()*1e6)
        b={k:int(v) for k,v in re.findall(r"\b([a-z_]+)=(\d+)",line)}
        if prev and start<=prev["time"]<now<=end:
            if prev["next"]!=b["previous"] or prev["block"]+1!=b["block"]:raise ValueError("Incomplete arm boundary")
            elapsed=(now-start)/1e6
            p=min(phases,key=lambda r:abs(float(r["elapsed_s"])-elapsed))
            if abs(float(p["elapsed_s"])-elapsed)>.15:raise ValueError("Missing CPU report")
            rows.append(dict(block=b["block"],arm=b["previous"],seconds=(now-prev["time"])/1e6,
                             frames=sum(prev["time"]<t<=now for t in times),refresh_ms=float(p["refresh_in_steps"]),
                             submit_ms=float(p["total"]),checked=float(p["checked"]),
                             **{k:b[k]-prev[k] for k in ("clean","dirty","fallback","writer","expired","uncovered","unsupported") if k in b}))
            if "writer" in b:
                row=rows[-1]
                if row["fallback"]!=sum(row[k] for k in ("writer","expired","uncovered","unsupported")):
                    raise ValueError("Fallback counts did not reconcile")
        prev=dict(time=now,**b)
    if not rows:raise ValueError("No measured intervals")
    with (out/"front-crossover-intervals.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    pairs=[]
    for group in sorted({(r["block"]-1)//4 for r in rows}):
        g=[r for r in rows if (r["block"]-1)//4==group]
        if len(g)!=4 or sum(r["arm"] for r in g)!=2:continue
        a,b=[sum_arm([r for r in g if r["arm"]==arm]) for arm in (0,1)]
        pairs.append(dict(group=group,delta_refresh_ms=round(b["mean_refresh_ms"]-a["mean_refresh_ms"],3),
                          delta_submit_ms=round(b["mean_submit_ms"]-a["mean_submit_ms"],3),
                          delta_fps=round(b["fps"]-a["fps"],3)))
    result=dict(route=route,reference=sum_arm([r for r in rows if not r["arm"]]),
                snapshot=sum_arm([r for r in rows if r["arm"]]),balanced_block_differences=pairs)
    (out/"front-crossover.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    measure(*(Path(p) for p in sys.argv[1:]))
