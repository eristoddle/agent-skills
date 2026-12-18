# Placement

`scripts/slots.py` splits the body into windows of ~interval words (default 500) and lists legal slots in each: paragraph boundaries that are not inside or directly before a continuation of a code fence, list, table, blockquote, HTML block, or frontmatter. Each slot has an index, the line number, and the first words of the paragraph it follows. Each window has cheap signal counts so you know where to look first; they are hints, not decisions.

## Window analysis (all modes)

Read the **whole window**, not the 600 characters around one slot. For each window answer:
1. What is this stretch actually about? (one line)
2. Is there a passage that earns a technical lane (`references/lanes.md`, "When a window earns a technical lane")? Which paragraph?
3. If not, is there a metaphor, story beat, or concept worth an illustration?

## Modes

### rhythm (default for general posts)
- One body image per window. Slot: the last legal slot of the window by default, or right after the strongest paragraph if one stands out.
- Lane: almost always `illustration` built from the window's main idea. If a window plainly earns a diagram or chart, use it (this is still rhythm; the count is what is fixed).
- Under one full window of body text: header only.

### hunt
- No fixed count. Score every window; only windows with an earned lane get an image. The image goes **right after the paragraph that earned it** (spatial contiguity), not at window end.
- Decorative budget: at most one pure illustration per three windows in hunt mode, and never one on every section.
- Minimum gap between body images: ~250 words. If two earners are closer, keep the stronger.
- Zero body images is an acceptable result. Say so plainly rather than inventing one.

### mixed (default for technical posts)
- Hunt first: place every earned diagram/chart.
- Then fill: any stretch longer than ~1.5 × interval with no image gets an illustration at its best slot.
- Same minimum gap as hunt.

### passage
- The user points at a passage ("an image for the bit about retries"). Find it, propose 2-3 lane options for that one slot (first option is your pick), one plan row.

## Is it technical?

Technical if any of: three or more code fences; commands, APIs, config, or architecture are the subject; the article's main claims are numeric (benchmarks, prices, latency). When in doubt in interactive mode, pick mixed and say so in the settings line; the user can switch.

## Existing images

`slots.py` reports existing image refs with their line numbers. Default: keep them, treat them as occupying their window, and do not place another image within the minimum gap. If the user says replace, plan a row with `replaces: <old ref>` and `insert_images.py` swaps the line in place.
