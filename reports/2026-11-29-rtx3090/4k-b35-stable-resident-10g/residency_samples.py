"""Compare Windows residency and paging over the photographed escort."""
import csv
import json
import statistics
import sys
from pathlib import Path


def collect(folder, output):
    state = json.loads((folder / "local-trial.json").read_text())
    native = Path(state["trial"])
    route = json.loads((folder / "profile.json").read_text())["route"]
    first, last = (int(Path(route[key]).stem) * 1000 for key in ("start_image", "end_image"))
    def samples(name):
        with (native / name).open(encoding="utf-8-sig") as source:
            return [r for r in csv.DictReader(source) if first <= int(r["utc_us"]) <= last]
    memory, hard = samples("memory.csv"), samples("process-faults.csv")
    def rate(rows, key):
        seconds = (int(rows[-1]["utc_us"])-int(rows[0]["utc_us"]))/1e6
        if seconds < .85*(last-first)/1e6:
            raise ValueError(f"Incomplete {key} coverage for {folder.name}")
        return {"delta": int(rows[-1][key])-int(rows[0][key]), "sample_seconds": round(seconds, 4),
                "per_second": round((int(rows[-1][key])-int(rows[0][key]))/seconds, 2)}
    with (output / (folder.name+"-residency.csv")).open("w", newline="") as target:
        w = csv.writer(target)
        w.writerow(("relative_s","resident_bytes","free_physical_bytes","cumulative_process_faults"))
        w.writerows(((int(r["utc_us"])-first)/1e6, r["working_set_bytes"], r["physical_available_bytes"], r["page_fault_count"]) for r in memory)
    caps = [json.loads(line) for line in (native/"benchmark-working-set.jsonl").read_text(encoding="utf-8-sig").splitlines()]
    return {"native_fps": route["fps"], "all_process_faults": rate(memory, "page_fault_count"),
            "hard_process_faults": rate(hard, "hard_faults"),
            "median_resident_gib": round(statistics.median(int(r["working_set_bytes"]) for r in memory)/2**30, 3),
            "min_free_physical_gib": round(min(int(r["physical_available_bytes"]) for r in memory)/2**30, 3),
            "ceiling_history": [{"relative_s": round((r["utc_ms"]*1000-first)/1e6, 3),
                                 "limit_gib": round(r["limit_bytes"]/2**30, 2)} for r in caps]}


if __name__ == "__main__":
    out = Path(sys.argv[1])
    reports = {folder.name: collect(folder, out) for folder in map(Path, sys.argv[2:])}
    (out/"residency-comparison.json").write_text(json.dumps(reports, indent=2) + "\n", encoding="utf8")
