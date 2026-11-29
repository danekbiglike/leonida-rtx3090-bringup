"""Compare linear colour-grading readback between separate D3D12 processes."""
import json
import os
from pathlib import Path
import re
import subprocess


def read_probe(exe, destination, mode, library, shift):
    env = os.environ.copy()
    for key in ("LIB66_LOAD", "LIB66_STORE", "SHIFT", "SWAP66", "SAMPLERS", "MANY_ROOTS", "PAST"):
        env.pop(key, None)
    env.update({"SM66": "1", "TEMP": str(destination), "TMP": str(destination), "SHIFT": str(shift)})
    if mode:
        env["LIB66_" + mode.upper()] = str(library)
    result = subprocess.run([exe], env=env, cwd=destination, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=55, check=True)
    assert "RTX 3090" in result.stdout
    if mode:
        assert ("probe66 loaded from the library" if mode == "load" else "probe66 stored") in result.stdout
    records = []
    row = r"^\s*(\d+) u\*33=\S+ got ([\d.]+) ([\d.]+) ([\d.]+)\s+linear ([\d.]+) nearest ([\d.]+)"
    for match in re.finditer(row, result.stdout, re.MULTILINE):
        sample, *rest = match.groups()
        r, g, b, linear, nearest = map(float, rest)
        records.append((int(sample), (r, g, b), linear, nearest))
    assert [record[0] for record in records] == list(range(64))
    return result.stdout, records


def main():
    folder = Path(__file__).resolve().parent
    dest = folder / "lut-probe"
    dest.mkdir(exist_ok=True)
    expected = {}
    info = {}
    for label, mode, lib, shift in (("direct", "", "zero", 0), ("store0", "store", "zero", 0),
                                    ("load0", "load", "zero", 0), ("wrong-order", "load", "zero", 10),
                                    ("store10", "store", "ten", 10), ("load10", "load", "ten", 10)):
        stdout, records = read_probe(folder / "lut3d_probe.exe", dest, mode, dest / (lib + ".bin"), shift)
        (dest / (label + ".log")).write_text(stdout, encoding="utf8")
        rgb = [r[1] for r in records]
        if label == "direct":
            expected = rgb
        linear = sum(max(abs(channel - row[2]) for channel in row[1]) <
                     max(abs(channel - row[3]) for channel in row[1]) for row in records)
        info[label] = dict(samples=len(rgb), nearer_to_linear=linear, matches_direct=sum(
            value == ref for value, ref in zip(rgb, expected)))
    (folder / "lut-results.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf8")
    assert all(info[label]["matches_direct"] == 64 and info[label]["nearer_to_linear"] == 64
               for label in ("direct", "store0", "load0", "store10", "load10"))
    print(json.dumps(info))


if __name__ == "__main__":
    main()
