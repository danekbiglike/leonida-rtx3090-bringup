"""Join native presents and one-second submission reports to the GPU samples inside each photographed walk."""
import csv
import json
import statistics
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from compare_walks import compare


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def explain(folder, output):
    route = read(folder/"profile.json")["route"]
    quality = read(folder/"quality.json")
    trial = Path(read(folder/"local-trial.json")["trial"])
    first, last = (int(Path(route[k]).stem)/1000 for k in ("start_image", "end_image"))
    with (folder/"frames.csv").open() as stream:
        frames = [(float(r["elapsed_s"]), int(r["present_interval_us"])/1000, int(r["draw_calls"]))
                  for r in csv.DictReader(stream)]
    with (folder/"submission-phases.csv").open() as stream:
        phases = [{k:float(v) for k,v in row.items()} for row in csv.DictReader(stream)]
    with (trial/"gpu.csv").open(encoding="utf-8-sig") as stream:
        gpu = [(datetime.strptime(row["timestamp"], "%Y/%m/%d %H:%M:%S.%f").timestamp(),
                row["pstate"], float(row["clocks.current.graphics [MHz]"]), float(row["power.draw [W]"]))
               for row in csv.DictReader(stream, skipinitialspace=True)]
    gpu = [sample for sample in gpu if first <= sample[0] < last]
    ms = [frame[1] for frame in frames]
    result = {"route":route,"renderer_sha256":quality["renderer_sha256"],
              "working_set_limit_gib":quality["working_set_limit_gib"], "output":quality["output_pixels"],
              "median_draws":statistics.median(frame[2] for frame in frames),
              "mean_present_ms":statistics.mean(ms), "median_present_ms":statistics.median(ms),
              "mean_present_clipped_at_125_ms":statistics.mean(min(x,125) for x in ms),
              "mean_excess_over_125_ms":statistics.mean(max(x-125,0) for x in ms),
              "intervals_above_250_ms":sum(x>250 for x in ms),
              "pipeline_building_counts":[s[2] for s in quality["draw_samples"]],
              "gpu_clock_mhz_median":statistics.median(s[2] for s in gpu),
              "gpu_board_w_mean":statistics.mean(s[3] for s in gpu),
              "pstates":dict(Counter(s[1] for s in gpu)), "gpu_samples":len(gpu),
              "min_free_physical_gib":quality["min_free_physical_gib"],
              "phase_medians_ms":{k:statistics.median(r[k] for r in phases) for k in
                    ("total","list_steps","refresh_in_steps","wait_flights","wait_heap_records","gpu_copy_preparation")}}
    with (output/(folder.name+"-gpu.csv")).open("w",newline="") as stream:
        w=csv.writer(stream);w.writerow(("elapsed_s","pstate","clock_mhz","board_w"))
        w.writerows((round(t-first,3),state,clock,watt) for t,state,clock,watt in gpu)
    return result


if __name__ == "__main__":
    a,b,out = (Path(s) for s in sys.argv[1:])
    out.mkdir(exist_ok=True,parents=True)
    result={p.name:explain(p,out) for p in (a,b)}
    assert result[a.name]["renderer_sha256"] == result[b.name]["renderer_sha256"]
    result["common_draw_bands"] = compare(a/"frames.csv",b/"frames.csv")
    (out/"variance.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
