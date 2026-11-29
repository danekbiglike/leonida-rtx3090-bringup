"""Compare four sequential warmups of the same previously drawn pipelines."""
import csv
import json
import statistics
import sys
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def summarize(source, destination):
    labels = ("first16", "repeat16", "store16", "verify16")
    batches = {label: read(source / f"{label}.json") for label in labels}
    expected = batches["first16"]["requested"]
    assert len(set(expected)) == len(expected) == 16
    for batch in batches.values():
        assert batch["exit_code"] == 0 and batch["requested"] == expected
        assert [row["index"] for row in batch["measured"]] == expected
        assert all(row["created"] for row in batch["measured"])
    for first, second in (labels[:2], labels[2:]):
        assert batches[first]["sha256"] == batches[second]["sha256"]
    totals = {}
    for label, batch in batches.items():
        times = [row["elapsed_ms"] for row in batch["measured"]]
        totals[label] = dict(successful=len(times), sum_ms=round(sum(times), 2),
                             median_ms=round(statistics.median(times), 2),
                             renderer_sha256=batch["sha256"].lower())
    initial = next(row for row in read(source / "clone-initial.json") if row["file"] == "host-pipelines.bin")
    after = read(source / "after-offline-library.json")
    summary = dict(batches=totals, library_bytes_before=initial["bytes"], library_bytes_after=after["bytes"],
                   same_library_sha256=initial["sha256"] == after["sha256"])
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "offline-warmups.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")
    with (destination / "offline-warmups.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("selection_rank", *labels))
        for rank in range(len(expected)):
            writer.writerow((rank + 1, *(batches[label]["measured"][rank]["elapsed_ms"] for label in labels)))


if __name__ == "__main__":
    summarize(*(Path(arg) for arg in sys.argv[1:]))
