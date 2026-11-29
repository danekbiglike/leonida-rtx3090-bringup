"""Account for activity on the renderer's Windows 3D engine during a native walk."""
import bisect
import csv
import json
import sys
from pathlib import Path


def measure(folder):
    state = json.loads((folder / "local-trial.json").read_text())
    trial = Path(state["trial"])
    route = json.loads((folder / "profile.json").read_text())["route"]
    first, last = (int(Path(route[key]).stem) for key in ("start_image", "end_image"))
    with (trial / "frame-times.csv").open(encoding="utf-8-sig") as file:
        frames = [int(r["utc_us"]) for r in csv.DictReader(file)]
    assert frames == sorted(frames)
    previous = None
    rows = []
    with (trial / "gpu-engines.csv").open(encoding="utf-8-sig") as file:
        next(file)
        for line in file:
            stamp, engine, percent = line.strip().split(",", 2)
            if engine != "eng_0_engtype_3d":
                continue
            before, previous = previous, int(stamp)
            if before is None or not first <= before < previous <= last:
                continue
            duration = previous - before
            if duration > 4000:
                continue
            busy = float(percent.replace(",", "."))
            if not 0 <= busy <= 100.01:
                raise ValueError(f"Invalid 3D counter in {folder.name}")
            count = bisect.bisect_right(frames, previous * 1000) - bisect.bisect_right(frames, before * 1000)
            rows.append((before-first, previous-first, duration, busy, count))
    seconds = sum(r[2] for r in rows)/1000
    if seconds < .75 * (last-first)/1000:
        raise ValueError(f"Insufficient coverage in {folder.name}")
    presents = sum(r[4] for r in rows)
    active = sum(r[2]*r[3]/100 for r in rows)
    return rows, {"intervals": len(rows), "seconds": round(seconds, 3), "presents": presents,
                  "measured_fps": round(presents/seconds, 2), "engine_busy_percent": round(active/(10*seconds), 2),
                  "estimated_3d_active_ms_per_present": round(active/presents, 2)}


if __name__ == "__main__":
    output = Path(sys.argv[1])
    result = {}
    with (output/"graphics-time.csv").open("w", newline="") as out:
        w = csv.writer(out)
        w.writerow(("run", "from_ms", "to_ms", "duration_ms", "engine_busy_percent", "native_presents"))
        for folder in map(Path, sys.argv[2:]):
            rows, result[folder.name] = measure(folder)
            w.writerows((folder.name, *r) for r in rows)
    (output/"graphics-time.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
