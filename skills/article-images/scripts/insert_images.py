#!/usr/bin/env python3
"""Insert the images of an executed plan into the article, then verify.

Usage: insert_images.py <slug.plan.json> [--dry-run]

For every row not already inserted/skipped:
  - file missing or empty      -> status failed, nothing inserted
  - alt text fails the rules   -> status failed (fix the alt in the plan, re-run)
  - header + frontmatter mode  -> sets the observed key (scalar, list, or nested
                                  children; YAML or TOML), value written the way
                                  sibling posts write theirs
  - header otherwise           -> image line at the top of the body
  - body with `replaces`       -> swaps the line holding the old ref
  - body                       -> new line after the slot (matched by `after` text,
                                  falling back to `slot` index)
  - screenshot + placeholder   -> HTML comment TODO
Inserts bottom-up so line numbers stay valid, then checks that every image
ref in the article resolves on disk, writes <slug>.manifest.json next to the
plan, and updates row statuses in the plan. Prints a JSON summary.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from slots import analyze, first_words, IMG_RE  # noqa: E402

LAZY = {"image", "picture", "photo", "diagram", "chart", "figure", "illustration", "screenshot", "graphic"}


def alt_problem(alt, heading=None):
    if not alt or not alt.strip():
        return "empty alt"
    words = alt.split()
    if len(words) < 4:
        return "alt under four words"
    if alt.strip().lower() in LAZY or (heading and alt.strip().lower() == heading.strip().lower()):
        return "alt is a lazy word or just the heading"
    if re.match(r'^(an? )?(image|picture|photo) of\b', alt.strip(), re.I):
        return "alt starts with 'image of'"
    return None


def ref_for(row, project, article):
    root = Path(project["root"])
    f = root / row["file"]
    if project.get("ref_style") == "absolute":
        return project["url_prefix"].rstrip("/") + "/" + f.name
    return os.path.relpath(f, article.parent)


def resolve(ref, project, article):
    root = Path(project["root"])
    if ref.startswith(("http://", "https://", "data:")):
        return True
    ref = ref.split("?")[0].split("#")[0]
    if ref.startswith("/"):
        cands = [root / ref.lstrip("/"), root / "static" / ref.lstrip("/"),
                 root / "public" / ref.lstrip("/"), root / "src" / ref.lstrip("/"), root / "assets" / ref.lstrip("/")]
    else:
        cands = [article.parent / ref]
    return any(c.is_file() for c in cands)


def match_slot(row, slots):
    # normalize like slots.py does (it strips markdown punctuation, hyphens included)
    want = first_words(row.get("after") or "", 40).lower()
    if want:
        for s in slots:
            a = s["after"].lower()
            if a.startswith(want[:40]) or want.startswith(a[:40]):
                return s
    idx = row.get("slot")
    if isinstance(idx, int) and 0 <= idx < len(slots):
        return slots[idx]
    return None


def header_value(row, project, article, ref):
    """The header path written the way sibling posts write theirs."""
    root = Path(project["root"])
    f = root / row["file"]
    style = project.get("header_value_style", "url")
    if style == "url":
        return ref if ref.startswith("/") else "/" + row["file"].lstrip("/")
    if style == "relative":
        r = os.path.relpath(f, article.parent)
        return r if r.startswith("..") else "./" + r
    base = project.get("header_base", "article")
    base_dir = article.parent if base == "article" else root / base
    return os.path.relpath(f, base_dir)


def fm_bounds(lines):
    if not lines or lines[0].strip() not in ("---", "+++"):
        return None, None
    fence = lines[0].strip()
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == fence), None)
    return ("toml" if fence == "+++" else "yaml"), end


def block_end(lines, i, end):
    j = i + 1
    while j < end and (lines[j].startswith((" ", "\t")) or not lines[j].strip()):
        j += 1
    return j


def set_frontmatter_header(lines, project, value):
    """Set the header image in the frontmatter key/shape detect_project.py observed."""
    syntax, end = fm_bounds(lines)
    if end is None:
        return False
    key, shape = project["header_key"], project.get("header_shape", "scalar")
    kids = project.get("header_children") or []
    if syntax == "yaml":
        if shape == "scalar":
            block = [f"{key}: {value}"]
        elif shape == "list":
            block = [f"{key}:", f"  - {value}"]
        else:
            block = [f"{key}:"] + [f"  {k}: {value}" for k in kids]
        for i in range(1, end):
            if re.match(rf'^{re.escape(key)}:', lines[i]):
                j = block_end(lines, i, end) if not lines[i].split(":", 1)[1].strip() else i + 1
                if shape == "nested" and j > i + 1:
                    # keep the block's other children (alt, caption, ...); set only the image ones
                    kept = [l for l in lines[i + 1:j]
                            if not any(re.match(rf'^\s+{re.escape(k)}:', l) for k in kids)]
                    lines[i:j] = block + kept
                    return True
                lines[i:j] = block
                return True
        lines[end:end] = block
        return True
    # toml
    if shape in ("scalar", "list"):
        line = f'{key} = "{value}"' if shape == "scalar" else f'{key} = ["{value}"]'
        for i in range(1, end):
            if re.match(rf'^{re.escape(key)}\s*=', lines[i]):
                lines[i] = line
                return True
        first_table = next((i for i in range(1, end) if lines[i].startswith("[")), end)
        lines[first_table:first_table] = [line]
        return True
    for i in range(1, end):
        if lines[i].strip() == f"[{key}]":
            j = i + 1
            while j < end and not lines[j].startswith("["):
                j += 1
            body = [l for l in lines[i + 1:j] if not any(re.match(rf'^{re.escape(k)}\s*=', l) for k in kids)]
            lines[i:j] = [f"[{key}]"] + [f'{k} = "{value}"' for k in kids] + body
            return True
    lines[end:end] = [f"[{key}]"] + [f'{k} = "{value}"' for k in kids]
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    plan_path = Path(a.plan)
    plan = json.loads(plan_path.read_text())
    article = Path(plan["article"])
    project = plan["project"]
    root = Path(project["root"])
    lines = article.read_text(encoding="utf-8").split("\n")
    info = analyze(article, plan.get("interval", 500))
    slots = info["slots"]
    body_start = info["summary"]["body_start_line"] - 1

    edits = []      # (line_index, kind, payload) applied bottom-up
    results = []
    for row in plan["rows"]:
        if row.get("status") in ("inserted", "skipped"):
            continue
        rid = row.get("id")
        if row.get("lane") == "screenshot":
            if row.get("placeholder"):
                s = match_slot(row, slots)
                if s:
                    edits.append((s["after_line"], "insert",
                                  ["", f"<!-- TODO screenshot: {row.get('purpose', '')} -->"]))
                    row["status"] = "inserted"
            else:
                row["status"] = "skipped"
                row["reason"] = "screenshot: human TODO"
            results.append({"id": rid, "status": row["status"], "lane": "screenshot"})
            continue
        f = root / row.get("file", "")
        if not row.get("file") or not f.is_file() or f.stat().st_size == 0:
            row["status"], row["reason"] = "failed", f"file missing: {row.get('file')}"
            results.append({"id": rid, "status": "failed", "reason": row["reason"]})
            continue
        s = None if row.get("kind") == "header" else match_slot(row, slots)
        prob = alt_problem(row.get("alt"), s["heading"] if s else None)
        if prob:
            row["status"], row["reason"] = "failed", prob
            results.append({"id": rid, "status": "failed", "reason": prob})
            continue
        ref = ref_for(row, project, article)
        img_line = f"![{row['alt'].replace(']', '')}]({ref})"
        payload = ["", img_line] + ([f"*{row['caption']}*"] if row.get("caption") else [])
        row["ref"] = ref

        if row.get("kind") == "header":
            if project.get("header_mode") == "frontmatter":
                edits.append((-1, "frontmatter", header_value(row, project, article, ref)))
            else:
                edits.append((body_start, "insert", [img_line, ""]))
        elif row.get("replaces"):
            hit = next((i for i, l in enumerate(lines) if row["replaces"] in l), None)
            if hit is None:
                row["status"], row["reason"] = "failed", f"old ref not found: {row['replaces']}"
                results.append({"id": rid, "status": "failed", "reason": row["reason"]})
                continue
            edits.append((hit, "replace", [img_line] + payload[2:]))
        elif s:
            edits.append((s["after_line"], "insert", payload))
        else:
            row["status"], row["reason"] = "failed", "slot not found (article changed?)"
            results.append({"id": rid, "status": "failed", "reason": row["reason"]})
            continue
        row["status"] = "inserted"
        results.append({"id": rid, "status": "inserted", "ref": ref})

    # bottom-up so earlier line numbers stay valid; frontmatter edit last
    for idx, kind, payload in sorted(edits, key=lambda e: e[0], reverse=True):
        if kind == "insert":
            lines[idx:idx] = payload
        elif kind == "replace":
            lines[idx:idx + 1] = payload
    for idx, kind, payload in edits:
        if kind == "frontmatter" and not set_frontmatter_header(lines, project, payload):
            results.append({"id": "header", "status": "failed", "reason": "no frontmatter to write the header into"})

    text = "\n".join(lines)
    unresolved = []
    for i, l in enumerate(lines):
        for m in IMG_RE.finditer(l):
            r = m.group(2) or m.group(3)
            if not resolve(r, project, article):
                unresolved.append({"line": i + 1, "ref": r})

    summary = {
        "dry_run": a.dry_run,
        "inserted": sum(1 for r in results if r["status"] == "inserted"),
        "failed": [r for r in results if r["status"] == "failed"],
        "skipped": [r for r in results if r["status"] == "skipped"],
        "unresolved_refs": unresolved,
    }
    if a.dry_run:
        print(json.dumps(summary, indent=1))
        return
    article.write_text(text, encoding="utf-8")
    manifest = {
        "article": str(article), "slug": plan["slug"], "updated": datetime.now().isoformat(timespec="seconds"),
        "style": plan.get("style", {}),
        "images": [{
            "id": r.get("id"), "kind": r.get("kind"), "lane": r.get("lane"), "file": r.get("file"),
            "ref": r.get("ref"), "alt": r.get("alt"), "caption": r.get("caption"),
            "source_file": r.get("source_file"), "model": r.get("model"),
            "hash": hashlib.sha1((r.get("prompt") or r.get("spec") or "").encode()).hexdigest()[:12],
            "status": r.get("status"), "reason": r.get("reason"),
        } for r in plan["rows"]],
    }
    plan_path.write_text(json.dumps(plan, indent=1))
    mpath = plan_path.with_name(plan_path.name.replace(".plan.json", ".manifest.json"))
    mpath.write_text(json.dumps(manifest, indent=1))
    summary["manifest"] = str(mpath)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
