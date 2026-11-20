#!/usr/bin/env python3
"""inventory.py — list every agent artifact and when it last did something.

Covers CLAUDE.md files, skills (optional source dirs + ~/.claude/skills + project
.claude/skills), agents, slash commands, and hooks. "Last used" comes from Claude
Code session transcripts (~/.claude/projects/*/*.jsonl): Skill tool calls, Agent
subagent_type, and <command-name> slash commands. Hooks are not visible in
transcripts, so for hooks it checks the thing that does break silently: whether
the script a hook calls still exists.

Read-only, stdlib-only. Prints a bounded table; --json writes everything.

  python3 inventory.py                    # last 90 days of transcripts
  python3 inventory.py --days 0           # all history
  python3 inventory.py --project PATH     # also scan PATH/.claude and PATH/CLAUDE.md
  python3 inventory.py --sessions SKILL   # list transcripts where SKILL was used
  python3 inventory.py --json out.json --top 40
  python3 inventory.py --source DIR       # a skills source dir that gets synced or
                                          # symlinked into ~/.claude/skills (repeatable;
                                          # or set TUNEUP_SKILLS_SOURCE=dir1:dir2)
"""
import argparse, glob, json, os, re, shlex, sys, time
from collections import defaultdict

HOME = os.path.expanduser("~")
PROJECTS = os.path.join(HOME, ".claude", "projects")
CMD_RE = re.compile(r"<command-name>/?([^<\s]+)</command-name>")


def mtime_days(p):
    try:
        return (time.time() - os.path.getmtime(p)) / 86400.0
    except OSError:
        return None


