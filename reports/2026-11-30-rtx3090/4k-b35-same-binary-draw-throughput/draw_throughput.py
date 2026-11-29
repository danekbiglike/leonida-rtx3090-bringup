"""Sum the native draw counter on the complete escort and the same photographed side-wall view."""
import csv
import json
import sys
from pathlib import Path

def count(frames, window):
    begin, end = (round(window[k] * 1_000_000) for k in ("from_seconds", "to_seconds"))
    selected = [draws for t, draws in frames if begin <= t < end]
    if len(selected) != window["presents"]:
        raise ValueError("Frame count does not agree with the landmark window")
    return summarize(len(selected), sum(selected), end-begin)

def summarize(presents, draws, micros):
    return {"presents": presents, "draws": draws, "microseconds": micros,
            "draws_per_second": round(draws * 1_000_000 / micros),
            "mean_draws_per_present": round(draws / presents, 1)}

def measure(slower_csv, faster_csv, matched_file, output):
    matched = json.loads(matched_file.read_text())
    result = {}
    for label, csv_path in (("slower", slower_csv), ("faster", faster_csv)):
        with csv_path.open() as f:
            frames = [(round(float(r["elapsed_s"])*1_000_000), int(r["draw_calls"]))
                      for r in csv.DictReader(f)]
        row = {k: count(frames, matched[label][k]) for k in ("walk", "panel", "best_five")}
        total, panel = row["walk"], row["panel"]
        row["outside_panel"] = summarize(*(total[k]-panel[k] for k in ("presents","draws","microseconds")))
        result[label] = row
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")

if __name__ == "__main__":
    measure(*(Path(arg) for arg in sys.argv[1:]))
