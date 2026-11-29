"""Export the native transfer times and the portion belonging to the scored walk."""
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path


def collect(folder, output):
    native = Path(json.loads((folder / "local-trial.json").read_text())["trial"])
    route = json.loads((folder / "profile.json").read_text())["route"]
    first, last = (int(Path(route[key]).stem) / 1000 for key in ("start_image", "end_image"))
    records = []
    fields = ("elapsed_us", "span_bytes", "setup_us", "read_title_us", "find_words_us",
              "apply_words_us", "publish_us", "move_us")
    with (native / "runtime.log").open(encoding="utf8", errors="replace") as source:
        for line in source:
            if "slow_transfer" not in line or "transfer" not in line:
                continue
            line = re.sub(r"\x1b\[[\d;]*m", "", line)
            stamp = datetime.fromisoformat(line.split()[0].replace("Z", "+00:00")).timestamp()
            params = dict(re.findall(r'\b([a-z_]+)=(\d+)\b', line))
            if "span_bytes" not in params or "elapsed_us" not in params:
                continue
            kind = re.search(r'\bkind="([^"]+)"', line)
            tag = kind.group(1) if kind else "plain detail" if "slow plain transfer" in line else "unclassified"
            start = stamp - int(params["elapsed_us"]) / 1e6
            which = "inside" if first <= start and stamp <= last else "overlaps" if start < last and stamp > first else "outside"
            records.append({"walk": which, "end_relative_s": round(stamp-first, 6), "kind": tag,
                            **{k: int(params[k]) if k in params else "" for k in fields}})
    with (output / "slow-transfers.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, ("walk", "end_relative_s", "kind", *fields))
        writer.writeheader()
        writer.writerows(records)
    def summary(items):
        # A plain copy inside take() has both an outer and an inner timer.
        by_kind = {}
        for item in items:
            by_kind.setdefault(item["kind"], []).append(item)
        return {kind: {"count": len(events), "longest": max(events, key=lambda r: r["elapsed_us"])}
                for kind, events in sorted(by_kind.items())}
    result = {key: summary([r for r in records if r["walk"] == key]) for key in ("inside", "overlaps", "outside")}
    (output / "slow-transfers.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    print(json.dumps(result))


if __name__ == "__main__":
    collect(*(Path(x) for x in sys.argv[1:]))