def scan_transcripts(days):
    """Return {kind: {name: {"count", "last_ts", "sessions": set}}}."""
    use = {"skill": defaultdict(lambda: {"count": 0, "last_ts": "", "sessions": set()}),
           "agent": defaultdict(lambda: {"count": 0, "last_ts": "", "sessions": set()}),
           "command": defaultdict(lambda: {"count": 0, "last_ts": "", "sessions": set()})}
    scanned = 0
    for path in glob.glob(os.path.join(PROJECTS, "**", "*.jsonl"), recursive=True):
        d = mtime_days(path)
        if days and (d is None or d > days):
            continue
        scanned += 1
        try:
            fh = open(path, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for line in fh:
                # cheap substring gate before json parsing — transcripts are large
                has_tool = '"tool_use"' in line and ('"Skill"' in line or '"Agent"' in line or '"Task"' in line)
                has_cmd = "<command-name>" in line
                if not (has_tool or has_cmd):
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                ts = rec.get("timestamp", "") or ""
                msg = rec.get("message") or {}
                content = msg.get("content")
                hits = []
                if isinstance(content, list):
                    for b in content:
                        if not isinstance(b, dict):
                            continue
                        if b.get("type") == "tool_use":
                            inp = b.get("input") or {}
                            if b.get("name") == "Skill":
                                n = inp.get("skill") or inp.get("command")
                                if n:
                                    hits.append(("skill", n))
                            elif b.get("name") in ("Agent", "Task"):
                                n = inp.get("subagent_type")
                                if n:
                                    hits.append(("agent", n))
                        elif b.get("type") == "text" and rec.get("type") == "user":
                            hits += [("command", m) for m in CMD_RE.findall(b.get("text", ""))]
                elif isinstance(content, str) and rec.get("type") == "user":
                    hits += [("command", m) for m in CMD_RE.findall(content)]
                for kind, name in hits:
                    name = name.lstrip("/")
                    u = use[kind][name]
                    u["count"] += 1
                    u["sessions"].add(path)
                    if ts > u["last_ts"]:
                        u["last_ts"] = ts
    return use, scanned


def front(path, key):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            head = fh.read(4000)
    except OSError:
        return ""
    m = re.search(rf"^{key}:\s*(.+)$", head, re.M)
    return m.group(1).strip().strip("'\"") if m else ""


def collect_artifacts(project, sources=()):
    arts = []
    roots = [("global", os.path.join(HOME, ".claude"))]
    if project:
        roots.append(("project", os.path.join(os.path.abspath(project), ".claude")))
    # CLAUDE.md / AGENTS.md
    cands = [os.path.join(HOME, ".claude", "CLAUDE.md")]
    if project:
        cands += [os.path.join(project, "CLAUDE.md"), os.path.join(project, "AGENTS.md")]
    seen = set()
    for c in cands:
        if os.path.exists(c):
            real = os.path.realpath(c)
            if real in seen:
                continue
            seen.add(real)
            arts.append({"kind": "claude-md", "name": c.replace(HOME, "~"), "path": real,
                         "lines": sum(1 for _ in open(real, errors="replace"))})
    # skills: a source dir (synced/symlinked into ~/.claude/skills) is the master;
    # same-named copies in ~/.claude/skills are not double-listed
    ss_names = set()
    for ss in sources:
        for d in sorted(glob.glob(os.path.join(os.path.expanduser(ss), "*", "SKILL.md"))):
            n = os.path.basename(os.path.dirname(d))
            if n in ss_names:
                continue
            ss_names.add(n)
            arts.append({"kind": "skill", "name": n, "path": os.path.dirname(d), "where": "source"})
    for scope, root in roots:
        for d in sorted(glob.glob(os.path.join(root, "skills", "*", "SKILL.md"))):
            n = os.path.basename(os.path.dirname(d))
            if scope == "global" and n in ss_names:
                continue
            arts.append({"kind": "skill", "name": n, "path": os.path.dirname(d),
                         "where": "claude-only" if scope == "global" else "project"})
        for f in sorted(glob.glob(os.path.join(root, "agents", "**", "*.md"), recursive=True)):
            arts.append({"kind": "agent", "name": front(f, "name") or os.path.splitext(os.path.basename(f))[0],
                         "path": f, "where": scope, "model": front(f, "model") or "MISSING"})
        for f in sorted(glob.glob(os.path.join(root, "commands", "**", "*.md"), recursive=True)):
            arts.append({"kind": "command", "name": os.path.splitext(os.path.basename(f))[0], "path": f, "where": scope})
        for sf in ("settings.json", "settings.local.json"):
            sp = os.path.join(root, sf)
            try:
                hooks = json.load(open(sp)).get("hooks", {})
            except (OSError, ValueError):
                continue
            for event, groups in hooks.items():
                for g in groups or []:
                    for h in g.get("hooks", []) or []:
                        cmd = h.get("command", "")
                        missing = []
                        try:
                            toks = shlex.split(cmd)
                        except ValueError:
                            toks = cmd.split()
                        for t in toks:
                            t2 = os.path.expanduser(os.path.expandvars(t))
                            if "/" in t2 and re.search(r"\.(sh|py|js|ts|mjs|rb)$", t2) and not os.path.exists(t2):
                                missing.append(t)
                        arts.append({"kind": "hook", "name": f"{event}[{g.get('matcher','*') or '*'}]",
                                     "path": sp, "where": scope, "command": cmd[:120],
                                     "broken": missing})
    return arts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--project")
    ap.add_argument("--source", action="append", default=[],
                    help="skills source dir synced into ~/.claude/skills (repeatable)")
    ap.add_argument("--json")
    ap.add_argument("--top", type=int, default=60, help="max rows printed")
    ap.add_argument("--sessions", metavar="NAME", help="list transcripts where this skill/agent/command was used")
    a = ap.parse_args()

    use, scanned = scan_transcripts(a.days)
    if a.sessions:
        for kind in use:
            if a.sessions in use[kind]:
                ss = sorted(use[kind][a.sessions]["sessions"], key=lambda p: -os.path.getmtime(p))
                print(f"{kind} {a.sessions}: {len(ss)} sessions (newest first)")
                for p in ss[: a.top]:
                    print(f"  {p}")
                return
        print(f"{a.sessions}: no uses in the last {a.days or 'all'} days of transcripts")
        return

    sources = a.source or [p for p in os.environ.get("TUNEUP_SKILLS_SOURCE", "").split(os.pathsep) if p]
    arts = collect_artifacts(a.project, sources)
    now = time.time()
    for x in arts:
        k = x["kind"]
        u = None
        if k in use:
            u = use[k].get(x["name"])
            if k == "skill":
                # a skill started by typing /name shows up as a slash command
                c = use["command"].get(x["name"])
                if c and (u is None or c["last_ts"] > u["last_ts"]):
                    merged = {"count": c["count"] + (u["count"] if u else 0),
                              "last_ts": max(c["last_ts"], u["last_ts"] if u else ""),
                              "sessions": c["sessions"] | (u["sessions"] if u else set())}
                    u = merged
            if u is None and k == "skill":
                # plugin / namespaced invocations, e.g. "plugin:skill"
                for n, v in use[k].items():
                    if n.endswith(":" + x["name"]):
                        u = v; break
        if u:
            x["uses"] = u["count"]; x["last_used"] = u["last_ts"][:10]
            try:
                t = time.mktime(time.strptime(u["last_ts"][:10], "%Y-%m-%d"))
                x["idle_days"] = int((now - t) / 86400)
            except ValueError:
                x["idle_days"] = None
        elif k in ("skill", "agent", "command"):
            x["uses"] = 0; x["last_used"] = "never in window"; x["idle_days"] = 10**6
        else:
            x["last_used"] = f"edited {int(mtime_days(x['path']) or 0)}d ago"; x["idle_days"] = None

    print(f"Inventory — {len(arts)} artifacts, {scanned} transcripts scanned "
          f"(window: {a.days or 'all'} days)\n")
    order = {"claude-md": 0, "hook": 1, "agent": 2, "command": 3, "skill": 4}
    arts.sort(key=lambda x: (order[x["kind"]], -(x.get("idle_days") or 0)))
    shown = 0
    for x in arts:
        if shown >= a.top:
            print(f"… {len(arts) - shown} more rows — see --json"); break
        flag = ""
        if x["kind"] == "hook" and x.get("broken"):
            flag = f"  ⚠ BROKEN: missing {', '.join(x['broken'])}"
        elif x["kind"] == "agent" and x.get("model") == "MISSING":
            flag = "  ⚠ no model: line (inherits host model)"
        elif x.get("idle_days") == 10**6:
            flag = "  ⚠ unused"
        elif (x.get("idle_days") or 0) >= 42:
            flag = "  ⚠ idle 6+ weeks"
        extra = f" ({x['where']})" if x.get("where") else ""
        uses = f" · {x['uses']} uses" if "uses" in x else ""
        print(f"{x['kind']:<9} {x['name']}{extra} — {x['last_used']}{uses}{flag}")
        shown += 1
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(arts, fh, indent=1, default=list)
        print(f"\nfull list → {a.json}")


if __name__ == "__main__":
    main()
