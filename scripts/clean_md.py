"""Clean pandoc gfm output of LaTeX papers for RAG indexing.

- MathML blocks -> their original TeX ($...$)
- $`...`$ inline math and ```math blocks -> plain $...$
- internal cross-reference links <a href="#sec:x" ...>4</a> -> plain text
- leftover <div ...>, </div>, {#tab:...} labels -> removed
Usage: python clean_md.py data/*.md   (files are rewritten in place)
"""
import re
import sys
from pathlib import Path

def clean(text: str) -> str:
    # MathML with TeX annotation -> $tex$
    text = re.sub(
        r'<math[^>]*>.*?<annotation encoding="application/x-tex">(.*?)</annotation>.*?</math>',
        lambda m: f"${m.group(1)}$", text, flags=re.S)
    # gfm inline math $`x`$ -> $x$
    text = re.sub(r"\$`(.*?)`\$", r"$\1$", text)
    # ```math blocks -> $$ ... $$ (drop equation environment)
    text = re.sub(r"``` math\s*\n(.*?)```",
                  lambda m: "$$" + re.sub(r"\\(begin|end)\{equation\*?\}", "", m.group(1)).strip() + "$$",
                  text, flags=re.S)
    # cross-reference links -> link text
    text = re.sub(r'<a href="#[^"]*"[^>]*>(.*?)</a>', r"\1", text)
    # leftover \ensuremath inside math is harmless but noisy
    text = text.replace("\\ensuremath", "")
    # HTML tables -> one line per row, cells separated by " | "
    text = re.sub(r"<caption>(.*?)</caption>", lambda m: "Table: " + " ".join(m.group(1).split()), text, flags=re.S)
    text = re.sub(r"</t[dh]>\s*<t[dh][^>]*>", " | ", text)
    text = re.sub(r"</?t[dhr][^>]*>|</?table[^>]*>", "", text)
    # html line breaks and simple tags
    text = re.sub(r"<br\s*/?>", " ", text)
    text = re.sub(r"</?(p|div|span|thead|tbody|semantics)[^>]*>", "", text)
    # pandoc labels {#tab:x}
    text = re.sub(r"\s*\{#[\w:.-]+\}", "", text)
    # collapse 3+ blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text

if __name__ == "__main__":
    for p in map(Path, sys.argv[1:]):
        before = p.read_text(encoding="utf-8")
        after = clean(before)
        p.write_text(after, encoding="utf-8")
        print(f"{p.name}: {len(before):,} -> {len(after):,} characters")
