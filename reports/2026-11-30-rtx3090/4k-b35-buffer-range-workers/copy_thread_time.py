"""Compare multi-second native buffer transfers with CPU time on the logging worker."""
import csv
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path


def extract(folder, target, include_tail=False):
    route = json.loads((folder/"profile.json").read_text())["route"]
    begin, end = (int(Path(route[k]).stem)*1000 for k in ("start_image","end_image"))
    native = Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    extract_interval(native, begin, end, target, include_tail)


def extract_interval(native, begin, end, target, include_tail=False, segment="photographed"):
    with (native/"thread-cpu.csv").open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    intervals = {int(r["utc_us"]):int(r["interval_us"]) for r in rows}
    names = {int(r["thread_id"]):r["thread_name"] for r in rows if r["thread_name"]}
    with (native/"stall-threads.csv").open(encoding="utf-8-sig") as file:
        states = list(csv.DictReader(file))
    events = []
    with (native/"runtime.log").open(encoding="utf8",errors="replace") as file:
        for line in file:
            if "slow stale buffer copy phases" not in line:
                continue
            line = re.sub(r"\x1b\[[\d;]*m", "", line)
            fields = {k:int(v) for k,v in re.findall(r"\b([a-z_]+)=(\d+)",line)}
            elapsed = fields["elapsed_us"]
            stop = round(datetime.fromisoformat(line.split()[0].replace("Z","+00:00")).timestamp()*1e6)
            start = stop - elapsed
            if start < begin or (not include_tail and stop > end) or elapsed < 2_000_000:
                continue
            thread = fields["windows_thread"]
            inside = {t for t,dt in intervals.items() if start <= t-dt < t <= stop}
            samples = [r for r in rows if int(r["thread_id"]) == thread and int(r["utc_us"]) in inside]
            cpu = Counter()
            for r in rows:
                if int(r["utc_us"]) in inside:
                    cpu[int(r["thread_id"])] += int(r["cpu_us"])
            why = Counter((r["state"]+" / "+r["wait_reason"]) for r in states if int(r["thread_id"])==thread
                          and start <= int(r["utc_us"]) <= stop)
            def total(key):
                return round(sum(int(r[key]) for r in samples)/1e6, 4)
            events.append({"segment":"ends_after_last_photo" if stop > end else segment,
                           "end_relative_s":round((stop-begin)/1e6,3),"wall_s":round(elapsed/1e6,4),
                           "transfer_s":round(fields["transfer_us"]/1e6,4),"copied_bytes":fields["copied_bytes"],
                           "complete_sampler_intervals":len(inside),
                           "covered_seconds":round(sum(intervals[t] for t in inside)/1e6,4),
                           "intervals_reporting_worker_cpu":len(samples),
                           "reported_user_cpu_s":total("user_us"),"reported_kernel_cpu_s":total("kernel_us"),
                           "worker_name":names.get(thread),"observed_thread_states":dict(why),
                           "busiest_threads":[{"name":names.get(t) or "(unnamed)", "cpu_s":round(us/1e6,4)}
                                              for t,us in cpu.most_common(4)]})
    events.sort(key=lambda e:-e["wall_s"])
    target.write_text(json.dumps(events,indent=2)+"\n",encoding="utf8")
    print(json.dumps(events[:4],indent=2))


if __name__ == "__main__":
    extract(Path(sys.argv[1]),Path(sys.argv[2]),"--include-tail" in sys.argv[3:])
