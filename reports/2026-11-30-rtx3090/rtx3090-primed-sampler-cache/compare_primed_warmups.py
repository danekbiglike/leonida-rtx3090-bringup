"""Compare identical selected pipeline entries across isolated renderer processes."""
import csv
import json
from pathlib import Path
import sys


def read(file):
    return json.loads(file.read_text(encoding="utf-8-sig"))


def compare(records, verification, destination):
    names = ("store16", "verify16", "primed-store16", "primed-load16")
    batches = {name: read(records / (name + ".json")) for name in names}
    indices = batches[names[0]]["requested"]
    if len(set(indices)) != 16:
        raise ValueError("Expected sixteen distinct entries")
    for name, batch in batches.items():
        if batch["exit_code"] or batch["requested"] != indices or [
            row["index"] for row in batch["measured"] if row["created"]
        ] != indices:
            raise ValueError("Incomplete batch " + name)
    for a, b in (names[:2], names[2:]):
        if batches[a]["sha256"] != batches[b]["sha256"] or batches[a]["trial"] == batches[b]["trial"]:
            raise ValueError("Need independent processes of the same writer")
    dest = Path(destination)
    dest.mkdir(exist_ok=True, parents=True)
    with (dest / "paired-entries.csv").open("w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(("entry_rank", *names))
        for i in range(16):
            writer.writerow((i + 1, *(batch["measured"][i]["elapsed_ms"] for batch in batches.values())))
    result = {name: {"total_ms": round(sum(r["elapsed_ms"] for r in batch["measured"]), 2),
                     "writer_sha256": batch["sha256"].lower()} for name, batch in batches.items()}
    for name in names[2:]:
        measured = read(verification / (name + ".json"))
        result[name].update(library_bytes=measured["library_bytes"], library_sha256=measured["library_sha256"].lower())
    result["seed_bytes"] = next(item["bytes"] for item in read(verification / "cache-before.json")
                                if item["file"] == "host-pipelines.bin")
    (dest / "batch-summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    return result


if __name__ == "__main__":
    print(json.dumps(compare(*(Path(arg) for arg in sys.argv[1:]))))
