"""Generate exact-order input-load variants of the buffer piece hash program."""
from pathlib import Path
import sys


def shaders(path):
    code = path.read_text().split('pub(crate) const CARD_COMPARE: &str = r#"',1)[1].split('"#;',1)[0]
    start = code.index("    // Eight loads at once:")
    end = code.index("    [loop]\n    for (; at < hi;", start)
    outputs = {"eight": code}
    for width, name in ((4, "four"), (16, "sixteen")):
        last = (width - 1) * 1024
        loop = ["    [loop]", f"    for (; at < hi && hi - at > {last}u; at += {width*1024}u) {{"]
        loop += [f"        uint4 v{i} = now.Load4(at + {i*1024}u);" for i in range(width)]
        for i in range(width):
            loop += [f"        h = (h ^ v{i}) * uint4(0x01000193u, 0x9E3779B1u, 0x85EBCA77u, 0xC2B2AE3Du);", "        h = h.yzwx ^ (h >> 15);"]
        loop.append("    }")
        outputs[name] = code[:start] + "\n".join(loop) + "\n" + code[end:]
    return outputs


if __name__ == "__main__":
    path, out = map(Path, sys.argv[1:])
    for name, code in shaders(path).items():
        (out/(name+".hlsl")).write_text(code)
