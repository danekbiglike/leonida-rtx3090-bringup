"""Preserve the hash recurrence and use wider grouped loads only on single-piece dispatches."""
from pathlib import Path
import sys


def optimized(body):
    start = body.index("    // Eight loads at once:")
    end = body.index("    [loop]\n    for (; at < hi;",start)
    stock = body[start:end]
    wide = """    [branch] if (pieces == 1u) {
        [loop]
        for (; at < hi && hi - at > 31u * 1024u; at += 32u * 1024u) {
            uint4 samples[32];
            [unroll] for (uint i = 0; i < 32; ++i)
                samples[i] = now.Load4(at + i * 1024u);
            [unroll] for (uint j = 0; j < 32; ++j) {
                h = (h ^ samples[j]) * uint4(0x01000193u, 0x9E3779B1u, 0x85EBCA77u, 0xC2B2AE3Du);
                h = h.yzwx ^ (h >> 15);
            }
        }
    } else {
"""
    return body[:start] + wide + "".join("    "+line for line in stock.splitlines(keepends=True)) + "    }\n" + body[end:]


if __name__ == "__main__":
    original, out = map(Path,sys.argv[1:])
    out.write_text(optimized(original.read_text()))
