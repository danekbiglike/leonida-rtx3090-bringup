"""Correlate slow source reads with sampling intervals contained in each read."""
import csv
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path


def rows(trial, name):
    with (trial / name).open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def measure(trial, output, begin, end):
    faults = rows(trial, "process-faults.csv")
    states = rows(trial, "stall-threads.csv")
    threads = rows(trial, "thread-cpu.csv")
    samples = {int(r["utc_us"]): int(r["interval_us"]) for r in threads}
    results = []
    with (trial / "runtime.log").open(encoding="utf8", errors="replace") as log:
        for line in log:
            if "slow staged GPU upload" not in line:
                continue
            line = re.sub(r"\x1b\[[\d;]*m", "", line)
            numbers = {k: int(v) for k, v in re.findall(r"\b([a-z_]+)=(\d+)", line)}
            finish = round(datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp()*1e6)
            finish -= numbers["store_us"]
            start = finish - numbers["source_us"]
            if not begin <= start <= finish <= end:
                continue
            f = [r for r in faults if start <= int(r["utc_us"]) <= finish]
            inside = {t for t, span in samples.items() if start <= t-span <= t <= finish}
            worker = str(numbers["windows_thread"])
            matching = [r for r in threads if r["thread_id"] == worker and int(r["utc_us"]) in inside]
            observed = Counter(r["state"] + "/" + r["wait_reason"] for r in states
                               if r["thread_id"] == worker and start <= int(r["utc_us"]) <= finish)
            results.append({"source_us": numbers["source_us"], "bytes": numbers["bytes"], "store_us": numbers["store_us"],
                            "process_fault_sample_us": int(f[-1]["utc_us"])-int(f[0]["utc_us"]) if len(f)>1 else 0,
                            "hard_process_faults": int(f[-1]["hard_faults"])-int(f[0]["hard_faults"]) if len(f)>1 else None,
                            "thread_sample_us": sum(samples[t] for t in inside), "rows_reporting_worker": len(matching),
                            "worker_cpu_us_reported": sum(int(r["cpu_us"]) for r in matching),
                            "observed_worker_states": dict(observed)})
    results.sort(key=lambda r: -r["source_us"])
    output.write_text(json.dumps(results, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    folder, output = map(Path, sys.argv[1:])
    trial = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    route = json.loads((folder / "profile.json").read_text())["route"]
    begin = int((trial / "cell-begin-ms.txt").read_text()) * 1000
    gate = int(Path(route["start_image"]).stem) * 1000
    measure(trial, output, begin, gate)
