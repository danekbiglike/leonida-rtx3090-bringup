"""Create exact-order variants of the renderer's final serial hash reduction."""
import sys
from pathlib import Path


def variants(source):
    body = source.split('pub(crate) const CARD_COMPARE: &str = r#"',1)[1].split('"#;',1)[0]
    first = body.index("    [loop]\n    for (uint i = 1u; i < 64u; ++i)")
    end = body.index("    if (compare != 0u)",first)
    original = body[first:end]
    operations = original.split("{\n",1)[1].rsplit("    }",1)[0]
    assert operations.count("parts[i]") == 1
    grouped = "    [loop]\n    for (uint i=1u; i<=57u; i+=4u) {\n"
    grouped += "".join(f"        uint4 p{j} = parts[i+{j}u];\n" for j in range(4))
    grouped += "".join(operations.replace("parts[i]",f"p{j}") for j in range(4))+"    }\n"
    grouped += "".join(operations.replace("parts[i]",f"parts[{j}]") for j in range(61,64))
    return {"loop":body,"unrolled":body[:first]+original.replace("[loop]","[unroll]")+body[end:],
            "grouped":body[:first]+grouped+body[end:]}


if __name__ == "__main__":
    path,output = map(Path,sys.argv[1:])
    for name,body in variants(path.read_text(encoding="utf8")).items():
        (output/(name+".hlsl")).write_text(body,encoding="utf8")
