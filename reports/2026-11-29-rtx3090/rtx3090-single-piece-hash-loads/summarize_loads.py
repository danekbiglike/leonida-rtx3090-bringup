"""Summarize exact-output D3D12 timings, pairing shader measurements within a round."""
import csv
import json
import statistics
import sys
from pathlib import Path


def measure(path):
    by = {}
    with path.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            n, skew, rnd = (int(row[k]) for k in ("pieces_per_dispatch", "skew", "round"))
            if int(row["verified_bytes"]) != 64*n*24:
                raise ValueError("Partial output comparison")
            key = (n, skew, rnd)
            sample = by.setdefault(key, {})
            shader = row["kernel"]
            if shader in sample:
                raise ValueError("Duplicate kernel")
            sample[shader] = [float(row[k]) for k in ("hash_us", "compare_us", "update_us")]
    if len(by) != 300 or any(set(v) != {"eight","compact","single32"} for v in by.values()):
        raise ValueError("Incomplete comparisons")
    results = []
    for n in (1,2,4,8,16):
        for skew in (0,16,4096,32784,60000):
            rounds = [by[n,skew,i] for i in range(12)]
            ratios = [sum(r["compact"])/sum(r["eight"]) for r in rounds]
            results.append(dict(pieces=n,skew=skew,ratio=round(statistics.median(ratios),5),
                faster=sum(v<1 for v in ratios),rounds=len(rounds),
                reference_us=[round(statistics.median(r["eight"][i] for r in rounds),3) for i in range(3)],
                compact_us=[round(statistics.median(r["compact"][i] for r in rounds),3) for i in range(3)]))
    return results


if __name__ == "__main__":
    dest, *files = map(Path,sys.argv[1:])
    dest.write_text(json.dumps({f.name:measure(f) for f in files},indent=2)+"\n")
