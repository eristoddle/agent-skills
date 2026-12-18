#!/usr/bin/env python3
"""Work out where images for a markdown article should go and how to reference them.

Usage: detect_project.py <article.md>

Prints JSON: project type, root, slug, year, image_dir (relative to root),
ref_style + url_prefix, header_mode (+ header settings), work_dir, style
profiles found, and `why` (the evidence for each choice, to repeat back to
the user).

Order of preference: what sibling posts actually do (image folder, absolute vs
relative refs, which frontmatter key holds the header image), then the
per-generator defaults in references/output.md.
"""
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
IMG_REF_RE = re.compile(r'!\[[^\]]*\]\(([^)\s]+)')
DATE_PREFIX_RE = re.compile(r'^(\d{4})-\d{2}-\d{2}-')
IMG_EXT = r'\.(?:jpe?g|png|webp|gif|svg|avif)'
YEAR_SEG = re.compile(r'^(19|20)\d{2}$')
# where an absolute URL path can live on disk, by generator
STATIC_DIRS = {"jekyll": [""], "hugo": ["static", "assets", ""], "astro": ["public", ""],
               "eleventy": ["", "src", "public"], "plain": [""]}


def find_up(start, names):
    for d in [start, *start.parents]:
        for name in names:
            hits = list(d.glob(name))
            if hits:
                return d, hits[0]
    return None, None


def git_root(start):
    d, _ = find_up(start, [".git"])
    return d


def slug_and_year(article):
    stem = article.stem
    if stem in ("index", "_index"):
        stem = article.parent.name
    m = DATE_PREFIX_RE.match(stem)
    year = m.group(1) if m else None
    slug = DATE_PREFIX_RE.sub("", stem)
    slug = re.sub(r'[^a-z0-9]+', '-', slug.lower()).strip('-')[:50].rstrip('-')
    if not year:
        try:
            fm = article.read_text(encoding="utf-8", errors="ignore")[:2000]
        except OSError:
            fm = ""
        dm = re.search(r'^date\s*[:=]\s*["\']?(\d{4})', fm, re.M)
        year = dm.group(1) if dm else None
    return slug, year


