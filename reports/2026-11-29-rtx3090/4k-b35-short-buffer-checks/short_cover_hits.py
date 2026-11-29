"""Match the renderer's batched clean-query counter to photographed native frames."""
import bisect
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path


def measure(folder, output):
    trial = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    route = json.loads((folder / "profile.json").read_text())["route"]
    start, end = (int(Path(route[key]).stem) / 1000 for key in ("start_image", "end_image"))
    with (folder / "frames.csv").open() as handle:
        frames = [float(row["elapsed_s"]) for row in csv.DictReader(handle)]
    samples = []
    ansi = re.compile(r"\x1b\[[\d;]*m")
    with (trial / "runtime.log").open(encoding="utf8", errors="replace") as native:
        for line in native:
            if "short_cover_hits" not in line:
                continue
            line = ansi.sub("", line)
            stamp = datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp()
            if start <= stamp <= end:
                count = int(re.search(r"short_cover_hits=(\d+)", line)[1])
                samples.append((stamp - start, count))
    if len(samples) < 2 or samples[-1][0] - samples[0][0] < 0.85 * (end - start):
        raise ValueError("Insufficient clean-query counter coverage")
    first, last = samples[0], samples[-1]
    presents = bisect.bisect_right(frames, last[0]) - bisect.bisect_right(frames, first[0])
    change = last[1] - first[1]
    with (output / "short-cover-counter.csv").open("w", newline="") as dest:
        writer = csv.writer(dest)
        writer.writerow(("elapsed_s", "cumulative_hits_in_completed_groups_of_256"))
        writer.writerows((round(time, 6), count) for time, count in samples)
    result = {"samples": len(samples), "sample_seconds": round(last[0] - first[0], 3),
              "counted_hits": change, "native_presents_between_samples": presents,
              "estimated_hits_per_present": round(change / presents, 1)}
    (output / "short-cover-counter.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    print(result)


if __name__ == "__main__":
    measure(Path(sys.argv[1]), Path(sys.argv[2]))
