#!/usr/bin/env python3
"""Split a markdown article into windows and legal image slots.

Usage: slots.py <article.md> [--interval 500]

Prints JSON to stdout: summary, windows (line ranges + signal counts + slots),
and existing image refs. Line numbers are 1-indexed lines of the whole file,
so the agent can Read a window with offset/limit instead of loading it all.

A slot is the boundary *after* a block. Never inside a code fence, list,
table, blockquote or HTML block; never after a heading; never after a
paragraph ending in ':' (it introduces whatever follows).
"""
import argparse
import json
import re
import sys
from pathlib import Path

IMG_RE = re.compile(r'!\[([^\]]*)\]\(([^)\s]+)[^)]*\)|<img\s[^>]*src=["\']([^"\']+)["\']', re.I)
FENCE_RE = re.compile(r'^\s{0,3}(```|~~~)')
LIST_RE = re.compile(r'^\s*([-*+]|\d+[.)])\s+')
WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'\-]*")

SIGNALS = {
    "numbers": re.compile(r'(?<![\w#])\$?\d[\d,.]*\s?(%|ms|s\b|x\b|k\b|gb|mb|tokens?|users?|hours?|minutes?)?', re.I),
    "steps": re.compile(r'\b(first|then|next|after that|finally|step \d+|once .* is done)\b', re.I),
    "comparison": re.compile(r'\b(vs\.?|versus|compared (to|with)|faster|slower|cheaper|better than|worse than|instead of)\b', re.I),
    "components": re.compile(r'\b(calls?|talks to|sits on|layer|service|server|database|api|queue|cache|worker|client|endpoint|pipeline|agent|plugin|module)\b', re.I),
    "metaphor": re.compile(r'\b(like a|as if|imagine|picture this|think of it as)\b', re.I),
}


def split_frontmatter(lines):
    """Return index of the first body line (0-based)."""
    if lines and lines[0].strip() == '---':
        for i in range(1, len(lines)):
            if lines[i].strip() in ('---', '...'):
                return i + 1
    return 0


def parse_blocks(lines, start):
    """Group body lines into blocks. Each block: type, start, end (0-based, inclusive), text."""
    blocks = []
    i = start
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        b_start = i
        if FENCE_RE.match(line):
            marker = FENCE_RE.match(line).group(1)
            i += 1
            while i < n and not lines[i].lstrip().startswith(marker):
                i += 1
            blocks.append(("code", b_start, min(i, n - 1)))
            i += 1
            continue
        if line.lstrip().startswith('#'):
            blocks.append(("heading", i, i))
            i += 1
            continue
        if IMG_RE.fullmatch(line.strip()) or (line.strip().startswith('![') and line.strip().endswith(')')):
            blocks.append(("image", i, i))
            i += 1
            continue
        if line.lstrip().startswith('|'):
            kind = "table"
        elif line.lstrip().startswith('>'):
            kind = "quote"
        elif LIST_RE.match(line):
            kind = "list"
        elif line.lstrip().startswith('<'):
            kind = "html"
        else:
            kind = "para"
        i += 1
        while i < n:
            nxt = lines[i]
            if not nxt.strip():
                # a list or html block may continue after a blank line
                j = i + 1
                while j < n and not lines[j].strip():
                    j += 1
                if kind == "list" and j < n and (LIST_RE.match(lines[j]) or lines[j].startswith(('  ', '\t'))):
                    i = j
                    continue
                break
            if FENCE_RE.match(nxt) and kind != "list":
                break
            if nxt.lstrip().startswith('#'):
                break
            if kind == "list" and FENCE_RE.match(nxt):
                # fenced code nested in a list item: swallow it
                marker = FENCE_RE.match(nxt).group(1)
                i += 1
                while i < n and not lines[i].lstrip().startswith(marker):
                    i += 1
            i += 1
        blocks.append((kind, b_start, i - 1))
    out = []
    for kind, s, e in blocks:
        out.append({"type": kind, "start": s, "end": e, "text": "\n".join(lines[s:e + 1])})
    return out


def prose_words(block):
    if block["type"] in ("code", "html", "image"):
        return 0
    return len(WORD_RE.findall(block["text"]))


def first_words(text, n=8):
    words = re.sub(r'[#>*_`|\-]+', ' ', text).split()
    return " ".join(words[:n])


def analyze(path, interval):
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    body_start = split_frontmatter(lines)
    blocks = parse_blocks(lines, body_start)

    heading = None
    offset = 0
    for b in blocks:
        b["heading"] = heading
        b["word_offset"] = offset
        offset += prose_words(b)
        if b["type"] == "heading":
            heading = b["text"].lstrip('#').strip()
    total = offset

    images = []
    for idx, line in enumerate(lines):
        for m in IMG_RE.finditer(line):
            images.append({"line": idx + 1, "alt": m.group(1), "ref": m.group(2) or m.group(3)})

    slots = []
    for k, b in enumerate(blocks):
        if b["type"] in ("heading", "image"):
            continue
        if b["type"] == "para" and b["text"].rstrip().endswith(':'):
            continue
        nxt = blocks[k + 1] if k + 1 < len(blocks) else None
        if nxt and nxt["type"] == "image":
            continue  # an image already sits here
        slots.append({
            "slot": len(slots),
            "after_line": b["end"] + 1,
            "after_type": b["type"],
            "after": first_words(b["text"]),
            "word_offset": b["word_offset"] + prose_words(b),
            "heading": b["heading"],
        })

    nwin = max(1, total // interval) if total >= interval else 0
    windows = []
    for w in range(nwin):
        lo = w * interval
        hi = total + 1 if w == nwin - 1 else (w + 1) * interval
        wb = [b for b in blocks if lo <= b["word_offset"] < hi]
        if not wb:
            continue
        text = "\n".join(b["text"] for b in wb if b["type"] != "code")
        sig = {k: len(r.findall(text)) for k, r in SIGNALS.items()}
        sig["code_fences"] = sum(1 for b in wb if b["type"] == "code")
        sig["list_items"] = sum(len(LIST_RE.findall(b["text"])) for b in wb if b["type"] == "list")
        windows.append({
            "window": w,
            "words": [lo, min(hi, total)],
            "lines": [wb[0]["start"] + 1, wb[-1]["end"] + 1],
            "headings": [b["text"].lstrip('#').strip() for b in wb if b["type"] == "heading"],
            "signals": sig,
            "slots": [s["slot"] for s in slots if lo < s["word_offset"] <= hi],
            "existing_images": [im["line"] for im in images
                                if wb[0]["start"] + 1 <= im["line"] <= wb[-1]["end"] + 1],
        })

    code_fences = sum(1 for b in blocks if b["type"] == "code")
    return {
        "summary": {
            "file": str(path),
            "body_start_line": body_start + 1,
            "prose_words": total,
            "interval": interval,
            "windows": len(windows),
            "slots": len(slots),
            "code_fences": code_fences,
            "existing_images": len(images),
            "looks_technical": code_fences >= 3,
        },
        "windows": windows,
        "slots": slots,
        "existing_images": images,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("article")
    ap.add_argument("--interval", type=int, default=500)
    a = ap.parse_args()
    if not Path(a.article).is_file():
        sys.exit(f"not a file: {a.article}")
    print(json.dumps(analyze(a.article, a.interval), indent=1))


if __name__ == "__main__":
    main()
