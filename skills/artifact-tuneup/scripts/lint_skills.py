#!/usr/bin/env python3
"""lint_skills.py — mechanical best-practice checks on skills. Read-only, stdlib-only.

Checks (see references/skill-best-practices.md for the why behind each):
  L1  SKILL.md over 500 lines
  L2  workflow/reference .md over 100 lines with no "## Contents" block
  L3  file in references/ not named anywhere in SKILL.md (reachable only via a workflow)
  L4  pinned dated model ID (e.g. claude-sonnet-4-6) instead of an alias
  L5  description missing, or under 20 words (undertriggers)
  L6  body says PARTIAL/stub/not yet built but the description doesn't say so
  L7  script referenced but the file doesn't exist
  L8  frontmatter name doesn't match the directory name

  python3 lint_skills.py                       # all skills in the source dir
  python3 lint_skills.py --skill my-skill      # one skill
  python3 lint_skills.py --root PATH           # another skills dir

The default root is the first entry of $TUNEUP_SKILLS_SOURCE (a ':'-separated
list of skill source dirs), else ~/.claude/skills.
"""
import argparse, glob, os, re

_SRC = [p for p in os.environ.get("TUNEUP_SKILLS_SOURCE", "").split(os.pathsep) if p]
ROOT = os.path.expanduser(_SRC[0] if _SRC else "~/.claude/skills")
MODEL_RE = re.compile(r"\bclaude-(?:opus|sonnet|haiku|fable)-\d[\w.-]*")
PARTIAL_RE = re.compile(r"\b(PARTIAL|partial build|stubbed|not yet built|TODO: build)\b")


def fm(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    return m.group(1) if m else ""


def desc_of(front):
    m = re.search(r"^description:\s*([|>][-+]?\s*\n((?:[ \t]+.*\n?)+)|.+)$", front, re.M)
    if not m:
        return ""
    return (m.group(2) or m.group(1)).strip()


def lint(skill_dir):
    out = []
    sp = os.path.join(skill_dir, "SKILL.md")
    try:
        text = open(sp, encoding="utf-8", errors="replace").read()
    except OSError:
        return [("L0", "no SKILL.md")]
    name = os.path.basename(skill_dir)
    front = fm(text)
    lines = text.count("\n") + 1
    if lines > 500:
        out.append(("L1", f"SKILL.md is {lines} lines (>500)"))
    for f in glob.glob(os.path.join(skill_dir, "workflows", "**", "*.md"), recursive=True) + \
             glob.glob(os.path.join(skill_dir, "references", "**", "*.md"), recursive=True):
        t = open(f, encoding="utf-8", errors="replace").read()
        n = t.count("\n") + 1
        if n > 100 and not re.search(r"^#+\s*Contents\b", t, re.M):
            out.append(("L2", f"{os.path.relpath(f, skill_dir)} is {n} lines, no ## Contents"))
    for f in glob.glob(os.path.join(skill_dir, "references", "**", "*"), recursive=True):
        if os.path.isfile(f):
            rel = os.path.relpath(f, skill_dir)
            if rel not in text and os.path.basename(f) not in text:
                out.append(("L3", f"{rel} not named in SKILL.md"))
    for f in [sp] + glob.glob(os.path.join(skill_dir, "**", "*.md"), recursive=True):
        if "/tests/" in f:
            continue
        for m in set(MODEL_RE.findall(open(f, encoding="utf-8", errors="replace").read())):
            out.append(("L4", f"{os.path.relpath(f, skill_dir)} pins {m}"))
    d = desc_of(front)
    if not d:
        out.append(("L5", "no description"))
    elif len(d.split()) < 20:
        out.append(("L5", f"description only {len(d.split())} words"))
    body = text[len(front):]
    if PARTIAL_RE.search(body) and not PARTIAL_RE.search(d):
        out.append(("L6", "body marks it partial; description doesn't"))
    for m in set(re.findall(r"scripts/[\w./-]+\.(?:py|sh|js|mjs|ts)", text)):
        if not os.path.exists(os.path.join(skill_dir, m)):
            out.append(("L7", f"references missing {m}"))
    fn = re.search(r"^name:\s*(\S+)", front, re.M)
    if fn and fn.group(1).strip("'\"") != name:
        out.append(("L8", f"name: {fn.group(1)} ≠ dir {name}"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--skill")
    ap.add_argument("--top", type=int, default=80, help="max findings printed")
    a = ap.parse_args()
    dirs = [os.path.join(a.root, a.skill)] if a.skill else \
        sorted(os.path.dirname(p) for p in glob.glob(os.path.join(a.root, "*", "SKILL.md")))
    total, shown, clean = 0, 0, 0
    for d in dirs:
        f = lint(d)
        if not f:
            clean += 1; continue
        total += len(f)
        if shown < a.top:
            print(os.path.basename(d))
            for code, msg in f:
                if shown >= a.top:
                    break
                print(f"  {code} {msg}"); shown += 1
    if shown < total:
        print(f"… {total - shown} more findings (narrow with --skill)")
    print(f"\n{len(dirs)} skills · {clean} clean · {total} findings")


if __name__ == "__main__":
    main()
