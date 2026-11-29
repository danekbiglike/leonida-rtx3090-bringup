"""Summarize Windows wait-chain queries within the two route photographs."""
import bisect
import csv
import json
import sys
from collections import Counter
from pathlib import Path


def collect(folder, out):
    route = json.loads((folder/"profile.json").read_text())["route"]
    native = Path(json.loads((folder/"local-trial.json").read_text())["trial"])
    first,last = (int(Path(route[k]).stem) for k in ("start_image","end_image"))
    with (native/"worker-waits.csv").open(encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if first <= int(r["utc_ms"]) <= last]
    with (native/"frame-times.csv").open(encoding="utf-8-sig") as f:
        presents = [int(r["utc_us"]) for r in csv.DictReader(f)]
    assert presents == sorted(presents)
    counts = Counter()
    confirmed = []
    with (out/"windows-wait-chains.csv").open("w",newline="") as f:
        w = csv.writer(f)
        w.writerow(("elapsed_s","quiet_ms","worker","node_count","cycle","win32_error","type_status_chain",
                    "ms_since_native_present","native_gap_confirmed"))
        for r in rows:
            stamp = int(r["utc_ms"])*1000
            index = bisect.bisect_right(presents,stamp)
            age = (stamp-presents[index-1])/1000 if index else None
            actual_gap = bool(0 < index < len(presents) and age >= 1650)
            w.writerow(((int(r["utc_ms"])-first)/1000,r["quiet_ms"],r["worker"],r["node_count"],
                        r["cycle"],r["win32_error"],r["type_status_chain"],age,actual_gap))
            if not actual_gap:
                continue
            confirmed.append(r)
            key = tuple(":".join(n.split(":")[:2]) for n in r["type_status_chain"].split("/"))
            counts["/".join(key)] += 1
    result = {"worker_observations":len(rows),"observations_with_confirmed_native_gap":len(confirmed),
              "errors_in_confirmed_gaps":sum(int(r["win32_error"])!=0 for r in confirmed),
              "cycles_in_confirmed_gaps":sum(int(r["cycle"])!=0 for r in confirmed),
              "multi_node_chains_in_confirmed_gaps":sum(int(r["node_count"])>1 for r in confirmed),
              "confirmed_windows_type_and_status_histogram":dict(counts)}
    (out/"windows-wait-chains.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(result)


if __name__ == "__main__":
    collect(Path(sys.argv[1]),Path(sys.argv[2]))
