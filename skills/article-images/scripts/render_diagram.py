#!/usr/bin/env python3
"""Render a diagram source (.mmd, .d2, .svg) to PNG, themed from the style profile.

Usage:
  render_diagram.py --check
  render_diagram.py <source> --out <diagram.png> [--profile <style.md>] [--scale 2]

Renderers:
  .mmd  Mermaid via `npx -y @mermaid-js/mermaid-cli` (first run downloads it)
  .d2   D2 via the `d2` binary (brew install d2)
  .svg  hand-authored SVG, screenshotted with Playwright (python) at --scale
Prints JSON; on failure includes the renderer's stderr tail so the source can be fixed.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from style_profile import load_profile, luminance  # noqa: E402

MMDC = ["npx", "-y", "@mermaid-js/mermaid-cli"]


def check():
    out = {"mermaid": bool(shutil.which("npx")), "d2": bool(shutil.which("d2"))}
    try:
        import playwright  # noqa: F401
        out["svg"] = True
    except ImportError:
        out["svg"] = False
    out["notes"] = []
    if not out["d2"]:
        out["notes"].append("d2 missing: brew install d2 (use Mermaid or SVG meanwhile)")
    if not out["svg"]:
        out["notes"].append("playwright missing: pip install playwright && playwright install chromium")
    print(json.dumps(out))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    return r.returncode, (r.stderr or r.stdout)[-800:]


def mermaid(src, out, pal, scale, prof=None):
    prof = prof or {}
    dark = luminance(pal["background"]) < 0.5
    cfg = {"theme": "base", "themeVariables": {
        "background": pal["background"], "primaryColor": pal["surface"], "primaryTextColor": pal["text"],
        "primaryBorderColor": pal.get("border", pal["accent"]), "lineColor": pal["muted"],
        "secondaryColor": pal["secondary"][0], "tertiaryColor": pal["background"],
        "edgeLabelBackground": pal["background"], "clusterBkg": pal["background"],
        "clusterBorder": pal["muted"], "titleColor": pal["text"],
        "fontFamily": prof.get("diagram_font", "system-ui, -apple-system, Segoe UI, sans-serif"),
        "darkMode": dark}}
    # sources carry their own <br/> breaks; a wide wrap stops Mermaid re-wrapping them into narrow towers
    cfg["flowchart"] = {"wrappingWidth": 420, "htmlLabels": True, "nodeSpacing": 40, "rankSpacing": 55}
    if prof.get("mermaid_look"):  # e.g. handDrawn (Mermaid 11+)
        cfg["look"] = prof["mermaid_look"]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg, f)
    cmd = MMDC + ["-i", str(src), "-o", str(out), "-c", f.name, "-b", pal["background"], "-s", str(scale)]
    chrome = playwright_chrome()
    if chrome:  # mmdc's puppeteer usually has no browser of its own; reuse Playwright's
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as pf:
            json.dump({"executablePath": chrome, "args": ["--no-sandbox"]}, pf)
        cmd += ["-p", pf.name]
    return run(cmd)


def playwright_chrome():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            path = p.chromium.executable_path
        return path if Path(path).exists() else None
    except Exception:
        return None


def d2(src, out, pal, scale):
    theme = "200" if luminance(pal["background"]) < 0.5 else "0"
    return run(["d2", "--theme", theme, "--pad", "40", "--scale", str(scale), str(src), str(out)])


def svg(src, out, pal, scale):
    from playwright.sync_api import sync_playwright
    markup = Path(src).read_text(encoding="utf-8")
    html = f"<html><body style='margin:0;background:{pal['background']}'>{markup}</body></html>"
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            page = b.new_page(device_scale_factor=scale)
            page.set_content(html)
            page.locator("svg").first.screenshot(path=str(out))
            b.close()
        return 0, ""
    except Exception as e:
        return 1, str(e)[-800:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--profile")
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        return check()
    if not a.source or not a.out:
        ap.error("source and --out are required")
    src, out = Path(a.source), Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    prof = load_profile(a.profile)
    pal = prof["palette"]
    ext = src.suffix.lower()
    fn = {".mmd": mermaid, ".mermaid": mermaid, ".d2": d2, ".svg": svg}.get(ext)
    if not fn:
        print(json.dumps({"ok": False, "error": f"unsupported source type {ext}"}))
        sys.exit(2)
    if fn is d2 and not shutil.which("d2"):
        print(json.dumps({"ok": False, "error": "d2 not installed (brew install d2); rewrite as Mermaid or SVG"}))
        sys.exit(3)
    code, err = fn(src, out, pal, a.scale, prof) if fn is mermaid else fn(src, out, pal, a.scale)
    ok = code == 0 and out.is_file() and out.stat().st_size > 0
    print(json.dumps({"ok": ok, "out": str(out), "renderer": ext.lstrip("."), **({} if ok else {"error": err})}))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
