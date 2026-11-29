"""Choose the original or a larger load group using the existing dispatch-size constant."""
import sys
from pathlib import Path
from make_loads import shaders


def variants(path):
    original = shaders(path)["eight"]
    start = original.index("    // Eight loads at once:")
    end = original.index("    [loop]\n    for (; at < hi;", start)
    core = original[start:end]
    variants = {"eight": original}
    for width, name in ((16, "single16"),(32, "single32")):
        larger = [f"        [loop] for (; at < hi && hi-at > {(width-1)*1024}u; at += {width*1024}u) {{"]
        larger += [f"            uint4 v{i} = now.Load4(at+{i*1024}u);" for i in range(width)]
        for i in range(width):
            larger += [f"            h = (h ^ v{i}) * uint4(0x01000193u,0x9E3779B1u,0x85EBCA77u,0xC2B2AE3Du);", "            h = h.yzwx ^ (h >> 15);"]
        larger.append("        }")
        middle = "    [branch] if (pieces == 1u) {\n" + "\n".join(larger) + "\n    } else {\n" + core + "    }\n"
        variants[name] = original[:start]+middle+original[end:]
    return variants


if __name__ == "__main__":
    path, out = map(Path,sys.argv[1:])
    for name, code in variants(path).items():
        (out/(name+".hlsl")).write_text(code)
