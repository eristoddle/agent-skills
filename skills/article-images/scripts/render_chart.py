#!/usr/bin/env python3
"""Render a chart from a JSON spec with the style profile's palette.

Usage: render_chart.py <spec.json> --out <chart.png> [--profile <style.md>]

Spec:
{
  "type": "bars" | "hbars" | "line" | "grouped",
  "title": "p95 latency by config",
  "subtitle": "lower is better",                 (optional)
  "labels": ["baseline", "cache", "cache+queue"],
  "series": [{"name": "p95 ms", "values": [840, 310, 220]}],
  "highlight": "cache+queue",                    (optional, label drawn in accent)
  "xlabel": "", "ylabel": "ms",                  (optional)
  "value_fmt": "{:,.0f}",                        (optional, labels on bars)
  "reference_line": {"value": 15000, "label": "threshold"},  (optional, dashed line)
  "source": "author's benchmark, this article"   (REQUIRED)
}
Prints JSON. Refuses a spec without `source`: a chart whose numbers you
cannot attribute is a chart with invented numbers.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from style_profile import load_profile  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--profile")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    if not spec.get("source"):
        print(json.dumps({"ok": False, "error": "spec has no `source`"}))
        sys.exit(2)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    prof = load_profile(a.profile)
    p = prof["palette"]
    plt.rcParams.update({
        "font.family": prof.get("font") if prof.get("font") not in (None, "system-ui") else "DejaVu Sans",
        "text.color": p["text"], "axes.labelcolor": p["text"],
        "xtick.color": p["text"], "ytick.color": p["text"],
        "axes.edgecolor": p["muted"], "figure.facecolor": p["background"], "axes.facecolor": p["background"],
    })
    labels = spec["labels"]
    series = spec["series"]
    hl = spec.get("highlight")
    fmt = spec.get("value_fmt", "{:,.4g}")
    kind = spec.get("type", "bars")
    palette = [p["accent"], *p["secondary"], p["muted"]]

    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=200)
    if kind in ("bars", "hbars"):
        vals = series[0]["values"]
        colors = [p["accent"] if (hl is None or lab == hl) else p["muted"] for lab in labels]
        if hl is None:
            colors = [p["accent"]] * len(labels)
        bars = (ax.barh if kind == "hbars" else ax.bar)(labels, vals, color=colors)
        for bar, v in zip(bars, vals):
            if kind == "hbars":
                ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2, " " + fmt.format(v),
                        va="center", color=p["text"], fontsize=10)
            else:
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), fmt.format(v),
                        ha="center", va="bottom", color=p["text"], fontsize=10)
        if kind == "hbars":
            ax.invert_yaxis()
    elif kind == "grouped":
        import numpy as np
        x = np.arange(len(labels))
        w = 0.8 / len(series)
        for i, s in enumerate(series):
            ax.bar(x + i * w - 0.4 + w / 2, s["values"], w, label=s["name"], color=palette[i % len(palette)])
        ax.set_xticks(x, labels)
        ax.legend(frameon=False)
    elif kind == "line":
        for i, s in enumerate(series):
            ax.plot(labels, s["values"], marker="o", linewidth=2.2, label=s["name"],
                    color=palette[i % len(palette)])
        if len(series) > 1:
            ax.legend(frameon=False)
    else:
        print(json.dumps({"ok": False, "error": f"unknown type {kind}"}))
        sys.exit(2)

    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ref = spec.get("reference_line")
    if ref:
        line = ax.axvline if kind == "hbars" else ax.axhline
        line(ref["value"], color=p["text"], linestyle="--", linewidth=1.4, alpha=0.8)
        lbl = f'{ref.get("label", "")} ({fmt.format(ref["value"])})'.strip()
        if kind == "hbars":
            ax.text(ref["value"], -0.6, " " + lbl, color=p["text"], fontsize=9.5, va="bottom")
        else:
            ax.text(len(labels) - 0.5, ref["value"], lbl + " ", color=p["text"], fontsize=9.5, ha="right", va="bottom")
    ax.grid(axis="x" if kind == "hbars" else "y", color=p["muted"], alpha=0.3)
    ax.set_axisbelow(True)
    ax.set_xlabel(spec.get("xlabel", ""))
    ax.set_ylabel(spec.get("ylabel", ""))
    fig.suptitle(spec.get("title", ""), x=0.06, ha="left", fontsize=15, fontweight="bold", color=p["text"])
    if spec.get("subtitle"):
        ax.set_title(spec["subtitle"], loc="left", fontsize=10.5, color=p["muted"])
    fig.text(0.06, 0.015, f"Source: {spec['source']}", fontsize=8.5, color=p["muted"])
    fig.tight_layout(rect=(0.02, 0.04, 1, 0.95))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor=p["background"])
    print(json.dumps({"ok": True, "out": str(out)}))


if __name__ == "__main__":
    main()
