"""Summarize a completed cell interval separately from the photographic walk."""
import csv
import json
import sys
from pathlib import Path

from copy_thread_time import extract_interval


def measure(state, output):
    native = Path(json.loads(state.read_text(encoding="utf-8-sig"))["trial"])
    report = next(json.loads(line) for line in (native/"driver.log").read_text(encoding="utf-8-sig").splitlines()
                  if line.startswith("{") and json.loads(line)["report_id"].endswith("-cell"))
    start = report["start_utc_us"]
    end = start + report["seconds"]*1_000_000
    with (native/"frame-times.csv").open(encoding="utf-8-sig") as f:
        frames = [(int(r["utc_us"]), int(r["present_interval_us"])) for r in csv.DictReader(f)
                  if start <= int(r["utc_us"]) < end]
    assert len(frames) == report["presents"]
    stamp, duration = max(frames,key=lambda p:p[1])
    extract_interval(native, start, end, output/"cell-copy-workers.json", segment="cell")
    result = {k:report[k] for k in ("seconds","presents","fps","worst_five_second_fps","p95_ms","max_ms")}
    with (native/"process-faults.csv").open(encoding="utf-8-sig") as f:
        faults = [(int(r["utc_us"]), int(r["hard_faults"])) for r in csv.DictReader(f)
                  if stamp-duration < int(r["utc_us"]) <= stamp]
    if len(faults)>=2:
        result["whole_process_hard_faults_between_samples_in_longest_frame"] = faults[-1][1]-faults[0][1]
        result["hard_fault_sample_seconds_in_longest_frame"] = (faults[-1][0]-faults[0][0])/1e6
    result.update({"longest_frame_end_s":round((stamp-start)/1e6,5),
                   "longest_frame_ms_from_present_trace":duration/1000,
                   "scope":"Cell benchmark only. Excluded from the B35 to A-102 route."})
    (output/"cell-only.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")


if __name__ == "__main__":
    measure(Path(sys.argv[1]),Path(sys.argv[2]))
