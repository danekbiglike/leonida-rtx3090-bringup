"""Compare alternate declaration paths between telemetry boundaries on the same escort."""
import csv
import json
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def summarize(rows):
    duration = sum(r["seconds"] for r in rows)
    count = sum(r["presents"] for r in rows)
    intervals = [i for r in rows for i in r["intervals"]]
    if not duration or not intervals:
        raise ValueError("No fully measured frames in arm")
    return dict(seconds=round(duration, 6), presents=count, fps=round(count/duration, 3),
                complete_present_intervals=len(intervals), mean_interval_ms=round(statistics.mean(intervals)/1000, 3),
                median_interval_ms=round(statistics.median(intervals)/1000, 3),
                p95_interval_ms=round(sorted(intervals)[(len(intervals)*95+99)//100-1]/1000, 3),
                card_preparation_reports=len(rows),
                mean_card_preparation_ms=round(statistics.mean(r["card_cpu_ms"] for r in rows), 3),
                mean_total_submission_ms=round(statistics.mean(r["submit_ms"] for r in rows), 3),
                own_mode_plan_calls=sum(r["same_calls"] for r in rows),
                other_mode_plan_calls=sum(r["other_calls"] for r in rows),
                declared_rows=sum(r["rows"] for r in rows), borrowed_rows=sum(r["borrowed"] for r in rows),
                already_ordered_rows=sum(r["ordered"] for r in rows))


def measure(folder, output):
    state=json.loads((folder/"local-trial.json").read_text(encoding="utf-8-sig"))
    route=json.loads((folder/"profile.json").read_text())["route"]
    start,end=[int(Path(route[k]).stem)*1000 for k in ("start_image","end_image")]
    phases=list(csv.DictReader((folder/"submission-phases.csv").open()))
    presents=[(start+round(float(r["elapsed_s"])*1e6),int(r["present_interval_us"]),int(r["draw_calls"]))
              for r in csv.DictReader((folder/"frames.csv").open())]
    batches={}
    for line in (Path(state["trial"])/"runtime.log").open(encoding="utf8",errors="replace"):
        if "card declaration crossover" not in line: continue
        line=re.sub(r"\x1b\[[0-9;]*m","",line)
        t=round(datetime.fromisoformat(line.split()[0].replace("Z","+00:00")).timestamp()*1e6)
        fields={k:int(v) for k,v in re.findall(r"\b([a-z_]+)=(\d+)",line)}
        b=batches.setdefault(fields["block"], {"t":t,"modes":{}})
        b["modes"][fields["mode"]]=fields
    rows=[]
    bands={0:defaultdict(list),1:defaultdict(list)}
    for block,b in sorted(batches.items()):
        a=batches.get(block-1)
        if not a or not (start<=a["t"]<b["t"]<=end): continue
        mode=a["modes"][0]["next"]
        if b["modes"][0]["previous"] != mode: raise ValueError("Inconsistent arm change")
        wall_a,wall_b=a["t"],b["t"]
        elapsed=(wall_b-start)/1e6
        phase=min(phases,key=lambda r:abs(float(r["elapsed_s"])-elapsed))
        if abs(float(phase["elapsed_s"])-elapsed)>.15: raise ValueError("Telemetry boundary mismatch")
        frames=[(t,dt,draws) for t,dt,draws in presents if wall_a < t <= wall_b]
        complete=[(dt,draws) for t,dt,draws in frames if t-dt>=wall_a]
        for dt,draws in complete:
            bands[mode][draws//500].append(dt)
        counts=b["modes"][mode]
        rows.append(dict(block=block,arm=mode,seconds=(wall_b-wall_a)/1e6,presents=len(frames),
                         card_cpu_ms=float(phase["gpu_copy_preparation"]),submit_ms=float(phase["total"]),
                         same_calls=counts["calls"],other_calls=b["modes"][1-mode]["calls"],
                         rows=counts["total"],borrowed=counts["borrowed"],ordered=counts["ordered"],
                         intervals=[dt for dt,_ in complete]))
    if not rows: raise ValueError("No whole crossover intervals on photographed walk")
    with (output/"declaration-intervals.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=[k for k in rows[0] if k!="intervals"])
        writer.writeheader()
        for r in rows: writer.writerow({k:r[k] for k in writer.fieldnames})
    arms={mode:summarize([r for r in rows if r["arm"]==mode]) for mode in (0,1)}
    groups=defaultdict(list)
    for r in rows: groups[(r["block"]-1)//4].append(r)
    pairs=[]
    for key,g in sorted(groups.items()):
        if len(g)!=4 or sum(r["arm"] for r in g)!=2: continue
        a,b=[summarize([r for r in g if r["arm"]==mode]) for mode in (0,1)]
        pairs.append(dict(group=key,baseline_fps=a["fps"],candidate_fps=b["fps"],
                          difference_card_cpu_ms=round(b["mean_card_preparation_ms"]-a["mean_card_preparation_ms"],3),
                          difference_fps=round(b["fps"]-a["fps"],3)))
    matched=[(k,min(len(vals),len(bands[1][k]))) for k,vals in bands[0].items() if bands[1][k]]
    weight=sum(n for k,n in matched)
    ms=[round(sum(statistics.mean(bands[mode][k])*n for k,n in matched)/weight/1000,3) for mode in (0,1)] if weight else []
    result=dict(route=route,complete_native_intervals=len(rows),baseline=arms[0],candidate=arms[1],
                matched_draw_weight=weight,draw_band_adjusted_mean_ms=ms,balanced_four_interval_groups=pairs)
    (output/"declaration-crossover.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    measure(*(Path(p) for p in sys.argv[1:]))
