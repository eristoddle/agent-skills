"""Load a style profile (markdown with YAML frontmatter) into a palette dict.

Shared by render_chart.py and render_diagram.py. Without a profile, a neutral
light palette is used.
"""
from pathlib import Path

DEFAULT_PALETTE = {
    "background": "#ffffff",
    "surface": "#f4f4f5",
    "text": "#18181b",
    "muted": "#a1a1aa",
    "accent": "#e4572e",
    "secondary": ["#2e86ab", "#f2c14e", "#76b041"],
}


def load_profile(path):
    if not path:
        return {"palette": dict(DEFAULT_PALETTE), "font": "DejaVu Sans"}
    import yaml
    text = Path(path).read_text(encoding="utf-8")
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        meta = yaml.safe_load(text[3:end]) or {}
    pal = dict(DEFAULT_PALETTE)
    pal.update(meta.get("palette") or {})
    if isinstance(pal.get("secondary"), str):
        pal["secondary"] = [pal["secondary"]]
    meta["palette"] = pal
    meta.setdefault("font", "DejaVu Sans")
    return meta


def luminance(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
