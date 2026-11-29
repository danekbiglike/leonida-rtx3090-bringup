"""Time-align Windows counters with complete native command-submission reporting intervals."""
import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def load_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def host_intervals(root):
    streams = defaultdict(list)
    for filename,metrics in (
        ("process-faults.csv",("hard_faults",)),("memory.csv",("page_fault_count","read_bytes"))):
        samples=load_csv(root/filename)
        for a,b in zip(samples,samples[1:]):
            start,end=int(a["utc_us"]),int(b["utc_us"])
            if end<=start:
                continue
            for metric in metrics:
                delta=int(b[metric])-int(a[metric])
                if delta>=0:
                    streams[metric].append((start,end,1e6*delta/(end-start)))
    threads=defaultdict(lambda:defaultdict(int))
    for r in load_csv(root/"thread-cpu.csv"):
        stamp=int(r["utc_us"]); span=int(r["interval_us"])
        name=r["thread_name"]
        cpu=int(r["cpu_us"])
        if name.startswith("D3D Background Thread"):
            threads[stamp,span]["d3d_background_cores"]+=cpu
        if name=="victory-submit":
            threads[stamp,span]["submitter_cores"]+=cpu
        threads[stamp,span]["all_process_cores"]+=cpu
    for (stamp,span),counters in sorted(threads.items()):
        if span<=0:
            continue
        for metric in ("d3d_background_cores","submitter_cores","all_process_cores"):
            streams[metric].append((stamp-span,stamp,counters[metric]/span))
    return streams


def window(source,a,b):
    duration=0;weighted=0
    for left,right,value in source:
        overlap=max(0,min(b,right)-max(a,left))
        duration+=overlap; weighted+=overlap*value
    if duration < .95*(b-a):
        return None
    return weighted/duration


def summarize(rows):
    keys=["refresh_ms","checks","hard_faults","page_fault_count","read_bytes",
          "d3d_background_cores","submitter_cores","all_process_cores"]
    result={"reports":len(rows)}
    for key in keys:
        data=[r[key] for r in rows if r[key] is not None]
        if data:
            result[key]={"mean":round(statistics.mean(data),3),"median":round(statistics.median(data),3),"samples":len(data)}
    return result


def measure(folder):
    trial=Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    route=json.loads((folder/"profile.json").read_text())["route"]
    start=int(Path(route["start_image"]).stem)*1000
    phases=load_csv(folder/"submission-phases.csv")
    streams=host_intervals(trial)
    rows=[]
    for prev,cur in zip(phases,phases[1:]):
        a=start+round(float(prev["elapsed_s"])*1e6); b=start+round(float(cur["elapsed_s"])*1e6)
        rows.append(dict(elapsed_s=float(cur["elapsed_s"]),refresh_ms=float(cur["refresh_in_steps"]),
                         checks=float(cur["checked"]), **{k:window(v,a,b) for k,v in streams.items()}))
    return rows


def main(q,destination):
    destination.mkdir(exist_ok=True)
    results={}
    for name,folder in (("slower","indexed-a"),("faster","indexed-b")):
        rows=measure(q/folder)
        with (destination/(name+"-intervals.csv")).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        results[name]={"full_intervals":summarize(rows),"refresh_above_35ms":summarize([r for r in rows if r["refresh_ms"]>35]),
                       "other_intervals":summarize([r for r in rows if r["refresh_ms"]<=35])}
    (destination/"aligned-host.json").write_text(json.dumps(results,indent=2)+"\n")


if __name__=="__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