def siblings(root, article, limit=40):
    """Other markdown articles near this one, most recent first."""
    found = sorted(article.parent.rglob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    up = article.parent.parent
    if len(found) < 5 and (up == root or root in up.parents):
        found += sorted(up.rglob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    out, seen = [], set()
    for p in found:
        if p == article or p in seen or "node_modules" in p.parts:
            continue
        seen.add(p)
        out.append(p)
    return out[:limit]


def read_head(p, n=None):
    try:
        t = p.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""
    return t[:n] if n else t


def templatize(segments, sib_slug, sib_stem, sib_year):
    """Turn one sibling's image folder into a template: its slug -> {slug}, its year -> {year}."""
    out = []
    for s in segments:
        if s and s in (sib_slug, sib_stem):
            out.append("{slug}")
        elif YEAR_SEG.match(s) and (sib_year is None or s == sib_year):
            out.append("{year}")
        else:
            out.append(s)
    return "/".join(out)


def observe_refs(root, sibs):
    """Templates for where sibling posts keep images, split by absolute and relative refs."""
    absolute, relative = Counter(), Counter()
    for p in sibs:
        refs = [r for r in IMG_REF_RE.findall(read_head(p)) if not r.startswith(("http://", "https://", "data:"))]
        if not refs:
            continue
        s_slug, s_year = slug_and_year(p)
        s_stem = p.parent.name if p.stem in ("index", "_index") else p.stem
        for r in refs:
            r = r.split("?")[0].split("#")[0]
            if r.startswith("/"):
                segs = r.strip("/").split("/")[:-1]
                absolute[templatize(segs, s_slug, s_stem, s_year)] += 1
            else:
                disk = (p.parent / r).resolve().parent
                rel = os.path.relpath(disk, p.parent)
                segs = [] if rel == "." else rel.split(os.sep)
                relative[templatize(segs, s_slug, s_stem, s_year)] += 1
    return absolute, relative


def fill(template, slug, year):
    if "{year}" in template and not year:
        return None
    return template.replace("{slug}", slug).replace("{year}", year or "")


def url_to_disk(root, kind, url_dir):
    """Where an absolute URL folder lives on disk: the first static dir that already holds it."""
    url_dir = url_dir.strip("/")
    cands = STATIC_DIRS.get(kind, [""])
    for base in cands:
        if (root / base / url_dir).is_dir():
            return str(Path(base) / url_dir) if base else url_dir
    # the folder may not exist yet (new slug or year): use the static dir its parent lives in
    parent = url_dir.rsplit("/", 1)[0] if "/" in url_dir else ""
    for base in cands:
        if parent and (root / base / parent).is_dir():
            return str(Path(base) / url_dir) if base else url_dir
    base = cands[0]
    return str(Path(base) / url_dir) if base else url_dir


# ---- header image in frontmatter -------------------------------------------

FM_SCALAR = re.compile(r'^([A-Za-z_][\w-]*)\s*[:=]\s*["\']?([^"\'\s\]]+' + IMG_EXT + r')["\']?\s*$', re.M | re.I)
FM_INLINE_LIST = re.compile(r'^([A-Za-z_][\w-]*)\s*[:=]\s*\[\s*["\']?([^"\'\s,\]]+' + IMG_EXT + r')', re.M | re.I)
FM_BLOCK_LIST = re.compile(r'^([A-Za-z_][\w-]*):\s*\n\s+-\s*["\']?([^"\'\s]+' + IMG_EXT + r')', re.M | re.I)
FM_NESTED = re.compile(r'^([A-Za-z_][\w-]*):\s*\n((?:[ \t]+.*\n?)+)', re.M)
FM_CHILD = re.compile(r'^[ \t]+([A-Za-z_][\w-]*):\s*["\']?([^"\'\s]+' + IMG_EXT + r')["\']?\s*$', re.M | re.I)


def frontmatter(text):
    if text.startswith("---"):
        end = text.find("\n---", 3)
        return ("yaml", text[3:end] + "\n") if end > 0 else (None, "")
    if text.startswith("+++"):
        end = text.find("\n+++", 3)
        return ("toml", text[3:end] + "\n") if end > 0 else (None, "")
    return (None, "")


def header_candidates(fm):
    """(shape, key, children, value) for each frontmatter entry that holds an image path."""
    out = []
    for m in FM_SCALAR.finditer(fm):
        out.append(("scalar", m.group(1), (), m.group(2)))
    for m in FM_INLINE_LIST.finditer(fm):
        out.append(("list", m.group(1), (), m.group(2)))
    for m in FM_BLOCK_LIST.finditer(fm):
        out.append(("list", m.group(1), (), m.group(2)))
    for m in FM_NESTED.finditer(fm):
        kids = FM_CHILD.findall(m.group(2))
        if kids:
            out.append(("nested", m.group(1), tuple(k for k, _ in kids), kids[0][1]))
    return out


def value_style(v):
    if v.startswith(("http://", "https://")):
        return "remote"
    if v.startswith("/"):
        return "url"
    if v.startswith(("./", "../")):
        return "relative"
    return "bare"


def bare_base(root, sib, value, kind):
    """A bare value like `2026/x.jpg` is relative to some folder; find the one where it exists."""
    bases = [sib.parent, root / "images", root / "assets" / "images", root / "assets", root / "static",
             root / "static" / "images", root / "public", root / "public" / "images", root / "src" / "assets", root]
    for b in bases:
        if (b / value).is_file():
            return "article" if b == sib.parent else os.path.relpath(b, root)
    return None


def observe_header(root, sibs, kind):
    counts, examples = Counter(), {}
    n = 0
    for p in sibs:
        syntax, fm = frontmatter(read_head(p, 4000))
        if not syntax:
            continue
        n += 1
        for shape, key, kids, value in header_candidates(fm):
            k = (syntax, shape, key, kids, value_style(value))
            counts[k] += 1
            examples.setdefault(k, (p, value))
    if not counts:
        return None
    (syntax, shape, key, kids, style), hits = counts.most_common(1)[0]
    need = 3 if n >= 5 else 2
    if hits < need or style == "remote":
        return None
    sib, value = examples[(syntax, shape, key, kids, style)]
    out = {"header_mode": "frontmatter", "header_key": key, "header_shape": shape,
           "header_children": list(kids), "header_value_style": style, "frontmatter_syntax": syntax,
           "header_evidence": f"{hits} sibling posts set `{key}` ({shape}) in frontmatter, e.g. {value}"}
    if style == "bare":
        base = bare_base(root, sib, value, kind)
        if base is None:
            return None
        out["header_base"] = base
    return out


# ---- per-generator defaults (references/output.md) --------------------------

def defaults(kind, root, article, slug, year):
    here = article.parent
    if kind == "jekyll":
        if year and (root / "images" / year).is_dir():
            return dict(ref_style="absolute", url_prefix=f"/images/{year}/", image_dir=f"images/{year}"), f"images/{year}/ exists"
        return dict(ref_style="absolute", url_prefix=f"/images/{slug}/", image_dir=f"images/{slug}"), "Jekyll default /images/<slug>/"
    if kind == "hugo" and article.name == "index.md":
        return dict(ref_style="relative", url_prefix="", image_dir=str(here.relative_to(root))), "Hugo page bundle: images live next to index.md"
    if kind == "hugo":
        return dict(ref_style="absolute", url_prefix=f"/images/{slug}/", image_dir=f"static/images/{slug}"), "Hugo default static/images/<slug>/"
    if kind == "astro":
        return dict(ref_style="absolute", url_prefix=f"/images/{slug}/", image_dir=f"public/images/{slug}"), "Astro default public/images/<slug>/"
    if kind == "eleventy":
        base = "src/images" if (root / "src").is_dir() and root / "src" in article.parents else "images"
        return dict(ref_style="absolute", url_prefix=f"/images/{slug}/", image_dir=f"{base}/{slug}"), \
            f"Eleventy default {base}/<slug>/ (make sure passthrough copy includes it)"
    sub = here / "images"
    img_dir = (sub / slug) if sub.is_dir() else here
    return dict(ref_style="relative", url_prefix="", image_dir=str(img_dir.relative_to(root))), \
        ("images/ folder exists next to the file" if sub.is_dir() else "same folder as the file")


def profiles(root):
    found = []
    for d in [root / ".article-images" / "styles", SKILL_DIR / "styles"]:
        if d.is_dir():
            found += [str(p) for p in sorted(d.glob("*.md"))]
    return found


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    article = Path(sys.argv[1]).resolve()
    if not article.is_file():
        sys.exit(f"not a file: {article}")
    here = article.parent
    slug, year = slug_and_year(article)
    why = []

    kind, root = "plain", None
    for k, markers in [("jekyll", ["_config.yml"]),
                       ("hugo", ["hugo.toml", "hugo.yaml", "hugo.json", "config.toml"]),
                       ("astro", ["astro.config.*"]),
                       ("eleventy", [".eleventy.js", "eleventy.config.*"])]:
        d, hit = find_up(here, markers)
        if d and (root is None or len(d.parts) > len(root.parts)):
            kind, root = k, d
            why.append(f"{k}: found {hit.name} in {d}")
    if root is None:
        root = git_root(here) or here
        why.append("plain markdown: no static-site config found above the file")

    sibs = siblings(root, article)
    absolute, relative = observe_refs(root, sibs)
    out = {"project": kind, "root": str(root), "article": str(article), "slug": slug, "year": year}

    chosen = None
    total = sum(absolute.values()) + sum(relative.values())
    if total >= 2:
        use_abs = sum(absolute.values()) >= sum(relative.values())
        counter = absolute if use_abs else relative
        for tmpl, hits in counter.most_common():
            path = fill(tmpl, slug, year)
            if path is None:
                continue
            if use_abs:
                url = "/" + path + "/" if path else "/"
                chosen = dict(ref_style="absolute", url_prefix=url, image_dir=url_to_disk(root, kind, path))
                why.append(f"sibling posts reference images under /{tmpl}/ ({hits} refs)")
            else:
                disk = (here / path).resolve() if path else here
                try:
                    image_dir = str(disk.relative_to(root))
                except ValueError:
                    continue
                chosen = dict(ref_style="relative", url_prefix="", image_dir=image_dir)
                why.append(f"sibling posts use relative refs into ./{tmpl or '.'} ({hits} refs)")
            break
    if chosen is None:
        chosen, reason = defaults(kind, root, article, slug, year)
        why.append(reason if total < 2 else f"sibling refs gave no usable folder; {reason}")
    out.update(chosen)
    if out["image_dir"] in ("", "."):
        out["image_dir"] = "."

    hdr = observe_header(root, sibs, kind)
    if hdr:
        why.append(hdr.pop("header_evidence"))
        out.update(hdr)
    else:
        out["header_mode"] = "inline"
        why.append("no frontmatter header convention in sibling posts: header goes inline at the top")

    out.update(
        work_dir=str(root / ".article-images"),
        profiles=profiles(root),
        sample_refs=[t for t, _ in (absolute + relative).most_common(5)],
        why=why,
    )
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
