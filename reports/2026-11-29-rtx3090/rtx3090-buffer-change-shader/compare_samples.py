"""Compare paired D3D12 timestamp samples separately at each dispatch size and skew."""
import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def load(path):
    with path.open(encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
    by = defaultdict(dict)
    for r in rows:
        key = int(r["pieces_per_dispatch"]), int(r["skew"]), int(r["round"])
        name = r["kernel"]
        if name in by[key]:
            raise ValueError("Repeated sample")
        by[key][name] = [float(r[k]) for k in ("hash_us","compare_us","update_us")]
        if int(r["verified_bytes"]) != 64*key[0]*24:
            raise ValueError("Unexpected output size")
    if len(by)!=72 or any(set(values)!={"loop","unrolled","grouped"} for values in by.values()):
        raise ValueError("Incomplete 12-round experiment")
    return by


def compare(path):
    by = load(path)
    report = []
    for pieces in (1,4,16):
        for skew in (0,4096):
            pairs = [by[pieces,skew,i] for i in range(12)]
            for name in ("loop","unrolled","grouped"):
                medians = list(map(statistics.median,zip(*(p[name] for p in pairs))))
                ratios = [sum(p[name])/sum(p["loop"]) for p in pairs]
                report.append({"pieces_per_dispatch":pieces,"skew":skew,"kernel":name,
                               "median_hash_us":medians[0],"median_compare_us":medians[1],
                               "median_update_us":medians[2],"median_paired_total_ratio":round(statistics.median(ratios),4),
                               "faster_rounds":sum(r<1 for r in ratios),"rounds":len(pairs)})
    return report


if __name__ == "__main__":
    out = Path(sys.argv[1])
    runs = {Path(name).name:compare(Path(name)) for name in sys.argv[2:]}
    out.write_text(json.dumps(runs,indent=2)+"\n",encoding="utf8")
