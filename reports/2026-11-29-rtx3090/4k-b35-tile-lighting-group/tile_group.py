"""Verify which measured pipeline set contains the tile-lighting shaders from VIctory-NVIDIA #1273."""
import json
import sys
from pathlib import Path

# These are the four bound shader labels for this group, in the renderer's sorted order.
ids = ["2dc364df5d3278b8", "34fb51b8a0312e82", "3811b0734e389cd6", "940c2635dc1312f4"]
key = 0xcbf29ce484222325
for shader in ids:
    name = f"[compute {shader}]".encode("ascii")
    for byte in len(name).to_bytes(8, "little") + name:
        key = ((key ^ byte) * 0x100000001b3) & ((1 << 64) - 1)

summary = json.loads(Path(sys.argv[1]).read_text())
group, = [g for g in summary["groups"] if int(g["signature"]) == key and g["pipeline_names"] == len(ids)]
ms = 32 * group["sampled_gpu_ms"] / summary["native_presents_in_intervals"]
print(json.dumps(dict(group=group, bound_shader_ids=ids, stride=32, covered_presents=summary["native_presents_in_intervals"],
                      estimated_gpu_ms_per_present=round(ms, 3)), indent=2))
