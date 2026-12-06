"""LaTeX papers -> clean Markdown for the RAG index.

    python scripts/convert_papers.py PAPERS_DIR data/

For every .tex in PAPERS_DIR:
  1. fix what pandoc drops: \\code{} and \\ph{} -> \\verb (inline code),
     \\seqsplit{} -> plain text, \\ddag etc. -> symbols, table column specs -> plain l
  2. pandoc LaTeX -> GitHub Markdown
  3. clean-up (MathML, HTML tables, links) from clean_md.py
  4. report places that still look like a dropped word, e.g. "in ;" or "( , )"
"""
import re
import subprocess
import sys
from pathlib import Path

from clean_md import clean

# Custom macros pandoc drops. Add more here if the check below still finds blanks.
VERBATIM_MACROS = ["code", "ph"]   # -> `inline code` (file, table, phase names)
PLAIN_MACROS = ["seqsplit"]        # -> plain text (SHA-256 hashes)
SYMBOLS = {"ddag": "‡", "dag": "†", "checkmark": "✓", "textdagger": "†", "textdaggerdbl": "‡"}

# Column specs with >{...} prefixes or p{...}/X columns make pandoc drop the
# leading number of cells ("24 of 154" -> "of 154", "5/21" -> "/21").
# Every tabular / tabularx / longtable spec is therefore rewritten to plain l columns.
TABLE_BEGIN = re.compile(r"\\begin\{(tabular|tabularx|longtable)\}(\[[^\]]*\])?")

SUSPICIOUS = re.compile(
    r"\w (?:in|as|with|by|see) [;,.)]|\(\s*[,;]?\s*\)|\(\s*,|,\s*,"
    r"|\|\s*(?:of|/)\s*\d|\|\s*\(\d+\s*%\)"   # "| of 154", "| (16 %)"
    r"|\|\s*\|(?!\s*$)"                                              # empty cell inside a row
)


def preprocess(tex: str) -> str:
    for name in VERBATIM_MACROS:
        def to_verb(m: re.Match) -> str:
            body = m.group(1)
            delim = next(c for c in "|!+@#" if c not in body)
            return f"\\verb{delim}{body}{delim}"
        tex = re.sub(rf"\\{name}\{{([^{{}}]*)\}}", to_verb, tex)
    for name in PLAIN_MACROS:
        tex = re.sub(rf"\\{name}\{{([^{{}}]*)\}}", r"\1", tex)

    for name, char in SYMBOLS.items():
        tex = re.sub(rf"\\{name}(?![a-zA-Z])(\{{\}})?", char, tex)

    return simplify_table_specs(tex)


def _group_end(s: str, i: int) -> int:
    """s[i] == '{' -> index just after the matching '}'."""
    depth = 0
    for j in range(i, len(s)):
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        if depth == 0:
            return j + 1
    raise ValueError("unbalanced braces in table spec")


def _count_columns(spec: str) -> int:
    n, i = 0, 0
    while i < len(spec):
        c = spec[i]
        if c in "@!><" and spec[i + 1:i + 2] == "{":      # @{..} !{..} >{..} <{..}: not columns
            i = _group_end(spec, i + 1)
        elif c in "pmb" and spec[i + 1:i + 2] == "{":     # p{width} m{..} b{..}
            n, i = n + 1, _group_end(spec, i + 1)
        elif c in "lcrXS":
            n, i = n + 1, i + 1
        else:
            i += 1
    return n


def simplify_table_specs(tex: str) -> str:
    out, pos = [], 0
    for m in TABLE_BEGIN.finditer(tex):
        if m.start() < pos:
            continue
        i = m.end()
        if m.group(1) == "tabularx":                      # skip the {width} argument
            i = _group_end(tex, tex.index("{", i))
        j = tex.index("{", i)
        end = _group_end(tex, j)
        spec = tex[j + 1:end - 1]
        n = _count_columns(spec)
        out.append(tex[pos:j] + "{" + ("l" * n if n else spec) + "}")
        pos = end
    out.append(tex[pos:])
    return "".join(out)


def convert(tex_path: Path, out_dir: Path) -> None:
    tex = preprocess(tex_path.read_text(encoding="utf-8"))
    md = subprocess.run(
        ["pandoc", "-f", "latex", "-t", "gfm", "--wrap=none"],
        input=tex, capture_output=True, text=True, check=True,
    ).stdout
    md = clean(md)
    out = out_dir / f"{tex_path.stem}.md"
    out.write_text(md, encoding="utf-8")

    hits = [(i, l.strip()) for i, l in enumerate(md.splitlines(), 1) if SUSPICIOUS.search(l)]
    print(f"{out.name}: {len(md):,} characters, {len(hits)} suspicious lines")
    for i, line in hits[:8]:
        print(f"    line {i}: {line[:110]}")


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.glob("*.tex")):
        convert(f, dst)
